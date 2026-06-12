"""Health check routes."""

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Return a small response that proves the backend is running."""
    return {"status": "ok", "environment": settings.app_env}
