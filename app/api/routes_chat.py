"""HTTP routes for the general chat agent."""

import json
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.agent.messages import ChatRequest
from app.agent.dependencies import get_agent_runtime
from app.agent.runtime import AgentRuntime
from app.core.auth import require_api_key


router = APIRouter(
    dependencies=[Depends(require_api_key)],
)

GENERAL_CHAT_AGENT_KEY = "general-chat"


def _to_sse(
    event_type: str,
    data: str,
) -> str:
    """Format an agent event as a Server-Sent Event."""
    payload = json.dumps(
        {
            "type": event_type,
            "data": data,
        }
    )

    return f"data: {payload}\n\n"


@router.post("/stream")
async def stream_chat(
    payload: ChatRequest,
    runtime: Annotated[
        AgentRuntime,
        Depends(get_agent_runtime),
    ],
) -> StreamingResponse:
    """Stream responses from the general chat agent."""

    def event_stream():
        events = runtime.stream(
            agent_key=GENERAL_CHAT_AGENT_KEY,
            messages=payload.messages,
            session_id=payload.session_id,
        )

        for event in events:
            if event.type in {
                "token",
                "status",
                "error",
            }:
                yield _to_sse(
                    event_type=event.type,
                    data=event.data,
                )

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
    )


@router.post("")
def chat(
    payload: ChatRequest,
    runtime: Annotated[
        AgentRuntime,
        Depends(get_agent_runtime),
    ],
) -> dict[str, str]:
    """Return one complete response from the general chat agent."""
    answer = runtime.run(
        agent_key=GENERAL_CHAT_AGENT_KEY,
        messages=payload.messages,
        session_id=payload.session_id,
    )

    return {
        "answer": answer,
    }