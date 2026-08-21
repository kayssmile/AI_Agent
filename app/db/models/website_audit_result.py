"""Database model for imported website audit results."""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Index,
    Numeric,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WebsiteAuditResult(SQLModel, table=True):
    __tablename__ = "website_audit_results"

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "url",
            name="uq_website_audit_results_run_id_url",
        ),
        Index(
            "ix_website_audit_results_run_id",
            "run_id",
        ),
        Index(
            "ix_website_audit_results_priority",
            "priority",
        ),
        Index(
            "ix_website_audit_results_audit_score",
            "audit_score",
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

    run_id: UUID = Field(
        sa_column=Column(
            PostgreSQLUUID(as_uuid=True),
            nullable=False,
        ),
    )

    url: str = Field(
        sa_column=Column(Text, nullable=False),
    )

    normalized_url: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    source: str | None = Field(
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

    http_status: int | None = None

    scrape_error: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    lh_error: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    performance_score: int | None = None
    accessibility_score: int | None = None
    best_practices_score: int | None = None
    seo_score: int | None = None

    fcp_ms: Decimal | None = Field(
        default=None,
        sa_column=Column(Numeric, nullable=True),
    )

    lcp_ms: Decimal | None = Field(
        default=None,
        sa_column=Column(Numeric, nullable=True),
    )

    tbt_ms: Decimal | None = Field(
        default=None,
        sa_column=Column(Numeric, nullable=True),
    )

    cls: Decimal | None = Field(
        default=None,
        sa_column=Column(Numeric, nullable=True),
    )

    speed_index_ms: Decimal | None = Field(
        default=None,
        sa_column=Column(Numeric, nullable=True),
    )

    total_requests: int | None = None
    total_bytes: int | None = None

    html_title: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    meta_description: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    h1: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    contact_emails: list[str] | None = Field(
        default=None,
        sa_column=Column(ARRAY(Text), nullable=True),
    )

    contact_phones: list[str] | None = Field(
        default=None,
        sa_column=Column(ARRAY(Text), nullable=True),
    )

    copyright_year: int | None = None

    cms_detected: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    https_ok: bool | None = None
    mobile_ok: bool | None = None
    title_ok: bool | None = None
    meta_description_ok: bool | None = None
    robots_ok: bool | None = None
    image_alt_ok: bool | None = None
    crawlable_ok: bool | None = None

    audit_score: Decimal | None = Field(
        default=None,
        sa_column=Column(
            Numeric(precision=4, scale=1),
            nullable=True,
        ),
    )

    audit_grade: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    priority: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    findings: list[str] | None = Field(
        default=None,
        sa_column=Column(ARRAY(Text), nullable=True),
    )

    recommendations: list[str] | None = Field(
        default=None,
        sa_column=Column(ARRAY(Text), nullable=True),
    )

    raw_result: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(
            JSONB,
            nullable=False,
            server_default=text("'{}'::jsonb"),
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

    raw_html: str | None = Field(
        default=None,
        sa_column=Column(Text, nullable=True),
    )

    structured_data_json: Any | None = Field(
        default=None,
        sa_column=Column(JSONB, nullable=True),
    )