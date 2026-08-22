"""Database model for website audit outreach emails."""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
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


class WebsiteAuditEmailOutbox(SQLModel, table=True):
    """Store email drafts and outbound email delivery state."""

    __tablename__ = "website_audit_email_outbox"

    __table_args__ = (
        UniqueConstraint(
            "idempotency_key",
            name="uq_email_outbox_idempotency_key",
        ),
        CheckConstraint(
            """
            status IN (
                'draft',
                'pending_approval',
                'ready_to_send',
                'sending',
                'sent',
                'failed',
                'cancelled'
            )
            """,
            name="website_audit_email_outbox_status_check",
        ),
        CheckConstraint(
            "send_attempt_count >= 0",
            name="website_audit_email_outbox_attempt_count_check",
        ),
        CheckConstraint(
            """
            body_text IS NOT NULL
            OR body_html IS NOT NULL
            """,
            name="website_audit_email_outbox_body_check",
        ),
        Index(
            "ix_website_audit_email_outbox_status",
            "status",
        ),
        Index(
            "ix_website_audit_email_outbox_outreach_case_id",
            "outreach_case_id",
        ),
        Index(
            "ix_website_audit_email_outbox_scheduled_at",
            "scheduled_at",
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

    outreach_case_id: int = Field(
        sa_column=Column(
            BigInteger,
            ForeignKey(
                "website_audit_outreach_cases.id",
                ondelete="RESTRICT",
            ),
            nullable=False,
        ),
    )

    status: str = Field(
        default="draft",
        sa_column=Column(
            Text,
            nullable=False,
            server_default=text("'draft'"),
        ),
    )

    idempotency_key: str = Field(
        sa_column=Column(
            Text,
            nullable=False,
        ),
    )

    sender_email: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    sender_name: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    recipient_email: str = Field(
        sa_column=Column(
            Text,
            nullable=False,
        ),
    )

    subject: str = Field(
        sa_column=Column(
            Text,
            nullable=False,
        ),
    )

    body_text: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    body_html: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    template_key: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    template_version: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    template_variables: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(
            JSONB,
            nullable=False,
            server_default=text("'{}'::jsonb"),
        ),
    )

    provider: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    provider_message_id: str | None = Field(
        default=None,
        sa_column=Column(
            Text,
            nullable=True,
        ),
    )

    send_attempt_count: int = Field(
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

    scheduled_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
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

    approved_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=True,
        ),
    )

    sent_at: datetime | None = Field(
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