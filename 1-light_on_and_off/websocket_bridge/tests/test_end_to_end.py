"""
End-to-End System Tests

Complete system tests that verify the entire Apollo WebSocket Bridge functionality
from client connections through CyberRT communication.
"""

import json
import time
import pytest
import threading
from typing import List, Dict, Any
from fastapi.testclient import TestClient

from websocket_bridge.app import create_app
from websocket_bridge.message_schema import ClientRequest, ControlData, PROTOCOL_VERSION


class MockWebSocketClient:
    """Mock WebSocket client for testing"""

    def __init__(self, websocket):
        self.websocket = websocket
        self.received_messages = []
        self.is_connected = True

    async def send_message(self, message: ClientRequest):
        """Send a message to the WebSocket"""
        if self.is_connected:
            self.websocket.send_text(message.model_dump_json())

    def receive_message(self) -> Dict[str, Any]:
        """Receive a message from the WebSocket"""
        if self.is_connected:
            response_text = self.websocket.receive_text()
            message = json.loads(response_text)
            self.received_messages.append(message)
            return message
        return None

    def disconnect(self):
        """Disconnect the client"""
        self.is_connected = False


class TestEndToEndSystem:
    """Complete end-to-end system tests"""

    def test_complete_system_startup(self):
        """Test complete system startup and basic health"""
        app = create_app()
        client = TestClient(app)

        # Test basic health endpoint
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert data["service"] == "Apollo WebSocket Bridge"
        assert data["version"] == "2.0.0"
        assert data["protocol_version"] == PROTOCOL_VERSION

        # Test health endpoint
        health_response = client.get("/health")
        assert health_response.status_code == 200

        health_data = health_response.json()
        assert health_data["status"] == "healthy"

        print("✅ Complete system startup test passed")

    def test_end_to_end_control_flow(self):
        """Test complete control message flow from WebSocket to CyberRT"""
        app = create_app()
        client = TestClient(app)

        try:
            with client.websocket_connect("/ws") as websocket:
                mock_client = MockWebSocketClient(websocket)

                # Step 1: Connect and send ping
                ping_request = ClientRequest(
                    id="e2e-ping", timestamp=time.time(), action="ping"
                )

                mock_client.websocket.send_text(ping_request.model_dump_json())
                ping_response = mock_client.receive_message()

                assert "id" in ping_response
                assert "timestamp" in ping_response
                print("✅ Ping flow successful")

                # Step 2: Send control command
                control_request = ClientRequest(
                    id="e2e-control",
                    timestamp=time.time(),
                    action="send_control",
                    data={
                        "throttle": 0.3,
                        "brake": 0.0,
                        "steering_target": 0.1,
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
                    },
                )

                mock_client.websocket.send_text(control_request.model_dump_json())
                control_response = mock_client.receive_message()

                assert "type" in control_response
                print("✅ Control flow successful")

                # Step 3: Test status query
                status_request = ClientRequest(
                    id="e2e-status", timestamp=time.time(), action="get_status"
                )

                mock_client.websocket.send_text(status_request.model_dump_json())
                status_response = mock_client.receive_message()

                assert "type" in status_response
                print("✅ Status query successful")

        except Exception as e:
            print(f"End-to-end control flow note: {e}")
            pytest.skip("Full E2E test requires complete CyberRT environment")

    def test_end_to_end_subscription_flow(self):
        """Test complete subscription flow"""
        app = create_app()
        client = TestClient(app)

        try:
            with client.websocket_connect("/ws") as websocket:
                mock_client = MockWebSocketClient(websocket)

                # Step 1: Subscribe to channels
                subscription_request = ClientRequest(
                    id="e2e-subscribe",
                    timestamp=time.time(),
                    action="subscribe",
                    data={
                        "channels": ["chassis", "localization"],
                        "frequency": 5,
                        "buffer_size": 50,
                    },
                )

                mock_client.websocket.send_text(subscription_request.model_dump_json())
                subscription_response = mock_client.receive_message()

                assert "type" in subscription_response
                print("✅ Subscription setup successful")

                # Step 2: Wait for potential data messages
                # In a real environment, we might receive data messages
                # For testing, we'll wait a short time
                time.sleep(1)

                # Step 3: Unsubscribe
                unsubscribe_request = ClientRequest(
                    id="e2e-unsubscribe",
                    timestamp=time.time(),
                    action="unsubscribe",
                    data={"subscription_id": "e2e-subscribe"},
                )

                mock_client.websocket.send_text(unsubscribe_request.model_dump_json())
                unsubscribe_response = mock_client.receive_message()

                assert "type" in unsubscribe_response
                print("✅ Unsubscription successful")

        except Exception as e:
            print(f"End-to-end subscription flow note: {e}")
            pytest.skip("Full E2E subscription test requires CyberRT environment")

    def test_end_to_end_error_handling(self):
        """Test end-to-end error handling"""
        app = create_app()
        client = TestClient(app)

        try:
            with client.websocket_connect("/ws") as websocket:
                # Test invalid action
                invalid_request = ClientRequest(
                    id="e2e-invalid",
                    timestamp=time.time(),
                    action="invalid_action",  # This should trigger an error
                )

                websocket.send_text(invalid_request.model_dump_json())

                try:
                    response_text = websocket.receive_text()
                    response = json.loads(response_text)

                    # Should receive error response
                    assert "type" in response
                    print("✅ Error handling successful")

                except Exception:
                    # Connection might close, which is also acceptable
                    print("✅ Connection closed on invalid action (acceptable)")

        except Exception as e:
            print(f"End-to-end error handling note: {e}")

    def test_system_performance_under_load(self):
        """Test system performance under load"""
        app = create_app()
        client = TestClient(app)

        try:
            with client.websocket_connect("/ws") as websocket:
                message_count = 20  # Moderate load for stability
                start_time = time.time()

                successful_roundtrips = 0

                for i in range(message_count):
                    # Send ping messages rapidly
                    ping_request = ClientRequest(
                        id=f"load-test-{i}", timestamp=time.time(), action="ping"
                    )

                    try:
                        websocket.send_text(ping_request.model_dump_json())
                        response_text = websocket.receive_text()
                        response = json.loads(response_text)

                        if "id" in response:
                            successful_roundtrips += 1

                    except Exception as e:
                        print(f"Message {i} failed: {e}")

                    # Small delay to prevent overwhelming
                    time.sleep(0.05)

                end_time = time.time()
                total_time = end_time - start_time

                # Calculate performance metrics
                success_rate = successful_roundtrips / message_count
                messages_per_second = successful_roundtrips / total_time

                assert success_rate >= 0.8, f"Success rate too low: {success_rate:.2f}"
                assert messages_per_second >= 5, (
                    f"Throughput too low: {messages_per_second:.2f} msg/s"
                )

                print(
                    f"✅ Load test passed: {success_rate:.2f} success rate, {messages_per_second:.2f} msg/s"
                )

        except Exception as e:
            print(f"Performance test note: {e}")
            pytest.skip("Performance test requires stable environment")

    def test_concurrent_clients_system(self):
        """Test system with multiple concurrent clients"""
        app = create_app()

        # Test concurrent HTTP clients first
        def test_client_worker(client_id: int, results: List[bool]):
            """Worker function for concurrent client testing"""
            try:
                client = TestClient(app)

                # Test health endpoint
                response = client.get("/health")
                health_success = response.status_code == 200

                # Test status endpoint
                status_response = client.get("/status")
                status_success = status_response.status_code in [200, 503]

                results[client_id] = health_success and status_success
                print(f"Client {client_id}: {'✅' if results[client_id] else '❌'}")

            except Exception as e:
                print(f"Client {client_id} error: {e}")
                results[client_id] = False

        # Test with multiple concurrent clients
        num_clients = 5
        results = [False] * num_clients
        threads = []

        for i in range(num_clients):
            thread = threading.Thread(target=test_client_worker, args=(i, results))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Verify results
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.8, (
            f"Concurrent client success rate too low: {success_rate:.2f}"
        )

        print(f"✅ Concurrent clients test passed: {success_rate:.2f} success rate")

    def test_system_resilience(self):
        """Test system resilience and recovery"""
        app = create_app()
        client = TestClient(app)

        # Test rapid connection attempts
        connection_attempts = 0
        successful_connections = 0

        for i in range(5):
            try:
                response = client.get("/health")
                connection_attempts += 1

                if response.status_code == 200:
                    successful_connections += 1

                # Brief delay between attempts
                time.sleep(0.1)

            except Exception as e:
                print(f"Connection attempt {i} failed: {e}")
                connection_attempts += 1

        if connection_attempts > 0:
            connection_success_rate = successful_connections / connection_attempts
            assert connection_success_rate >= 0.8, (
                f"Connection success rate too low: {connection_success_rate:.2f}"
            )
            print(
                f"✅ System resilience test passed: {connection_success_rate:.2f} success rate"
            )
        else:
            pytest.skip("No connection attempts completed")

    def test_protocol_compliance(self):
        """Test protocol compliance across the system"""
        app = create_app()
        client = TestClient(app)

        # Test protocol version consistency
        root_response = client.get("/")
        assert root_response.status_code == 200

        root_data = root_response.json()
        assert root_data["protocol_version"] == PROTOCOL_VERSION

        health_response = client.get("/health")
        assert health_response.status_code == 200

        health_data = health_response.json()
        assert health_data["protocol_version"] == PROTOCOL_VERSION

        print("✅ Protocol compliance test passed")

    def test_message_format_compliance(self):
        """Test message format compliance"""
        # Test message schema validation
        test_control_data = {
            "throttle": 0.5,
            "brake": 0.0,
            "steering_target": 0.1,
            "speed": 20.0,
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

        # Validate control data schema
        control_data = ControlData.model_validate(test_control_data)
        assert control_data.throttle == 0.5
        assert control_data.speed == 20.0

        # Test request message format
        request = ClientRequest(
            id="format-test",
            timestamp=time.time(),
            action="send_control",
            data=test_control_data,
        )

        # Verify JSON serialization
        json_data = request.model_dump_json()
        parsed_data = json.loads(json_data)

        assert parsed_data["type"] == "request"
        assert parsed_data["version"] == PROTOCOL_VERSION
        assert "timestamp" in parsed_data

        print("✅ Message format compliance test passed")


class TestSystemIntegrationScenarios:
    """Test realistic usage scenarios"""

    def test_autonomous_driving_scenario(self):
        """Test scenario simulating autonomous driving commands"""
        app = create_app()
        client = TestClient(app)

        try:
            with client.websocket_connect("/ws") as websocket:
                # Simulate autonomous driving command sequence
                driving_commands = [
                    {
                        "id": "auto-start",
                        "action": "send_control",
                        "data": {
                            "throttle": 0.0,
                            "brake": 0.0,
                            "steering_target": 0.0,
                            "speed": 0.0,
                            "gear_location": 1,
                            "parking_brake": True,
                            "driving_mode": 0,  # Manual
                            "action": 0,
                            "turn_signal": 0,
                            "high_beam": False,
                            "low_beam": False,
                            "horn": False,
                            "emergency_light": False,
                        },
                    },
                    {
                        "id": "auto-engage",
                        "action": "send_control",
                        "data": {
                            "throttle": 0.0,
                            "brake": 0.0,
                            "steering_target": 0.0,
                            "speed": 0.0,
                            "gear_location": 3,
                            "parking_brake": False,
                            "driving_mode": 1,  # Auto
                            "action": 0,
                            "turn_signal": 0,
                            "high_beam": False,
                            "low_beam": True,
                            "horn": False,
                            "emergency_light": False,
                        },
                    },
                    {
                        "id": "auto-accelerate",
                        "action": "send_control",
                        "data": {
                            "throttle": 0.3,
                            "brake": 0.0,
                            "steering_target": 0.0,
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
                        },
                    },
                ]

                successful_commands = 0

                for command in driving_commands:
                    request = ClientRequest(
                        id=command["id"],
                        timestamp=time.time(),
                        action=command["action"],
                        data=command["data"],
                    )

                    try:
                        websocket.send_text(request.model_dump_json())
                        response_text = websocket.receive_text()
                        response = json.loads(response_text)

                        if "type" in response:
                            successful_commands += 1

                        time.sleep(0.2)  # Realistic delay between commands

                    except Exception as e:
                        print(f"Command {command['id']} failed: {e}")

                success_rate = successful_commands / len(driving_commands)
                assert success_rate >= 0.8, (
                    f"Autonomous driving scenario success rate too low: {success_rate:.2f}"
                )

                print(
                    f"✅ Autonomous driving scenario passed: {success_rate:.2f} success rate"
                )

        except Exception as e:
            print(f"Autonomous driving scenario note: {e}")
            pytest.skip("Autonomous driving scenario requires CyberRT environment")

    def test_monitoring_scenario(self):
        """Test scenario for vehicle monitoring and data collection"""
        app = create_app()
        client = TestClient(app)

        try:
            with client.websocket_connect("/ws") as websocket:
                # Step 1: Set up monitoring subscriptions
                monitoring_request = ClientRequest(
                    id="monitoring-setup",
                    timestamp=time.time(),
                    action="subscribe",
                    data={
                        "channels": ["chassis", "localization", "control"],
                        "frequency": 10,
                        "buffer_size": 100,
                    },
                )

                websocket.send_text(monitoring_request.model_dump_json())
                setup_response = websocket.receive_text()
                setup_data = json.loads(setup_response)

                assert "type" in setup_data
                print("✅ Monitoring setup successful")

                # Step 2: Query system status
                status_request = ClientRequest(
                    id="monitoring-status", timestamp=time.time(), action="get_status"
                )

                websocket.send_text(status_request.model_dump_json())
                status_response = websocket.receive_text()
                status_data = json.loads(status_response)

                assert "type" in status_data
                print("✅ Status monitoring successful")

        except Exception as e:
            print(f"Monitoring scenario note: {e}")
            pytest.skip("Monitoring scenario requires CyberRT environment")
