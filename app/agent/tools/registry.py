"""Registry for tools available to agents."""

from collections.abc import Iterable

from app.agent.tools.base import AgentTool


class ToolRegistryError(Exception):
    """Base exception for tool registry errors."""


class ToolAlreadyRegisteredError(ToolRegistryError):
    """Raised when a tool name is registered more than once."""


class ToolNotFoundError(ToolRegistryError):
    """Raised when a requested tool is not registered."""


class ToolRegistry:
    """Register and resolve tools by their unique names."""

    def __init__(
        self,
        tools: Iterable[AgentTool] | None = None,
    ) -> None:
        self._tools: dict[str, AgentTool] = {}

        for tool in tools or ():
            self.register(tool)

    def register(self, tool: AgentTool) -> None:
        """Register one tool."""
        if tool.name in self._tools:
            raise ToolAlreadyRegisteredError(
                f"Tool is already registered: {tool.name}"
            )

        self._tools[tool.name] = tool

    def get(self, name: str) -> AgentTool:
        """Return one registered tool."""
        try:
            return self._tools[name]
        except KeyError as error:
            raise ToolNotFoundError(
                f"Tool is not registered: {name}"
            ) from error

    def resolve(
        self,
        names: tuple[str, ...],
    ) -> tuple[AgentTool, ...]:
        """Resolve multiple tool names in their requested order."""
        return tuple(
            self.get(name)
            for name in names
        )

    def contains(self, name: str) -> bool:
        """Return whether a tool is registered."""
        return name in self._tools

    def names(self) -> tuple[str, ...]:
        """Return all registered tool names in sorted order."""
        return tuple(sorted(self._tools))