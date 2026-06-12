"""Agent orchestration layer.

The runner owns model calls, tracing, callbacks, and streaming events. HTTP
routes should depend on this layer instead of calling the OpenAI SDK directly.
"""

from collections.abc import Iterator

from openai import OpenAI

from app.agent.messages import ChatMessage
from app.agent.callbacks import AgentCallbacks
from app.agent.events import AgentEvent
from app.agent.prompts import SYSTEM_PROMPT


class AgentRunner:
    """Run the chat agent against the configured OpenAI model."""

    def __init__(self, model: str = "gpt-5.2") -> None:
        self.model = model
        self.client = OpenAI()

    def run(
        self,
        messages: list[ChatMessage],
        session_id: str | None = None,
        callbacks: AgentCallbacks | None = None,
    ) -> str:
        """Return a complete agent response for a conversation."""
        callbacks = callbacks or AgentCallbacks()

        response = self.client.responses.create(
            model=self.model,
            instructions=SYSTEM_PROMPT,
            input=self._to_openai_input(messages),
        )

        answer = response.output_text
        callbacks.on_complete(answer)
        return answer

    def _to_openai_input(self, messages: list[ChatMessage]) -> list[dict[str, str]]:
        """Convert validated chat messages into the OpenAI input format."""
        return [message.model_dump() for message in messages]

    def stream(
        self,
        messages: list[ChatMessage],
        session_id: str | None = None,
        callbacks: AgentCallbacks | None = None,
    ) -> Iterator[AgentEvent]:
        """Yield token events while the model response is generated."""
        callbacks = callbacks or AgentCallbacks()
        chunks: list[str] = []

        yield AgentEvent(type="status", data="Thinking")

        try:
            events = self.client.responses.create(
                model=self.model,
                instructions=SYSTEM_PROMPT,
                input=self._to_openai_input(messages),
                stream=True,
            )

            for event in events:
                if event.type == "response.output_text.delta":
                    token = event.delta
                    chunks.append(token)
                    callbacks.on_token(token)
                    yield AgentEvent(type="token", data=token)

        except Exception as exc:
            error_message = str(exc)
            yield AgentEvent(type="error", data=error_message)
            raise

        answer = "".join(chunks)
        callbacks.on_complete(answer)
        yield AgentEvent(type="complete", data=answer)


def get_agent_runner() -> AgentRunner:
    """FastAPI dependency that provides the configured agent runner."""
    return AgentRunner()
