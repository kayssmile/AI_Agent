from typing import Any, TypeVar

from pydantic import ValidationError
from sqlmodel import SQLModel

from app.db.models import (
    WebsiteAuditAiAssessment,
    WebsiteAuditResult,
)


class ImportValidationError(Exception):
    """Raised when an imported record does not match the expected model."""


ModelType = TypeVar("ModelType", bound=SQLModel)

ALLOWED_CONTACT_PRIORITIES = {
    "hoch",
    "mittel",
    "tief",
    "kein_kontakt",
}


def validate_records(
    records: list[dict[str, Any]],
    model_class: type[ModelType],
    required_fields: set[str],
) -> list[ModelType]:
    """
    Validate imported records against a SQLModel model.

    Unknown fields are rejected to prevent silently losing data during
    an import after the source schema has changed.
    """
    validated_records: list[ModelType] = []
    allowed_fields = set(model_class.model_fields)

    for index, record in enumerate(records):
        unknown_fields = set(record) - allowed_fields

        if unknown_fields:
            fields = ", ".join(sorted(unknown_fields))
            raise ImportValidationError(
                f"Record {index}: unknown fields: {fields}"
            )

        missing_fields = required_fields - set(record)

        if missing_fields:
            fields = ", ".join(sorted(missing_fields))
            raise ImportValidationError(
                f"Record {index}: required fields missing: {fields}"
            )

        null_fields = {
            field
            for field in required_fields
            if record.get(field) is None
        }

        if null_fields:
            fields = ", ".join(sorted(null_fields))
            raise ImportValidationError(
                f"Record {index}: required fields cannot be null: {fields}"
            )
            
        try:
            validated_record = model_class.model_validate(record)
        except ValidationError as error:
            raise ImportValidationError(
                f"Record {index} is invalid: {error}"
            ) from error

        validated_records.append(validated_record)

    return validated_records


def validate_audit_results(
    records: list[dict[str, Any]],
) -> list[WebsiteAuditResult]:
    """Validate records for the website_audit_results table."""
    return validate_records(
        records=records,
        model_class=WebsiteAuditResult,
        required_fields={"id", "run_id", "url"},
    )


def validate_ai_assessments(
    records: list[dict[str, Any]],
) -> list[WebsiteAuditAiAssessment]:
    """Validate records for the website_audit_ai_assessment table."""
    assessments = validate_records(
        records=records,
        model_class=WebsiteAuditAiAssessment,
        required_fields={"id", "website_audit_result_id"},
    )

    for index, assessment in enumerate(assessments):
        priority = assessment.kontakt_prioritaet

        if (
            priority is not None
            and priority not in ALLOWED_CONTACT_PRIORITIES
        ):
            raise ImportValidationError(
                f"Record {index}: invalid kontakt_prioritaet: {priority}"
            )

    return assessments