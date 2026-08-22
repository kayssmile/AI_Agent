"""Definition of a configurable agent."""

from dataclasses import dataclass, field

from pydantic import BaseModel


@dataclass(frozen=True, slots=True)
class AgentDefinition:
    """
    Describe the configuration and capabilities of one agent.

    The definition contains no runtime state and executes neither model
    calls nor tools.
    """

    key: str
    name: str
    model: str
    instructions: str
    description: str | None = None
    tool_names: tuple[str, ...] = field(default_factory=tuple)
    output_schema: type[BaseModel] | None = None
    max_tool_rounds: int = 8

    def __post_init__(self) -> None:
        """Validate the static agent configuration."""
        if not self.key.strip():
            raise ValueError("Agent key cannot be empty")

        if not self.name.strip():
            raise ValueError("Agent name cannot be empty")

        if not self.model.strip():
            raise ValueError("Agent model cannot be empty")

        if not self.instructions.strip():
            raise ValueError("Agent instructions cannot be empty")

        if self.max_tool_rounds < 1:
            raise ValueError(
                "Agent max_tool_rounds must be at least 1"
            )

        if len(set(self.tool_names)) != len(self.tool_names):
            raise ValueError(
                "Agent tool_names cannot contain duplicates"
            )