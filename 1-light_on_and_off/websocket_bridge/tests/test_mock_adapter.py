"""
Mock adapter functionality tests

Specifically tests bidirectional communication functionality in Mock mode, avoiding CyberAPI initialization issues
"""

import asyncio
import time
from typing import Any
from unittest.mock import patch

import pytest
from websocket_bridge.can_service import CanService


class TestMockAdapterCommunication:
    """Mock adapter bidirectional communication tests"""

    @pytest.mark.asyncio
    async def test_mock_service_initialization(self):
        """Test Mock service initialization"""
        # Force use of Mock adapter
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            assert service is not None
            assert not service._running

    @pytest.mark.asyncio
    async def test_mock_service_lifecycle(self):
        """Test Mock service lifecycle"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            await service.start()
            assert service._running

            await service.stop()
            assert not service._running

    @pytest.mark.asyncio
    async def test_mock_control_commands(self):
        """Test control command sending in Mock mode"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                control_data = {
                    "speed": 2.0,
                    "steering": 0.1,
                    "throttle": 0.5,
                    "low_beam": True,
                    "horn": False,
                }

                result = await service.send_control(control_data)
                assert result is True  # Mock adapter always returns True

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_mock_chassis_subscription(self):
        """Test chassis subscription in Mock mode"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                messages_received = []

                def chassis_callback(channel: str, message: Any):
                    messages_received.append({"channel": channel, "message": message})

                result = await service.subscribe_to_chassis(chassis_callback)
                assert result is True  # Mock adapter always returns True

                # Verify callback function is stored
                assert len(messages_received) == 0  # No actual messages in Mock mode

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_mock_localization_subscription(self):
        """Test localization subscription in Mock mode"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                messages_received = []

                def localization_callback(channel: str, message: Any):
                    messages_received.append({"channel": channel, "message": message})

                result = await service.subscribe_to_localization(localization_callback)
                assert result is True

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_mock_control_subscription(self):
        """Test control subscription in Mock mode"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                messages_received = []

                def control_callback(channel: str, message: Any):
                    messages_received.append({"channel": channel, "message": message})

                result = await service.subscribe_to_control(control_callback)
                assert result is True

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_mock_multiple_subscriptions(self):
        """Test multiple subscriptions in Mock mode"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                chassis_messages = []
                loc_messages = []
                control_messages = []

                def chassis_callback(channel: str, message: Any):
                    chassis_messages.append(message)

                def localization_callback(channel: str, message: Any):
                    loc_messages.append(message)

                def control_callback(channel: str, message: Any):
                    control_messages.append(message)

                # Subscribe to all types
                chassis_result = await service.subscribe_to_chassis(chassis_callback)
                loc_result = await service.subscribe_to_localization(
                    localization_callback
                )
                control_result = await service.subscribe_to_control(control_callback)

                assert chassis_result is True
                assert loc_result is True
                assert control_result is True

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_mock_bidirectional_simulation(self):
        """Test bidirectional communication simulation in Mock mode (similar to bidirectional_example.py)"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                # Subscribe to messages
                chassis_messages = []
                localization_messages = []
                control_messages = []

                def chassis_callback(channel: str, message: Any):
                    chassis_messages.append({"ts": time.time(), "data": message})

                def localization_callback(channel: str, message: Any):
                    localization_messages.append({"ts": time.time(), "data": message})

                def control_callback(channel: str, message: Any):
                    control_messages.append({"ts": time.time(), "data": message})

                # Set up subscriptions
                await service.subscribe_to_chassis(chassis_callback)
                await service.subscribe_to_localization(localization_callback)
                await service.subscribe_to_control(control_callback)

                # Simulate sending a series of control commands (similar to bidirectional_example.py)
                for seq in range(10):
                    speed = 2.0 + (seq % 5) * 0.5
                    steering = ((seq % 20) - 10) * 0.05
                    turn_signal = 1 if (seq % 10) < 5 else 2

                    control_data = {
                        "speed": speed,
                        "steering": steering,
                        "turn_signal": turn_signal,
                        "high_beam": False,
                        "low_beam": True,
                        "horn": seq % 3 == 0,
                        "sequence": seq,
                    }

                    result = await service.send_control(control_data)
                    assert result is True

                    # Brief delay to simulate real operation
                    await asyncio.sleep(0.01)

                # Verify system is running normally
                assert len(chassis_messages) == 0  # No actual messages in Mock mode
                assert len(localization_messages) == 0
                assert len(control_messages) == 0

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_message_queue_functionality(self):
        """Test message queue functionality"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Create different types of message queues
            chassis_queue = service.create_message_queue("chassis")
            loc_queue = service.create_message_queue("localization")
            control_queue = service.create_message_queue("control")

            assert chassis_queue is not None
            assert loc_queue is not None
            assert control_queue is not None

            # Verify queues are independent
            assert chassis_queue is not loc_queue
            assert loc_queue is not control_queue

            # Verify getting existing queue
            same_chassis_queue = service.get_message_queue("chassis")
            assert same_chassis_queue is chassis_queue

            # Verify getting non-existent queue
            nonexistent_queue = service.get_message_queue("nonexistent")
            assert nonexistent_queue is None

    @pytest.mark.asyncio
    async def test_high_frequency_commands(self):
        """Test high frequency command sending"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                start_time = time.time()
                command_count = 50

                for i in range(command_count):
                    control_data = {
                        "speed": 1.0 + (i % 5) * 0.1,
                        "steering": (i % 10 - 5) * 0.02,
                        "sequence": i,
                    }

                    result = await service.send_control(control_data)
                    assert result is True

                end_time = time.time()
                duration = end_time - start_time
                commands_per_second = command_count / duration

                # Mock mode should be very fast
                assert commands_per_second > 100  # At least 100 commands per second
                print(f"Mock mode commands per second: {commands_per_second:.2f}")

            finally:
                await service.stop()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
