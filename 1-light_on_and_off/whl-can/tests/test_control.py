import pytest
from whl_can.proto_handlers import ControlCommandBuilder, ControlCommandProcessor


def test_control_command_builder_sets_fields():
    b = ControlCommandBuilder()
    b.reset()
    b.set_throttle(0.7)
    b.set_speed(3.2)
    b.set_steering_target(12.5)
    b.set_gear_location(1)
    b.set_brake(5.0)
    b.set_parking_brake(True)
    b.set_driving_mode(2)
    b.set_action(3)
    b.set_turn_signal(1)
    b.set_high_beam(True)
    b.set_low_beam(False)
    b.set_horn(True)
    b.set_emergency_light(True)

    msg = b.build()
    assert msg.throttle == pytest.approx(0.7)
    assert msg.speed == pytest.approx(3.2)
    assert msg.steering_target == pytest.approx(12.5)
    assert msg.gear_location == 1
    assert msg.brake == pytest.approx(5.0)
    assert msg.parking_brake is True
    assert msg.pad_msg.driving_mode == 2
    assert msg.pad_msg.action == 3
    assert msg.signal.turn_signal == 1
    assert msg.signal.high_beam is True
    assert msg.signal.low_beam is False
    assert msg.signal.horn is True
    assert msg.signal.emergency_light is True


class FakeCyberAPI:
    def __init__(self):
        self.published = []

    def send_message(self, topic, message):
        self.published.append((topic, message))
        return True


def test_control_command_processor_processes_frontend_command():
    cm = FakeCyberAPI()
    p = ControlCommandProcessor(cm)
    ok = p.process_frontend_command(
        {
            "throttle": 0.5,
            "speed": 1.2,
            "steering": 10.0,
            "gear": 3,
            "brake": 2.0,
            "parking_brake": True,
            "driving_mode": 1,
            "action": 1,
            "turn_signal": 2,
            "high_beam": False,
            "low_beam": True,
            "horn": False,
            "emergency_light": False,
        }
    )
    assert ok is True
    assert len(cm.published) == 1
    topic, msg = cm.published[0]
    assert topic == "/apollo/control"
    assert msg.throttle == pytest.approx(0.5)
    assert msg.signal.low_beam is True


def test_control_command_processor_handles_invalid_input_gracefully():
    cm = FakeCyberAPI()
    p = ControlCommandProcessor(cm)
    # When speed is a non-float string, it should catch the exception, return False, and publish nothing
    ok = p.process_frontend_command(
        {
            "throttle": 0.1,
            "speed": "not-a-number",
        }
    )
    assert ok is False
    assert len(cm.published) == 0


def test_builder_reset_sets_default_header_fields():
    b = ControlCommandBuilder()
    # After modifying header, reset should restore default module name and sequence number (timestamp is unpredictable; only check type)
    b.set_header(module_name="x", sequence_num=123)
    b.reset()
    msg = b.build()
    assert msg.header.module_name == "whl_can"
    assert msg.header.sequence_num == 0
    assert isinstance(msg.header.timestamp_sec, float)


def test_control_command_processor_bool_casting():
    cm = FakeCyberAPI()
    p = ControlCommandProcessor(cm)
    ok = p.process_frontend_command(
        {
            "parking_brake": 1,
            "high_beam": 0,
            "low_beam": 1,
            "horn": 0,
            "emergency_light": 1,
        }
    )
    assert ok is True
    assert len(cm.published) == 1
    _, msg = cm.published[0]
    assert msg.parking_brake is True
    assert msg.signal.high_beam is False
    assert msg.signal.low_beam is True
    assert msg.signal.horn is False
    assert msg.signal.emergency_light is True
