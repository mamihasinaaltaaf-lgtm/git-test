from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    tier: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPreferencesUpdate(BaseModel):
    niche: str | None = None
    audience_type: str | None = None
    tone: str | None = None
    preferred_platforms: list[str] | None = None
    preferred_clip_duration: int | None = None
    hook_style: str | None = None
    brand_keywords: list[str] | None = None


class UserPreferencesResponse(BaseModel):
    niche: str | None = None
    audience_type: str | None = None
    tone: str | None = None
    preferred_platforms: list[str] | None = None
    preferred_clip_duration: int | None = None
    hook_style: str | None = None
    brand_keywords: list[str] | None = None

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
