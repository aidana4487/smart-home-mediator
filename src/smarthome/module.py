from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Any

from .commands import Command


class SmartHomeModule(ABC):
    """Colleague interface. Modules do NOT communicate directly with each other."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._hub: Optional[Any] = None  # set by hub.register()

    def attach_hub(self, hub: Any) -> None:
        self._hub = hub

    @abstractmethod
    def handle(self, command: Command) -> None:
        """Receive command from mediator."""
        raise NotImplementedError

    def emit(self, event: Any) -> None:
        """Send event to mediator."""
        if self._hub is None:
            raise RuntimeError(f"Module {self.name} is not registered in a hub.")
        self._hub.notify(sender=self.name, event=event)
