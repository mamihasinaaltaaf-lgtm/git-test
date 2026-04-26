import enum
from datetime import UTC, datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Platform(enum.StrEnum):
    TIKTOK = "tiktok"
    INSTAGRAM_REELS = "instagram_reels"
    YOUTUBE_SHORTS = "youtube_shorts"


class Clip(Base):
    __tablename__ = "clips"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id"), index=True)
    start_time: Mapped[float] = mapped_column(Float)
    end_time: Mapped[float] = mapped_column(Float)
    duration: Mapped[float] = mapped_column(Float)
    virality_score: Mapped[float] = mapped_column(Float, index=True)
    rank: Mapped[int] = mapped_column(Integer)

    # File paths per platform
    file_path_tiktok: Mapped[str | None] = mapped_column(String(1000))
    file_path_reels: Mapped[str | None] = mapped_column(String(1000))
    file_path_shorts: Mapped[str | None] = mapped_column(String(1000))

    # Transcript excerpt
    transcript_text: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    video: Mapped["Video"] = relationship(back_populates="clips")  # noqa: F821
    content: Mapped["ClipContent | None"] = relationship(
        back_populates="clip", uselist=False
    )
    performance: Mapped["ClipPerformance | None"] = relationship(  # noqa: F821
        back_populates="clip", uselist=False
    )


class ClipContent(Base):
    __tablename__ = "clip_contents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    clip_id: Mapped[int] = mapped_column(ForeignKey("clips.id"), unique=True)

    # Generated content
    hooks_json: Mapped[str | None] = mapped_column(Text)  # JSON array of hook variants
    title: Mapped[str | None] = mapped_column(String(500))
    caption: Mapped[str | None] = mapped_column(Text)
    hashtags: Mapped[str | None] = mapped_column(Text)  # JSON array

    # Platform-specific titles
    title_tiktok: Mapped[str | None] = mapped_column(String(300))
    title_reels: Mapped[str | None] = mapped_column(String(300))
    title_shorts: Mapped[str | None] = mapped_column(String(300))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )

    clip: Mapped["Clip"] = relationship(back_populates="content")
