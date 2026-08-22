"""Upsert imported n8n website audit data."""

from dataclasses import dataclass
from typing import TypeVar

from sqlmodel import SQLModel, Session, select

from app.db.models import (
    WebsiteAuditAiAssessment,
    WebsiteAuditResult,
)


@dataclass
class ImportStats:
    """Statistics for one imported table."""

    inserted: int = 0
    updated: int = 0
    unchanged: int = 0


ModelType = TypeVar("ModelType", bound=SQLModel)


def update_model_fields(
    existing: ModelType,
    incoming: ModelType,
) -> bool:
    """
    Copy changed fields without changing the primary key.

    Returns:
        True if at least one field was changed.
    """
    if type(existing) is not type(incoming):
        raise TypeError("Cannot update different model types")

    has_changes = False

    for field_name in type(incoming).model_fields:
        if field_name == "id":
            continue

        existing_value = getattr(existing, field_name)
        incoming_value = getattr(incoming, field_name)

        if existing_value != incoming_value:
            setattr(existing, field_name, incoming_value)
            has_changes = True

    return has_changes


def upsert_audit_results(
    session: Session,
    records: list[WebsiteAuditResult],
) -> ImportStats:
    """Insert, update or skip website audit results."""
    stats = ImportStats()

    for incoming in records:
        if incoming.id is None:
            raise ValueError("Audit result ID cannot be null")

        existing = session.get(WebsiteAuditResult, incoming.id)

        if existing is None:
            session.add(incoming)
            stats.inserted += 1
            continue

        if update_model_fields(existing, incoming):
            stats.updated += 1
        else:
            stats.unchanged += 1

    return stats


def upsert_ai_assessments(
    session: Session,
    records: list[WebsiteAuditAiAssessment],
) -> ImportStats:
    """Insert, update or skip website audit AI assessments."""
    stats = ImportStats()

    for incoming in records:
        if incoming.id is None:
            raise ValueError("AI assessment ID cannot be null")

        statement = select(WebsiteAuditAiAssessment).where(
            WebsiteAuditAiAssessment.website_audit_result_id
            == incoming.website_audit_result_id
        )

        existing = session.exec(statement).one_or_none()

        if existing is None:
            session.add(incoming)
            stats.inserted += 1
            continue

        if update_model_fields(existing, incoming):
            stats.updated += 1
        else:
            stats.unchanged += 1

    return stats