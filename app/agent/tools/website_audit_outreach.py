"""Tool for starting the website audit outreach workflow."""

import json

from pydantic import BaseModel, ConfigDict, Field
from sqlmodel import Session

from app.agent.tools.base import AgentTool, ToolContext, ToolResult
from app.db.session import engine


class RunWebsiteAuditOutreachInput(BaseModel):
    """Input for starting the website audit outreach workflow."""

    model_config = ConfigDict(extra="forbid")

    limit: int | None = Field(
        default=None,
        ge=1,
        description="Maximum number of pending website audits to process. If omitted, all pending audits are processed.",
    )


def run_website_audit_outreach(input_data: BaseModel, context: ToolContext) -> ToolResult:
    """Start the website audit outreach workflow."""
    if not isinstance(input_data, RunWebsiteAuditOutreachInput):
        raise TypeError("Expected RunWebsiteAuditOutreachInput")

    # Local import prevents a circular import while the tool registry is built.
    from app.agent.dependencies import get_agent_runtime
    from app.workflows.website_audit_outreach.evaluator import WebsiteAuditEvaluator
    from app.workflows.website_audit_outreach.workflow import WebsiteAuditOutreachWorkflow

    runtime = get_agent_runtime()
    evaluator = WebsiteAuditEvaluator(runtime)
    definition = runtime.get_definition(WebsiteAuditEvaluator.AGENT_KEY)
    
    evaluation_metadata = {
    "agent_key": definition.key,
    "agent_name": definition.name,
    "agent_model": definition.model,
    }

    # Open a database session and run the workflow
    with Session(engine) as session:
        workflow = WebsiteAuditOutreachWorkflow(
            session=session,
            evaluator=evaluator.evaluate,
            evaluation_metadata=evaluation_metadata,
        )

        summary = workflow.run(limit=input_data.limit)

    return ToolResult(
        content=json.dumps(summary, ensure_ascii=False),
        data=summary,
    )


RUN_WEBSITE_AUDIT_OUTREACH_TOOL = AgentTool(
    name="run_website_audit_outreach",
    description="Process pending website audits and prepare outreach email drafts. This tool never sends emails.",
    input_schema=RunWebsiteAuditOutreachInput,
    handler=run_website_audit_outreach,
    requires_approval=True,
    is_mutating=True,
)