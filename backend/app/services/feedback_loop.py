"""Feedback Loop — tracks performance and improves future predictions."""

import json
import logging
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.analytics import ClipPerformance, ViralityModelWeights
from app.models.clip import Clip

logger = logging.getLogger(__name__)


def compute_performance_score(performance: ClipPerformance) -> float:
    """Compute a normalized performance score from raw metrics.

    Weighted combination of engagement signals:
    - Views: baseline reach
    - Engagement rate: quality of engagement
    - Watch time: content quality signal
    - Shares: virality signal (highest weight)
    """
    if performance.views == 0:
        return 0.0

    # Normalize metrics relative to views
    weighted_engagement = (
        performance.likes
        + performance.comments * 2
        + performance.shares * 3
        + performance.saves * 2
    )
    engagement_rate = weighted_engagement / max(performance.views, 1)

    # Watch time ratio (higher is better, cap at 1.0)
    watch_ratio = min(performance.watch_time_avg / 60.0, 1.0)

    # Share rate (strong virality signal)
    share_rate = performance.shares / max(performance.views, 1)

    # View magnitude (log scale for fairness)
    import math
    view_magnitude = min(math.log10(max(performance.views, 1)) / 6, 1.0)  # cap at 1M views

    score = (
        0.25 * engagement_rate * 100  # normalized to ~0-1 range
        + 0.30 * watch_ratio
        + 0.25 * min(share_rate * 1000, 1.0)
        + 0.20 * view_magnitude
    )

    return round(min(score, 1.0), 4)


def compute_reward_signal(
    actual_score: float,
    predicted_score: float,
) -> float:
    """Compute reward signal: how well prediction matched reality.

    reward > 1.0: model underestimated (should learn to score higher)
    reward = 1.0: perfect prediction
    reward < 1.0: model overestimated (should learn to score lower)
    """
    if predicted_score == 0:
        return 1.0

    reward = actual_score / max(predicted_score, 0.01)
    return round(max(min(reward, 3.0), 0.0), 4)


def record_performance(
    db: Session,
    clip_id: int,
    platform: str,
    views: int,
    likes: int = 0,
    comments: int = 0,
    shares: int = 0,
    saves: int = 0,
    watch_time_avg: float = 0.0,
) -> ClipPerformance:
    """Record clip performance and compute derived metrics."""
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise ValueError(f"Clip {clip_id} not found")

    # Compute metrics
    total_engagement = likes + comments + shares + saves
    engagement_rate = total_engagement / max(views, 1)
    retention_rate = min(watch_time_avg / max(clip.duration, 1), 1.0)

    # Get or create performance record
    performance = (
        db.query(ClipPerformance)
        .filter(ClipPerformance.clip_id == clip_id)
        .first()
    )

    if performance:
        performance.views = views
        performance.likes = likes
        performance.comments = comments
        performance.shares = shares
        performance.saves = saves
        performance.watch_time_avg = watch_time_avg
        performance.engagement_rate = round(engagement_rate, 4)
        performance.retention_rate = round(retention_rate, 4)
    else:
        performance = ClipPerformance(
            clip_id=clip_id,
            platform=platform,
            views=views,
            likes=likes,
            comments=comments,
            shares=shares,
            saves=saves,
            watch_time_avg=watch_time_avg,
            engagement_rate=round(engagement_rate, 4),
            retention_rate=round(retention_rate, 4),
        )
        db.add(performance)

    # Compute scores and reward
    actual_score = compute_performance_score(performance)
    predicted_score = clip.virality_score
    reward = compute_reward_signal(actual_score, predicted_score)

    performance.actual_performance_score = actual_score
    performance.predicted_performance_score = predicted_score
    performance.reward_signal = reward

    db.commit()
    db.refresh(performance)

    return performance


def update_model_weights(
    db: Session,
    niche: str,
    reward_signal: float,
    learning_rate: float = 0.05,
) -> ViralityModelWeights:
    """Update virality model weights based on feedback.

    Uses exponential moving average to gradually shift weights
    based on accumulated reward signals.
    """
    weights = (
        db.query(ViralityModelWeights)
        .filter(ViralityModelWeights.niche == niche)
        .first()
    )

    if not weights:
        weights = ViralityModelWeights(
            niche=niche,
            emotional_spike_weight=0.30,
            curiosity_gap_weight=0.25,
            retention_weight=0.20,
            trend_alignment_weight=0.15,
            pacing_weight=0.10,
            sample_count=0,
            avg_reward=1.0,
        )
        db.add(weights)

    # Update average reward with EMA
    weights.avg_reward = round(
        weights.avg_reward * (1 - learning_rate) + reward_signal * learning_rate, 4
    )
    weights.sample_count += 1

    # Adjust weights based on reward direction
    # If reward > 1 (model underestimated), increase all weights slightly
    # If reward < 1 (model overestimated), decrease weights slightly
    adjustment = (reward_signal - 1.0) * learning_rate

    weights.emotional_spike_weight = _clamp_weight(
        weights.emotional_spike_weight + adjustment * 0.3
    )
    weights.curiosity_gap_weight = _clamp_weight(
        weights.curiosity_gap_weight + adjustment * 0.25
    )
    weights.retention_weight = _clamp_weight(
        weights.retention_weight + adjustment * 0.2
    )
    weights.trend_alignment_weight = _clamp_weight(
        weights.trend_alignment_weight + adjustment * 0.15
    )
    weights.pacing_weight = _clamp_weight(
        weights.pacing_weight + adjustment * 0.1
    )

    # Normalize weights to sum to 1.0
    total = (
        weights.emotional_spike_weight
        + weights.curiosity_gap_weight
        + weights.retention_weight
        + weights.trend_alignment_weight
        + weights.pacing_weight
    )
    if total > 0:
        weights.emotional_spike_weight = round(weights.emotional_spike_weight / total, 4)
        weights.curiosity_gap_weight = round(weights.curiosity_gap_weight / total, 4)
        weights.retention_weight = round(weights.retention_weight / total, 4)
        weights.trend_alignment_weight = round(weights.trend_alignment_weight / total, 4)
        weights.pacing_weight = round(weights.pacing_weight / total, 4)

    # Store history
    history_entry = {
        "timestamp": datetime.now(UTC).isoformat(),
        "reward": reward_signal,
        "weights": {
            "emotional_spike": weights.emotional_spike_weight,
            "curiosity_gap": weights.curiosity_gap_weight,
            "retention": weights.retention_weight,
            "trend_alignment": weights.trend_alignment_weight,
            "pacing": weights.pacing_weight,
        },
    }

    existing_history = json.loads(weights.history_json) if weights.history_json else []
    existing_history.append(history_entry)
    # Keep last 100 entries
    weights.history_json = json.dumps(existing_history[-100:])

    db.commit()
    db.refresh(weights)
    return weights


def process_feedback(
    db: Session,
    clip_id: int,
    platform: str,
    views: int,
    likes: int = 0,
    comments: int = 0,
    shares: int = 0,
    saves: int = 0,
    watch_time_avg: float = 0.0,
    niche: str = "general",
) -> dict:
    """Full feedback loop: record performance → compute reward → update model."""
    # Step 1: Record performance
    performance = record_performance(
        db, clip_id, platform, views, likes, comments, shares, saves, watch_time_avg
    )

    # Step 2: Update model weights
    updated_weights = update_model_weights(db, niche, performance.reward_signal)

    return {
        "performance_score": performance.actual_performance_score,
        "predicted_score": performance.predicted_performance_score,
        "reward_signal": performance.reward_signal,
        "updated_weights": {
            "emotional_spike": updated_weights.emotional_spike_weight,
            "curiosity_gap": updated_weights.curiosity_gap_weight,
            "retention": updated_weights.retention_weight,
            "trend_alignment": updated_weights.trend_alignment_weight,
            "pacing": updated_weights.pacing_weight,
        },
        "model_samples": updated_weights.sample_count,
    }


def _clamp_weight(value: float, min_val: float = 0.05, max_val: float = 0.50) -> float:
    """Clamp weight to reasonable range."""
    return round(max(min(value, max_val), min_val), 4)
