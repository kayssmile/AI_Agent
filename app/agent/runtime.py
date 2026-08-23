"""Generic runtime for configured agents."""
import json
from collections.abc import Iterator
from pydantic import BaseModel
from typing import Any

from openai import OpenAI

from app.agent.callbacks import AgentCallbacks
from app.agent.definition import AgentDefinition
from app.agent.events import AgentEvent
from app.agent.messages import ChatMessage
from app.agent.registry import AgentRegistry
from app.agent.tools import AgentTool, ToolContext, ToolRegistry




class AgentRuntime:
    """Execute agents loaded from the agent registry."""

    def __init__(self, agent_registry: AgentRegistry, tool_registry: ToolRegistry, client: OpenAI | None = None) -> None:
        self.agent_registry = agent_registry
        self.tool_registry = tool_registry
        self.client = client or OpenAI()

    def run(
    self,
    agent_key: str,
    messages: list[ChatMessage],
    session_id: str | None = None,
    callbacks: AgentCallbacks | None = None,
    ) -> str | BaseModel:
        """Return a complete response from the selected agent."""
        callbacks = callbacks or AgentCallbacks()
        definition = self._get_definition(agent_key)

        self._validate_runtime_support(definition, streaming=False)

        if definition.output_schema is not None:
            response = self.client.responses.parse(
                model=definition.model,
                instructions=definition.instructions,
                input=self._to_openai_input(messages),
                text_format=definition.output_schema,
            )

            parsed_response = response.output_parsed

            if parsed_response is None:
                raise RuntimeError(
                    f"Agent did not return structured output: {response.output_text}"
                )

            if not isinstance(parsed_response, definition.output_schema):
                raise TypeError(
                    f"Expected {definition.output_schema.__name__}, "
                    f"received {type(parsed_response).__name__}"
                )

            callbacks.on_complete(parsed_response.model_dump_json())

            return parsed_response

        response = self.client.responses.create(
            model=definition.model,
            instructions=definition.instructions,
            input=self._to_openai_input(messages),
        )

        answer = response.output_text
        callbacks.on_complete(answer)

        return answer

    def stream(self, agent_key: str, messages: list[ChatMessage], session_id: str | None = None, callbacks: AgentCallbacks | None = None) -> Iterator[AgentEvent]:
        """Stream responses and execute tools requested by the agent."""
        callbacks = callbacks or AgentCallbacks()
        definition = self._get_definition(agent_key)

        self._validate_runtime_support(definition, streaming=True)

        tools = self.tool_registry.resolve(definition.tool_names)
        available_tools = {tool.name: tool for tool in tools}
        openai_tools = self._to_openai_tools(tools)
        input_items: list[Any] = list(self._to_openai_input(messages))
        chunks: list[str] = []

        yield AgentEvent(type="status", data=f"{definition.name} is thinking")

        try:
            for tool_round in range(definition.max_tool_rounds + 1):
                request: dict[str, Any] = {
                    "model": definition.model,
                    "instructions": definition.instructions,
                    "input": input_items,
                    "stream": True,
                }

                if openai_tools:
                    request["tools"] = openai_tools
                    request["parallel_tool_calls"] = False

                completed_response = None
                events = self.client.responses.create(**request)

                for event in events:
                    if event.type == "response.output_text.delta":
                        token = event.delta
                        chunks.append(token)
                        callbacks.on_token(token)
                        yield AgentEvent(type="token", data=token)

                    elif event.type == "response.completed":
                        completed_response = event.response

                if completed_response is None:
                    raise RuntimeError("The model stream ended without a completed response")

                if completed_response.usage is not None:
                    callbacks.on_token_usage(completed_response.usage.model_dump())

                tool_calls = [item for item in completed_response.output if item.type == "function_call"]

                if not tool_calls:
                    answer = "".join(chunks)
                    callbacks.on_complete(answer)
                    yield AgentEvent(type="complete", data=answer)
                    return

                if tool_round >= definition.max_tool_rounds:
                    raise RuntimeError(f"Agent exceeded the maximum of {definition.max_tool_rounds} tool rounds")

                input_items.extend(completed_response.output)

                for tool_call in tool_calls:
                    tool = available_tools.get(tool_call.name)

                    if tool is None:
                        raise RuntimeError(f"Agent requested an unavailable tool: {tool_call.name}")

                    arguments = json.loads(tool_call.arguments)

                    if tool.requires_approval and not callbacks.on_tool_approval(tool.name, arguments):
                        raise PermissionError(f"Tool execution was not approved: {tool.name}")

                    callbacks.on_tool_call_start(tool.name, arguments)
                    yield AgentEvent(type="status", data=f"Running tool: {tool.name}")

                    context = ToolContext(
                        agent_key=definition.key,
                        session_id=session_id,
                        run_id=tool_call.call_id,
                        metadata=dict(callbacks.metadata),
                    )

                    result = tool.execute(arguments, context)

                    callbacks.on_tool_call_end(tool.name, result.content)
                    yield AgentEvent(type="status", data=f"Tool completed: {tool.name}")

                    input_items.append(
                        {
                            "type": "function_call_output",
                            "call_id": tool_call.call_id,
                            "output": result.content,
                        }
                    )

            raise RuntimeError("Agent stream finished unexpectedly")

        except Exception as error:
            yield AgentEvent(type="error", data=str(error))
            return




    def _get_definition(self, agent_key: str) -> AgentDefinition:
        """Load one agent definition from the registry."""
        return self.agent_registry.get(agent_key)



    def _validate_runtime_support(self, definition: AgentDefinition, *, streaming: bool) -> None:
        """Reject capabilities not supported by the selected execution mode."""
        if not streaming and definition.tool_names:
            raise NotImplementedError("Agent tools are currently only supported while streaming")

        if streaming and definition.output_schema is not None:
            raise NotImplementedError("Structured output is not supported while streaming")



    @staticmethod
    def _to_openai_tools(tools: tuple[AgentTool, ...]) -> list[dict[str, Any]]:
        """Convert registered tools into OpenAI function definitions."""
        return [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema.model_json_schema(),
                "strict": False,
            }
            for tool in tools
        ]




    @staticmethod
    def _to_openai_input(messages: list[ChatMessage]) -> list[dict[str, str]]:
        """Convert validated messages into OpenAI input messages."""
        return [message.model_dump() for message in messages]
