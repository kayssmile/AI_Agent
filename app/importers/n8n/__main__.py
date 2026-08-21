"""Command-line entry point for importing n8n website audit data."""

import argparse
from pathlib import Path

from sqlalchemy import text
from sqlmodel import Session

from app.db.session import engine
from app.importers.n8n.importer import (
    ImportStats,
    upsert_ai_assessments,
    upsert_audit_results,
)
from app.importers.n8n.reader import read_json_records
from app.importers.n8n.validator import (
    validate_ai_assessments,
    validate_audit_results,
)


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Import website audit data exported from n8n."
    )

    parser.add_argument(
        "--results",
        type=Path,
        required=True,
        help="Path to the website audit results JSON file.",
    )

    parser.add_argument(
        "--assessments",
        type=Path,
        required=True,
        help="Path to the AI assessments JSON file.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and execute the import without committing changes.",
    )

    return parser.parse_args()


def reset_id_sequences(session: Session) -> None:
    """
    Move PostgreSQL ID sequences behind the highest imported IDs.

    Imported records retain their original IDs. PostgreSQL sequences do
    not automatically advance when explicit IDs are inserted.
    """
    session.execute(
        text(
            """
            SELECT setval(
                pg_get_serial_sequence(
                    'website_audit_results',
                    'id'
                ),
                COALESCE(MAX(id), 1),
                MAX(id) IS NOT NULL
            )
            FROM website_audit_results
            """
        )
    )

    session.execute(
        text(
            """
            SELECT setval(
                pg_get_serial_sequence(
                    'website_audit_ai_assessment',
                    'id'
                ),
                COALESCE(MAX(id), 1),
                MAX(id) IS NOT NULL
            )
            FROM website_audit_ai_assessment
            """
        )
    )


def print_stats(table_name: str, stats: ImportStats) -> None:
    """