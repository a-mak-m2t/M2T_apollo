#!/usr/bin/env python3
"""
API Usage Example

Demonstrates the usage of the three-layer architecture API, all messages are sent to Apollo official channels:
1. Low-level interface: Directly send protobuf to Apollo official channel
2. Middle-level interface: Send and receive through Apollo standard mapping
3. High-level interface: On-demand listening to Apollo standard topics and callback registration
"""

import logging
import signal
import time

# Import required modules
from whl_can.communication import (
    CyberAPI,
    create_rate_limit_condition,
)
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
logger = logging.getLogger("examples.api")


def main() -> int:
    """Main function, demonstrating API usage"""

    # Import protobuf types
    control_cmd_pb2 = import_control_cmd()
    localization_pb2 = import_localization()
    chassis_pb2 = import_chassis()

    if not control_cmd_pb2:
        logger.error("control_cmd_pb2 import failed")
        return 1

    # Create API instance (automatically load default mappings)
    with CyberAPI(node_name="api_demo") as api:
        logger.info("=== Cyber API Usage Example ===")

        # =====================================================================
        # 1. Low-level Interface Example: Directly send protobuf to any channel
        # =====================================================================
        logger.info("\n--- 1. Low-level Interface Example ---")

        # Create Apollo official control command channel publisher
        apollo_control_channel = "/apollo/control"
        api.create_publisher(apollo_control_channel, control_cmd_pb2.ControlCommand)

        # Build control command
        builder = ControlCommandBuilder()
        builder.set_speed(5.0).set_steering_target(0.2).set_low_beam(True)
        control_msg = builder.build()

        # Send directly to Apollo control command channel
        success = api.send_message(apollo_control_channel, control_msg)
        logger.info(
            f"Send message to Apollo control channel '{apollo_control_channel}': {success}"
        )

        # =====================================================================
        # 2. Middle-level Interface Example: Send through mapping
        # =====================================================================
        logger.info("\n--- 2. Middle-level Interface Example ---")

        # View existing Apollo standard mappings
        mappings = api.get_all_mappings()
        logger.info(f"Registered Apollo standard mappings: {list(mappings.keys())}")

        # Send by type to Apollo standard channel (automatically find corresponding channel)
        success = api.send_by_type(control_msg)
        logger.info(f"Send by type to Apollo standard channel: {success}")

        # Verify message was indeed sent to Apollo control channel
        control_channel = api.get_channel_by_type(control_cmd_pb2.ControlCommand)
        logger.info(f"Control command channel corresponding to type: {control_channel}")

        # =====================================================================
        # 3. High-level Interface Example: On-demand listening and callback registration
        # =====================================================================
        logger.info("\n--- 3. High-level Interface Example ---")

        # Define message callback functions
        def on_localization_received(channel: str, message) -> None:
            try:
                pos_x = message.pose.position.x
                pos_y = message.pose.position.y
                heading = message.pose.heading
                timestamp = message.header.timestamp_sec

                logger.info(
                    f"Localization information: Time={timestamp:.3f}, "
                    f"Position=({pos_x:.3f}, {pos_y:.3f}), Heading={heading:.3f}"
                )
            except AttributeError as e:
                logger.warning(f"Failed to parse localization message: {e}")

        def on_chassis_received(channel: str, message) -> None:
            try:
                speed = message.speed_mps
                steering = message.steering_percentage
                gear = message.gear_location

                logger.info(
                    f"Chassis information: Speed={speed:.3f}m/s, Steering={steering:.3f}%, Gear={gear}"
                )
            except AttributeError as e:
                logger.warning(f"Failed to parse chassis message: {e}")

        def on_control_received(channel: str, message) -> None:
            try:
                speed = message.speed
                steering = message.steering_target
                throttle = message.throttle

                logger.info(
                    f"Control command: Speed={speed:.3f}, "
                    f"Steering={steering:.3f}, Throttle={throttle:.3f}"
                )
            except AttributeError as e:
                logger.warning(f"Failed to parse control message: {e}")

        # Subscribe to Apollo standard topics (if available)
        subscribed_topics = []

        # Try to subscribe to localization information
        if localization_pb2 and api.subscribe_to_localization(on_localization_received):
            subscribed_topics.append("localization")
            logger.info("Successfully subscribed to localization information")

        # Try to subscribe to chassis information
        if chassis_pb2 and api.subscribe_to_chassis(on_chassis_received):
            subscribed_topics.append("chassis")
            logger.info("Successfully subscribed to chassis information")

        # Subscribe to control command (listen to messages we send ourselves)
        if api.subscribe_to_type(control_cmd_pb2.ControlCommand, on_control_received):
            subscribed_topics.append("control")
            logger.info("Successfully subscribed to control command")

        # =====================================================================
        # 4. Advanced callback functionality example
        # =====================================================================
        logger.info("\n--- 4. Advanced callback functionality example ---")

        control_channel = api.get_channel_by_type(control_cmd_pb2.ControlCommand)
        if control_channel:
            # Add conditional callback: only trigger when speed is greater than 3.0
            api.add_callback(
                control_channel,
                lambda ch, msg: logger.info(
                    f"High-speed mode detection: Speed={msg.speed}"
                ),
                condition=lambda ch, msg: msg.speed > 3.0,
                priority=10,
            )

            # Add rate limit callback: trigger at most once every 2 seconds
            rate_limit_condition = create_rate_limit_condition(
                0.5
            )  # 0.5 times/second = once every 2 seconds
            api.add_callback(
                control_channel,
                lambda ch, msg: logger.info(
                    f"Rate limit callback triggered: Steering={msg.steering_target}"
                ),
                condition=rate_limit_condition,
                priority=5,
            )

            # Add one-time callback: execute only once
            api.add_callback(
                control_channel,
                lambda ch, msg: logger.info(
                    "This is a one-time callback that will only execute once"
                ),
                once=True,
                priority=1,
            )

        # =====================================================================
        # 5. Continuously publish control command to Apollo official channel and listen for messages
        # =====================================================================
        logger.info(
            "\n--- 5. Start listening for messages and publishing control command to Apollo official channel ---"
        )
        logger.info(f"Subscribed topics: {subscribed_topics}")
        logger.info(
            f"Control command will be published to Apollo official channel: {api.get_channel_by_type(control_cmd_pb2.ControlCommand)}"
        )

        if not subscribed_topics:
            logger.warning(
                "No topics successfully subscribed to, only demonstrating publishing functionality"
            )

        # Set up signal handling
        stop_flag = {"stop": False}

        def handle_signal(signum, frame):
            stop_flag["stop"] = True

        signal.signal(signal.SIGINT, handle_signal)
        signal.signal(signal.SIGTERM, handle_signal)

        logger.info("Start cycling publish control command, press Ctrl+C to stop...")

        seq = 0
        try:
            while not stop_flag["stop"]:
                # Build varying control command
                builder.reset()
                builder.set_header(module_name="api_demo", sequence_num=seq)

                # Simulate varying control parameters
                speed = 2.0 + (seq % 8) * 0.5  # 2.0 - 5.5 variation
                steering = ((seq % 20) - 10) * 0.1  # -1.0 to 1.0 variation
                turn_signal = 1 if (seq % 15) < 5 else (2 if (seq % 15) < 10 else 0)

                builder.set_speed(speed)
                builder.set_steering_target(steering)
                builder.set_turn_signal(turn_signal)
                builder.set_low_beam(True)
                builder.set_high_beam(seq % 10 == 0)  # Flash high beam every 10 times
                builder.set_horn(seq % 20 == 0)  # Honk horn every 20 times

                # Publish message to Apollo official control channel
                cmd = builder.build()
                success = api.send_by_type(cmd)  # Automatically send to /apollo/control

                if not success:
                    logger.warning(
                        "Failed to publish control command to Apollo official channel"
                    )

                seq += 1
                time.sleep(0.5)  # 2Hz publish frequency

        except KeyboardInterrupt:
            logger.info("Received interrupt signal")

        # =====================================================================
        # 6. Display statistics
        # =====================================================================
        logger.info("\n--- 6. Statistics ---")

        # Display subscription statistics
        for channel in api.get_all_subscriptions():
            stats = api.get_subscription_stats(channel)
            if stats:
                logger.info(
                    f"Channel '{channel}': "
                    f"Message count={stats['message_count']}, "
                    f"Callback count={stats['callback_count']}, "
                    f"Runtime={time.time() - stats['start_time']:.1f} seconds"
                )

        # Display mapping information
        logger.info(f"Publisher channels: {api.get_published_channels()}")
        logger.info(f"Subscriber channels: {api.get_subscribed_channels()}")

        logger.info("Demo completed")

    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
