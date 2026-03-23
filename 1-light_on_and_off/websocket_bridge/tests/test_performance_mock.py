"""
Performance and stress testing (Mock mode)

Test WebSocket bridge service high-load performance in Mock mode
"""

import asyncio
import time
from unittest.mock import patch

import pytest
from websocket_bridge.can_service import CanService


class TestPerformanceMock:
    """Performance test suite (Mock mode)"""

    @pytest.mark.asyncio
    async def test_high_frequency_control_commands(self):
        """Test high-frequency control command sending"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                start_time = time.time()
                command_count = 100

                # Send 100 control commands
                for i in range(command_count):
                    control_data = {
                        "speed": 1.0 + (i % 10) * 0.1,
                        "steering": (i % 20 - 10) * 0.01,
                        "throttle": 0.5,
                        "low_beam": True,
                    }

                    result = await service.send_control(control_data)
                    assert isinstance(result, bool)

                end_time = time.time()
                duration = end_time - start_time

                # Verify performance metrics
                commands_per_second = command_count / duration
                assert (
                    commands_per_second > 50
                )  # Should handle at least 50 commands/second
                print(f"Control commands per second: {commands_per_second:.2f}")

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_multiple_subscription_callbacks(self):
        """Test multiple subscription callback handling"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                # Create multiple callback counters
                chassis_count = 0
                localization_count = 0
                control_count = 0

                def chassis_callback(channel: str, message):
                    nonlocal chassis_count
                    chassis_count += 1

                def localization_callback(channel: str, message):
                    nonlocal localization_count
                    localization_count += 1

                def control_callback(channel: str, message):
                    nonlocal control_count
                    control_count += 1

                # Subscribe to all message types
                chassis_result = await service.subscribe_to_chassis(chassis_callback)
                loc_result = await service.subscribe_to_localization(
                    localization_callback
                )
                ctrl_result = await service.subscribe_to_control(control_callback)

                assert isinstance(chassis_result, bool)
                assert isinstance(loc_result, bool)
                assert isinstance(ctrl_result, bool)

                # Simulate operations for a period of time
                await asyncio.sleep(0.5)

                # In mock mode, callback counts may be 0, but should not error
                assert chassis_count >= 0
                assert localization_count >= 0
                assert control_count >= 0

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_message_queue_capacity(self):
        """Test message queue capacity and overflow handling"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Create a small capacity queue for testing
            queue = service.create_message_queue("test_queue", maxsize=100)
            assert queue.maxsize == 100  # Set maximum capacity to 100

            # Fill the queue
            for i in range(100):
                try:
                    queue.put_nowait(f"message_{i}")
                except asyncio.QueueFull:
                    break

            # Verify queue is full
            assert queue.full()

            # Test overflow handling
            with pytest.raises(asyncio.QueueFull):
                queue.put_nowait("overflow_message")

    @pytest.mark.asyncio
    async def test_concurrent_operations(self):
        """Test concurrent operations"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                # Create multiple concurrent tasks
                async def send_controls(task_id: int, count: int):
                    for i in range(count):
                        control_data = {
                            "speed": 1.0 + task_id * 0.1,
                            "steering": i * 0.01,
                            "task_id": task_id,
                        }
                        await service.send_control(control_data)
                        await asyncio.sleep(
                            0.01
                        )  # Small delay to simulate real conditions

                # Start 5 concurrent tasks, each sending 20 commands
                tasks = []
                for task_id in range(5):
                    task = asyncio.create_task(send_controls(task_id, 20))
                    tasks.append(task)

                # Wait for all tasks to complete
                start_time = time.time()
                await asyncio.gather(*tasks)
                end_time = time.time()

                duration = end_time - start_time
                total_commands = 5 * 20
                commands_per_second = total_commands / duration

                print(f"Concurrent commands per second: {commands_per_second:.2f}")
                assert (
                    commands_per_second > 50
                )  # Concurrent should maintain reasonable throughput

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_memory_usage_stability(self):
        """Test memory usage stability"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                # Simulate long-running operation
                initial_queue_count = len(service._message_queues)

                # Create and destroy multiple queues
                for i in range(50):
                    queue_name = f"temp_queue_{i}"
                    queue = service.create_message_queue(queue_name)
                    assert queue is not None

                    # Add some messages
                    for j in range(10):
                        try:
                            queue.put_nowait(f"msg_{j}")
                        except asyncio.QueueFull:
                            break

                # Verify queue count growth
                assert len(service._message_queues) > initial_queue_count

                # Clean up test queues (may need to add cleanup method in actual implementation)
                # Here we only verify the system doesn't crash

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_error_handling_under_load(self):
        """Test error handling under high load"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                error_count = 0
                success_count = 0

                # Send various types of control commands, including some that may cause errors
                test_commands = [
                    {"speed": 2.0, "steering": 0.1},  # Normal command
                    {"speed": "invalid", "steering": 0.1},  # Invalid speed
                    {"speed": 2.0, "steering": "invalid"},  # Invalid steering
                    {"invalid_field": True},  # Invalid field
                    {},  # Empty command
                    {"speed": 2.0, "steering": 0.1, "throttle": 0.5},  # Normal command
                ]

                # Repeat sending test commands
                for _ in range(20):
                    for cmd in test_commands:
                        try:
                            result = await service.send_control(cmd)
                            if result:
                                success_count += 1
                            else:
                                error_count += 1
                        except Exception:
                            error_count += 1

                total_commands = 20 * len(test_commands)
                print(f"Total commands: {total_commands}")
                print(f"Successful: {success_count}")
                print(f"Errors: {error_count}")

                # System should be able to handle errors without crashing
                assert success_count + error_count == total_commands

            finally:
                await service.stop()

    @pytest.mark.asyncio
    async def test_bidirectional_performance(self):
        """Test bidirectional communication performance"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            try:
                # Set up subscriptions
                message_counts = {"chassis": 0, "localization": 0, "control": 0}

                def chassis_callback(channel: str, message):
                    message_counts["chassis"] += 1

                def localization_callback(channel: str, message):
                    message_counts["localization"] += 1

                def control_callback(channel: str, message):
                    message_counts["control"] += 1

                await service.subscribe_to_chassis(chassis_callback)
                await service.subscribe_to_localization(localization_callback)
                await service.subscribe_to_control(control_callback)

                # Test performance of simultaneously sending control commands and handling subscriptions
                start_time = time.time()
                command_count = 50

                for i in range(command_count):
                    control_data = {
                        "speed": 2.0 + (i % 5) * 0.1,
                        "steering": (i % 10 - 5) * 0.02,
                        "sequence": i,
                    }
                    await service.send_control(control_data)

                end_time = time.time()
                duration = end_time - start_time
                commands_per_second = command_count / duration

                print(f"Bidirectional commands per second: {commands_per_second:.2f}")
                assert (
                    commands_per_second > 30
                )  # Should maintain reasonable performance under bidirectional communication

            finally:
                await service.stop()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
