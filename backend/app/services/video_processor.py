"""Main video processing orchestrator — coordinates all AI layers."""

import json
import logging
import os

from sqlalchemy.orm import Session

from app.config import settings
from app.models.clip import Clip, ClipContent
from app.models.video import Video, VideoStatus
from app.services.clip_optimizer import extract_clip, get_video_duration, optimize_for_platform
from app.services.content_generator import generate_all_content
from app.services.nlp_analyzer import extract_topics
from app.services.personalization import (
    get_preferred_hook_styles,
    get_user_personalization,
)
from app.services.transcription import process_transcription
from app.services.virality_scorer import score_all_segments, select_top_clips

logger = logging.getLogger(__name__)


def process_video(db: Session, video_id: int) -> Video:
    """Full video processing pipeline.

    Orchestrates all 4 AI layers:
    1. Content Understanding (transcription, NLP, emotion)
    2. Viral Intelligence (scoring, ranking)
    3. Content Generation (hooks, titles, captions)
    4. Optimization (platform formatting)
    """
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise ValueError(f"Video {video_id} not found")

    try:
        # Get user personalization
        personalization = get_user_personalization(db, video.user_id)
        niche = personalization.get("niche")
        prefs = personalization.get("preferences", {})
        max_clips = _get_max_clips_for_tier(video.user)

        # ── LAYER 1: Content Understanding ──
        video.status = VideoStatus.TRANSCRIBING
        db.commit()

        transcript = process_transcription(db, video)
        segments = json.loads(transcript.segments_json)

        # Update video duration if not set
        if video.duration <= 0:
            video.duration = get_video_duration(video.file_path)
            if video.duration <= 0 and segments:
                video.duration = segments[-1]["end"]

        # ── LAYER 2: Viral Intelligence ──
        video.status = VideoStatus.ANALYZING
        db.commit()

        scored_segments = score_all_segments(segments, db, video.id, niche)
        clip_windows = select_top_clips(
            scored_segments,
            max_clips=max_clips,
            min_duration=settings.min_clip_duration,
            max_duration=prefs.get("preferred_clip_duration", settings.max_clip_duration),
        )

        # ── LAYER 3 & 4: Content Generation + Optimization ──
        video.status = VideoStatus.CLIPPING
        db.commit()

        clips_dir = os.path.join(settings.upload_dir, f"clips/{video.id}")
        os.makedirs(clips_dir, exist_ok=True)

        for clip_data in clip_windows:
            # Create clip record
            clip = Clip(
                video_id=video.id,
                start_time=clip_data["start_time"],
                end_time=clip_data["end_time"],
                duration=clip_data["duration"],
                virality_score=clip_data["score"],
                rank=clip_data["rank"],
                transcript_text=clip_data["text"],
            )
            db.add(clip)
            db.flush()

            # Extract raw clip
            raw_clip_path = os.path.join(clips_dir, f"clip_{clip.id}_raw.mp4")
            try:
                extract_clip(
                    video.file_path,
                    clip_data["start_time"],
                    clip_data["end_time"],
                    raw_clip_path,
                )
            except Exception as e:
                logger.warning(f"Clip extraction failed for clip {clip.id}: {e}")
                raw_clip_path = None

            # Generate content (Layer 3)
            topics = extract_topics(clip_data["text"])
            hook_styles = get_preferred_hook_styles(niche, prefs.get("hook_style"))
            content = generate_all_content(
                clip_data["text"], topics, niche, hook_styles
            )

            clip_content = ClipContent(
                clip_id=clip.id,
                hooks_json=json.dumps(content["hooks"]),
                title=content["title"],
                caption=content["caption"],
                hashtags=json.dumps(content["hashtags"]),
                title_tiktok=content["title_tiktok"],
                title_reels=content["title_reels"],
                title_shorts=content["title_shorts"],
            )
            db.add(clip_content)

            # Optimize for platforms (Layer 4)
            if raw_clip_path and os.path.exists(raw_clip_path):
                platforms = prefs.get(
                    "preferred_platforms",
                    ["tiktok", "instagram_reels", "youtube_shorts"],
                )
                # Get transcript segments for this clip window
                clip_segments = [
                    s for s in segments
                    if s["start"] >= clip_data["start_time"]
                    and s["end"] <= clip_data["end_time"]
                ]

                for platform in platforms:
                    try:
                        optimized_path = optimize_for_platform(
                            raw_clip_path, platform, clips_dir, clip.id, clip_segments
                        )
                        if platform == "tiktok":
                            clip.file_path_tiktok = optimized_path
                        elif platform == "instagram_reels":
                            clip.file_path_reels = optimized_path
                        elif platform == "youtube_shorts":
                            clip.file_path_shorts = optimized_path
                    except Exception as e:
                        logger.warning(f"Platform optimization failed ({platform}): {e}")

        video.status = VideoStatus.COMPLETED
        db.commit()
        db.refresh(video)

        logger.info(
            f"Video {video.id} processed: {len(clip_windows)} clips generated"
        )
        return video

    except Exception as e:
        video.status = VideoStatus.FAILED
        video.error_message = str(e)[:500]
        db.commit()
        logger.error(f"Video processing failed for {video.id}: {e}")
        raise


def _get_max_clips_for_tier(user) -> int:
    """Get maximum clips per video based on user's subscription tier."""
    tier_limits = {
        "free": settings.free_clips_per_video,
        "creator": settings.creator_clips_per_video,
        "pro": settings.pro_clips_per_video,
        "agency": 50,
    }
    return tier_limits.get(user.tier.value if user.tier else "free", settings.free_clips_per_video)
