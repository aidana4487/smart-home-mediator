from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Iterable

from .events import Event
from .module import SmartHomeModule
from .rules import Rule, RuleResult, default_rules
from .commands import NoOp


class SmartHomeHub:
    """Mediator: central component coordinating interactions between modules."""

    def __init__(self, rules: Optional[List[Rule]] = None) -> None:
        self._modules: Dict[str, SmartHomeModule] = {}
        self._rules: List[Rule] = rules or default_rules()

    def register(self, module: SmartHomeModule) -> None:
        """Register a module in the hub. Required by the spec (registration interface)."""
        if module.name in self._modules:
            raise ValueError(f"Module name already registered: {module.name!r}")
        self._modules[module.name] = module
        module.attach_hub(self)

    def notify(self, sender: str, event: Event) -> None:
        """Receive event from a module and route to recipients."""
        outputs: List[RuleResult] = []
        for rule in self._rules:
            if rule.matches(event):
                outputs.extend(rule.execute(event))

        if not outputs:
            # No rule -> optionally no-op
            print(f"[Hub] No rules for event {type(event).__name__} from {sender}")
            return

        for out in outputs:
            target = self._modules.get(out.target_module)
            if target is None:
                print(f"[Hub] Target module not found: {out.target_module!r} (event from {sender})")
                continue
            target.handle(out.command)

    def list_modules(self) -> List[str]:
        return sorted(self._modules.keys())

    def add_rule(self, rule: Rule) -> None:
        """Add new routing rule without changing existing modules."""
        self._rules.append(rule)
