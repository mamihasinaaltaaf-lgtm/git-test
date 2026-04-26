"""Trend endpoints — current trends, trend analysis."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.analytics import TrendResponse
from app.services.trend_analyzer import get_current_trends, seed_trends

router = APIRouter()


@router.get("/current", response_model=list[TrendResponse])
def get_trends(
    category: str | None = None,
    niche: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get current trending patterns."""
    # Seed trends if database is empty
    seed_trends(db)

    # Use user's niche if not specified
    if not niche and current_user.preferences and current_user.preferences.niche:
        niche = current_user.preferences.niche

    trends = get_current_trends(db, category=category, niche=niche)
    return [TrendResponse.model_validate(t) for t in trends]
