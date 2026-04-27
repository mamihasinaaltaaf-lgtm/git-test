"""Trend Analysis Module — identifies viral patterns and trending content."""

import json
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.trend import TrendPattern

logger = logging.getLogger(__name__)

# Simulated trend data — in production, this would come from API scraping
SEED_TRENDS = [
    # Hook trends
    {
        "category": "hook",
        "pattern": "question_hook",
        "description": "Start with a provocative question that challenges assumptions",
        "score": 0.92,
        "examples": [
            "What if everything you know about X is wrong?",
            "Why do 99% of people fail at X?",
        ],
    },
    {
        "category": "hook",
        "pattern": "story_hook",
        "description": "Open with a personal story that creates emotional connection",
        "score": 0.88,
        "examples": [
            "I went from $0 to $1M in 12 months. Here's how.",
            "This one mistake almost cost me everything.",
        ],
    },
    {
        "category": "hook",
        "pattern": "statistic_hook",
        "description": "Lead with a shocking statistic",
        "score": 0.85,
        "examples": [
            "97% of startups fail. Here's why the 3% succeed.",
            "The average person wastes 2 hours daily on this.",
        ],
    },
    # Topic trends
    {
        "category": "topic",
        "pattern": "ai_tools",
        "description": "AI tools and automation for productivity",
        "score": 0.95,
    },
    {
        "category": "topic",
        "pattern": "side_hustle",
        "description": "Side hustle and passive income strategies",
        "score": 0.90,
    },
    {
        "category": "topic",
        "pattern": "personal_growth",
        "description": "Personal development and mindset shifts",
        "score": 0.87,
    },
    # Format trends
    {
        "category": "format",
        "pattern": "quick_tips",
        "description": "3-5 quick tips in under 60 seconds",
        "score": 0.91,
    },
    {
        "category": "format",
        "pattern": "before_after",
        "description": "Before/after transformation reveal",
        "score": 0.89,
    },
    {
        "category": "format",
        "pattern": "day_in_life",
        "description": "Day-in-the-life format with voice over",
        "score": 0.84,
    },
]


def seed_trends(db: Session) -> list[TrendPattern]:
    """Initialize trend database with seed data."""
    existing = db.query(TrendPattern).count()
    if existing > 0:
        return []

    patterns = []
    for trend in SEED_TRENDS:
        pattern = TrendPattern(
            category=trend["category"],
            pattern=trend["pattern"],
            description=trend.get("description"),
            score=trend["score"],
            examples_json=json.dumps(trend.get("examples", [])),
            expires_at=datetime.now(UTC) + timedelta(days=7),
        )
        db.add(pattern)
        patterns.append(pattern)

    db.commit()
    return patterns


def get_current_trends(
    db: Session,
    category: str | None = None,
    niche: str | None = None,
    limit: int = 20,
) -> list[TrendPattern]:
    """Get current active trends, optionally filtered."""
    query = db.query(TrendPattern)

    if category:
        query = query.filter(TrendPattern.category == category)
    if niche:
        query = query.filter(
            (TrendPattern.niche == niche) | (TrendPattern.niche.is_(None))
        )

    # Filter out expired trends
    now = datetime.now(UTC)
    query = query.filter(
        (TrendPattern.expires_at.is_(None)) | (TrendPattern.expires_at > now)
    )

    return query.order_by(TrendPattern.score.desc()).limit(limit).all()


def compute_trend_alignment(
    text: str,
    topics: list[str],
    db: Session,
    niche: str | None = None,
) -> float:
    """Compute how well content aligns with current trends.

    Returns a score from 0.0 to 1.0.
    """
    trends = get_current_trends(db, niche=niche)
    if not trends:
        return 0.0

    text_lower = text.lower()
    topic_set = {t.lower() for t in topics}

    alignment_scores = []

    for trend in trends:
        score = 0.0

        # Check topic match
        if trend.pattern and trend.pattern.replace("_", " ") in text_lower:
            score += 0.4

        # Check topic overlap
        if trend.description:
            desc_words = set(trend.description.lower().split())
            topic_overlap = len(topic_set & desc_words)
            if topic_overlap > 0:
                score += min(topic_overlap * 0.15, 0.3)

        # Check example similarity
        if trend.examples_json:
            examples = json.loads(trend.examples_json)
            for example in examples:
                example_words = set(example.lower().split())
                text_words = set(text_lower.split())
                overlap = len(example_words & text_words)
                if overlap >= 3:
                    score += 0.2
                    break

        if score > 0:
            alignment_scores.append(score * trend.score)

    if not alignment_scores:
        return 0.0

    return round(min(max(alignment_scores), 1.0), 4)


def update_trend_from_performance(
    db: Session,
    pattern_id: int,
    performance_score: float,
) -> None:
    """Update trend score based on observed clip performance."""
    trend = db.query(TrendPattern).filter(TrendPattern.id == pattern_id).first()
    if not trend:
        return

    # Exponential moving average update
    alpha = 0.1
    trend.score = round(trend.score * (1 - alpha) + performance_score * alpha, 4)
    trend.usage_count += 1
    db.commit()
