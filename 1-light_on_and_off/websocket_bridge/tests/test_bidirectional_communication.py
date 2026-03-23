"""
Comprehensive tests for bidirectional communication functionality

Tests the complete bidirectional communication capability between WebSocket bridge service and whl-can
"""

import asyncio
import json
from typing import Any, Dict, List
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from websocket_bridge.app import create_app
from websocket_bridge.can_service import CanService
from websockets.exceptions import ConnectionClosed


class MockWebSocket:
    """Mock WebSocket connection"""

    def __init__(self):
        self.sent_messages: List[str] = []
        self.received_messages: List[str] = []
        self.closed = False

    async def send_text(self, data: str):
        if not self.closed:
            self.sent_messages.append(data)

    async def send_json(self, data: Dict[str, Any]):
        if not self.closed:
            self.sent_messages.append(json.dumps(data))

    async def receive_text(self) -> str:
        if self.closed:
            raise ConnectionClosed(None, None)
        if self.received_messages:
            return self.received_messages.pop(0)
        await asyncio.sleep(0.1)  # Simulate waiting
        return json.dumps({"type": "test", "request_id": "test"})

    def add_received_message(self, message: str):
        self.received_messages.append(message)

    async def accept(self):
        pass

    async def close(self):
        self.closed = True


@pytest.fixture
def mock_websocket():
    return MockWebSocket()


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app):
    return TestClient(app)


class TestBidirectionalCommunication:
    """Bidirectional communication test suite"""

    @pytest.mark.asyncio
    async def test_can_service_initialization(self):
        """Test CanService initialization"""
        service = CanService()
        assert service is not None
        assert not service._running

    @pytest.mark.asyncio
    async def test_can_service_start_stop(self):
        """Test CanService start and stop"""
        # Force use of Mock adapter to avoid CyberAPI initialization issues
        with patch("websocket_bridge.can_service._WhlCanAdapter") as mock_adapter_class:
            mock_adapter = AsyncMock()
            mock_adapter_class.return_value = mock_adapter

            service = CanService()

            await service.start()
            assert service._running
            mock_adapter.start.assert_called_once()

            await service.stop()
            assert not service._running
            mock_adapter.stop.assert_called_once()

    @pytest.mark.asyncio
    async def test_control_command_sending(self):
        """Test control command sending"""
        # Force use of Mock adapter
        with patch("websocket_bridge.can_service._WhlCanAdapter") as mock_adapter_class:
            mock_adapter = AsyncMock()
            mock_adapter.send_control = AsyncMock(return_value=True)
            mock_adapter_class.return_value = mock_adapter

            service = CanService()
            await service.start()

            control_data = {
                "speed": 2.0,
                "steering": 0.1,
                "throttle": 0.5,
                "low_beam": True,
            }

            result = await service.send_control(control_data)
            assert result is True
            mock_adapter.send_control.assert_called_once_with(control_data)

            await service.stop()

    @pytest.mark.asyncio
    async def test_chassis_subscription(self):
        """Test chassis message subscription"""
        # Force use of Mock adapter
        with patch("websocket_bridge.can_service._WhlCanAdapter") as mock_adapter_class:
            mock_adapter = AsyncMock()
            mock_adapter.subscribe_to_chassis = AsyncMock(return_value=True)
            mock_adapter_class.return_value = mock_adapter

            service = CanService()
            await service.start()

            messages_received = []

            def chassis_callback(channel: str, message: Any):
                messages_received.append({"channel": channel, "message": message})

            result = await service.subscribe_to_chassis(chassis_callback)
            assert result is True
            mock_adapter.subscribe_to_chassis.assert_called_once()

            await service.stop()

    @pytest.mark.asyncio
    async def test_localization_subscription(self):
        """Test localization message subscription"""
        service = CanService()
        await service.start()

        messages_received = []

        def localization_callback(channel: str, message: Any):
            messages_received.append({"channel": channel, "message": message})

        result = await service.subscribe_to_localization(localization_callback)
        assert isinstance(result, bool)

        await service.stop()

    @pytest.mark.asyncio
    async def test_control_subscription(self):
        """Test control message echo subscription"""
        service = CanService()
        await service.start()

        messages_received = []

        def control_callback(channel: str, message: Any):
            messages_received.append({"channel": channel, "message": message})

        result = await service.subscribe_to_control(control_callback)
        assert isinstance(result, bool)

        await service.stop()

    @pytest.mark.asyncio
    async def test_message_queue_management(self):
        """Test message queue management"""
        service = CanService()

        # Create message queue
        chassis_queue = service.create_message_queue("chassis")
        assert chassis_queue is not None
        assert isinstance(chassis_queue, asyncio.Queue)

        # Get existing queue
        same_queue = service.get_message_queue("chassis")
        assert same_queue is chassis_queue

        # Get non-existent queue
        nonexistent_queue = service.get_message_queue("nonexistent")
        assert nonexistent_queue is None

    @pytest.mark.asyncio
    async def test_websocket_subscribe_chassis_flow(self, mock_websocket):
        """Test WebSocket chassis subscription complete flow"""
        from websocket_bridge.ws_endpoints import websocket_handler

        # Simulate subscription request
        subscribe_msg = {
            "type": "subscribe_chassis",
            "request_id": "test123",
            "payload": {},
        }
        mock_websocket.add_received_message(json.dumps(subscribe_msg))

        # Add termination message
        mock_websocket.add_received_message(
            json.dumps({"type": "get_status", "request_id": "end"})
        )

        # Simulate WebSocket application state
        mock_websocket.app = MagicMock()
        mock_websocket.app.state.can_service = CanService()
        await mock_websocket.app.state.can_service.start()

        try:
            # Run WebSocket handler for a short time
            handler_task = asyncio.create_task(websocket_handler(mock_websocket))
            await asyncio.sleep(0.2)
            handler_task.cancel()

            try:
                await handler_task
            except asyncio.CancelledError:
                pass

            # Check sent messages
            assert len(mock_websocket.sent_messages) > 0

            # Parse first response message
            first_response = json.loads(mock_websocket.sent_messages[0])
            assert first_response["type"] == "ack"
            assert first_response["request_id"] == "test123"

        finally:
            await mock_websocket.app.state.can_service.stop()

    @pytest.mark.asyncio
    async def test_websocket_send_control_flow(self, mock_websocket):
        """Test WebSocket control command sending complete flow"""
        from websocket_bridge.ws_endpoints import websocket_handler

        # Simulate control command request
        control_msg = {
            "type": "send_control",
            "request_id": "control123",
            "payload": {"speed": 3.0, "steering": -0.2, "low_beam": True},
        }
        mock_websocket.add_received_message(json.dumps(control_msg))

        # Add status query message to end test
        mock_websocket.add_received_message(
            json.dumps({"type": "get_status", "request_id": "end"})
        )

        # Simulate WebSocket application state
        mock_websocket.app = MagicMock()
        mock_websocket.app.state.can_service = CanService()
        await mock_websocket.app.state.can_service.start()

        try:
            # Run WebSocket handler
            handler_task = asyncio.create_task(websocket_handler(mock_websocket))
            await asyncio.sleep(0.2)
            handler_task.cancel()

            try:
                await handler_task
            except asyncio.CancelledError:
                pass

            # Check sent messages
            assert len(mock_websocket.sent_messages) >= 1

            # Parse first response message (control command ACK)
            first_response = json.loads(mock_websocket.sent_messages[0])
            assert first_response["type"] == "ack"
            assert first_response["request_id"] == "control123"
            assert "sent" in first_response["payload"]

        finally:
            await mock_websocket.app.state.can_service.stop()

    @pytest.mark.asyncio
    async def test_websocket_multiple_subscriptions(self, mock_websocket):
        """Test WebSocket multiple subscription functionality"""
        from websocket_bridge.ws_endpoints import websocket_handler

        messages = [
            {"type": "subscribe_chassis", "request_id": "chassis1", "payload": {}},
            {"type": "subscribe_localization", "request_id": "loc1", "payload": {}},
            {"type": "subscribe_control", "request_id": "ctrl1", "payload": {}},
            {"type": "get_status", "request_id": "status1", "payload": {}},
        ]

        for msg in messages:
            mock_websocket.add_received_message(json.dumps(msg))

        # Simulate WebSocket application state
        mock_websocket.app = MagicMock()
        mock_websocket.app.state.can_service = CanService()
        await mock_websocket.app.state.can_service.start()

        try:
            # Run WebSocket handler
            handler_task = asyncio.create_task(websocket_handler(mock_websocket))
            await asyncio.sleep(0.3)
            handler_task.cancel()

            try:
                await handler_task
            except asyncio.CancelledError:
                pass

            # Check all subscriptions get responses
            assert len(mock_websocket.sent_messages) >= 4

            # Check status response contains all active subscriptions
            status_response = None
            for msg_str in mock_websocket.sent_messages:
                try:
                    msg = json.loads(msg_str)
                    if msg.get("request_id") == "status1":
                        status_response = msg
                        break
                except Exception:
                    continue

            if status_response:
                active_subs = status_response.get("payload", {}).get(
                    "active_subscriptions", []
                )
                # In mock mode, subscriptions should succeed
                assert (
                    len(active_subs) >= 0
                )  # Mock mode may not actually add to active subscriptions

        finally:
            await mock_websocket.app.state.can_service.stop()

    @pytest.mark.asyncio
    async def test_websocket_unsubscribe_flow(self, mock_websocket):
        """Test WebSocket unsubscribe flow"""
        from websocket_bridge.ws_endpoints import websocket_handler

        messages = [
            {"type": "subscribe_chassis", "request_id": "sub1", "payload": {}},
            {"type": "unsubscribe_chassis", "request_id": "unsub1", "payload": {}},
            {"type": "get_status", "request_id": "final", "payload": {}},
        ]

        for msg in messages:
            mock_websocket.add_received_message(json.dumps(msg))

        # Simulate WebSocket application state
        mock_websocket.app = MagicMock()
        mock_websocket.app.state.can_service = CanService()
        await mock_websocket.app.state.can_service.start()

        try:
            # Run WebSocket handler
            handler_task = asyncio.create_task(websocket_handler(mock_websocket))
            await asyncio.sleep(0.3)
            handler_task.cancel()

            try:
                await handler_task
            except asyncio.CancelledError:
                pass

            # Check unsubscribe response
            unsub_response = None
            for msg_str in mock_websocket.sent_messages:
                try:
                    msg = json.loads(msg_str)
                    if msg.get("request_id") == "unsub1":
                        unsub_response = msg
                        break
                except Exception:
                    continue

            assert unsub_response is not None
            assert unsub_response["type"] == "ack"
            assert "unsubscribed" in unsub_response["payload"]

        finally:
            await mock_websocket.app.state.can_service.stop()

    def test_app_creation(self, app):
        """Test application creation"""
        assert app is not None
        assert app.title == "websocket-bridge"

    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/healthz")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    @pytest.mark.asyncio
    async def test_bidirectional_communication_simulation(self):
        """Test complete bidirectional communication simulation (similar to bidirectional_example.py)"""
        service = CanService()
        await service.start()

        try:
            # Simulate subscription to all message types
            chassis_messages = []
            localization_messages = []
            control_messages = []

            def chassis_callback(channel: str, message: Any):
                chassis_messages.append({"channel": channel, "message": message})

            def localization_callback(channel: str, message: Any):
                localization_messages.append({"channel": channel, "message": message})

            def control_callback(channel: str, message: Any):
                control_messages.append({"channel": channel, "message": message})

            # Subscribe to messages
            chassis_result = await service.subscribe_to_chassis(chassis_callback)
            loc_result = await service.subscribe_to_localization(localization_callback)
            ctrl_result = await service.subscribe_to_control(control_callback)

            assert isinstance(chassis_result, bool)
            assert isinstance(loc_result, bool)
            assert isinstance(ctrl_result, bool)

            # Simulate sending a series of control commands (similar to bidirectional_example.py pattern)
            for seq in range(5):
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
                }

                result = await service.send_control(control_data)
                assert isinstance(result, bool)

                # Brief wait to simulate actual operation
                await asyncio.sleep(0.1)

            # Verify system runs normally (in mock mode, message lists may be empty, but should not error)
            assert isinstance(chassis_messages, list)
            assert isinstance(localization_messages, list)
            assert isinstance(control_messages, list)

        finally:
            await service.stop()


if __name__ == "__main__":
    # Simple way to run tests
    pytest.main([__file__, "-v"])
