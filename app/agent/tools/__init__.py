"""Agent tool interfaces and registry."""

from app.agent.tools.base import AgentTool, ToolContext, ToolResult
from app.agent.tools.registry import ToolAlreadyRegisteredError, ToolNotFoundError, ToolRegistry, ToolRegistryError
from app.agent.tools.website_audit_outreach import RUN_WEBSITE_AUDIT_OUTREACH_TOOL, RunWebsiteAuditOutreachInput
from app.agent.tools.send_website_audit_email import SEND_WEBSITE_AUDIT_EMAIL_TOOL, SendWebsiteAuditEmailInput

__all__ = [
    "AgentTool",
    "RUN_WEBSITE_AUDIT_OUTREACH_TOOL",
    "RunWebsiteAuditOutreachInput",
    "SEND_WEBSITE_AUDIT_EMAIL_TOOL",
    "SendWebsiteAuditEmailInput",
    "ToolAlreadyRegisteredError",
    "ToolContext",
    "ToolNotFoundError",
    "ToolRegistry",
    "ToolRegistryError",
    "ToolResult",
]
