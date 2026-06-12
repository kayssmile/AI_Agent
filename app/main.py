"""FastAPI application entry point.

This module creates the API app and attaches all route modules. Uvicorn loads
the global `app` object when you run `uvicorn app.main:app --reload`.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_chat import router as chat_router
from app.api.routes_health import router as health_router
from app.core.config import settings


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    
    app = FastAPI(title=settings.app_name)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router)
    app.include_router(chat_router, prefix="/chat", tags=["chat"])
    return app


# Uvicorn imports this object from `app.main:app`.
app = create_app()
