"""Typed events produced by the agent runner."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True, slots=True)
class AgentEvent:
    """A single event emitted during an agent run."""

    type: Literal["token", "complete", "error", "status"]
    data: str
