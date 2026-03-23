from typing import List

import pytest
from whl_can.core.ui import RichUI


def test_initial_state():
    ui = RichUI()
    state = ui.get_control_state()
    assert state["speed"] == 0.0
    assert state["steering"] == 0.0
    assert state["brake"] == 0.0
    assert state["gear"] == ui.gear_list[ui.gear_index]
    assert state["epb"] == 0
    assert state["manual_turn_signal"] == 0


def test_control_increments_and_limits():
    ui = RichUI()

    # speed up until max
    for _ in range(100):
        ui.move_forward()
    assert ui.get_control_state()["speed"] == pytest.approx(ui.speed_max)

    # speed down until min
    for _ in range(200):
        ui.move_backward()
    assert ui.get_control_state()["speed"] == pytest.approx(ui.speed_min)

    # steering left/right within limits
    for _ in range(1000):
        ui.turn_left()
    assert ui.get_control_state()["steering"] == pytest.approx(ui.steering_max)

    for _ in range(2000):
        ui.turn_right()
    assert ui.get_control_state()["steering"] == pytest.approx(ui.steering_min)

    # brake within limits
    for _ in range(1000):
        ui.brake_inc()
    assert ui.get_control_state()["brake"] == pytest.approx(ui.brake_max)

    for _ in range(2000):
        ui.brake_dec()
    assert ui.get_control_state()["brake"] == pytest.approx(ui.brake_min)


def test_gear_loop_cycles():
    ui = RichUI()
    start_index = ui.gear_index
    # loop through all gears once
    for _ in range(len(ui.gear_list)):
        ui.loop_gear()
    assert ui.gear_index == start_index
    assert ui.gear == ui.gear_list[ui.gear_index]


def test_toggle_flags_and_turn_signals():
    ui = RichUI()

    ui.toggle_epb()
    assert ui.get_control_state()["epb"] == 1
    ui.toggle_epb()
    assert ui.get_control_state()["epb"] == 0

    ui.toggle_high_beam()
    assert ui.get_control_state()["high_beam"] is True
    ui.toggle_high_beam()
    assert ui.get_control_state()["high_beam"] is False

    ui.toggle_low_beam()
    assert ui.get_control_state()["low_beam"] is True
    ui.toggle_low_beam()
    assert ui.get_control_state()["low_beam"] is False

    ui.toggle_horn()
    assert ui.get_control_state()["horn"] is True
    ui.toggle_horn()
    assert ui.get_control_state()["horn"] is False

    ui.toggle_emergency_light()
    assert ui.get_control_state()["emergency_light"] is True
    ui.toggle_emergency_light()
    assert ui.get_control_state()["emergency_light"] is False

    # turn signals left/right/hazard with toggle behavior
    ui.turn_signal_left()
    assert ui.get_control_state()["manual_turn_signal"] == 1
    ui.turn_signal_left()
    assert ui.get_control_state()["manual_turn_signal"] == 0

    ui.turn_signal_right()
    assert ui.get_control_state()["manual_turn_signal"] == 2
    ui.turn_signal_right()
    assert ui.get_control_state()["manual_turn_signal"] == 0

    ui.toggle_hazard_warning()
    assert ui.get_control_state()["manual_turn_signal"] == 3
    ui.toggle_hazard_warning()
    assert ui.get_control_state()["manual_turn_signal"] == 0


def test_turn_signal_threshold_bounds():
    ui = RichUI()
    for _ in range(1000):
        ui.turn_signal_threshold_inc()
    assert ui.get_control_state()["turn_signal_threshold"] == pytest.approx(
        ui.steering_max
    )

    for _ in range(2000):
        ui.turn_signal_threshold_dec()
    assert ui.get_control_state()["turn_signal_threshold"] == pytest.approx(0.0)


def test_emergency_stop_sets_speed_zero_and_brake_max():
    ui = RichUI()
    ui.move_forward()
    ui.brake_dec()  # ensure not at max
    ui.emergency_stop()
    state = ui.get_control_state()
    assert state["speed"] == 0
    assert state["brake"] == ui.brake_max


def test_callback_is_invoked_on_notify():
    received: List[dict] = []

    def cb(state):
        received.append(state)

    ui = RichUI(control_callback=cb)
    ui.move_forward()
    ui._notify_control_change()
    assert len(received) == 1
    assert "speed" in received[0]
