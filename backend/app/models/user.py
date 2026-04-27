import enum
from datetime import UTC, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class SubscriptionTier(enum.StrEnum):
    FREE = "free"
    CREATOR = "creator"
    PRO = "pro"
    AGENCY = "agency"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    tier: Mapped[SubscriptionTier] = mapped_column(
        Enum(SubscriptionTier), default=SubscriptionTier.FREE
    )
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    preferences: Mapped["UserPreferences | None"] = relationship(
        back_populates="user", uselist=False
    )
    videos: Mapped[list["Video"]] = relationship(back_populates="user")  # noqa: F821
    subscription: Mapped["Subscription | None"] = relationship(  # noqa: F821
        back_populates="user", uselist=False
    )


class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    niche: Mapped[str | None] = mapped_column(String(100))
    audience_type: Mapped[str | None] = mapped_column(String(100))
    tone: Mapped[str | None] = mapped_column(String(50))
    preferred_platforms: Mapped[str | None] = mapped_column(Text)  # JSON list
    preferred_clip_duration: Mapped[int | None] = mapped_column(default=30)
    hook_style: Mapped[str | None] = mapped_column(String(50))
    brand_keywords: Mapped[str | None] = mapped_column(Text)  # JSON list

    user: Mapped["User"] = relationship(back_populates="preferences")
