"""
Test suite for the controller module.
Tests the main WhlCanController functionality.
"""

import time
from unittest.mock import Mock, patch

import pytest
from whl_can.core.controller import WhlCanController


class FakeCyberAPI:
    """Fake CyberAPI for testing."""

    def __init__(self, node_name, use_default_mappings=True):
        self.node_name = node_name
        self.use_default_mappings = use_default_mappings
        self.published = []
        self.created = {}
        self._initialized = False

    def initialize(self):
        self._initialized = True
        return True

    def create_publisher(self, topic, message_type):
        self.created[topic] = message_type
        return True

    def send_message(self, topic, message):
        if not self._initialized:
            return False
        self.published.append((topic, message))
        return True

    def shutdown(self):
        self._initialized = False


@pytest.fixture()
def controller(monkeypatch):
    """Create a controller with mocked CyberAPI."""
    c = WhlCanController()

    # Replace real cyber_api with fake
    fake_api = FakeCyberAPI("whl_can_controller")
    c.cyber_api = fake_api

    return c


def test_initialize_creates_publisher(controller):
    """Test that initialization creates the control publisher."""
    ok = controller.initialize()
    assert ok is True
    assert "/apollo/control" in controller.cyber_api.created


def test_calculate_turn_signal_logic(controller):
    """Test turn signal calculation logic."""
    # threshold <= 0 -> 0
    assert controller._calculate_turn_signal(10.0, 0.0) == 0
    assert controller._calculate_turn_signal(-10.0, -1.0) == 0

    # left turn signal (positive steering > threshold)
    assert controller._calculate_turn_signal(5.1, 5.0) == 1

    # right turn signal (negative steering < -threshold)
    assert controller._calculate_turn_signal(-6.0, 5.0) == 2

    # no turn signal (within threshold)
    assert controller._calculate_turn_signal(3.0, 5.0) == 0


def test_publish_control_command_uses_manual_turn_signal(controller):
    """Test that manual turn signal overrides automatic calculation."""
    controller.initialize()

    state = {
        "speed": 1.0,
        "steering": 0.0,
        "gear": 1,
        "brake": 0.0,
        "epb": 0,
        "turn_signal_threshold": 10.0,
        "high_beam": False,
        "low_beam": False,
        "horn": False,
        "emergency_light": False,
        "manual_turn_signal": 2,  # Manual right turn signal
    }

    controller._publish_control_command(state)

    # Verify message was published
    assert len(controller.cyber_api.published) == 1
    topic, msg = controller.cyber_api.published[0]
    assert topic == "/apollo/control"
    assert msg.signal.turn_signal == 2


def test_publish_control_command_auto_turn_signal(controller):
    """Test automatic turn signal calculation."""
    controller.initialize()

    state = {
        "speed": 1.0,
        "steering": 20.0,  # Exceeds threshold, should trigger left turn
        "gear": 1,
        "brake": 0.0,
        "epb": 0,
        "turn_signal_threshold": 10.0,
        "high_beam": False,
        "low_beam": False,
        "horn": False,
        "emergency_light": False,
        "manual_turn_signal": 0,  # No manual override
    }

    controller._publish_control_command(state)

    # Verify automatic left turn signal
    assert len(controller.cyber_api.published) == 1
    _, msg = controller.cyber_api.published[0]
    assert msg.signal.turn_signal == 1


def test_manual_overrides_auto_even_when_steering_exceeds_threshold(controller):
    """Test that manual turn signal always takes priority."""
    controller.initialize()

    state = {
        "speed": 1.0,
        "steering": 30.0,  # Would trigger left if auto
        "gear": 1,
        "brake": 0.0,
        "epb": 0,
        "turn_signal_threshold": 10.0,
        "high_beam": False,
        "low_beam": False,
        "horn": False,
        "emergency_light": False,
        "manual_turn_signal": 2,  # Manual right should win
    }

    controller._publish_control_command(state)
    _, msg = controller.cyber_api.published[-1]
    assert msg.signal.turn_signal == 2


def test_controller_control_loop_functionality(controller):
    """Test the control loop thread functionality."""
    controller.initialize()

    # Mock UI to return control state
    mock_ui = Mock()
    mock_ui.get_control_state.return_value = {
        "speed": 2.0,
        "steering": 0.5,
        "brake": 0.0,
        "gear": 1,
        "epb": 0,
        "turn_signal_threshold": 5.0,
        "high_beam": False,
        "low_beam": True,
        "horn": False,
        "emergency_light": False,
        "manual_turn_signal": 0,
    }
    controller.ui = mock_ui

    # Start control loop
    controller._start_control_loop()
    assert controller.control_loop_running is True
    assert controller.control_loop_thread is not None

    # Let it run briefly
    time.sleep(0.15)

    # Stop control loop
    controller._stop_control_loop()
    assert controller.control_loop_running is False

    # Verify UI was queried
    assert mock_ui.get_control_state.called

    # Verify some messages were published
    assert len(controller.cyber_api.published) > 0


def test_controller_initialization_failure():
    """Test controller initialization failure handling."""
    with patch("whl_can.config.apollo_config.import_control_cmd", return_value=None):
        controller = WhlCanController()
        assert controller.initialize() is False


def test_controller_graceful_shutdown(controller):
    """Test controller graceful shutdown."""
    controller.initialize()

    # Start control loop
    controller._start_control_loop()
    assert controller.control_loop_running is True

    # Stop controller
    controller.stop()

    # Verify everything is shut down
    assert controller.control_loop_running is False
    assert controller.cyber_api._initialized is False


def test_control_command_building(controller):
    """Test that control commands are built correctly."""
    controller.initialize()

    state = {
        "speed": 3.5,
        "steering": -15.2,
        "gear": 2,
        "brake": 10.5,
        "epb": 1,
        "turn_signal_threshold": 8.0,
        "high_beam": True,
        "low_beam": False,
        "horn": True,
        "emergency_light": False,
        "manual_turn_signal": 1,
    }

    controller._publish_control_command(state)

    # Verify message content
    assert len(controller.cyber_api.published) == 1
    _, msg = controller.cyber_api.published[0]

    assert msg.speed == 3.5
    assert msg.steering_target == -15.2
    assert msg.gear_location == 2
    assert msg.brake == 10.5
    assert msg.parking_brake is True
    assert msg.signal.high_beam is True
    assert msg.signal.low_beam is False
    assert msg.signal.horn is True
    assert msg.signal.emergency_light is False
    assert msg.signal.turn_signal == 1


def test_publish_without_initialize_fails(monkeypatch):
    """Test that publishing without initialization fails gracefully."""
    c = WhlCanController()
    fake_api = FakeCyberAPI("test_node")
    c.cyber_api = fake_api

    state = {
        "speed": 0.5,
        "steering": 0.0,
        "gear": 1,
        "brake": 0.0,
        "epb": 0,
        "turn_signal_threshold": 5.0,
        "high_beam": False,
        "low_beam": False,
        "horn": False,
        "emergency_light": False,
        "manual_turn_signal": 0,
    }

    # Try to publish without initialization
    c._publish_control_command(state)

    # Should not have published anything
    assert len(fake_api.published) == 0
