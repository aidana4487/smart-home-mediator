from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


class Command:
    """Base class for commands routed from the hub to modules."""


@dataclass(frozen=True)
class LightOn(Command):
    mode: str = "normal"  # 'normal' or 'emergency'


@dataclass(frozen=True)
class LightOff(Command):
    pass


@dataclass(frozen=True)
class SetHeating(Command):
    target_celsius: float


@dataclass(frozen=True)
class ReduceHeating(Command):
    delta_celsius: float = 3.0


@dataclass(frozen=True)
class MultimediaStop(Command):
    reason: str = "security"


@dataclass(frozen=True)
class MultimediaPlay(Command):
    track: str = "default"


@dataclass(frozen=True)
class MultimediaVolume(Command):
    level: int  # 0..100


@dataclass(frozen=True)
class NoOp(Command):
    reason: str = "no_action"
