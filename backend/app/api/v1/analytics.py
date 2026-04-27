"""Analytics endpoints — dashboard, performance tracking, feedback."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.analytics import ClipPerformance
from app.models.clip import Clip
from app.models.user import User
from app.models.video import Video
from app.schemas.analytics import (
    AnalyticsDashboard,
    ClipPerformanceCreate,
    ClipPerformanceResponse,
)
from app.services.feedback_loop import process_feedback

router = APIRouter()


@router.get("/dashboard", response_model=AnalyticsDashboard)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get analytics dashboard data."""
    # Total videos
    total_videos = (
        db.query(func.count(Video.id))
        .filter(Video.user_id == current_user.id)
        .scalar()
    ) or 0

    # Total clips
    total_clips = (
        db.query(func.count(Clip.id))
        .join(Video)
        .filter(Video.user_id == current_user.id)
        .scalar()
    ) or 0

    # Average virality score
    avg_score = (
        db.query(func.avg(Clip.virality_score))
        .join(Video)
        .filter(Video.user_id == current_user.id)
        .scalar()
    ) or 0.0

    # Top performing clips (by virality score)
    top_clips = (
        db.query(Clip)
        .join(Video)
        .filter(Video.user_id == current_user.id)
        .order_by(Clip.virality_score.desc())
        .limit(5)
        .all()
    )
    top_performing = [
        {
            "clip_id": c.id,
            "video_id": c.video_id,
            "virality_score": round(c.virality_score, 4),
            "duration": c.duration,
            "rank": c.rank,
        }
        for c in top_clips
    ]

    # Virality distribution (buckets)
    all_clips = (
        db.query(Clip.virality_score)
        .join(Video)
        .filter(Video.user_id == current_user.id)
        .all()
    )
    distribution = _compute_distribution([c.virality_score for c in all_clips])

    # Performance over time
    videos_by_date = (
        db.query(
            func.date(Video.created_at).label("date"),
            func.count(Video.id).label("count"),
        )
        .filter(Video.user_id == current_user.id)
        .group_by(func.date(Video.created_at))
        .order_by(func.date(Video.created_at))
        .limit(30)
        .all()
    )
    performance_timeline = [
        {"date": str(row.date), "videos": row.count} for row in videos_by_date
    ]

    # Improvement suggestions
    suggestions = _generate_suggestions(avg_score, total_videos, total_clips)

    return AnalyticsDashboard(
        total_videos=total_videos,
        total_clips=total_clips,
        avg_virality_score=round(avg_score, 4),
        top_performing_clips=top_performing,
        virality_distribution=distribution,
        performance_over_time=performance_timeline,
        improvement_suggestions=suggestions,
    )


@router.post("/performance", response_model=ClipPerformanceResponse)
def record_clip_performance(
    data: ClipPerformanceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Record performance data for a clip (feedback loop input)."""
    # Verify ownership
    clip = db.query(Clip).filter(Clip.id == data.clip_id).first()
    if not clip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")

    video = (
        db.query(Video)
        .filter(Video.id == clip.video_id, Video.user_id == current_user.id)
        .first()
    )
    if not video:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    # Get user niche for model update
    niche = "general"
    if current_user.preferences and current_user.preferences.niche:
        niche = current_user.preferences.niche

    # Process feedback (record + update model)
    process_feedback(
        db,
        clip_id=data.clip_id,
        platform=data.platform,
        views=data.views,
        likes=data.likes,
        comments=data.comments,
        shares=data.shares,
        saves=data.saves,
        watch_time_avg=data.watch_time_avg,
        niche=niche,
    )

    # Return the performance record
    performance = (
        db.query(ClipPerformance)
        .filter(ClipPerformance.clip_id == data.clip_id)
        .first()
    )
    return ClipPerformanceResponse.model_validate(performance)


def _compute_distribution(scores: list[float]) -> list[dict]:
    """Compute virality score distribution in buckets."""
    buckets = [
        {"range": "0.0-0.2", "min": 0.0, "max": 0.2, "count": 0},
        {"range": "0.2-0.4", "min": 0.2, "max": 0.4, "count": 0},
        {"range": "0.4-0.6", "min": 0.4, "max": 0.6, "count": 0},
        {"range": "0.6-0.8", "min": 0.6, "max": 0.8, "count": 0},
        {"range": "0.8-1.0", "min": 0.8, "max": 1.0, "count": 0},
    ]
    for score in scores:
        for bucket in buckets:
            if bucket["min"] <= score < bucket["max"] or (
                bucket["max"] == 1.0 and score == 1.0
            ):
                bucket["count"] += 1
                break

    return [{"range": b["range"], "count": b["count"]} for b in buckets]


def _generate_suggestions(avg_score: float, total_videos: int, total_clips: int) -> list[str]:
    """Generate improvement suggestions based on analytics."""
    suggestions = []

    if total_videos == 0:
        suggestions.append("Upload your first video to start generating viral clips!")
        return suggestions

    if avg_score < 0.3:
        suggestions.append(
            "Your average virality score is low. Try content with stronger emotional hooks."
        )
    elif avg_score < 0.5:
        suggestions.append(
            "Good start! Focus on creating curiosity gaps and bold claims to boost scores."
        )
    elif avg_score < 0.7:
        suggestions.append(
            "Strong content! Experiment with trending topics to push scores higher."
        )
    else:
        suggestions.append(
            "Excellent virality scores! Keep creating content in this style."
        )

    if total_clips > 0:
        clips_per_video = total_clips / total_videos
        if clips_per_video < 3:
            suggestions.append(
                "Consider longer source videos (5+ minutes) for more clip opportunities."
            )

    suggestions.append(
        "Record performance data for published clips to improve future predictions."
    )

    return suggestions
