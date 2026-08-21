import json
from pathlib import Path
from typing import Any


class ImportFileError(Exception):
    pass


def read_json_records(file_path: str | Path) -> list[dict[str, Any]]:
    path = Path(file_path)

    if not path.exists():
        raise ImportFileError(f"Importdatei nicht gefunden: {path}")

    if not path.is_file():
        raise ImportFileError(f"Der Pfad ist keine Datei: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ImportFileError(
            f"Ungültiges JSON in {path}: {error}"
        ) from error

    if not isinstance(data, list):
        raise ImportFileError(
            f"Die Importdatei muss eine JSON-Liste enthalten: {path}"
        )

    for index, record in enumerate(data):
        if not isinstance(record, dict):
            raise ImportFileError(
                f"Eintrag {index} in {path} ist kein JSON-Objekt"
            )

    return data