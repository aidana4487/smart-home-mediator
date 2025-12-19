from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .commands import (
    Command,
    LightOn,
    LightOff,
    SetHeating,
    ReduceHeating,
    MultimediaStop,
    MultimediaPlay,
    MultimediaVolume,
    NoOp,
)
from .module import SmartHomeModule


class LightingModule(SmartHomeModule):
    def __init__(self, name: str = "lighting") -> None:
        super().__init__(name)
        self.is_on: bool = False
        self.mode: str = "normal"

    def handle(self, command: Command) -> None:
        if isinstance(command, LightOn):
            self.is_on = True
            self.mode = command.mode
            print(f"[Lighting] ON (mode={self.mode})")
        elif isinstance(command, LightOff):
            self.is_on = False
            self.mode = "normal"
            print("[Lighting] OFF")
        elif isinstance(command, NoOp):
            print(f"[Lighting] NoOp: {command.reason}")
        else:
            print(f"[Lighting] Unsupported command: {command!r}")


class HeatingModule(SmartHomeModule):
    def __init__(self, name: str = "heating", initial_target: float = 22.0) -> None:
        super().__init__(name)
        self.target_celsius: float = initial_target

    def handle(self, command: Command) -> None:
        if isinstance(command, SetHeating):
            self.target_celsius = command.target_celsius
            print(f"[Heating] target={self.target_celsius:.1f}C")
        elif isinstance(command, ReduceHeating):
            self.target_celsius = max(10.0, self.target_celsius - command.delta_celsius)
            print(f"[Heating] reduced -> target={self.target_celsius:.1f}C")
        elif isinstance(command, NoOp):
            print(f"[Heating] NoOp: {command.reason}")
        else:
            print(f"[Heating] Unsupported command: {command!r}")


class SecurityModule(SmartHomeModule):
    def __init__(self, name: str = "security") -> None:
        super().__init__(name)
        self.alarm: bool = False

    def handle(self, command: Command) -> None:
        # security mostly emits events, but can also receive commands if you want to extend
        if isinstance(command, NoOp):
            print(f"[Security] NoOp: {command.reason}")
        else:
            print(f"[Security] Command received: {command!r}")


class MultimediaModule(SmartHomeModule):
    def __init__(self, name: str = "multimedia") -> None:
        super().__init__(name)
        self.playing: bool = False
        self.track: str = ""
        self.volume: int = 50

    def handle(self, command: Command) -> None:
        if isinstance(command, MultimediaStop):
            self.playing = False
            print(f"[Multimedia] STOP (reason={command.reason})")
        elif isinstance(command, MultimediaPlay):
            self.playing = True
            self.track = command.track
            print(f"[Multimedia] PLAY '{self.track}'")
        elif isinstance(command, MultimediaVolume):
            self.volume = max(0, min(100, command.level))
            print(f"[Multimedia] VOLUME {self.volume}")
        elif isinstance(command, NoOp):
            print(f"[Multimedia] NoOp: {command.reason}")
        else:
            print(f"[Multimedia] Unsupported command: {command!r}")


class MotionSensor(SmartHomeModule):
    """Sensor module that emits MotionDetected events."""

    def __init__(self, sensor_id: str, location: str, name: str = "motion_sensor") -> None:
        super().__init__(name)
        self.sensor_id = sensor_id
        self.location = location

    def handle(self, command: Command) -> None:
        # Sensors typically don't handle commands in this simplified model
        if isinstance(command, NoOp):
            print(f"[MotionSensor] NoOp: {command.reason}")

    def detect_motion(self) -> None:
        from .events import MotionDetected
        print(f"[MotionSensor] motion at {self.location}")
        self.emit(MotionDetected(sensor_id=self.sensor_id, location=self.location))


class TemperatureSensor(SmartHomeModule):
    """Sensor module that emits TemperatureUpdated events."""

    def __init__(self, sensor_id: str, name: str = "temp_sensor") -> None:
        super().__init__(name)
        self.sensor_id = sensor_id

    def handle(self, command: Command) -> None:
        if isinstance(command, NoOp):
            print(f"[TempSensor] NoOp: {command.reason}")

    def update(self, celsius: float, timestamp_hhmm: str) -> None:
        from .events import TemperatureUpdated
        print(f"[TempSensor] temp={celsius:.1f}C at {timestamp_hhmm}")
        self.emit(TemperatureUpdated(sensor_id=self.sensor_id, celsius=celsius, timestamp_hhmm=timestamp_hhmm))
