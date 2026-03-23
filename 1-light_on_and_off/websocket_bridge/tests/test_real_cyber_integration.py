"""
Real CyberRT Integration Tests

Tests using actual CyberRT and whl-can implementation without mocks.
These tests verify real communication and message handling.
"""

import asyncio
import pytest
import time
from unittest.mock import Mock

from websocket_bridge.can_service import CanService


class TestRealCyberRTIntegration:
    """Integration tests with real CyberRT components"""

    @pytest.mark.asyncio
    async def test_real_can_service_initialization(self):
        """Test real CanService initialization and lifecycle"""
        service = CanService()

        # Verify we're using real adapter
        assert hasattr(service._adapter, "_api")
        assert hasattr(
            service._adapter, "_control_cmd_pb2"
        )  # Real adapter has protobuf imports
        assert not hasattr(service._adapter, "_message_callbacks")  # Not a mock adapter
        assert (
            type(service._adapter).__name__ == "_WhlCanAdapter"
        )  # Verify real adapter type

        try:
            await service.start()
            # Give some time for initialization
            await asyncio.sleep(0.5)

            # Verify service is operational
            assert service._adapter is not None

        finally:
            await service.stop()
            # Allow cleanup time
            await asyncio.sleep(0.1)

    @pytest.mark.asyncio
    async def test_real_control_message_sending(self):
        """Test sending control messages through real CyberRT"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Test control message sending
            control_data = {
                "throttle": 0.3,
                "brake": 0.0,
                "steering_target": 0.1,
                "speed": 10.0,
                "gear_location": 3,
                "parking_brake": False,
                "driving_mode": 1,
                "action": 0,
                "turn_signal": 0,
                "high_beam": False,
                "low_beam": True,
                "horn": False,
                "emergency_light": False,
            }

            result = await service.send_control(control_data)
            assert result is True

            # Test multiple control messages
            for i in range(3):
                control_data["throttle"] = 0.1 * (i + 1)
                result = await service.send_control(control_data)
                assert result is True
                await asyncio.sleep(0.1)

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_subscription_setup(self):
        """Test setting up real subscriptions"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Set up callbacks
            chassis_callback = Mock()
            localization_callback = Mock()
            control_callback = Mock()

            # Subscribe to channels
            chassis_result = await service.subscribe_to_chassis(chassis_callback)
            assert chassis_result is True

            localization_result = await service.subscribe_to_localization(
                localization_callback
            )
            assert localization_result is True

            control_result = await service.subscribe_to_control(control_callback)
            assert control_result is True

            # Give time for subscriptions to be established
            await asyncio.sleep(0.5)

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_message_queues(self):
        """Test message queue functionality with real adapter"""
        service = CanService()

        try:
            await service.start()

            # Create message queues
            chassis_queue = service.create_message_queue("chassis", maxsize=50)
            localization_queue = service.create_message_queue(
                "localization", maxsize=30
            )
            control_queue = service.create_message_queue("control", maxsize=20)

            # Verify queue properties
            assert chassis_queue.maxsize == 50
            assert localization_queue.maxsize == 30
            assert control_queue.maxsize == 20

            # Test queue retrieval
            assert service.get_message_queue("chassis") is chassis_queue
            assert service.get_message_queue("localization") is localization_queue
            assert service.get_message_queue("control") is control_queue

            # Test queue statistics
            chassis_stats = service.get_queue_stats("chassis")
            assert "dropped" in chassis_stats
            assert "processed" in chassis_stats

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_can_frame_operations(self):
        """Test CAN frame operations with real adapter"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Test sending CAN frames
            await service.send_frame(0x123, [0x01, 0x02, 0x03, 0x04])
            await service.send_frame(0x456, [0x05, 0x06, 0x07, 0x08], extended=True)
            await service.send_frame(0x789, [0x09, 0x0A], channel="test_channel")

            # Give time for frames to be processed
            await asyncio.sleep(0.1)

            # Note: We can't easily test frame reception without a full Apollo environment
            # This test mainly verifies that frame sending doesn't crash

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_concurrent_operations(self):
        """Test concurrent operations with real CyberRT"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Test concurrent control sending
            async def send_control_sequence(throttle_base):
                for i in range(5):
                    control_data = {
                        "throttle": throttle_base + 0.01 * i,
                        "brake": 0.0,
                        "steering_target": 0.0,
                        "speed": 5.0 + i,
                        "gear_location": 3,
                        "parking_brake": False,
                        "driving_mode": 1,
                        "action": 0,
                        "turn_signal": 0,
                        "high_beam": False,
                        "low_beam": True,
                        "horn": False,
                        "emergency_light": False,
                    }
                    result = await service.send_control(control_data)
                    assert result is True
                    await asyncio.sleep(0.05)

            # Run concurrent control sequences
            tasks = [
                send_control_sequence(0.1),
                send_control_sequence(0.2),
                send_control_sequence(0.3),
            ]

            await asyncio.gather(*tasks)

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_service_robustness(self):
        """Test service robustness with various scenarios"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Test rapid start/stop cycles (should be handled gracefully)
            for _ in range(3):
                await service.stop()
                await asyncio.sleep(0.1)
                await service.start()
                await asyncio.sleep(0.1)

            # Test operations after restart
            control_data = {
                "throttle": 0.5,
                "brake": 0.0,
                "steering_target": 0.0,
                "speed": 15.0,
                "gear_location": 3,
                "parking_brake": False,
                "driving_mode": 1,
                "action": 0,
                "turn_signal": 0,
                "high_beam": False,
                "low_beam": True,
                "horn": False,
                "emergency_light": False,
            }

            result = await service.send_control(control_data)
            assert result is True

        finally:
            await service.stop()


class TestRealCyberRTPerformance:
    """Performance tests with real CyberRT components"""

    @pytest.mark.asyncio
    async def test_real_high_frequency_control(self):
        """Test high frequency control message sending"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.3)

            start_time = time.time()
            message_count = 50

            for i in range(message_count):
                control_data = {
                    "throttle": 0.1 + (i % 10) * 0.01,
                    "brake": 0.0,
                    "steering_target": -0.1 + (i % 20) * 0.01,
                    "speed": 10.0 + i * 0.1,
                    "gear_location": 3,
                    "parking_brake": False,
                    "driving_mode": 1,
                    "action": 0,
                    "turn_signal": 0,
                    "high_beam": False,
                    "low_beam": True,
                    "horn": False,
                    "emergency_light": False,
                }

                result = await service.send_control(control_data)
                assert result is True

                # Small delay to prevent overwhelming the system
                await asyncio.sleep(0.01)

            end_time = time.time()
            total_time = end_time - start_time

            # Performance assertion - should handle at least 10 messages per second
            messages_per_second = message_count / total_time
            assert messages_per_second >= 10, (
                f"Performance too slow: {messages_per_second:.2f} msg/s"
            )

            print(
                f"✅ Performance test passed: {messages_per_second:.2f} messages/second"
            )

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_queue_performance(self):
        """Test queue performance with real adapter"""
        service = CanService()

        try:
            await service.start()

            # Create queues with different sizes
            queue_configs = [
                ("chassis", 100),
                ("localization", 200),
                ("control", 50),
                ("perception", 150),
                ("planning", 75),
            ]

            queues = {}
            for name, size in queue_configs:
                queue = service.create_message_queue(name, maxsize=size)
                queues[name] = queue
                assert queue.maxsize == size

            # Test queue access performance
            start_time = time.time()
            for _ in range(1000):
                for name, _ in queue_configs:
                    retrieved_queue = service.get_message_queue(name)
                    assert retrieved_queue is queues[name]

                    # Get stats
                    stats = service.get_queue_stats(name)
                    assert "dropped" in stats
                    assert "processed" in stats

            end_time = time.time()
            operations_time = end_time - start_time

            # Should be able to handle queue operations efficiently
            assert operations_time < 5.0, (
                f"Queue operations too slow: {operations_time:.2f}s"
            )

            print(
                f"✅ Queue performance test passed: {operations_time:.3f}s for 5000 operations"
            )

        finally:
            await service.stop()


class TestRealCyberRTErrorHandling:
    """Error handling tests with real CyberRT"""

    @pytest.mark.asyncio
    async def test_real_invalid_control_data(self):
        """Test handling of invalid control data"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Test with incomplete control data (should be handled gracefully)
            incomplete_control = {
                "throttle": 0.5,
                "brake": 0.0,
                # Missing required fields
            }

            # This should either succeed (if adapter handles missing fields)
            # or fail gracefully without crashing
            try:
                result = await service.send_control(incomplete_control)
                # If it succeeds, that's also acceptable
                print(f"Incomplete control data result: {result}")
            except Exception as e:
                # If it fails, it should be a controlled failure
                print(f"Expected error for incomplete data: {e}")
                assert "missing" in str(e).lower() or "required" in str(e).lower()

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_service_state_management(self):
        """Test service state management with real adapter"""
        service = CanService()

        # Test operations on stopped service
        control_data = {
            "throttle": 0.0,
            "brake": 0.0,
            "steering_target": 0.0,
            "speed": 0.0,
            "gear_location": 1,
            "parking_brake": True,
            "driving_mode": 0,
            "action": 0,
            "turn_signal": 0,
            "high_beam": False,
            "low_beam": False,
            "horn": False,
            "emergency_light": False,
        }

        # Should handle operations on stopped service gracefully
        try:
            result = await service.send_control(control_data)
            # May succeed or fail, but shouldn't crash
            print(f"Control on stopped service: {result}")
        except Exception as e:
            print(f"Expected error on stopped service: {e}")

        # Now test normal lifecycle
        try:
            await service.start()
            await asyncio.sleep(0.2)

            result = await service.send_control(control_data)
            assert result is True

        finally:
            await service.stop()


class TestRealCyberRTSubscriptions:
    """Subscription tests with real CyberRT"""

    @pytest.mark.asyncio
    async def test_real_subscription_callbacks(self):
        """Test real subscription callback setup"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.3)

            # Track callback invocations
            chassis_calls = []
            localization_calls = []
            control_calls = []

            def chassis_callback(channel, data):
                chassis_calls.append((channel, data))
                print(
                    f"Chassis callback: {channel}, data keys: {list(data.keys()) if isinstance(data, dict) else type(data)}"
                )

            def localization_callback(channel, data):
                localization_calls.append((channel, data))
                print(
                    f"Localization callback: {channel}, data keys: {list(data.keys()) if isinstance(data, dict) else type(data)}"
                )

            def control_callback(channel, data):
                control_calls.append((channel, data))
                print(
                    f"Control callback: {channel}, data keys: {list(data.keys()) if isinstance(data, dict) else type(data)}"
                )

            # Set up subscriptions
            await service.subscribe_to_chassis(chassis_callback)
            await service.subscribe_to_localization(localization_callback)
            await service.subscribe_to_control(control_callback)

            # Give time for subscriptions to be established
            await asyncio.sleep(0.5)

            # Send some control messages to potentially trigger callbacks
            control_data = {
                "throttle": 0.2,
                "brake": 0.0,
                "steering_target": 0.05,
                "speed": 8.0,
                "gear_location": 3,
                "parking_brake": False,
                "driving_mode": 1,
                "action": 0,
                "turn_signal": 0,
                "high_beam": False,
                "low_beam": True,
                "horn": False,
                "emergency_light": False,
            }

            for i in range(3):
                control_data["throttle"] = 0.1 + i * 0.05
                await service.send_control(control_data)
                await asyncio.sleep(0.2)

            # Give time for any potential callbacks
            await asyncio.sleep(1.0)

            # Note: In a test environment, we might not receive actual data
            # but the subscriptions should be set up without errors
            print(f"Chassis callbacks received: {len(chassis_calls)}")
            print(f"Localization callbacks received: {len(localization_calls)}")
            print(f"Control callbacks received: {len(control_calls)}")

        finally:
            await service.stop()

    @pytest.mark.asyncio
    async def test_real_multiple_subscriptions_same_type(self):
        """Test multiple subscriptions to the same channel type"""
        service = CanService()

        try:
            await service.start()
            await asyncio.sleep(0.2)

            # Set up multiple chassis callbacks
            chassis_calls_1 = []
            chassis_calls_2 = []

            def chassis_callback_1(channel, data):
                chassis_calls_1.append((channel, data))

            def chassis_callback_2(channel, data):
                chassis_calls_2.append((channel, data))

            # Subscribe both callbacks
            result1 = await service.subscribe_to_chassis(chassis_callback_1)
            result2 = await service.subscribe_to_chassis(chassis_callback_2)

            assert result1 is True
            assert result2 is True

            # Give time for subscriptions
            await asyncio.sleep(0.5)

            print("✅ Multiple subscriptions to same channel type successful")

        finally:
            await service.stop()
