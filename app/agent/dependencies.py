"""Application-level agent dependency configuration."""

from functools import lru_cache

from app.agent.definitions import GENERAL_CHAT_AGENT
from app.agent.registry import AgentRegistry
from app.agent.runtime import AgentRuntime
from app.agent.tools import ToolRegistry


@lru_cache
def get_tool_registry() -> ToolRegistry:
    """Return the application tool registry."""
    return ToolRegistry(
        tools=(),
    )


@lru_cache
def get_agent_registry() -> AgentRegistry:
    """Return the application agent registry."""
    return AgentRegistry(
        definitions=(
            GENERAL_CHAT_AGENT,
        ),
    )


@lru_cache
def get_agent_runtime() -> AgentRuntime:
    """Return the application agent runtime."""
    return AgentRuntime(
        agent_registry=get_agent_registry(),
        tool_registry=get_tool_registry(),
    )