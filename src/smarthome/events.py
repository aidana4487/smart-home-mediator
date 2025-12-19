from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from typing import Any, Dict, Optional


class Event:
    """Base class for all events flowing into the hub."""


@dataclass(frozen=True)
class MotionDetected(Event):
    sensor_id: str
    location: str


@dataclass(frozen=True)
class TemperatureUpdated(Event):
    sensor_id: str
    celsius: float
    timestamp_hhmm: str  # 'HH:MM' for simplicity


@dataclass(frozen=True)
class IntrusionDetected(Event):
    sensor_id: str
    location: str
    severity: str = "high"


@dataclass(frozen=True)
class UserCommand(Event):
    source: str  # e.g. 'mobile_app'
    target_module: str  # e.g. 'multimedia'
    action: str  # e.g. 'play', 'stop', 'volume'
    params: Optional[Dict[str, Any]] = None


def parse_hhmm(hhmm: str) -> time:
    """Parse 'HH:MM' into datetime.time."""
    parts = hhmm.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time format: {hhmm!r}")
    h, m = int(parts[0]), int(parts[1])
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"Invalid time: {hhmm!r}")
    return time(hour=h, minute=m)
