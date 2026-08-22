"""Registry for available agent definitions."""

from collections.abc import Iterable

from app.agent.definition import AgentDefinition


class AgentRegistryError(Exception):
    """Base exception for agent registry errors."""


class AgentAlreadyRegisteredError(AgentRegistryError):
    """Raised when an agent key is registered more than once."""


class AgentNotFoundError(AgentRegistryError):
    """Raised when an agent definition is not registered."""


class AgentRegistry:
    """Register and resolve agent definitions by their unique keys."""

    def __init__(
        self,
        definitions: Iterable[AgentDefinition] | None = None,
    ) -> None:
        self._definitions: dict[str, AgentDefinition] = {}

        for definition in definitions or ():
            self.register(definition)

    def register(
        self,
        definition: AgentDefinition,
    ) -> None:
        """Register one agent definition."""
        if definition.key in self._definitions:
            raise AgentAlreadyRegisteredError(
                f"Agent is already registered: {definition.key}"
            )

        self._definitions[definition.key] = definition

    def get(self, key: str) -> AgentDefinition:
        """Return one registered agent definition."""
        try:
            return self._definitions[key]
        except KeyError as error:
            raise AgentNotFoundError(
                f"Agent is not registered: {key}"
            ) from error

    def contains(self, key: str) -> bool:
        """Return whether an agent definition is registered."""
        return key in self._definitions

    def keys(self) -> tuple[str, ...]:
        """Return all registered agent keys in sorted order."""
        return tuple(sorted(self._definitions))