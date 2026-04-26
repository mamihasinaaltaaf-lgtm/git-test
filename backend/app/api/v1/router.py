from fastapi import APIRouter

from app.api.v1 import analytics, auth, clips, trends, videos

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(videos.router, prefix="/videos", tags=["Videos"])
api_router.include_router(clips.router, prefix="/clips", tags=["Clips"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(trends.router, prefix="/trends", tags=["Trends"])
