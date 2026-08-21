"""Database engine and session management."""

from collections.abc import Generator
from sqlmodel import Session, create_engine
from app.core.config import settings


engine = create_engine(
    settings.database_url,
    echo=settings.app_env == "development",
    pool_pre_ping=True,
)


def get_session() -> Generator[Session, None, None]:
    """Provide one database session per operation."""

    with Session(engine) as session:
        yield session