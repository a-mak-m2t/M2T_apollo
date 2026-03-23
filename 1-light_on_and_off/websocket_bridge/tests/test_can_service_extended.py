import asyncio
import pytest
from unittest.mock import patch, Mock

from websocket_bridge.can_service import CanService, _MockAdapter


class TestCanServiceExtended:
    """Extended tests for CanService functionality"""

    @pytest.mark.asyncio
    async def test_can_service_initialization_with_mock(self):
        """Test CanService initialization with mock adapter"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            assert service._adapter is not None
            assert isinstance(service._adapter, _MockAdapter)

    @pytest.mark.asyncio
    async def test_can_service_queue_operations(self):
        """Test message queue operations"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Test queue creation
            queue1 = service.create_message_queue("chassis", maxsize=10)
            assert queue1.maxsize == 10

            # Test getting existing queue
            queue2 = service.get_message_queue("chassis")
            assert queue1 is queue2

            # Test getting non-existent queue
            queue3 = service.get_message_queue("nonexistent")
            assert queue3 is None

    @pytest.mark.asyncio
    async def test_can_service_queue_stats(self):
        """Test queue statistics functionality"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Create and populate a queue
            queue = service.create_message_queue("test_channel", maxsize=100)

            # Add some messages
            for i in range(5):
                queue.put_nowait(f"message_{i}")

            stats = service.get_queue_stats("test_channel")
            assert stats["dropped"] == 0
            assert stats["processed"] == 0

            # Test stats for non-existent queue
            stats_none = service.get_queue_stats("nonexistent")
            assert stats_none["dropped"] == 0
            assert stats_none["processed"] == 0

    @pytest.mark.asyncio
    async def test_can_service_subscription_methods(self):
        """Test subscription management methods"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            # Test chassis subscription
            callback = Mock()
            result = await service.subscribe_to_chassis(callback)
            assert result is True

            # Test localization subscription
            result = await service.subscribe_to_localization(callback)
            assert result is True

            # Test control subscription
            result = await service.subscribe_to_control(callback)
            assert result is True

            await service.stop()

    @pytest.mark.asyncio
    async def test_can_service_control_sending(self):
        """Test control command sending"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            control_data = {"throttle": 0.5, "brake": 0.0, "steering_target": 0.1}

            result = await service.send_control(control_data)
            assert result is True

            await service.stop()

    @pytest.mark.asyncio
    async def test_can_service_frame_operations(self):
        """Test CAN frame operations"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            # Test frame sending
            await service.send_frame(0x123, [0x01, 0x02, 0x03, 0x04])

            # Test frame subscription
            frame_count = 0
            async for frame in service.frames():
                frame_count += 1
                if frame_count >= 1:  # Just test one frame
                    break

            await service.stop()

    @pytest.mark.asyncio
    async def test_can_service_lifecycle_multiple_cycles(self):
        """Test multiple start/stop cycles"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Test multiple start/stop cycles
            for _ in range(3):
                await service.start()
                assert service._adapter._running is True
                await service.stop()
                assert service._adapter._running is False

    @pytest.mark.asyncio
    async def test_can_service_error_handling(self):
        """Test error handling in service operations"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Test operations on stopped service
            # These should work with mock adapter even when not started
            result = await service.send_control({"throttle": 0.0})
            assert result is True

    @pytest.mark.asyncio
    async def test_can_service_concurrent_operations(self):
        """Test concurrent operations on the service"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            # Create multiple queues concurrently
            async def create_queue(name):
                return service.create_message_queue(f"queue_{name}")

            queues = await asyncio.gather(*[create_queue(i) for i in range(5)])
            assert len(queues) == 5
            assert all(q is not None for q in queues)

            # Test concurrent control sending
            async def send_control(value):
                return await service.send_control({"throttle": value})

            results = await asyncio.gather(*[send_control(0.1 * i) for i in range(5)])
            assert all(r is True for r in results)

            await service.stop()


class TestMockAdapterExtended:
    """Extended tests for _MockAdapter functionality"""

    @pytest.mark.asyncio
    async def test_mock_adapter_lifecycle(self):
        """Test mock adapter start/stop lifecycle"""
        adapter = _MockAdapter()
        assert adapter._running is False

        await adapter.start()
        assert adapter._running is True

        await adapter.stop()
        assert adapter._running is False

    @pytest.mark.asyncio
    async def test_mock_adapter_frame_operations(self):
        """Test mock adapter frame operations"""
        adapter = _MockAdapter()
        await adapter.start()

        # Test frame sending (should not raise)
        await adapter.send_frame(0x123, [0x01, 0x02], extended=True, channel="test")

        # Test frame iteration
        frame_count = 0
        async for frame in adapter.frames():
            frame_count += 1
            if frame_count >= 2:  # Test a couple iterations
                break

        await adapter.stop()

    @pytest.mark.asyncio
    async def test_mock_adapter_control_operations(self):
        """Test mock adapter control operations"""
        adapter = _MockAdapter()

        control_data = {"throttle": 0.5, "brake": 0.2}
        result = await adapter.send_control(control_data)
        assert result is True

    @pytest.mark.asyncio
    async def test_mock_adapter_subscription_callbacks(self):
        """Test mock adapter callback management"""
        adapter = _MockAdapter()

        # Test chassis subscription
        callback1 = Mock()
        result = await adapter.subscribe_to_chassis(callback1)
        assert result is True
        assert "chassis" in adapter._message_callbacks
        assert callback1 in adapter._message_callbacks["chassis"]

        # Test multiple callbacks for same channel
        callback2 = Mock()
        await adapter.subscribe_to_chassis(callback2)
        assert len(adapter._message_callbacks["chassis"]) == 2

        # Test localization subscription
        callback3 = Mock()
        result = await adapter.subscribe_to_localization(callback3)
        assert result is True
        assert "localization" in adapter._message_callbacks

        # Test control subscription
        callback4 = Mock()
        result = await adapter.subscribe_to_control(callback4)
        assert result is True
        assert "control" in adapter._message_callbacks

    @pytest.mark.asyncio
    async def test_mock_adapter_callback_invocation(self):
        """Test that callbacks are properly stored and can be invoked"""
        adapter = _MockAdapter()

        callback = Mock()
        await adapter.subscribe_to_chassis(callback)

        # Verify callback is stored
        assert "chassis" in adapter._message_callbacks
        assert callback in adapter._message_callbacks["chassis"]

        # Manually trigger callback (simulating what would happen in real implementation)
        for cb in adapter._message_callbacks["chassis"]:
            cb("test_channel", {"test": "data"})

        callback.assert_called_once_with("test_channel", {"test": "data"})


class TestCanServiceIntegration:
    """Integration tests for CanService with different scenarios"""

    @pytest.mark.asyncio
    async def test_can_service_full_workflow(self):
        """Test complete workflow with subscriptions and control"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()
            await service.start()

            # Create message queues for different channels
            chassis_queue = service.create_message_queue("chassis")
            localization_queue = service.create_message_queue("localization")
            control_queue = service.create_message_queue("control")

            # Set up subscriptions
            chassis_callback = Mock()
            localization_callback = Mock()
            control_callback = Mock()

            await service.subscribe_to_chassis(chassis_callback)
            await service.subscribe_to_localization(localization_callback)
            await service.subscribe_to_control(control_callback)

            # Send control commands
            control_commands = [
                {"throttle": 0.3, "brake": 0.0},
                {"throttle": 0.5, "brake": 0.0},
                {"throttle": 0.0, "brake": 0.8},
            ]

            for cmd in control_commands:
                result = await service.send_control(cmd)
                assert result is True

            # Verify queues exist and have correct properties
            assert chassis_queue.maxsize == 500  # Default size
            assert localization_queue.maxsize == 500
            assert control_queue.maxsize == 500

            # Test queue statistics
            chassis_stats = service.get_queue_stats("chassis")
            assert chassis_stats["dropped"] == 0
            assert chassis_stats["processed"] == 0

            await service.stop()

    @pytest.mark.asyncio
    async def test_can_service_queue_overflow_handling(self):
        """Test queue overflow handling"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Create a small queue for testing overflow
            small_queue = service.create_message_queue("test_overflow", maxsize=3)
            assert small_queue.maxsize == 3

            # Fill the queue
            for i in range(3):
                small_queue.put_nowait(f"message_{i}")

            # Verify queue is full
            assert small_queue.full() is True
            assert small_queue.qsize() == 3

            # Try to add another message (should raise QueueFull)
            with pytest.raises(asyncio.QueueFull):
                small_queue.put_nowait("overflow_message")

    @pytest.mark.asyncio
    async def test_can_service_multiple_queue_types(self):
        """Test creating and managing multiple different queue types"""
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Force mock"),
        ):
            service = CanService()

            # Create queues with different sizes
            queue_configs = [
                ("chassis", 100),
                ("localization", 200),
                ("control", 50),
                ("perception", 300),
                ("planning", 150),
            ]

            queues = {}
            for name, size in queue_configs:
                queue = service.create_message_queue(name, maxsize=size)
                queues[name] = queue
                assert queue.maxsize == size

            # Verify all queues are accessible
            for name, expected_size in queue_configs:
                retrieved_queue = service.get_message_queue(name)
                assert retrieved_queue is queues[name]
                assert retrieved_queue.maxsize == expected_size

                # Test stats for each queue
                stats = service.get_queue_stats(name)
                assert stats["dropped"] == 0
                assert stats["processed"] == 0

    @pytest.mark.asyncio
    async def test_can_service_adapter_fallback_behavior(self):
        """Test adapter fallback behavior when whl-can is unavailable"""
        # Test that the service gracefully falls back to mock adapter
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=ImportError("whl-can not available"),
        ):
            service = CanService()
            assert isinstance(service._adapter, _MockAdapter)

        # Test with different exception types
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=ModuleNotFoundError("No module named 'whl_can'"),
        ):
            service = CanService()
            assert isinstance(service._adapter, _MockAdapter)

        # Test with generic exception
        with patch(
            "websocket_bridge.can_service._WhlCanAdapter",
            side_effect=Exception("Generic error"),
        ):
            service = CanService()
            assert isinstance(service._adapter, _MockAdapter)
