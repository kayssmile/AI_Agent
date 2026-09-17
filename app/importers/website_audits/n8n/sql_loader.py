"""Load Adminer SQL exports into temporary PostgreSQL tables."""

import re
from dataclasses import dataclass
from typing import Any

from sqlalchemy import text
from sqlmodel import Session

from app.importers.website_audits.n8n.validator import (
    INSERT_TABLE_PATTERN,
    mask_sql_non_code,
    validate_sql_dump,
)


@dataclass
class LoadedImport:
    """Records loaded from temporary import tables."""

    audit_results: list[dict[str, Any]]
    ai_assessments: list[dict[str, Any]]


TEMP_TABLES = {"website_audit_results": "n8n_import_website_audit_results", "website_audit_ai_assessment": ("n8n_import_website_audit_ai_assessment")}


def redirect_insert_targets(sql_content: str) -> str:
    """
    Redirect real Adminer INSERT targets to temporary PostgreSQL tables.
    """
    sql_code = mask_sql_non_code(sql_content)

    parts: list[str] = []
    last_end = 0

    for match in INSERT_TABLE_PATTERN.finditer(sql_code):
        source_table = match.group("quoted_table") or match.group("plain_table")

        if source_table is None:
            raise ValueError("Could not determine INSERT table")

        temporary_table = TEMP_TABLES[source_table.lower()]

        # Die Positionen stimmen mit sql_content überein, weil die
        # Maskierung die Länge des Textes nicht verändert.
        parts.append(sql_content[last_end : match.start()])
        parts.append(f'INSERT INTO pg_temp."{temporary_table}"')
        last_end = match.end()

    parts.append(sql_content[last_end:])

    return "".join(parts)


def create_temporary_tables(session: Session) -> None:
    """Create temporary copies of the destination tables."""
    session.execute(
        text(
            """
            CREATE TEMP TABLE n8n_import_website_audit_results
            (
                LIKE public.website_audit_results
            )
            ON COMMIT DROP
            """
        )
    )

    session.execute(
        text(
            """
            CREATE TEMP TABLE n8n_import_website_audit_ai_assessment
            (
                LIKE public.website_audit_ai_assessment
            )
            ON COMMIT DROP
            """
        )
    )


def execute_sql_dump(session: Session, sql_content: str) -> None:
    """Execute redirected Adminer inserts in the current transaction."""
    sqlalchemy_connection = session.connection()
    pooled_connection = sqlalchemy_connection.connection
    driver_connection = pooled_connection.driver_connection

    with driver_connection.cursor() as cursor:
        cursor.execute(sql_content, prepare=False)


def read_temporary_records(session: Session) -> LoadedImport:
    """Read all records from the temporary import tables."""
    result_rows = (
        session.execute(
            text(
                """
                SELECT *
                FROM pg_temp.n8n_import_website_audit_results
                ORDER BY id
                """
            )
        )
        .mappings()
        .all()
    )

    assessment_rows = (
        session.execute(
            text(
                """
                SELECT *
                FROM pg_temp.n8n_import_website_audit_ai_assessment
                ORDER BY id
                """
            )
        )
        .mappings()
        .all()
    )

    return LoadedImport(audit_results=[dict(record) for record in result_rows], ai_assessments=[dict(record) for record in assessment_rows])


def load_sql_dump(session: Session, sql_content: str) -> LoadedImport:
    """
    Validate and load an Adminer dump into temporary tables.

    This function does not change permanent application tables.
    """
    validate_sql_dump(sql_content)
    create_temporary_tables(session)

    redirected_sql = redirect_insert_targets(sql_content)
    execute_sql_dump(session, redirected_sql)

    return read_temporary_records(session)
