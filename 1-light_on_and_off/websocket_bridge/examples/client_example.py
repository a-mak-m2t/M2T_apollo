#!/usr/bin/env python3
"""
Modern WebSocket Bridge Client Example
Using new unified protocol for bidirectional communication
"""

import asyncio
import json
import logging
import time
import uuid
from typing import Any, Dict

import websockets

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(name)s: %(message)s",
)
logger = logging.getLogger("examples.client_v2")


class ModernWebSocketClient:
    """Modern WebSocket client using unified protocol"""

    def __init__(self, uri: str = "ws://localhost:8080/ws"):
        self.uri = uri
        self.websocket = None
        self.running = False
        self.subscription_id = None
        # Map request_id -> asyncio.Future to correlate responses
        self.pending_requests: Dict[str, asyncio.Future] = {}
        # Per-channel queues to confirm server push after sending
        self.channel_queues: Dict[str, asyncio.Queue] = {
            "chassis": asyncio.Queue(maxsize=100),
            "localization": asyncio.Queue(maxsize=100),
            "control": asyncio.Queue(maxsize=100),
        }

    async def connect(self):
        """Connect to WebSocket server"""
        try:
            self.websocket = await websockets.connect(self.uri)
            self.running = True
            logger.info(f"Connected to {self.uri}")

            # Send connection request
            await self.send_request("connect", {})
        except Exception as e:
            logger.error(f"Failed to connect to {self.uri}: {e}")
            raise

    async def disconnect(self):
        """Disconnect from server"""
        self.running = False
        if self.websocket:
            await self.websocket.close()
            logger.info("Disconnected from WebSocket server")

    async def send_request(self, action: str, data: Dict[str, Any] = None) -> str:
        """Send request message"""
        if not self.websocket:
            raise RuntimeError("Not connected to WebSocket server")

        request_id = str(uuid.uuid4())
        message = {
            "id": request_id,
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": action,
            "data": data or {},
        }

        # Prepare a future to await the response for this request
        loop = asyncio.get_running_loop()
        self.pending_requests[request_id] = loop.create_future()
        await self.websocket.send(json.dumps(message))
        logger.debug(f"Sent {action} request with ID: {request_id}")
        return request_id

    async def wait_for_response(
        self, request_id: str, timeout: float = 3.0
    ) -> Dict[str, Any]:
        """Wait for server response correlated by request_id"""
        future = self.pending_requests.get(request_id)
        if future is None:
            raise RuntimeError(f"No pending request for ID: {request_id}")
        try:
            result = await asyncio.wait_for(future, timeout=timeout)
            return result
        finally:
            # Clean up regardless of success/timeout
            self.pending_requests.pop(request_id, None)

    async def send_request_and_wait(
        self, action: str, data: Dict[str, Any] = None, timeout: float = 3.0
    ) -> Dict[str, Any]:
        """Send a request and wait for its response with timeout"""
        request_id = await self.send_request(action, data)
        return await self.wait_for_response(request_id, timeout)

    async def receive_messages(self):
        """Receive and process server messages"""
        if not self.websocket:
            raise RuntimeError("Not connected to WebSocket server")

        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    await self._handle_message(data)
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse message: {e}")
                except Exception as e:
                    logger.error(f"Error handling message: {e}")
        except websockets.exceptions.ConnectionClosed:
            logger.info("WebSocket connection closed")
        except Exception as e:
            logger.error(f"Error receiving messages: {e}")

    async def _handle_message(self, data: Dict[str, Any]):
        """Handle received messages"""
        msg_type = data.get("type")

        if msg_type == "response":
            await self._handle_response(data)
        elif msg_type == "data":
            await self._handle_data_message(data)
        elif msg_type == "error":
            await self._handle_error_message(data)
        elif msg_type == "event":
            await self._handle_event_message(data)
        else:
            logger.debug(f"Received unknown message type: {msg_type}")

    async def _handle_response(self, data: Dict[str, Any]):
        """Handle response messages"""
        success = data.get("success", False)
        response_data = data.get("data", {})
        request_id = data.get("id")

        if success:
            logger.info(f"Request successful: {response_data}")
        else:
            error = data.get("error", "Unknown error")
            logger.error(f"Request failed: {error}")

        # Resolve pending waiter if present
        if request_id and request_id in self.pending_requests:
            future = self.pending_requests.get(request_id)
            if future and not future.done():
                future.set_result(
                    {
                        "success": success,
                        "data": response_data,
                        "error": data.get("error"),
                    }
                )

    async def _handle_data_message(self, data: Dict[str, Any]):
        """Handle data messages"""
        channel = data.get("channel")
        vehicle_data = data.get("data", {})

        # Push to per-channel queue for confirmation waiters
        if channel in self.channel_queues:
            try:
                await self.channel_queues[channel].put(
                    {"channel": channel, "data": vehicle_data, "timestamp": time.time()}
                )
            except Exception:
                pass

        if channel == "chassis" and "chassis" in vehicle_data:
            chassis = vehicle_data["chassis"]
            logger.info(
                f"Chassis: Speed={chassis.get('speed_mps', 0):.2f}m/s, "
                f"Steering={chassis.get('steering_percentage', 0):.1f}%, "
                f"Gear={chassis.get('gear_location', 0)}"
            )

        elif channel == "localization" and "localization" in vehicle_data:
            loc = vehicle_data["localization"]
            logger.info(
                f"Position: ({loc.get('position_x', 0):.2f}, {loc.get('position_y', 0):.2f}), "
                f"Heading={loc.get('heading', 0):.3f}rad"
            )

        elif channel == "control" and "control" in vehicle_data:
            ctrl = vehicle_data["control"]
            logger.info(
                f"Control: Speed={ctrl.get('speed', 0):.2f}m/s, "
                f"Throttle={ctrl.get('throttle', 0):.2f}, "
                f"Brake={ctrl.get('brake', 0):.2f}"
            )

    async def _handle_error_message(self, data: Dict[str, Any]):
        """Handle error messages"""
        code = data.get("code", "UNKNOWN")
        message = data.get("message", "No message")
        logger.error(f"Server error [{code}]: {message}")

    async def _handle_event_message(self, data: Dict[str, Any]):
        """Handle event messages"""
        event = data.get("event")
        event_data = data.get("data", {})

        if event == "connection_established":
            logger.info("Connection established successfully")
        elif event == "subscription_started":
            logger.info(f"Subscription started: {event_data}")
        elif event == "heartbeat":
            logger.debug("Heartbeat received")
        else:
            logger.info(f"Event [{event}]: {event_data}")

    async def subscribe_to_vehicle_data(self):
        """Subscribe to vehicle data"""
        subscription_config = {
            "subscription_id": str(uuid.uuid4()),
            "channels": ["chassis", "localization", "control"],
            "frequency": 30,  # 30Hz
            "buffer_size": 1000,
            "priority": "high",
        }

        request_id = await self.send_request("subscribe", subscription_config)
        self.subscription_id = subscription_config["subscription_id"]
        logger.info(f"Subscribed to vehicle data (Request ID: {request_id})")

    async def unsubscribe_from_vehicle_data(self):
        """Unsubscribe from vehicle data"""
        if self.subscription_id:
            request_id = await self.send_request(
                "unsubscribe", {"subscription_id": self.subscription_id}
            )
            logger.info(f"Unsubscribed from vehicle data (Request ID: {request_id})")
            self.subscription_id = None

    async def send_control_command(self, control_data: Dict[str, Any]):
        """Send control command"""
        request_id = await self.send_request("send_control", control_data)
        logger.info(f"Sent control command (Request ID: {request_id}): {control_data}")

    async def send_control_and_confirm(
        self,
        control_data: Dict[str, Any],
        response_timeout: float = 3.0,
        data_timeout: float = 2.0,
    ) -> Dict[str, Any]:
        """Send control, wait for response ack and next control data push"""
        # Send and wait for the response ack
        response = await self.send_request_and_wait(
            "send_control", control_data, timeout=response_timeout
        )
        # Then wait for at least one control data push as confirmation of server push
        control_push = await self.wait_for_channel_data("control", timeout=data_timeout)
        logger.info("Confirmed control push from server")
        return {"response": response, "control_data": control_push}

    async def wait_for_channel_data(
        self, channel: str, timeout: float = 2.0
    ) -> Dict[str, Any]:
        """Wait for next data message from a channel"""
        if channel not in self.channel_queues:
            raise ValueError(f"Unknown channel: {channel}")
        return await asyncio.wait_for(
            self.channel_queues[channel].get(), timeout=timeout
        )

    async def get_system_status(self):
        """Get system status"""
        request_id = await self.send_request("get_status")
        logger.info(f"Requested system status (Request ID: {request_id})")

    async def ping_server(self):
        """Send heartbeat"""
        request_id = await self.send_request("ping")
        logger.debug(f"Ping sent (Request ID: {request_id})")


async def demo_full_protocol():
    """Full protocol demonstration"""
    client = ModernWebSocketClient()

    try:
        # Connect to server
        await client.connect()

        # Get system status
        await client.get_system_status()
        await asyncio.sleep(1)

        # Subscribe to vehicle data
        await client.subscribe_to_vehicle_data()
        await asyncio.sleep(1)

        # Start message receiving task
        receive_task = asyncio.create_task(client.receive_messages())

        # Send a series of control commands
        control_commands = [
            {
                "throttle": 0.1,
                "speed": 2.0,
                "steering_target": 0.0,
                "brake": 0.0,
                "gear_location": 4,  # D gear
                "parking_brake": False,
                "driving_mode": 1,
                "action": 0,
                "turn_signal": 0,
                "high_beam": False,
                "low_beam": True,
                "horn": False,
                "emergency_light": False,
            },
            {
                "throttle": 0.2,
                "speed": 5.0,
                "steering_target": 0.1,
                "brake": 0.0,
                "gear_location": 4,
                "parking_brake": False,
                "driving_mode": 1,
                "action": 0,
                "turn_signal": 1,  # Left turn
                "high_beam": False,
                "low_beam": True,
                "horn": False,
                "emergency_light": False,
            },
            {
                "throttle": 0.0,
                "speed": 0.0,
                "steering_target": 0.0,
                "brake": 1.0,
                "gear_location": 1,  # P gear
                "parking_brake": True,
                "driving_mode": 0,
                "action": 0,
                "turn_signal": 0,
                "high_beam": False,
                "low_beam": True,
                "horn": False,
                "emergency_light": True,  # Emergency lights
            },
        ]

        logger.info("Starting control command sequence...")
        for i, cmd in enumerate(control_commands):
            logger.info(f"Sending command {i + 1}/{len(control_commands)}")
            await client.send_control_command(cmd)
            await asyncio.sleep(2)

        # Send heartbeat test
        await client.ping_server()

        # Run for a while to receive data
        logger.info("Listening for vehicle data for 10 seconds...")
        await asyncio.sleep(10)

        # Unsubscribe
        await client.unsubscribe_from_vehicle_data()

        # Stop receiving task
        receive_task.cancel()
        try:
            await receive_task
        except asyncio.CancelledError:
            pass

        logger.info("Demo completed successfully")

    except KeyboardInterrupt:
        logger.info("Demo interrupted by user")
    except Exception as e:
        logger.error(f"Demo failed: {e}")
    finally:
        await client.disconnect()


async def demo_control_only():
    """Control commands only demonstration"""
    client = ModernWebSocketClient()

    try:
        await client.connect()

        # Start message receiving task
        receive_task = asyncio.create_task(client.receive_messages())

        logger.info("Starting simple control sequence...")

        # Start vehicle
        await client.send_control_command(
            {
                "throttle": 0.1,
                "speed": 1.0,
                "steering_target": 0.0,
                "brake": 0.0,
                "gear_location": 4,
                "parking_brake": False,
                "low_beam": True,
            }
        )
        await asyncio.sleep(2)

        # Accelerate forward
        await client.send_control_command(
            {
                "throttle": 0.3,
                "speed": 8.0,
                "steering_target": 0.0,
                "brake": 0.0,
                "gear_location": 4,
                "parking_brake": False,
            }
        )
        await asyncio.sleep(3)

        # Stop vehicle
        await client.send_control_command(
            {
                "throttle": 0.0,
                "speed": 0.0,
                "steering_target": 0.0,
                "brake": 1.0,
                "gear_location": 1,
                "parking_brake": True,
                "emergency_light": True,
            }
        )

        logger.info("Control sequence completed")

        # Stop receiving task
        receive_task.cancel()
        try:
            await receive_task
        except asyncio.CancelledError:
            pass

    except Exception as e:
        logger.error(f"Control demo failed: {e}")
    finally:
        await client.disconnect()


async def main():
    """Main function"""
    import sys

    if len(sys.argv) > 1:
        if sys.argv[1] == "control-only":
            await demo_control_only()
        elif sys.argv[1] == "full":
            await demo_full_protocol()
        else:
            logger.info(f"Unknown mode: {sys.argv[1]}")
            logger.info("Available modes: full (default), control-only")
            await demo_full_protocol()
    else:
        await demo_full_protocol()


if __name__ == "__main__":
    asyncio.run(main())
