import enum
from datetime import UTC, datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class VideoStatus(enum.StrEnum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    CLIPPING = "clipping"
    OPTIMIZING = "optimizing"
    COMPLETED = "completed"
    FAILED = "failed"


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(500))
    original_filename: Mapped[str] = mapped_column(String(500))
    file_path: Mapped[str] = mapped_column(String(1000))
    file_size: Mapped[int] = mapped_column(Integer)
    duration: Mapped[float] = mapped_column(Float)
    status: Mapped[VideoStatus] = mapped_column(
        Enum(VideoStatus), default=VideoStatus.UPLOADED
    )
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    user: Mapped["User"] = relationship(back_populates="videos")  # noqa: F821
    transcript: Mapped["VideoTranscript | None"] = relationship(
        back_populates="video", uselist=False
    )
    segments: Mapped[list["VideoSegment"]] = relationship(back_populates="video")
    clips: Mapped[list["Clip"]] = relationship(back_populates="video")  # noqa: F821


class VideoTranscript(Base):
    __tablename__ = "video_transcripts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id"), unique=True)
    full_text: Mapped[str] = mapped_column(Text)
    language: Mapped[str | None] = mapped_column(String(10))
    segments_json: Mapped[str] = mapped_column(Text)  # JSON array of timestamped segments
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    video: Mapped["Video"] = relationship(back_populates="transcript")


class VideoSegment(Base):
    __tablename__ = "video_segments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id"), index=True)
    start_time: Mapped[float] = mapped_column(Float)
    end_time: Mapped[float] = mapped_column(Float)
    text: Mapped[str] = mapped_column(Text)

    # NLP analysis
    sentiment_score: Mapped[float] = mapped_column(Float, default=0.0)
    emotion_label: Mapped[str | None] = mapped_column(String(50))
    emotion_intensity: Mapped[float] = mapped_column(Float, default=0.0)
    keywords: Mapped[str | None] = mapped_column(Text)  # JSON list
    topics: Mapped[str | None] = mapped_column(Text)  # JSON list

    # Virality factors
    emotional_spike: Mapped[float] = mapped_column(Float, default=0.0)
    curiosity_gap: Mapped[float] = mapped_column(Float, default=0.0)
    retention_probability: Mapped[float] = mapped_column(Float, default=0.0)
    trend_alignment: Mapped[float] = mapped_column(Float, default=0.0)
    pacing_score: Mapped[float] = mapped_column(Float, default=0.0)
    virality_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)

    video: Mapped["Video"] = relationship(back_populates="segments")
