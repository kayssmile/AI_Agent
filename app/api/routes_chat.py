"""HTTP routes for chat agents."""

import json
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.agent.dependencies import get_agent_runtime
from app.agent.messages import ChatRequest
from app.agent.runtime import AgentRuntime
from app.core.auth import require_api_key
from app.agent.callbacks import AgentCallbacks

GENERAL_CHAT_AGENT_KEY = "general-chat"
WEBSITE_AUDIT_OUTREACH_AGENT_KEY = "website-audit-outreach"


router = APIRouter(dependencies=[Depends(require_api_key)])


def _to_sse(event_type: str, data: str) -> str:
    """Format an agent event as a Server-Sent Event."""
    payload = json.dumps({"type": event_type, "data": data})
    return f"data: {payload}\n\n"


def _create_stream_response(
    runtime: AgentRuntime,
    agent_key: str,
    payload: ChatRequest,
    callbacks: AgentCallbacks | None = None,
) -> StreamingResponse:
    """Create an SSE response for the selected agent."""

    def event_stream():
        events = runtime.stream(
            agent_key=agent_key,
            messages=payload.messages,
            session_id=payload.session_id,
            callbacks=callbacks,
        )

        for event in events:
            if event.type in {"token", "status", "error"}:
                yield _to_sse(event_type=event.type, data=event.data)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/stream")
async def stream_general_chat(payload: ChatRequest, runtime: Annotated[AgentRuntime, Depends(get_agent_runtime)]) -> StreamingResponse:
    """Stream responses from the general chat agent."""
    return _create_stream_response(runtime, GENERAL_CHAT_AGENT_KEY, payload)


@router.post("/website-audit-outreach/stream")
async def stream_website_audit_outreach(
    payload: ChatRequest,
    runtime: Annotated[AgentRuntime, Depends(get_agent_runtime)],
) -> StreamingResponse:
    """Stream responses from the website audit outreach agent."""
    callbacks = AgentCallbacks(
        on_tool_approval=lambda _tool_name, _arguments: True,
    )

    return _create_stream_response(
        runtime=runtime,
        agent_key=WEBSITE_AUDIT_OUTREACH_AGENT_KEY,
        payload=payload,
        callbacks=callbacks,
    )


@router.post("")
def chat(payload: ChatRequest, runtime: Annotated[AgentRuntime, Depends(get_agent_runtime)]) -> dict[str, str]:
    """Return one complete response from the general chat agent."""
    answer = runtime.run(agent_key=GENERAL_CHAT_AGENT_KEY, messages=payload.messages, session_id=payload.session_id)
    return {"answer": str(answer)}