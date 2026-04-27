"""Video endpoints — upload, status, list."""

import os
import shutil
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import settings
from app.core.database import get_db
from app.models.user import User
from app.models.video import Video, VideoStatus
from app.schemas.video import VideoResponse, VideoUploadResponse
from app.services.clip_optimizer import get_video_duration
from app.services.video_processor import process_video

router = APIRouter()


@router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile,
    title: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a video for processing."""
    # Validate file type
    allowed_types = {"video/mp4", "video/mpeg", "video/quicktime", "video/x-msvideo", "video/webm"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported file type: {file.content_type}."
                f" Allowed: {', '.join(allowed_types)}"
            ),
        )

    # Check file size
    content = await file.read()
    file_size = len(content)
    max_size = settings.max_video_size_mb * 1024 * 1024
    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.max_video_size_mb}MB",
        )

    # Save file
    upload_dir = os.path.join(settings.upload_dir, f"videos/{current_user.id}")
    os.makedirs(upload_dir, exist_ok=True)

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(upload_dir, safe_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    # Get duration
    duration = get_video_duration(file_path)

    # Create video record
    video = Video(
        user_id=current_user.id,
        title=title or file.filename or "Untitled",
        original_filename=file.filename or "unknown",
        file_path=file_path,
        file_size=file_size,
        duration=duration,
        status=VideoStatus.UPLOADED,
    )
    db.add(video)
    db.commit()
    db.refresh(video)

    # Process video synchronously for MVP
    # In production, this would be a Celery task
    try:
        process_video(db, video.id)
    except Exception:
        pass  # Status is set to FAILED inside process_video

    db.refresh(video)
    return VideoUploadResponse(
        id=video.id,
        title=video.title,
        status=video.status.value,
        message=(
            "Video processed successfully!"
            if video.status == VideoStatus.COMPLETED
            else f"Video status: {video.status.value}"
        ),
    )


@router.get("/", response_model=list[VideoResponse])
def list_videos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20,
):
    """List user's videos."""
    videos = (
        db.query(Video)
        .filter(Video.user_id == current_user.id)
        .order_by(Video.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        VideoResponse(
            id=v.id,
            title=v.title,
            original_filename=v.original_filename,
            duration=v.duration,
            status=v.status.value,
            error_message=v.error_message,
            clip_count=len(v.clips),
            created_at=v.created_at,
        )
        for v in videos
    ]


@router.get("/{video_id}", response_model=VideoResponse)
def get_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get video details."""
    video = (
        db.query(Video)
        .filter(Video.id == video_id, Video.user_id == current_user.id)
        .first()
    )
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    return VideoResponse(
        id=video.id,
        title=video.title,
        original_filename=video.original_filename,
        duration=video.duration,
        status=video.status.value,
        error_message=video.error_message,
        clip_count=len(video.clips),
        created_at=video.created_at,
    )


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a video and its associated clips."""
    video = (
        db.query(Video)
        .filter(Video.id == video_id, Video.user_id == current_user.id)
        .first()
    )
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    # Delete files
    if os.path.exists(video.file_path):
        os.remove(video.file_path)

    clips_dir = os.path.join(settings.upload_dir, f"clips/{video.id}")
    if os.path.exists(clips_dir):
        shutil.rmtree(clips_dir)

    db.delete(video)
    db.commit()
