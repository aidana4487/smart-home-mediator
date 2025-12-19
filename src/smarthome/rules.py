from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple, Type, Union

from .commands import (
    Command,
    LightOn,
    SetHeating,
    ReduceHeating,
    MultimediaStop,
    MultimediaPlay,
    MultimediaVolume,
    NoOp,
)
from .events import (
    Event,
    MotionDetected,
    TemperatureUpdated,
    IntrusionDetected,
    UserCommand,
    parse_hhmm,
)


@dataclass(frozen=True)
class RuleResult:
    target_module: str
    command: Command


Predicate = Callable[[Event], bool]
Action = Callable[[Event], List[RuleResult]]


@dataclass
class Rule:
    """A rule maps an Event -> one or more (module, command) outputs."""
    event_type: Type[Event]
    predicate: Optional[Predicate]
    action: Action

    def matches(self, event: Event) -> bool:
        if not isinstance(event, self.event_type):
            return False
        if self.predicate is None:
            return True
        return bool(self.predicate(event))

    def execute(self, event: Event) -> List[RuleResult]:
        return self.action(event)


def default_rules() -> List[Rule]:
    rules: List[Rule] = []

    # Scenario 1: Motion -> Turn on light
    rules.append(
        Rule(
            event_type=MotionDetected,
            predicate=None,
            action=lambda e: [RuleResult("lighting", LightOn(mode="normal"))],
        )
    )

    # Scenario 2: Intrusion -> emergency light + stop multimedia + reduce heating
    rules.append(
        Rule(
            event_type=IntrusionDetected,
            predicate=None,
            action=lambda e: [
                RuleResult("lighting", LightOn(mode="emergency")),
                RuleResult("multimedia", MultimediaStop(reason="security_alert")),
                RuleResult("heating", ReduceHeating(delta_celsius=4.0)),
            ],
        )
    )

    # Scenario 3: User command -> route to target module (multimedia)
    def user_action(e: Event) -> List[RuleResult]:
        assert isinstance(e, UserCommand)
        if e.target_module != "multimedia":
            return [RuleResult(e.target_module, NoOp(reason=f"Unsupported target {e.target_module!r}"))]
        params = e.params or {}
        if e.action == "play":
            track = str(params.get("track", "default"))
            return [RuleResult("multimedia", MultimediaPlay(track=track))]
        if e.action == "stop":
            return [RuleResult("multimedia", MultimediaStop(reason="user"))]
        if e.action == "volume":
            level = int(params.get("level", 50))
            return [RuleResult("multimedia", MultimediaVolume(level=level))]
        return [RuleResult("multimedia", NoOp(reason=f"Unknown action {e.action!r}"))]

    rules.append(
        Rule(
            event_type=UserCommand,
            predicate=None,
            action=user_action,
        )
    )

    # Heating regulation based on temperature and time of day:
    # - Night (22:00-06:00): target 20C if temp below 19C, else keep.
    # - Day (06:00-22:00): target 22C if temp below 21C, else keep.
    def is_night(e: Event) -> bool:
        assert isinstance(e, TemperatureUpdated)
        t = parse_hhmm(e.timestamp_hhmm)
        return (t.hour >= 22) or (t.hour < 6)

    def heat_action(e: Event) -> List[RuleResult]:
        assert isinstance(e, TemperatureUpdated)
        t = parse_hhmm(e.timestamp_hhmm)
        night = (t.hour >= 22) or (t.hour < 6)
        if night:
            if e.celsius < 19.0:
                return [RuleResult("heating", SetHeating(target_celsius=20.0))]
            return [RuleResult("heating", NoOp(reason="night_temp_ok"))]
        # day
        if e.celsius < 21.0:
            return [RuleResult("heating", SetHeating(target_celsius=22.0))]
        return [RuleResult("heating", NoOp(reason="day_temp_ok"))]

    rules.append(
        Rule(
            event_type=TemperatureUpdated,
            predicate=None,
            action=heat_action,
        )
    )

    return rules
