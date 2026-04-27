from datetime import datetime

from pydantic import BaseModel


class HookItem(BaseModel):
    style: str
    text: str


class ClipResponse(BaseModel):
    id: int
    video_id: int
    start_time: float
    end_time: float
    duration: float
    virality_score: float
    rank: int
    transcript_text: str | None = None
    has_tiktok: bool = False
    has_reels: bool = False
    has_shorts: bool = False
    content: "ClipContentResponse | None" = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ClipContentResponse(BaseModel):
    hooks: list[HookItem] = []
    title: str | None = None
    caption: str | None = None
    hashtags: list[str] = []
    title_tiktok: str | None = None
    title_reels: str | None = None
    title_shorts: str | None = None

    model_config = {"from_attributes": True}


class ClipDownloadRequest(BaseModel):
    platform: str = "tiktok"  # tiktok, instagram_reels, youtube_shorts
