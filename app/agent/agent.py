"""Compatibility wrapper around the structured agent runner."""

from app.agent.runner import AgentRunner


def run_agent(user_message: str) -> str:
    """Send one user message to OpenAI and return the model's text response."""
    return AgentRunner().run(user_message)
