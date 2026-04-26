from datetime import datetime

from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    id: int
    title: str
    status: str
    message: str = "Video uploaded successfully. Processing will begin shortly."

    model_config = {"from_attributes": True}


class VideoResponse(BaseModel):
    id: int
    title: str
    original_filename: str
    duration: float
    status: str
    error_message: str | None = None
    clip_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class VideoSegmentResponse(BaseModel):
    id: int
    start_time: float
    end_time: float
    text: str
    sentiment_score: float
    emotion_label: str | None
    emotion_intensity: float
    virality_score: float

    model_config = {"from_attributes": True}
