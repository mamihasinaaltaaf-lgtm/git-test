from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ClipPerformance(Base):
    __tablename__ = "clip_performances"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    clip_id: Mapped[int] = mapped_column(ForeignKey("clips.id"), unique=True)
    platform: Mapped[str] = mapped_column(String(50))

    # Metrics
    views: Mapped[int] = mapped_column(Integer, default=0)
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comments: Mapped[int] = mapped_column(Integer, default=0)
    shares: Mapped[int] = mapped_column(Integer, default=0)
    saves: Mapped[int] = mapped_column(Integer, default=0)
    watch_time_avg: Mapped[float] = mapped_column(Float, default=0.0)
    engagement_rate: Mapped[float] = mapped_column(Float, default=0.0)
    retention_rate: Mapped[float] = mapped_column(Float, default=0.0)

    # Computed
    actual_performance_score: Mapped[float] = mapped_column(Float, default=0.0)
    predicted_performance_score: Mapped[float] = mapped_column(Float, default=0.0)
    reward_signal: Mapped[float] = mapped_column(Float, default=0.0)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    clip: Mapped["Clip"] = relationship(back_populates="performance")  # noqa: F821


class ViralityModelWeights(Base):
    __tablename__ = "virality_model_weights"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    niche: Mapped[str] = mapped_column(String(100), index=True)
    emotional_spike_weight: Mapped[float] = mapped_column(Float, default=0.30)
    curiosity_gap_weight: Mapped[float] = mapped_column(Float, default=0.25)
    retention_weight: Mapped[float] = mapped_column(Float, default=0.20)
    trend_alignment_weight: Mapped[float] = mapped_column(Float, default=0.15)
    pacing_weight: Mapped[float] = mapped_column(Float, default=0.10)
    sample_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_reward: Mapped[float] = mapped_column(Float, default=1.0)
    history_json: Mapped[str | None] = mapped_column(Text)  # JSON array of weight updates
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )
