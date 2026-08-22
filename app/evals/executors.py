"""Executors for running agent evaluations."""

from app.agent.messages import ChatMessage
from app.agent.dependencies import get_agent_runtime
from app.agent.runtime import AgentRuntime
from app.evals.types import (
    MultiTurnEvalData,
    ResponseEvalData,
)


GENERAL_CHAT_AGENT_KEY = "general-chat"


def response_executor(
    data: dict,
    runtime: AgentRuntime | None = None,
    agent_key: str = GENERAL_CHAT_AGENT_KEY,
) -> str:
    """Run one single-turn response evaluation."""
    eval_data = ResponseEvalData.model_validate(data)
    runtime = runtime or get_agent_runtime()

    messages = [
        ChatMessage.model_validate(message)
        for message in eval_data.messages
    ]

    return runtime.run(
        agent_key=agent_key,
        messages=messages,
        session_id=f"eval:{eval_data.name}",
    )


def multi_turn_response_executor(
    data: dict,
    runtime: AgentRuntime | None = None,
    agent_key: str = GENERAL_CHAT_AGENT_KEY,
) -> str:
    """Run one multi-turn response evaluation."""
    eval_data = MultiTurnEvalData.model_validate(data)
    runtime = runtime or get_agent_runtime()

    messages = [
        ChatMessage.model_validate(message)
        for message in eval_data.messages
    ]

    return runtime.run(
        agent_key=agent_key,
        messages=messages,
        session_id=f"eval:multi-turn:{eval_data.name}",
    )