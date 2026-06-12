"""Chat API routes.

The route layer only handles HTTP details. Agent behavior lives in
`app.agent.runner`.
"""

import json
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.agent.messages import ChatRequest
from app.agent.runner import AgentRunner, get_agent_runner
from app.core.auth import require_api_key

router = APIRouter(dependencies=[Depends(require_api_key)])


def _to_sse(event_type: str, data: str) -> str:
    """Format a JSON payload as a Server-Sent Event message."""
    payload = json.dumps({"type": event_type, "data": data})
    return f"data: {payload}\n\n"


@router.post("/stream")
async def stream_chat(
    payload: ChatRequest,
    agent_runner: Annotated[AgentRunner, Depends(get_agent_runner)],
) -> StreamingResponse:
    """Stream agent tokens as Server-Sent Events."""

    def event_stream():
        for event in agent_runner.stream(payload.messages, session_id=payload.session_id):
            if event.type in ("token", "status", "error"):
                yield _to_sse(event.type, event.data)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("")
def chat(
    request: ChatRequest,
    agent_runner: Annotated[AgentRunner, Depends(get_agent_runner)],
):
    """Run the agent once and return a complete response."""
    answer = agent_runner.run(request.messages, session_id=request.session_id)
    return {"answer": answer}
