"""Agent tool interfaces and registry."""

from app.agent.tools.base import AgentTool, ToolContext, ToolResult
from app.agent.tools.registry import ToolAlreadyRegisteredError, ToolNotFoundError, ToolRegistry, ToolRegistryError
from app.agent.tools.website_audit_outreach import RUN_WEBSITE_AUDIT_OUTREACH_TOOL, RunWebsiteAuditOutreachInput
from app.agent.tools.send_website_audit_email import SEND_WEBSITE_AUDIT_EMAIL_TOOL, SendWebsiteAuditEmailInput
from app.agent.tools.load_website_audit_raw_html import LOAD_WEBSITE_AUDIT_RAW_HTML_TOOL, LoadWebsiteAuditRawHtmlInput


__all__ = [
    "LOAD_WEBSITE_AUDIT_RAW_HTML_TOOL",
    "LoadWebsiteAuditRawHtmlInput",
    "RUN_WEBSITE_AUDIT_OUTREACH_TOOL",
    "RunWebsiteAuditOutreachInput",
    "SEND_WEBSITE_AUDIT_EMAIL_TOOL",
    "SendWebsiteAuditEmailInput",
    "AgentTool",
    "ToolAlreadyRegisteredError",
    "ToolContext",
    "ToolNotFoundError",
    "ToolRegistry",
    "ToolRegistryError",
    "ToolResult",
]
