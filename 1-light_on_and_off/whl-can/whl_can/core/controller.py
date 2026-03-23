#!/usr/bin/env python3

import logging
import threading
import time
from typing import Any, Dict

from ..communication import CyberAPI
from ..proto_handlers import ControlCommandBuilder
from .ui import RichUI

logger = logging.getLogger(__name__)


class WhlCanController:
    """
    Main controller class that integrates keyboard input with cyber communication.
    Handles control command generation and publishing.
    """

    def __init__(self):
        node_name = "whl_can_controller"
        self.cyber_api = CyberAPI(node_name, use_default_mappings=True)
        self.control_builder = ControlCommandBuilder()
        self.ui = RichUI()  # Remove callback since we'll use periodic publishing

        # Control topic
        self.control_topic = "/apollo/control"

        # Control loop settings
        self.control_loop_running = False
        self.control_loop_thread = None
        self.control_frequency = 10.0

    def initialize(self) -> bool:
        """Initialize cyber communication."""
        if not self.cyber_api.initialize():
            logger.error("Failed to initialize cyber API")
            return False

        # Create publisher for control commands using the API
        from ..config.apollo_config import import_control_cmd

        control_cmd_pb2 = import_control_cmd()
        if control_cmd_pb2 is None:
            logger.error(
                "Failed to import control_cmd_pb2. Please check Apollo protobuf configuration."
            )
            return False

        if not self.cyber_api.create_publisher(
            self.control_topic, control_cmd_pb2.ControlCommand
        ):
            logger.error(f"Failed to create publisher for topic '{self.control_topic}'")
            return False

        logger.info("WhlCanController initialized successfully")
        return True

    def start(self) -> None:
        """Start the controller."""
        try:
            # Start control loop thread
            self._start_control_loop()

            # Start UI (this will handle keyboard input and display)
            self.ui.start()
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        finally:
            self.stop()

    def stop(self) -> None:
        """Stop the controller."""
        self._stop_control_loop()
        self.ui.stop()
        self.cyber_api.shutdown()

    def _start_control_loop(self) -> None:
        """Start the 10Hz control loop thread."""
        self.control_loop_running = True
        self.control_loop_thread = threading.Thread(
            target=self._control_loop, daemon=True
        )
        self.control_loop_thread.start()
        logger.info(f"Started control loop at {self.control_frequency}Hz")

    def _stop_control_loop(self) -> None:
        """Stop the control loop thread."""
        self.control_loop_running = False
        if self.control_loop_thread:
            self.control_loop_thread.join(timeout=1.0)
        logger.info("Stopped control loop")

    def _control_loop(self) -> None:
        """Main control loop running at 10Hz."""
        sleep_time = 1.0 / self.control_frequency
        while self.control_loop_running:
            try:
                # Get current control state from UI
                control_state = self.ui.get_control_state()

                # Publish control command
                self._publish_control_command(control_state)

                time.sleep(sleep_time)
            except Exception as e:
                logger.error(f"Error in control loop: {e}")
                time.sleep(sleep_time)

    def on_control_change(self, control_state: Dict[str, Any]) -> None:
        """Callback for control state changes."""
        logger.debug(f"Control state changed: {control_state}")
        # Publish control command when state changes
        self._publish_control_command(control_state)

    def _publish_control_command(self, control_state: Dict[str, Any]) -> None:
        """Publish control command based on current state."""
        try:
            # Build control command
            self.control_builder.reset()

            # Set control parameters
            self.control_builder.set_throttle(control_state["throttle"])
            self.control_builder.set_speed(control_state["speed"])
            self.control_builder.set_steering_target(control_state["steering"])
            self.control_builder.set_gear_location(control_state["gear"])
            self.control_builder.set_brake(control_state["brake"])
            self.control_builder.set_parking_brake(control_state["epb"] == 1)

            # Set driving mode and action from control state
            self.control_builder.set_driving_mode(control_state["driving_mode"])
            self.control_builder.set_action(control_state["action"])

            # Set turn signal - manual override takes priority
            if control_state["manual_turn_signal"] > 0:
                # Use manual turn signal
                self.control_builder.set_turn_signal(
                    control_state["manual_turn_signal"]
                )
            else:
                # Use automatic turn signal based on steering
                turn_signal = self._calculate_turn_signal(
                    control_state["steering"], control_state["turn_signal_threshold"]
                )
                self.control_builder.set_turn_signal(turn_signal)

            # Set light controls
            self.control_builder.set_high_beam(control_state["high_beam"])
            self.control_builder.set_low_beam(control_state["low_beam"])
            self.control_builder.set_horn(control_state["horn"])
            self.control_builder.set_emergency_light(control_state["emergency_light"])

            # Build and publish message
            control_msg = self.control_builder.build()
            success = self.cyber_api.send_message(self.control_topic, control_msg)

            if not success:
                logger.warning("Failed to publish control command")

        except Exception as e:
            logger.error(f"Error publishing control command: {e}")

    def _calculate_turn_signal(self, steering: float, threshold: float) -> int:
        """Calculate turn signal based on steering angle and threshold."""
        if threshold <= 0:
            return 0  # No turn signal override

        if steering > threshold:
            return 1  # Left turn signal
        elif steering < -threshold:
            return 2  # Right turn signal
        else:
            return 0  # No turn signal


def cli_main():
    """Command line entry point."""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    logger.info("Starting WhlCan controller...")

    # Create and initialize controller
    controller = WhlCanController()

    if not controller.initialize():
        logger.error("Failed to initialize controller")
        return

    try:
        controller.start()
    except Exception as e:
        logger.error(f"Error in main loop: {e}")
    finally:
        controller.stop()


if __name__ == "__main__":
    cli_main()
