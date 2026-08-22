"""Callback hooks emitted during an agent run."""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


def _noop(
    *args: Any,
    **kwargs: Any,
) -> None:
    """Default callback that intentionally does nothing."""
    return None


def _deny_approval(
    *args: Any,
    **kwargs: Any,
) -> bool:
    """Deny tool approvals unless an explicit policy is provided."""
    return False


@dataclass(slots=True)
class AgentCallbacks:
    """Callbacks fired while an agent is running."""

    on_token: Callable[[str], None] = _noop

    on_tool_call_start: Callable[
        [str, dict[str, Any]],
        None,
    ] = _noop

    on_tool_call_end: Callable[
        [str, str],
        None,
    ] = _noop

    on_complete: Callable[[str], None] = _noop

    on_tool_approval: Callable[
        [str, dict[str, Any]],
        bool,
    ] = _deny_approval

    on_token_usage: Callable[
        [dict[str, int]],
        None,
    ] = _noop

    metadata: dict[str, Any] = field(
        default_factory=dict
    )