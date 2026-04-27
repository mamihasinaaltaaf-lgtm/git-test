"""Celery tasks for async video processing."""

import logging

from app.core.database import SessionLocal
from app.services.video_processor import process_video

logger = logging.getLogger(__name__)

# Celery would be initialized here in production:
# from celery import Celery
# celery_app = Celery("viralai", broker=settings.redis_url)


def process_video_task(video_id: int) -> dict:
    """Process a video asynchronously.

    In production, this would be decorated with @celery_app.task
    For MVP, called synchronously from the upload endpoint.
    """
    db = SessionLocal()
    try:
        video = process_video(db, video_id)
        return {
            "video_id": video.id,
            "status": video.status.value,
            "clips_count": len(video.clips),
        }
    except Exception as e:
        logger.error(f"Video processing task failed: {e}")
        return {"video_id": video_id, "status": "failed", "error": str(e)}
    finally:
        db.close()
