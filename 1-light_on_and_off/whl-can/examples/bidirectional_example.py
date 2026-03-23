#!/usr/bin/env python3

import logging
import signal
import sys
import time

from whl_can.communication import CyberAPI
from whl_can.config.apollo_config import (
    import_chassis,
    import_control_cmd,
    import_localization,
)
from whl_can.proto_handlers import ControlCommandBuilder

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(name)s: %(message)s",
)
logger = logging.getLogger("examples.bidirectional")


def main() -> int:
    control_cmd_pb2 = import_control_cmd()
    localization_pb2 = import_localization()
    chassis_pb2 = import_chassis()

    if not control_cmd_pb2:
        logger.error(
            "control_cmd_pb2 import failed, please confirm Apollo environment and bazel build artifacts are available"
        )
        return 1

    # Use the API
    api = CyberAPI(node_name="whl_can_bidirectional_demo")
    if not api.initialize():
        logger.error("CyberAPI initialization failed")
        return 1

    # Subscribe to one or more topics from Cyber (prioritize localization, then chassis)
    subscribed_any = False

    def on_localization(topic: str, message) -> None:
        try:
            logger.info(
                "localization update: timestamp=%.3f position=(%.3f, %.3f) heading=%.3f",
                message.header.timestamp_sec,
                message.pose.position.x,
                message.pose.position.y,
                message.pose.heading,
            )
        except AttributeError as e:
            logger.warning(f"Failed to parse localization message: {e}")

    def on_chassis(topic: str, message) -> None:
        try:
            logger.info(
                "chassis update: speed=%.3f steering=%.3f gear=%s",
                message.speed_mps,
                message.steering_percentage,
                str(message.gear_location),
            )
        except AttributeError as e:
            logger.warning(f"Failed to parse chassis message: {e}")

    def on_control(topic: str, message) -> None:
        try:
            logger.info(
                "control command: throttle=%.3f speed=%.3f steering=%.3f turn_signal=%s",
                message.throttle,
                message.speed,
                message.steering_target,
                str(message.signal.turn_signal),
            )
        except AttributeError as e:
            logger.warning(f"Failed to parse control message: {e}")

    # Use API to subscribe to topics
    if localization_pb2:
        try:
            if api.subscribe_to_localization(on_localization):
                subscribed_any = True
        except Exception as exc:
            logger.warning("Failed to subscribe to localization: %s", exc)

    # Subscribe to chassis information
    if chassis_pb2:
        try:
            if api.subscribe_to_chassis(on_chassis):
                subscribed_any = True
        except Exception as exc:
            logger.warning("Failed to subscribe to chassis: %s", exc)

    # Subscribe to control commands (listen to messages we send ourselves)
    try:
        if api.subscribe_to_type(control_cmd_pb2.ControlCommand, on_control):
            subscribed_any = True
            logger.info(
                "Successfully subscribed to /apollo/control topic, will listen to our own published messages"
            )
    except Exception as exc:
        logger.warning("Failed to subscribe to /apollo/control: %s", exc)

    if not subscribed_any:
        logger.warning(
            "Failed to subscribe to any topics, can still demonstrate publishing control commands; please confirm if Apollo side is publishing corresponding topics"
        )

    # Build control command publisher
    builder = ControlCommandBuilder()

    stop_flag = {"stop": False}

    def handle_sigint(signum, frame):  # noqa: ARG001
        stop_flag["stop"] = True

    signal.signal(signal.SIGINT, handle_sigint)
    signal.signal(signal.SIGTERM, handle_sigint)

    logger.info(
        "Starting to publish control commands while listening for messages from Cyber. Press Ctrl+C to exit."
    )

    seq = 0
    try:
        while not stop_flag["stop"]:
            builder.reset()
            builder.set_header(module_name="whl_can", sequence_num=seq)
            # Simple example: alternate turning on lights and changing speed/steering
            speed = 2.0 + (seq % 5) * 0.5
            steering = ((seq % 20) - 10) * 0.5
            turn_signal = 1 if (seq % 10) < 5 else 2  # LEFT=1, RIGHT=2 (example value)

            builder.set_speed(speed)
            builder.set_steering_target(steering)
            builder.set_turn_signal(turn_signal)
            builder.set_high_beam(False)
            builder.set_low_beam(True)
            builder.set_horn(False)

            cmd = builder.build()
            ok = api.send_by_type(
                cmd
            )  # Use API to automatically find corresponding channel
            if not ok:
                logger.warning("Failed to publish /apollo/control")

            seq += 1
            time.sleep(0.2)
    finally:
        logger.info("Preparing to exit, cleaning up resources...")
        api.shutdown()

    return 0


if __name__ == "__main__":
    sys.exit(main())
