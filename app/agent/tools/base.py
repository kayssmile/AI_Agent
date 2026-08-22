"""Base types for agent tools."""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel


@dataclass(slots=True)
class ToolContext:
    """
    Runtime context passed to a tool handler.

    Dependencies can contain services such as template loaders or email
    providers without making them global dependencies of the tool.
    """

    agent_key: str
    session_id: str | None = None
    run_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    dependencies: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ToolResult:
    """Structured result returned by a tool handler."""

    content: str
    data: dict[str, Any] | None = None


ToolHandler = Callable[
    [BaseModel, ToolContext],
    ToolResult,
]


@dataclass(frozen=True, slots=True)
class AgentTool:
    """Define one tool that can be made available to an agent."""

    name: str
    description: str
    input_schema: type[BaseModel]
    handler: ToolHandler
    requires_approval: bool = False
    is_mutating: bool = False

    def __post_init__(self) -> None:
        """Validate the static tool configuration."""
        if not self.name.strip():
            raise ValueError("Tool name cannot be empty")

        if not self.description.strip():
            raise ValueError("Tool description cannot be empty")

        if not issubclass(self.input_schema, BaseModel):
            raise TypeError(
                "Tool input_schema must inherit from BaseModel"
            )

        if self.is_mutating and not self.requires_approval:
            raise ValueError(
                "Mutating tools must require approval"
            )

    def validate_arguments(
        self,
        arguments: dict[str, Any],
    ) -> BaseModel:
        """Validate raw model arguments against the tool schema."""
        return self.input_schema.model_validate(arguments)

    def execute(
        self,
        arguments: dict[str, Any],
        context: ToolContext,
    ) -> ToolResult:
        """Validate arguments and execute the tool handler."""
        validated_arguments = self.validate_arguments(arguments)

        return self.handler(
            validated_arguments,
            context,
        )