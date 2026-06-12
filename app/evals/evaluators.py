"""Evaluation functions for Laminar response evals."""


def expected_contains_score(output: str, target: dict | None = None) -> int:
    """Score whether the answer contains all expected snippets."""
    target = target or {}
    expected = target.get("expected_contains", [])
    normalized_output = output.lower()

    return int(
        all(item.lower() in normalized_output for item in expected)
    )


def forbidden_contains_score(output: str, target: dict | None = None) -> int:
    """Score whether the answer avoids all forbidden snippets."""
    target = target or {}
    forbidden = target.get("forbidden_contains", [])
    normalized_output = output.lower()

    return int(
        all(item.lower() not in normalized_output for item in forbidden)
    )


def non_empty_score(output: str, target: dict | None = None) -> int:
    """Score whether the answer is non-empty."""
    return int(bool(output.strip()))