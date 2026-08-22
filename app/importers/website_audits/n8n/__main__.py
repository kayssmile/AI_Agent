"""CLI entry point for importing n8n website audit data."""

import argparse
import sys
from pathlib import Path

from sqlalchemy import text
from sqlmodel import Session

from app.db.session import engine
from app.importers.website_audits.n8n.importer import (
    ImportStats,
    upsert_ai_assessments,
    upsert_audit_results,
)
from app.importers.website_audits.n8n.reader import read_sql_dump
from app.importers.website_audits.n8n.sql_loader import load_sql_dump
from app.importers.website_audits.n8n.validator import (
    validate_ai_assessments,
    validate_audit_results,
)


def parse_arguments() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Import an Adminer website audit SQL export."
    )

    parser.add_argument(
        "--file",
        type=Path,
        required=True,
        help="Path to the Adminer SQL export.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Execute and validate the import without committing it.",
    )

    return parser.parse_args()


def reset_id_sequences(session: Session) -> None:
    """Move ID sequences behind the highest imported IDs."""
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


def print_stats(
    table_name: str,
    stats: ImportStats,
) -> None:
    """Print import statistics for one table."""
    print(table_name)
    print(f"  inserted:  {stats.inserted}")
    print(f"  updated:   {stats.updated}")
    print(f"  unchanged: {stats.unchanged}")


def run_import(
    file_path: Path,
    dry_run: bool,
) -> None:
    """Execute the complete import workflow."""
    sql_content = read_sql_dump(file_path)

    with Session(engine) as session:
        try:
            loaded_import = load_sql_dump(
                session=session,
                sql_content=sql_content,
            )

            audit_results = validate_audit_results(
                loaded_import.audit_results
            )

            ai_assessments = validate_ai_assessments(
                loaded_import.ai_assessments
            )

            print(
                f"Validated {len(audit_results)} audit results."
            )
            print(
                f"Validated {len(ai_assessments)} AI assessments."
            )

            result_stats = upsert_audit_results(
                session=session,
                records=audit_results,
            )

            # Results must exist before their assessments are inserted.
            session.flush()

            assessment_stats = upsert_ai_assessments(
                session=session,
                records=ai_assessments,
            )

            # Execute pending SQL and validate database constraints.
            session.flush()

            if dry_run:
                session.rollback()
                print("Dry run successful. Changes were rolled back.")
            else:
                reset_id_sequences(session)
                session.commit()
                print("Import committed successfully.")

        except Exception:
            session.rollback()
            raise

    print_stats(
        "website_audit_results",
        result_stats,
    )

    print_stats(
        "website_audit_ai_assessment",
        assessment_stats,
    )


def main() -> int:
    """Run the importer and return its exit code."""
    arguments = parse_arguments()

    try:
        run_import(
            file_path=arguments.file,
            dry_run=arguments.dry_run,
        )
    except Exception as error:
        print(
            f"Import failed: {error}",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())