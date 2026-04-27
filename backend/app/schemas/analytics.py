from datetime import datetime

from pydantic import BaseModel


class ClipPerformanceCreate(BaseModel):
    clip_id: int
    platform: str
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    watch_time_avg: float = 0.0


class ClipPerformanceResponse(BaseModel):
    clip_id: int
    platform: str
    views: int
    likes: int
    comments: int
    shares: int
    saves: int
    watch_time_avg: float
    engagement_rate: float
    retention_rate: float
    actual_performance_score: float
    predicted_performance_score: float
    reward_signal: float
    updated_at: datetime

    model_config = {"from_attributes": True}


class AnalyticsDashboard(BaseModel):
    total_videos: int
    total_clips: int
    avg_virality_score: float
    top_performing_clips: list[dict]
    virality_distribution: list[dict]
    performance_over_time: list[dict]
    improvement_suggestions: list[str]


class TrendResponse(BaseModel):
    id: int
    category: str
    pattern: str
    description: str | None
    niche: str | None
    platform: str | None
    score: float

    model_config = {"from_attributes": True}
