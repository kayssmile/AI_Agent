"""Database model for AI assessments of website audits."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WebsiteAuditAiAssessment(SQLModel, table=True):
    __tablename__ = "website_audit_ai_assessment"

    __table_args__ = (
        UniqueConstraint(
            "website_audit_result_id",
            name="uq_ai_assessment_website_audit_result_id",
        ),
        CheckConstraint(
            """
            kontakt_prioritaet IN (
                'hoch',
                'mittel',
                'tief',
                'kein_kontakt'
            )
            """,
            name="website_audit_ai_contact_priority_check",
        ),
    )

    id: int | None = Field(
        default=None,
        sa_column=Column(
            BigInteger,
            primary_key=True,
            autoincrement=True,
        ),
    )

    website_audit_result_id: int = Field(
        sa_column=Column(
            BigInteger,
            ForeignKey(
                "website_audit_results.id",
                ondelete="CASCADE",
            ),
            nullable=False,
        ),
    )

    staerken: list[str] = Field(
        default_factory=list,
        sa_column=Column(
            ARRAY(Text),
            nullable=False,
            server_default=text("'{}'::text[]"),
        ),
    )

    schwaechen: list[str] = Field(
        default_factory=list,
        sa_column=Column(
            ARRAY(Text),
            nullable=False,
            server_default=text("'{}'::text[]"),
        ),
    )

    top_3_massnahmen: list[Any] = Field(
        default_factory=list,
        sa_column=Column(
            JSONB,
            nullable=False,
            server_default=text("'[]'::jsonb"),
        ),
    )

    empfehlung: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    kontakt_prioritaet: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    kontakt_begruendung: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    ai_model: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    raw_ai_response: Any | None = Field(
        default=None,
        sa_column=Column(JSONB, nullable=True),
    )

    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=False,
            server_default=func.now(),
        ),
    )

    updated_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=False,
            server_default=func.now(),
            onupdate=func.now(),
        ),
    )

    url: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    branche: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    ort: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )