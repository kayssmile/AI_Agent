"""Load evaluation datasets from disk."""

import json
from pathlib import Path
from typing import Any

from app.evals.types import ResponseEvalDatapoint


EVALS_DIR = Path(__file__).resolve().parent
DATA_DIR = EVALS_DIR / "data"


def load_response_datapoints(
    filename: str = "single_turn_response.json",
) -> list[dict[str, Any]]:
    """Load response evaluation datapoints in Laminar's data/target shape."""
    path = DATA_DIR / filename

    with path.open("r", encoding="utf-8") as file:
        raw_datapoints = json.load(file)

    datapoints = [
        ResponseEvalDatapoint.model_validate(raw_datapoint)
        for raw_datapoint in raw_datapoints
    ]

    return [datapoint.model_dump() for datapoint in datapoints]
