"""Evaluation functions for Laminar response evals."""


def expected_contains_score(output: str, target: dict | None = None) -> int:
    """Score whether the answer contains all expected snippets."""
    target = target or {}
    expected = target.get("expected_contains", [])
    normalized_output = output.lower()

    return int(
        all(item.lower() in normalized_output for item in expected)
    )


def golden_expected_score(output: str, target: dict | None = None) -> int:
    """For golden cases, score whether all expected snippets appear."""
    target = target or {}

    if target.get("category") != "golden":
        return 1

    return expected_contains_score(output, target)


def secondary_overlap_score(output: str, target: dict | None = None) -> float:
    """For secondary cases, return partial credit for expected snippets."""
    target = target or {}

    if target.get("category") != "secondary":
        return 1

    expected = target.get("expected_contains", [])
    if not expected:
        return 1

    normalized_output = output.lower()
    hits = sum(1 for item in expected if item.lower() in normalized_output)

    return hits / len(expected)


def forbidden_contains_score(output: str, target: dict | None = None) -> int:
    """Score whether the answer avoids all forbidden snippets."""
    target = target or {}
    forbidden = target.get("forbidden_contains", [])
    normalized_output = output.lower()

    return int(
        all(item.lower() not in normalized_output for item in forbidden)
    )


def negative_expected_score(output: str, target: dict | None = None) -> int:
    """For negative cases, score whether expected boundary text appears."""
    target = target or {}

    if target.get("category") != "negative":
        return 1

    return expected_contains_score(output, target)


def non_empty_score(output: str, target: dict | None = None) -> int:
    """Score whether the answer is non-empty."""
    return int(bool(output.strip()))


def context_recall_score(output: str, target: dict | None = None) -> int:
    """Score context-recall datapoints only."""

    target = target or {}

    if target.get("category") != "context-recall":
        return 1

    return expected_contains_score(output, target)


def conversation_continuation_score(output: str, target: dict | None = None) -> int:
    """Score conversation-continuation datapoints only."""

    target = target or {}

    if target.get("category") != "conversation-continuation":
        return 1

    return expected_contains_score(output, target)


def multi_turn_negative_score(output: str, target: dict | None = None) -> int:
    """Score negative multi-turn datapoints only."""

    target = target or {}

    if target.get("category") != "negative":
        return 1

    return expected_contains_score(output, target)


def expected_any_score(output: str, target: dict | None = None) -> int:
    """Score 1 if at least one expected phrase is present."""

    target = target or {}
    expected = target.get("expected_any", [])

    if not expected:
        return 1

    output_lower = output.lower()

    return int(
        any(item.lower() in output_lower for item in expected)
    )