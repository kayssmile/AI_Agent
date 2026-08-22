"""Read Adminer SQL export files."""

from pathlib import Path


class ImportFileError(Exception):
    """Raised when an import file cannot be read."""


def read_sql_dump(file_path: str | Path) -> str:
    """
    Read an Adminer SQL export file.

    Args:
        file_path: Path to the SQL export file.

    Returns:
        The complete SQL content.

    Raises:
        ImportFileError: If the path is invalid or the file is empty.
    """
    path = Path(file_path)

    if not path.exists():
        raise ImportFileError(f"Import file not found: {path}")

    if not path.is_file():
        raise ImportFileError(f"Import path is not a file: {path}")

    if path.suffix.lower() != ".sql":
        raise ImportFileError(
            f"Import file must have the .sql extension: {path}"
        )

    try:
        sql_content = path.read_text(encoding="utf-8-sig")
    except OSError as error:
        raise ImportFileError(
            f"Could not read import file {path}: {error}"
        ) from error

    if not sql_content.strip():
        raise ImportFileError(f"Import file is empty: {path}")

    return sql_content