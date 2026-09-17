"""Application-level agent dependency configuration."""

from functools import lru_cache

from app.agent.definitions import GENERAL_CHAT_AGENT, WEBSITE_AUDIT_EVALUATOR_AGENT, WEBSITE_AUDIT_OUTREACH_AGENT
from app.agent.registry import AgentRegistry
from app.agent.runtime import AgentRuntime
from app.agent.tools import LOAD_WEBSITE_AUDIT_RAW_HTML_TOOL, RUN_WEBSITE_AUDIT_OUTREACH_TOOL, SEND_WEBSITE_AUDIT_EMAIL_TOOL, ToolRegistry

@lru_cache
def get_tool_registry() -> ToolRegistry:
    """Return the application tool registry."""
    return ToolRegistry(
        tools=(
            RUN_WEBSITE_AUDIT_OUTREACH_TOOL,
            SEND_WEBSITE_AUDIT_EMAIL_TOOL,
            LOAD_WEBSITE_AUDIT_RAW_HTML_TOOL,
        )
    )

@lru_cache
def get_agent_registry() -> AgentRegistry:
    """Return the application agent registry."""
    return AgentRegistry(definitions=(GENERAL_CHAT_AGENT, WEBSITE_AUDIT_EVALUATOR_AGENT, WEBSITE_AUDIT_OUTREACH_AGENT))


@lru_cache
def get_agent_runtime() -> AgentRuntime:
    """Return the application agent runtime."""
    return AgentRuntime(agent_registry=get_agent_registry(), tool_registry=get_tool_registry())
