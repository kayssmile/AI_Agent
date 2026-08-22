"""Database model for website audit outreach cases."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class WebsiteAuditOutreachCase(SQLModel, table=True):
    """Track the outreach state for one website audit result."""

    __tablename__ = "website_audit_outreach_cases"

    __table_args__ = (
        UniqueConstraint(
            "website_audit_result_id",
            name="uq_outreach_case_website_audit_result_id",
        ),
        CheckConstraint(
            """
            status IN (
                'pending',
                'evaluating',
                'rejected',
                'draft_ready',
                'approved',
                'sending',
                'sent',
                'failed'
            )
            """,
            name="website_audit_outreach_case_status_check",
        ),
        CheckConstraint(
            """
            confidence IS NULL
            OR (
                confidence >= 0.00
                AND confidence <= 1.00
            )
            """,
            name="website_audit_outreach_case_confidence_check",
        ),
        CheckConstraint(
            "attempt_count >= 0",
            name="website_audit_outreach_case_attempt_count_check",
        ),
        Index(
            "ix_website_audit_outreach_cases_status",
            "status",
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
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
    )

    status: str = Field(
        default="pending",
        sa_column=Column(
            Text,
            nullable=False,
            server_default=text("'pending'"),
        ),
    )

    qualified: bool | None = Field(
        default=None,
        sa_column=Column(
            Boolean,
            nullable=True,
        ),
    )

    decision_reason: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    confidence: Decimal | None = Field(
        default=None,
        sa_column=Column(
            Numeric(precision=3, scale=2),
            nullable=True,
        ),
    )

    recipient_email: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    agent_name: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    agent_model: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    prompt_version: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    raw_agent_response: Any | None = Field(
        default=None,
        sa_column=Column(
            JSONB,
            nullable=True,
        ),
    )

    attempt_count: int = Field(
        default=0,
        sa_column=Column(
            Integer,
            nullable=False,
            server_default=text("0"),
        ),
    )

    last_error: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    claimed_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=True,
        ),
    )

    evaluated_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=True,
        ),
    )

    completed_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=True,
        ),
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