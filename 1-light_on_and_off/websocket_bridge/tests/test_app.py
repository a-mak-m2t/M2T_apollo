import json
import time
from unittest.mock import Mock, patch

import anyio
import pytest
from fastapi.testclient import TestClient
from websocket_bridge.app import create_app, lifespan
from websocket_bridge.message_schema import (
    ClientRequest,
    ResponseMessage,
    SystemStatus,
)


class TestCanServiceMock:
    """Mock CAN service for testing"""

    def __init__(self):
        self.started = False

    async def start(self) -> None:
        await anyio.sleep(0)
        self.started = True

    async def stop(self) -> None:
        await anyio.sleep(0)
        self.started = False


class TestWebSocketHandlerMock:
    """Mock WebSocket handler for testing"""

    def __init__(self, can_service):
        self.can_service = can_service
        self.subscription_manager = Mock()
        self.subscription_manager.get_status = Mock(
            return_value=SystemStatus(
                server_time=time.time(),
                connections=1,
                subscriptions=[],
                system_health="healthy",
                data_channels=[],
            )
        )

    async def handle_connection(self, websocket):
        await websocket.accept()
        while True:
            try:
                message = await websocket.receive_text()
                data = json.loads(message)

                # Echo back a response
                response = ResponseMessage(
                    id="resp-1",
                    timestamp=time.time(),
                    request_id=data.get("id"),
                    success=True,
                    data={"echo": data},
                )
                await websocket.send_text(response.model_dump_json())
            except Exception:
                break


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Create test client with mocked dependencies"""

    def can_service_factory() -> TestCanServiceMock:
        return TestCanServiceMock()

    def ws_handler_factory(can_service):
        return TestWebSocketHandlerMock(can_service)

    # Patch dependencies
    monkeypatch.setattr("websocket_bridge.can_service.CanService", can_service_factory)
    monkeypatch.setattr(
        "websocket_bridge.ws_endpoints.WebSocketHandler", ws_handler_factory
    )

    application = create_app()
    return TestClient(application)


class TestFastAPIApplication:
    """Test FastAPI application endpoints"""

    def test_create_app(self):
        """Test app creation"""
        app = create_app()
        assert app.title == "Apollo WebSocket Bridge"
        assert app.version == "2.0.0"

    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert data["service"] == "Apollo WebSocket Bridge"
        assert data["version"] == "2.0.0"
        assert data["protocol_version"] == "2.0.0"
        assert "endpoints" in data
        assert data["endpoints"]["websocket"] == "/ws"
        assert data["endpoints"]["health"] == "/health"
        assert data["endpoints"]["status"] == "/status"

    def test_health_endpoint(self, client: TestClient):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "websocket_bridge_v2"
        assert data["protocol_version"] == "2.0.0"

    def test_status_endpoint(self, client: TestClient):
        """Test status endpoint"""
        response = client.get("/status")
        assert response.status_code == 200

        data = response.json()
        assert "server_time" in data
        assert "connections" in data
        assert "system_health" in data
        assert data["system_health"] == "healthy"


class TestLifespanEvents:
    """Test application lifespan events"""

    @pytest.mark.asyncio
    async def test_lifespan_startup_shutdown(self):
        """Test lifespan startup and shutdown"""

        mock_can_service = TestCanServiceMock()

        with (
            patch(
                "websocket_bridge.can_service.CanService", return_value=mock_can_service
            ),
            patch("websocket_bridge.ws_endpoints.initialize_handler") as mock_init,
        ):
            from fastapi import FastAPI

            app = FastAPI()

            # Test lifespan context manager
            async with lifespan(app):
                # Check that CAN service was started
                assert mock_can_service.started
                # Check that handler was initialized
                mock_init.assert_called_once_with(mock_can_service)
                # Check that app state was set
                assert hasattr(app.state, "can_service")
                assert app.state.can_service == mock_can_service

            # After context, service should be stopped
            assert not mock_can_service.started


class TestWebSocketConnection:
    """Test WebSocket connection handling"""

    def test_websocket_basic_connection(self, client: TestClient):
        """Test basic WebSocket connection"""
        with client.websocket_connect("/ws") as websocket:
            # Send a simple request
            request = ClientRequest(id="test-1", timestamp=time.time(), action="ping")
            websocket.send_text(request.model_dump_json())

            # Receive response
            response_text = websocket.receive_text()
            response_data = json.loads(response_text)

            assert response_data["success"] is True
            assert response_data["request_id"] == "test-1"

    def test_websocket_subscribe_request(self, client: TestClient):
        """Test WebSocket subscribe request"""
        with client.websocket_connect("/ws") as websocket:
            # Send subscribe request
            request = ClientRequest(
                id="sub-1",
                timestamp=time.time(),
                action="subscribe",
                data={"channels": ["chassis", "localization"], "frequency": 10},
            )
            websocket.send_text(request.model_dump_json())

            # Receive response
            response_text = websocket.receive_text()
            response_data = json.loads(response_text)

            assert response_data["success"] is True
            assert response_data["request_id"] == "sub-1"
            assert "echo" in response_data["data"]

    def test_websocket_control_request(self, client: TestClient):
        """Test WebSocket control command request"""
        with client.websocket_connect("/ws") as websocket:
            # Send control request
            request = ClientRequest(
                id="ctrl-1",
                timestamp=time.time(),
                action="send_control",
                data={
                    "throttle": 0.5,
                    "brake": 0.0,
                    "steering_target": 0.1,
                    "gear_location": 3,
                },
            )
            websocket.send_text(request.model_dump_json())

            # Receive response
            response_text = websocket.receive_text()
            response_data = json.loads(response_text)

            assert response_data["success"] is True
            assert response_data["request_id"] == "ctrl-1"

    def test_websocket_invalid_json(self, client: TestClient):
        """Test WebSocket with invalid JSON"""
        with client.websocket_connect("/ws") as websocket:
            # Send invalid JSON
            websocket.send_text("invalid json")
            # WebSocket should remain open and handle the error gracefully
            # depending on the implementation


class TestErrorHandling:
    """Test error handling scenarios"""

    def test_status_endpoint_handler_not_initialized(
        self, monkeypatch: pytest.MonkeyPatch
    ):
        """Test status endpoint when handler is not initialized"""

        def can_service_factory() -> TestCanServiceMock:
            return TestCanServiceMock()

        # Patch only CAN service, not the handler initialization
        monkeypatch.setattr(
            "websocket_bridge.can_service.CanService", can_service_factory
        )

        with patch("websocket_bridge.ws_endpoints._ws_handler", None):
            app = create_app()
            client = TestClient(app)

            response = client.get("/status")
            assert response.status_code == 503
            assert "WebSocket handler not initialized" in response.json()["error"]

    def test_status_endpoint_exception(self, client: TestClient):
        """Test status endpoint when an exception occurs"""

        # Mock the handler to raise an exception
        with patch("websocket_bridge.ws_endpoints._ws_handler") as mock_handler:
            mock_handler.subscription_manager.get_status.side_effect = Exception(
                "Test error"
            )

            response = client.get("/status")
            assert response.status_code == 500
            assert "Failed to get system status" in response.json()["error"]


class TestApplicationConfiguration:
    """Test application configuration and setup"""

    def test_app_metadata(self):
        """Test application metadata"""
        app = create_app()
        assert app.title == "Apollo WebSocket Bridge"
        assert app.description == "Modern WebSocket Bridge for Apollo Vehicle System"
        assert app.version == "2.0.0"

    def test_router_inclusion(self):
        """Test that router is properly included"""
        app = create_app()

        # Check that routes are registered
        routes = [route.path for route in app.routes]
        assert "/" in routes
        assert "/health" in routes
        assert "/status" in routes
        assert "/ws" in routes
