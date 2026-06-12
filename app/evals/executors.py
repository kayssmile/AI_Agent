"""Executors for running agent evaluations."""

from app.agent.messages import ChatMessage
from app.agent.runner import AgentRunner
from app.evals.types import ResponseEvalData


def response_executor(
    data: dict,
    runner: AgentRunner | None = None,
) -> str:
    """Run the agent for one Laminar response eval datapoint."""
    eval_data = ResponseEvalData.model_validate(data)
    runner = runner or AgentRunner()

    messages = [
        ChatMessage.model_validate(message)
        for message in eval_data.messages
    ]

    return runner.run(
        messages=messages,
        session_id=f"eval:{eval_data.name}",
    )