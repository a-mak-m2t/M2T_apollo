#!/usr/bin/env python3

import datetime
import logging
from typing import Any, Dict, Optional

from google.protobuf.json_format import MessageToDict, ParseDict

from ..config.apollo_config import import_control_cmd, import_vehicle_signal

control_cmd_pb2 = import_control_cmd()
vehicle_signal_pb2 = import_vehicle_signal()

logger = logging.getLogger(__name__)


class ControlCommandHandler:
    """Handler for control command messages using protobuf serialization."""

    def handle_message(self, message: control_cmd_pb2.ControlCommand) -> Dict[str, Any]:
        """Convert control command message to dictionary using protobuf MessageToDict."""
        try:
            # Use protobuf's built-in serialization to dictionary
            return MessageToDict(message, preserving_proto_field_name=True)
        except Exception as e:
            logger.error(f"Error handling control command message: {e}")
            return {}


class ControlCommandBuilder:
    """Builder class for creating control command messages using protobuf serialization."""

    def __init__(self):
        self.reset()

    def reset(self) -> None:
        """Reset the builder to create a new message."""
        self.control_cmd = control_cmd_pb2.ControlCommand()
        self._set_default_header()

    def _set_default_header(self) -> None:
        """Set default header values."""
        self.control_cmd.header.timestamp_sec = datetime.datetime.now().timestamp()
        self.control_cmd.header.module_name = "whl_can"
        self.control_cmd.header.sequence_num = 0

    def set_header(
        self, module_name: str = "whl_can", sequence_num: Optional[int] = None
    ) -> "ControlCommandBuilder":
        """Set header information."""
        self.control_cmd.header.timestamp_sec = datetime.datetime.now().timestamp()
        self.control_cmd.header.module_name = module_name
        if sequence_num is not None:
            self.control_cmd.header.sequence_num = sequence_num
        return self

    def set_throttle(self, throttle: float) -> "ControlCommandBuilder":
        """Set throttle value."""
        self.control_cmd.throttle = throttle
        return self

    def set_speed(self, speed: float) -> "ControlCommandBuilder":
        """Set speed value."""
        self.control_cmd.speed = speed
        return self

    def set_steering_target(self, steering: float) -> "ControlCommandBuilder":
        """Set steering target value."""
        self.control_cmd.steering_target = steering
        return self

    def set_gear_location(self, gear: int) -> "ControlCommandBuilder":
        """Set gear location."""
        self.control_cmd.gear_location = gear
        return self

    def set_brake(self, brake: float) -> "ControlCommandBuilder":
        """Set brake value."""
        self.control_cmd.brake = brake
        return self

    def set_parking_brake(self, parking_brake: bool) -> "ControlCommandBuilder":
        """Set parking brake state."""
        self.control_cmd.parking_brake = parking_brake
        return self

    def set_driving_mode(self, driving_mode: int) -> "ControlCommandBuilder":
        """Set driving mode."""
        self.control_cmd.pad_msg.driving_mode = driving_mode
        return self

    def set_action(self, action: int) -> "ControlCommandBuilder":
        """Set action."""
        self.control_cmd.pad_msg.action = action
        return self

    def set_turn_signal(self, turn_signal: int) -> "ControlCommandBuilder":
        """Set turn signal."""
        self.control_cmd.signal.turn_signal = turn_signal
        return self

    def set_high_beam(self, high_beam: bool) -> "ControlCommandBuilder":
        """Set high beam light."""
        self.control_cmd.signal.high_beam = high_beam
        return self

    def set_low_beam(self, low_beam: bool) -> "ControlCommandBuilder":
        """Set low beam light."""
        self.control_cmd.signal.low_beam = low_beam
        return self

    def set_horn(self, horn: bool) -> "ControlCommandBuilder":
        """Set horn."""
        self.control_cmd.signal.horn = horn
        return self

    def set_emergency_light(self, emergency_light: bool) -> "ControlCommandBuilder":
        """Set emergency light."""
        self.control_cmd.signal.emergency_light = emergency_light
        return self

    def build(self) -> control_cmd_pb2.ControlCommand:
        """Build and return the control command message."""
        return self.control_cmd

    def build_from_dict(self, data: Dict[str, Any]) -> control_cmd_pb2.ControlCommand:
        """Build control command from dictionary using protobuf ParseDict."""
        try:
            # Use protobuf's built-in deserialization from dictionary
            message = control_cmd_pb2.ControlCommand()
            ParseDict(data, message)
            return message
        except Exception as e:
            logger.error(f"Error building control command from dict: {e}")
            return self.control_cmd


class ControlCommandProcessor:
    """Processor for handling control commands from frontend using protobuf serialization."""

    def __init__(self, cyber_api):
        self.cyber_api = cyber_api
        self.control_topic = "/apollo/control"
        self.builder = ControlCommandBuilder()

    def process_frontend_command(self, command: Dict[str, Any]) -> bool:
        """Process control command from frontend using protobuf serialization."""
        try:
            # Option 1: Use builder pattern (existing approach)
            self.builder.reset()

            # Set basic control parameters
            if "throttle" in command:
                self.builder.set_throttle(float(command["throttle"]))
            if "speed" in command:
                self.builder.set_speed(float(command["speed"]))
            if "steering" in command:
                self.builder.set_steering_target(float(command["steering"]))
            if "gear" in command:
                self.builder.set_gear_location(int(command["gear"]))
            if "brake" in command:
                self.builder.set_brake(float(command["brake"]))
            if "parking_brake" in command:
                self.builder.set_parking_brake(bool(command["parking_brake"]))
            if "driving_mode" in command:
                self.builder.set_driving_mode(int(command["driving_mode"]))
            if "action" in command:
                self.builder.set_action(int(command["action"]))
            if "turn_signal" in command:
                self.builder.set_turn_signal(int(command["turn_signal"]))
            if "high_beam" in command:
                self.builder.set_high_beam(bool(command["high_beam"]))
            if "low_beam" in command:
                self.builder.set_low_beam(bool(command["low_beam"]))
            if "horn" in command:
                self.builder.set_horn(bool(command["horn"]))
            if "emergency_light" in command:
                self.builder.set_emergency_light(bool(command["emergency_light"]))

            # Build and publish message
            control_msg = self.builder.build()
            return self.cyber_api.send_message(self.control_topic, control_msg)

        except Exception as e:
            logger.error(f"Error processing frontend command: {e}")
            return False

    def process_frontend_command_from_dict(self, command: Dict[str, Any]) -> bool:
        """Process control command from frontend using direct protobuf serialization."""
        try:
            # Option 2: Use direct protobuf serialization (new approach)
            control_msg = self.builder.build_from_dict(command)
            return self.cyber_api.send_message(self.control_topic, control_msg)

        except Exception as e:
            logger.error(f"Error processing frontend command from dict: {e}")
            return False
