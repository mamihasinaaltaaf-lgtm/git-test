"""Layer 2: Viral Intelligence Engine — virality scoring and segment ranking."""

import logging

from sqlalchemy.orm import Session

from app.models.analytics import ViralityModelWeights
from app.models.video import VideoSegment
from app.services.emotion_detector import compute_emotional_spike, detect_emotions
from app.services.nlp_analyzer import compute_segment_nlp

logger = logging.getLogger(__name__)

# Default weights for the virality formula
DEFAULT_WEIGHTS = {
    "emotional_spike": 0.30,
    "curiosity_gap": 0.25,
    "retention_probability": 0.20,
    "trend_alignment": 0.15,
    "pacing": 0.10,
}


def get_weights_for_niche(db: Session, niche: str | None) -> dict[str, float]:
    """Get learned weights for a niche, or defaults."""
    if niche:
        model_weights = (
            db.query(ViralityModelWeights)
            .filter(ViralityModelWeights.niche == niche)
            .first()
        )
        if model_weights:
            return {
                "emotional_spike": model_weights.emotional_spike_weight,
                "curiosity_gap": model_weights.curiosity_gap_weight,
                "retention_probability": model_weights.retention_weight,
                "trend_alignment": model_weights.trend_alignment_weight,
                "pacing": model_weights.pacing_weight,
            }
    return DEFAULT_WEIGHTS.copy()


def compute_curiosity_gap(text: str) -> float:
    """Score how well the text creates a curiosity gap.

    Curiosity gaps are created by:
    - Questions that imply surprising answers
    - Incomplete information that begs resolution
    - Contrasts between expectation and reality
    - Numbered lists that promise specific value
    """
    score = 0.0
    text_lower = text.lower()

    # Question hooks
    question_starters = [
        "what if", "did you know", "have you ever", "why do",
        "how do", "can you", "would you believe",
    ]
    for starter in question_starters:
        if starter in text_lower:
            score += 0.25

    # Incomplete information hooks
    incomplete_patterns = [
        "the secret", "here's why", "the truth about", "nobody tells you",
        "the real reason", "what they don't", "you won't believe",
        "the one thing", "turns out",
    ]
    for pattern in incomplete_patterns:
        if pattern in text_lower:
            score += 0.2

    # Contrast patterns
    contrast_patterns = [
        ("but", 0.1), ("however", 0.1), ("instead", 0.1),
        ("not about", 0.15), ("wrong", 0.1), ("actually", 0.1),
    ]
    for pattern, weight in contrast_patterns:
        if pattern in text_lower:
            score += weight

    # Number patterns (listicles, stats)
    import re

    if re.search(r"\b\d+\b", text):
        score += 0.1

    return round(min(score, 1.0), 4)


def compute_retention_probability(
    text: str, position_ratio: float, segment_duration: float
) -> float:
    """Estimate how likely viewers are to keep watching.

    Factors:
    - Segment position (earlier = higher baseline retention)
    - Text density (too much or too little is bad)
    - Presence of resolution/payoff signals
    """
    # Position decay: retention naturally drops over time
    position_factor = max(1.0 - (position_ratio * 0.4), 0.3)

    # Text density: ideal is 2-4 words per second
    word_count = len(text.split())
    words_per_second = word_count / max(segment_duration, 1)
    if 2.0 <= words_per_second <= 4.0:
        density_factor = 1.0
    elif 1.0 <= words_per_second <= 5.0:
        density_factor = 0.8
    else:
        density_factor = 0.5

    # Payoff signals boost retention
    payoff_words = ["step", "here", "this is", "the answer", "result", "proof", "example"]
    payoff_factor = 1.0
    for word in payoff_words:
        if word in text.lower():
            payoff_factor += 0.05
    payoff_factor = min(payoff_factor, 1.3)

    score = position_factor * density_factor * payoff_factor
    return round(min(score, 1.0), 4)


def compute_pacing_score(segment_duration: float, word_count: int) -> float:
    """Score the pacing of a segment.

    Good pacing means:
    - Not too fast (viewers can't follow)
    - Not too slow (viewers get bored)
    - Ideal: 130-170 words per minute
    """
    if segment_duration <= 0:
        return 0.5

    wpm = (word_count / segment_duration) * 60

    if 130 <= wpm <= 170:
        return 1.0
    elif 100 <= wpm <= 200:
        return 0.8
    elif 80 <= wpm <= 250:
        return 0.5
    else:
        return 0.3


def score_segment(
    segment: dict,
    previous_segments: list[dict],
    position_ratio: float,
    weights: dict[str, float],
    trend_score: float = 0.0,
) -> dict:
    """Compute the full virality score for a segment.

    V(segment) = w1 * EmotionalSpike
               + w2 * CuriosityGap
               + w3 * RetentionProbability
               + w4 * TrendAlignment
               + w5 * PacingScore
    """
    text = segment["text"]
    duration = segment["end"] - segment["start"]
    word_count = len(text.split())

    # Detect emotions
    emotion_result = detect_emotions(text)

    # Compute individual scores
    emotional_spike = compute_emotional_spike(
        {"primary_intensity": emotion_result["primary_intensity"]},
        [{"primary_intensity": detect_emotions(s["text"])["primary_intensity"]}
         for s in previous_segments[-3:]],
    )
    curiosity_gap = compute_curiosity_gap(text)
    retention_prob = compute_retention_probability(text, position_ratio, duration)
    pacing = compute_pacing_score(duration, word_count)

    # Weighted virality score
    virality_score = (
        weights["emotional_spike"] * emotional_spike
        + weights["curiosity_gap"] * curiosity_gap
        + weights["retention_probability"] * retention_prob
        + weights["trend_alignment"] * trend_score
        + weights["pacing"] * pacing
    )

    return {
        "emotional_spike": round(emotional_spike, 4),
        "curiosity_gap": round(curiosity_gap, 4),
        "retention_probability": round(retention_prob, 4),
        "trend_alignment": round(trend_score, 4),
        "pacing_score": round(pacing, 4),
        "virality_score": round(min(virality_score, 1.0), 4),
        "emotion_label": emotion_result["primary_emotion"],
        "emotion_intensity": emotion_result["primary_intensity"],
    }


def score_all_segments(
    segments: list[dict],
    db: Session,
    video_id: int,
    niche: str | None = None,
) -> list[VideoSegment]:
    """Score all transcript segments and store in database."""
    weights = get_weights_for_niche(db, niche)
    total_segments = len(segments)
    scored_segments = []

    for i, seg in enumerate(segments):
        position_ratio = i / max(total_segments - 1, 1)
        previous = segments[max(0, i - 3):i]

        scores = score_segment(seg, previous, position_ratio, weights)
        nlp_data = compute_segment_nlp(seg["text"])

        db_segment = VideoSegment(
            video_id=video_id,
            start_time=seg["start"],
            end_time=seg["end"],
            text=seg["text"],
            sentiment_score=nlp_data["sentiment_score"],
            keywords=nlp_data["keywords"],
            topics=nlp_data["topics"],
            emotion_label=scores["emotion_label"],
            emotion_intensity=scores["emotion_intensity"],
            emotional_spike=scores["emotional_spike"],
            curiosity_gap=scores["curiosity_gap"],
            retention_probability=scores["retention_probability"],
            trend_alignment=scores["trend_alignment"],
            pacing_score=scores["pacing_score"],
            virality_score=scores["virality_score"],
        )
        db.add(db_segment)
        scored_segments.append(db_segment)

    db.commit()
    return scored_segments


def select_top_clips(
    segments: list[VideoSegment],
    max_clips: int = 5,
    min_duration: float = 15.0,
    max_duration: float = 60.0,
) -> list[dict]:
    """Select top clip windows from scored segments.

    Uses a sliding window approach to find the best contiguous
    groups of segments that form good clips.
    """
    if not segments:
        return []

    sorted_segs = sorted(segments, key=lambda s: s.start_time)

    # Generate candidate clip windows
    candidates = []
    for i in range(len(sorted_segs)):
        for j in range(i + 1, len(sorted_segs) + 1):
            window = sorted_segs[i:j]
            duration = window[-1].end_time - window[0].start_time

            if duration < min_duration or duration > max_duration:
                continue

            avg_score = sum(s.virality_score for s in window) / len(window)
            max_score = max(s.virality_score for s in window)
            # Blend average and peak score
            combined_score = 0.6 * avg_score + 0.4 * max_score

            candidates.append({
                "start_time": window[0].start_time,
                "end_time": window[-1].end_time,
                "duration": duration,
                "score": round(combined_score, 4),
                "text": " ".join(s.text for s in window),
                "segment_ids": [s.id for s in window],
            })

    # Sort by score and deduplicate overlapping windows
    candidates.sort(key=lambda c: c["score"], reverse=True)
    selected: list[dict] = []

    for candidate in candidates:
        if len(selected) >= max_clips:
            break

        # Check overlap with already selected clips
        overlaps = False
        for sel in selected:
            overlap_start = max(candidate["start_time"], sel["start_time"])
            overlap_end = min(candidate["end_time"], sel["end_time"])
            if overlap_start < overlap_end:
                overlap_ratio = (overlap_end - overlap_start) / candidate["duration"]
                if overlap_ratio > 0.3:
                    overlaps = True
                    break

        if not overlaps:
            selected.append(candidate)

    # Assign ranks
    for rank, clip in enumerate(selected, 1):
        clip["rank"] = rank

    return selected
