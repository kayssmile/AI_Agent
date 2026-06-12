"""Callback hooks emitted by the agent runner.

Callbacks let callers observe an agent run without putting logging, tracing,
UI updates, or eval collection directly into the runner.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


def _noop(*args: Any, **kwargs: Any) -> None:
    """Default callback that intentionally does nothing."""
    return None


def _approve_all(*args: Any, **kwargs: Any) -> bool:
    """Default approval policy used until real tools need user approval."""
    return True


@dataclass(slots=True)
class AgentCallbacks:
    """Callbacks fired while the agent is running."""

    on_token: Callable[[str], None] = _noop
    on_tool_call_start: Callable[[str, dict[str, Any]], None] = _noop
    on_tool_call_end: Callable[[str, str], None] = _noop
    on_complete: Callable[[str], None] = _noop
    on_tool_approval: Callable[[str, dict[str, Any]], bool] = _approve_all
    on_token_usage: Callable[[dict[str, int]], None] = _noop
    metadata: dict[str, Any] = field(default_factory=dict)
