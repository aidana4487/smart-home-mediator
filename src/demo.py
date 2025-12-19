from __future__ import annotations

from smarthome.hub import SmartHomeHub
from smarthome.modules import (
    LightingModule,
    HeatingModule,
    SecurityModule,
    MultimediaModule,
    MotionSensor,
    TemperatureSensor,
)
from smarthome.events import IntrusionDetected, UserCommand


def main() -> None:
    hub = SmartHomeHub()

    # Core modules
    lighting = LightingModule()
    heating = HeatingModule(initial_target=22.0)
    security = SecurityModule()
    multimedia = MultimediaModule()

    # Sensors
    motion = MotionSensor(sensor_id="MS-01", location="Hall")
    temp = TemperatureSensor(sensor_id="TS-01")

    # Register everything in the hub (no direct module-to-module links)
    for m in [lighting, heating, security, multimedia, motion, temp]:
        hub.register(m)

    print("Registered modules:", hub.list_modules())
    print()

    # Scenario 1: motion -> light on
    motion.detect_motion()
    print()

    # Scenario 2: temp regulation by time of day
    temp.update(celsius=18.5, timestamp_hhmm="23:10")  # night, too cold -> set 20
    temp.update(celsius=20.0, timestamp_hhmm="23:30")  # night ok -> no-op
    temp.update(celsius=20.5, timestamp_hhmm="08:15")  # day, too cold -> set 22
    temp.update(celsius=22.0, timestamp_hhmm="09:00")  # day ok -> no-op
    print()

    # Scenario 3: user controls multimedia via app
    # user command is an event routed through hub to multimedia module
    multimedia.emit(UserCommand(source="mobile_app", target_module="multimedia", action="play", params={"track": "Lo-Fi"}))
    multimedia.emit(UserCommand(source="mobile_app", target_module="multimedia", action="volume", params={"level": 70}))
    multimedia.emit(UserCommand(source="mobile_app", target_module="multimedia", action="stop"))
    print()

    # Scenario 2: intrusion -> emergency actions
    security.emit(IntrusionDetected(sensor_id="SEC-01", location="Front door"))
    print()


if __name__ == "__main__":
    main()
