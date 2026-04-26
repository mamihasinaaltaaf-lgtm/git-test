"""Clip endpoints — list, detail, download."""

import json
import os

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.clip import Clip
from app.models.user import User
from app.models.video import Video
from app.schemas.clip import ClipContentResponse, ClipDownloadRequest, ClipResponse

router = APIRouter()


@router.get("/video/{video_id}", response_model=list[ClipResponse])
def list_clips_for_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all clips for a video."""
    video = (
        db.query(Video)
        .filter(Video.id == video_id, Video.user_id == current_user.id)
        .first()
    )
    if not video:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    clips = (
        db.query(Clip)
        .filter(Clip.video_id == video_id)
        .order_by(Clip.rank)
        .all()
    )

    return [_build_clip_response(clip) for clip in clips]


@router.get("/{clip_id}", response_model=ClipResponse)
def get_clip(
    clip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get clip details with viral score and generated content."""
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")

    # Verify ownership
    video = (
        db.query(Video)
        .filter(Video.id == clip.video_id, Video.user_id == current_user.id)
        .first()
    )
    if not video:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    return _build_clip_response(clip)


@router.post("/{clip_id}/download")
def download_clip(
    clip_id: int,
    request: ClipDownloadRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Download an optimized clip for a specific platform."""
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")

    # Verify ownership
    video = (
        db.query(Video)
        .filter(Video.id == clip.video_id, Video.user_id == current_user.id)
        .first()
    )
    if not video:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    # Get file path for requested platform
    platform_paths = {
        "tiktok": clip.file_path_tiktok,
        "instagram_reels": clip.file_path_reels,
        "youtube_shorts": clip.file_path_shorts,
    }
    file_path = platform_paths.get(request.platform)

    if not file_path or not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Clip not available for platform: {request.platform}",
        )

    filename = f"viralai_clip_{clip_id}_{request.platform}.mp4"
    return FileResponse(file_path, media_type="video/mp4", filename=filename)


def _build_clip_response(clip: Clip) -> ClipResponse:
    """Build a ClipResponse from a Clip model."""
    content = None
    if clip.content:
        content = ClipContentResponse(
            hooks=json.loads(clip.content.hooks_json) if clip.content.hooks_json else [],
            title=clip.content.title,
            caption=clip.content.caption,
            hashtags=json.loads(clip.content.hashtags) if clip.content.hashtags else [],
            title_tiktok=clip.content.title_tiktok,
            title_reels=clip.content.title_reels,
            title_shorts=clip.content.title_shorts,
        )

    return ClipResponse(
        id=clip.id,
        video_id=clip.video_id,
        start_time=clip.start_time,
        end_time=clip.end_time,
        duration=clip.duration,
        virality_score=clip.virality_score,
        rank=clip.rank,
        transcript_text=clip.transcript_text,
        has_tiktok=bool(clip.file_path_tiktok),
        has_reels=bool(clip.file_path_reels),
        has_shorts=bool(clip.file_path_shorts),
        content=content,
        created_at=clip.created_at,
    )
