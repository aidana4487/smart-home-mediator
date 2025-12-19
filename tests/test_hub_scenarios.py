from __future__ import annotations

from smarthome.hub import SmartHomeHub
from smarthome.modules import LightingModule, HeatingModule, MultimediaModule, MotionSensor, TemperatureSensor, SecurityModule
from smarthome.events import IntrusionDetected, UserCommand


def setup_hub():
    hub = SmartHomeHub()
    lighting = LightingModule()
    heating = HeatingModule(initial_target=22.0)
    multimedia = MultimediaModule()
    security = SecurityModule()
    motion = MotionSensor(sensor_id="MS-01", location="Hall")
    temp = TemperatureSensor(sensor_id="TS-01")
    for m in [lighting, heating, multimedia, security, motion, temp]:
        hub.register(m)
    return hub, lighting, heating, multimedia, security, motion, temp


def test_motion_turns_on_light():
    hub, lighting, *_ = setup_hub()
    assert lighting.is_on is False
    # trigger motion
    from smarthome.events import MotionDetected
    hub.notify("motion_sensor", MotionDetected(sensor_id="MS-01", location="Hall"))
    assert lighting.is_on is True
    assert lighting.mode == "normal"


def test_intrusion_triggers_emergency_actions():
    hub, lighting, heating, multimedia, security, *_ = setup_hub()
    multimedia.playing = True
    # intrusion event
    security.emit(IntrusionDetected(sensor_id="SEC-01", location="Front door"))
    assert lighting.is_on is True
    assert lighting.mode == "emergency"
    assert multimedia.playing is False
    assert heating.target_celsius <= 22.0


def test_temp_rules_day_night():
    hub, lighting, heating, multimedia, security, motion, temp = setup_hub()
    # night too cold -> set 20
    temp.update(18.0, "23:00")
    assert heating.target_celsius == 20.0
    # day too cold -> set 22
    temp.update(20.0, "08:00")
    assert heating.target_celsius == 22.0


def test_user_command_routes_to_multimedia():
    hub, lighting, heating, multimedia, security, motion, temp = setup_hub()
    multimedia.emit(UserCommand(source="mobile_app", target_module="multimedia", action="play", params={"track": "X"}))
    assert multimedia.playing is True
    assert multimedia.track == "X"
    multimedia.emit(UserCommand(source="mobile_app", target_module="multimedia", action="volume", params={"level": 10}))
    assert multimedia.volume == 10
    multimedia.emit(UserCommand(source="mobile_app", target_module="multimedia", action="stop"))
    assert multimedia.playing is False
