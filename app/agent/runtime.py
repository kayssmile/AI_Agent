"""Generic runtime for configured agents."""

from collections.abc import Iterator

from openai import OpenAI

from app.agent.callbacks import AgentCallbacks
from app.agent.definition import AgentDefinition
from app.agent.events import AgentEvent
from app.agent.messages import ChatMessage
from app.agent.registry import AgentRegistry
from app.agent.tools import ToolRegistry


class AgentRuntime:
    """Execute agents loaded from the agent registry."""

    def __init__(
        self,
        agent_registry: AgentRegistry,
        tool_registry: ToolRegistry,
        client: OpenAI | None = None,
    ) -> None:
        self.agent_registry = agent_registry
        self.tool_registry = tool_registry
        self.client = client or OpenAI()

    def run(
        self,
        agent_key: str,
        messages: list[ChatMessage],
        session_id: str | None = None,
        callbacks: AgentCallbacks | None = None,
    ) -> str:
        """Return a complete response from the selected agent."""
        callbacks = callbacks or AgentCallbacks()
        definition = self._get_definition(agent_key)

        self._validate_runtime_support(definition)

        response = self.client.responses.create(
            model=definition.model,
            instructions=definition.instructions,
            input=self._to_openai_input(messages),
        )

        answer = response.output_text
        callbacks.on_complete(answer)

        return answer

    def stream(
        self,
        agent_key: str,
        messages: list[ChatMessage],
        session_id: str | None = None,
        callbacks: AgentCallbacks | None = None,
    ) -> Iterator[AgentEvent]:
        """Stream response events from the selected agent."""
        callbacks = callbacks or AgentCallbacks()
        definition = self._get_definition(agent_key)

        self._validate_runtime_support(definition)

        chunks: list[str] = []

        yield AgentEvent(
            type="status",
            data=f"{definition.name} is thinking",
        )

        try:
            events = self.client.responses.create(
                model=definition.model,
                instructions=definition.instructions,
                input=self._to_openai_input(messages),
                stream=True,
            )

            for event in events:
                if event.type != "response.output_text.delta":
                    continue

                token = event.delta
                chunks.append(token)

                callbacks.on_token(token)

                yield AgentEvent(
                    type="token",
                    data=token,
                )

        except Exception as error:
            yield AgentEvent(
                type="error",
                data=str(error),
            )
            raise

        answer = "".join(chunks)

        callbacks.on_complete(answer)

        yield AgentEvent(
            type="complete",
            data=answer,
        )

    def _get_definition(
        self,
        agent_key: str,
    ) -> AgentDefinition:
        """Load one agent definition from the registry."""
        return self.agent_registry.get(agent_key)

    def _validate_runtime_support(
        self,
        definition: AgentDefinition,
    ) -> None:
        """
        Reject capabilities not yet supported by this runtime version.

        This prevents configured tools or structured outputs from being
        silently ignored.
        """
        if definition.tool_names:
            raise NotImplementedError(
                "Agent tools are not supported by this runtime yet"
            )

        if definition.output_schema is not None:
            raise NotImplementedError(
                "Structured output is not supported by this runtime yet"
            )

    @staticmethod
    def _to_openai_input(
        messages: list[ChatMessage],
    ) -> list[dict[str, str]]:
        """Convert validated messages into OpenAI input messages."""
        return [
            message.model_dump()
            for message in messages
        ]
