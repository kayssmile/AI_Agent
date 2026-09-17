"""Validate Adminer SQL dumps and imported records."""

import re
from typing import Any, TypeVar

from pydantic import ValidationError
from sqlmodel import SQLModel

from app.db.models import WebsiteAuditAiAssessment, WebsiteAuditResult


class ImportValidationError(Exception):
    """Raised when imported data does not match the expected format."""


ModelType = TypeVar("ModelType", bound=SQLModel)

ALLOWED_IMPORT_TABLES = {"website_audit_results", "website_audit_ai_assessment"}

ALLOWED_CONTACT_PRIORITIES = {"hoch", "mittel", "tief", "kein_kontakt"}

SQL_NON_CODE_PATTERN = re.compile(
    r"""
    --[^\r\n]*                             # SQL-Zeilenkommentar
    |
    /\*.*?\*/                              # SQL-Blockkommentar
    |
    (?P<dollar_tag>
        \$(?:[a-z_][a-z0-9_]*)?\$
    )
    .*?
    (?P=dollar_tag)                        # PostgreSQL-Dollar-String
    |
    [eE]'(?:\\.|''|[^'])*'                 # PostgreSQL-Escape-String
    |
    '(?:''|[^'])*'                         # normaler SQL-String
    """,
    flags=re.IGNORECASE | re.DOTALL | re.VERBOSE,
)


def mask_sql_non_code(sql_content: str) -> str:
    """
    Replace strings and comments with spaces while preserving positions
    and line breaks.
    """

    def mask_match(match: re.Match[str]) -> str:
        return re.sub(r"[^\r\n]", " ", match.group(0))

    return SQL_NON_CODE_PATTERN.sub(mask_match, sql_content)


DISALLOWED_SQL_PATTERN = re.compile(
    r"""
    ^[ \t]*
    (?P<statement>
        CREATE
        | DROP
        | ALTER
        | TRUNCATE
        | DELETE
        | UPDATE
        | COPY
        | MERGE
        | SELECT\s+(?:pg_catalog\.)?setval
        | BEGIN
        | COMMIT
        | ROLLBACK
        | START\s+TRANSACTION
        | GRANT
        | REVOKE
        | VACUUM
        | ANALYZE
        | LOCK
        | CALL
        | DO
        | SET\s+ROLE
        | SET\s+SESSION\s+AUTHORIZATION
        | SET\s+search_path
    )
    (?=\s|;)
    """,
    flags=re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

INSERT_TABLE_PATTERN = re.compile(
    r"""
    \bINSERT\s+INTO\s+
    (?:
        (?:"public"|public)
        \s*\.\s*
    )?
    (?:
        "(?P<quoted_table>[a-z_][a-z0-9_]*)"
        |
        (?P<plain_table>[a-z_][a-z0-9_]*)
    )
    """,
    flags=re.IGNORECASE | re.VERBOSE,
)


def validate_sql_dump(sql_content: str) -> None:
    """
    Validate that the SQL dump only inserts data into allowed tables.
    """
    sql_code = mask_sql_non_code(sql_content)

    disallowed_match = DISALLOWED_SQL_PATTERN.search(sql_code)

    if disallowed_match:
        statement = disallowed_match.group("statement").upper()

        raise ImportValidationError(
            f"SQL import contains a disallowed statement: {statement}"
        )

    imported_tables: set[str] = set()

    # Wichtig: im maskierten SQL suchen, nicht im ursprünglichen Inhalt.
    for match in INSERT_TABLE_PATTERN.finditer(sql_code):
        table_name = match.group("quoted_table") or match.group("plain_table")

        if table_name is not None:
            imported_tables.add(table_name.lower())

    if not imported_tables:
        raise ImportValidationError(
            "SQL import does not contain any INSERT statements"
        )

    unsupported_tables = imported_tables - ALLOWED_IMPORT_TABLES

    if unsupported_tables:
        tables = ", ".join(sorted(unsupported_tables))

        raise ImportValidationError(
            f"SQL import contains unsupported tables: {tables}"
        )

    missing_tables = ALLOWED_IMPORT_TABLES - imported_tables

    if missing_tables:
        tables = ", ".join(sorted(missing_tables))

        raise ImportValidationError(
            f"SQL import is missing required tables: {tables}"
        )


def validate_records(records: list[dict[str, Any]], model_class: type[ModelType], required_fields: set[str]) -> list[ModelType]:
    """
    Validate imported records against a SQLModel model.
    """
    validated_records: list[ModelType] = []
    allowed_fields = set(model_class.model_fields)

    for index, record in enumerate(records):
        unknown_fields = set(record) - allowed_fields

        if unknown_fields:
            fields = ", ".join(sorted(unknown_fields))

            raise ImportValidationError(f"Record {index}: unknown fields: {fields}")

        missing_fields = required_fields - set(record)

        if missing_fields:
            fields = ", ".join(sorted(missing_fields))

            raise ImportValidationError(f"Record {index}: required fields missing: {fields}")

        null_fields = {field for field in required_fields if record.get(field) is None}

        if null_fields:
            fields = ", ".join(sorted(null_fields))

            raise ImportValidationError(f"Record {index}: required fields cannot be null: {fields}")

        try:
            validated_record = model_class.model_validate(record)
        except ValidationError as error:
            raise ImportValidationError(f"Record {index} is invalid: {error}") from error

        validated_records.append(validated_record)

    return validated_records


def validate_audit_results(records: list[dict[str, Any]]) -> list[WebsiteAuditResult]:
    """Validate website audit result records."""
    return validate_records(records=records, model_class=WebsiteAuditResult, required_fields={"id", "run_id", "url"})


def validate_ai_assessments(records: list[dict[str, Any]]) -> list[WebsiteAuditAiAssessment]:
    """Validate website audit AI assessment records."""
    assessments = validate_records(records=records, model_class=WebsiteAuditAiAssessment, required_fields={"id", "website_audit_result_id"})

    for index, assessment in enumerate(assessments):
        priority = assessment.kontakt_prioritaet

        if priority is not None and priority not in ALLOWED_CONTACT_PRIORITIES:
            raise ImportValidationError(f"Record {index}: invalid kontakt_prioritaet: {priority}")

    return assessments
