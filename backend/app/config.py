from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "ViralAI Agent"
    debug: bool = False

    # Database
    database_url: str = "postgresql://viralai:viralai@localhost:5432/viralai"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    secret_key: str = "change-me-in-production-use-a-real-secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # OpenAI
    openai_api_key: str = ""

    # Storage
    storage_backend: str = "local"  # "local" or "s3"
    upload_dir: str = "./uploads"
    s3_bucket: str = ""
    s3_region: str = "us-east-1"
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""

    # Video processing
    max_video_size_mb: int = 500
    max_clip_duration: int = 90
    min_clip_duration: int = 15

    # Rate limits (per tier)
    free_videos_per_month: int = 3
    free_clips_per_video: int = 3
    creator_videos_per_month: int = 25
    creator_clips_per_video: int = 10
    pro_videos_per_month: int = 100
    pro_clips_per_video: int = 25

    # Whisper
    whisper_model: str = "base"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
