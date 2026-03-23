# Getting Started with Apollo WebSocket Bridge

This guide will help you get up and running with the Apollo WebSocket Bridge quickly.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [First Steps](#first-steps)
- [Basic Usage Examples](#basic-usage-examples)
- [Common Patterns](#common-patterns)
- [Troubleshooting](#troubleshooting)
- [Next Steps](#next-steps)

## Prerequisites

Before you begin, ensure you have:

- **Python 3.13+** installed on your system
- **Basic understanding** of WebSockets and asynchronous programming
- **Apollo Cyber RT** (optional, for production mode)
- **Network access** to the Apollo vehicle system (for production)

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.13 | 3.13+ |
| RAM | 512MB | 2GB+ |
| Storage | 100MB | 1GB+ |
| Network | 100Mbps | 1Gbps+ |

## Installation

### Option 1: Using uv (Recommended)

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone <repository-url>
cd websocket_bridge

# Install dependencies
uv sync

# Verify installation
uv run websocket-bridge --help
```

### Option 2: Using pip

```bash
# Clone the repository
git clone <repository-url>
cd websocket_bridge

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .

# Verify installation
websocket-bridge --help
```

### Option 3: Development Setup

```bash
# Clone repository
git clone <repository-url>
cd websocket_bridge

# Install with development dependencies
uv sync --dev

# Install pre-commit hooks (optional)
pre-commit install
```

## First Steps

### 1. Start the Service

```bash
# Start in development mode
uv run websocket-bridge

# Or with custom host/port
uv run websocket-bridge --host 0.0.0.0 --port 9090

# Check if service is running
curl http://localhost:8080/health
```

You should see output similar to:

```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
```

### 2. Verify Service Health

```bash
# Check health endpoint
curl http://localhost:8080/health

# Expected response:
# {
#   "status": "healthy",
#   "service": "websocket_bridge_v2",
#   "protocol_version": "2.0.0"
# }
```

### 3. Test WebSocket Connection

Create a simple test file `test_connection.py`:

```python
import asyncio
import json
import websockets

async def test_connection():
    uri = "ws://localhost:8080/ws"

    try:
        async with websockets.connect(uri) as websocket:
            # Send connect request
            connect_msg = {
                "id": "test-001",
                "timestamp": 1726570123.456,
                "version": "2.0.0",
                "type": "request",
                "action": "connect"
            }

            await websocket.send(json.dumps(connect_msg))

            # Wait for response
            response = await websocket.recv()
            data = json.loads(response)

            print(f"Connection successful: {data}")

    except Exception as e:
        print(f"Connection failed: {e}")

# Run the test
asyncio.run(test_connection())
```

Run the test:

```bash
python test_connection.py
```

## Basic Usage Examples

### Example 1: Simple Data Subscription

```python
import asyncio
import json
import websockets
import time

async def subscribe_to_chassis():
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Connect
        await websocket.send(json.dumps({
            "id": "connect-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        # Wait for connection response
        response = await websocket.recv()
        print(f"Connected: {response}")

        # Subscribe to chassis data
        await websocket.send(json.dumps({
            "id": "sub-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "chassis-sub-1",
                "channels": ["chassis"],
                "frequency": 10  # 10 Hz
            }
        }))

        # Listen for data
        for i in range(10):  # Receive 10 messages
            message = await websocket.recv()
            data = json.loads(message)

            if data.get("type") == "data" and data.get("channel") == "chassis":
                chassis = data["data"]["chassis"]
                print(f"Speed: {chassis['speed_mps']:.2f} m/s, "
                      f"Steering: {chassis['steering_percentage']:.1f}%")

asyncio.run(subscribe_to_chassis())
```

### Example 2: Sending Control Commands

```python
import asyncio
import json
import websockets
import time

async def send_control_commands():
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Connect
        await websocket.send(json.dumps({
            "id": "connect-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        await websocket.recv()  # Wait for connection response

        # Send control command
        control_cmd = {
            "id": "ctrl-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "send_control",
            "data": {
                "throttle": 0.1,
                "speed": 2.0,
                "steering_target": 0.0,
                "brake": 0.0,
                "gear_location": 4,  # Drive
                "low_beam": True
            }
        }

        await websocket.send(json.dumps(control_cmd))

        # Wait for acknowledgment
        response = await websocket.recv()
        print(f"Control command response: {response}")

asyncio.run(send_control_commands())
```

### Example 3: Multi-Channel Subscription

```python
import asyncio
import json
import websockets
import time

class VehicleDataClient:
    def __init__(self, uri="ws://localhost:8080/ws"):
        self.uri = uri
        self.websocket = None

    async def connect(self):
        self.websocket = await websockets.connect(self.uri)

        # Send connect request
        await self.websocket.send(json.dumps({
            "id": "connect-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        response = await self.websocket.recv()
        print(f"Connected: {json.loads(response)}")

    async def subscribe_all_channels(self):
        await self.websocket.send(json.dumps({
            "id": "sub-all",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "all-channels",
                "channels": ["chassis", "localization", "control"],
                "frequency": 20,
                "priority": "high"
            }
        }))

    async def listen_for_data(self):
        async for message in self.websocket:
            data = json.loads(message)

            if data.get("type") == "data":
                channel = data.get("channel")
                vehicle_data = data.get("data", {})

                if channel == "chassis" and "chassis" in vehicle_data:
                    chassis = vehicle_data["chassis"]
                    print(f"[CHASSIS] Speed: {chassis.get('speed_mps', 0):.2f} m/s")

                elif channel == "localization" and "localization" in vehicle_data:
                    loc = vehicle_data["localization"]
                    print(f"[LOCATION] Position: ({loc.get('position_x', 0):.2f}, "
                          f"{loc.get('position_y', 0):.2f})")

                elif channel == "control" and "control" in vehicle_data:
                    ctrl = vehicle_data["control"]
                    print(f"[CONTROL] Throttle: {ctrl.get('throttle', 0):.2f}")

async def main():
    client = VehicleDataClient()

    try:
        await client.connect()
        await client.subscribe_all_channels()
        await client.listen_for_data()
    except KeyboardInterrupt:
        print("Shutting down...")
    except Exception as e:
        print(f"Error: {e}")

asyncio.run(main())
```

## Common Patterns

### Pattern 1: Request-Response with Timeout

```python
import asyncio
import json
import websockets
import time

async def send_request_with_timeout(websocket, request, timeout=5.0):
    # Send request
    await websocket.send(json.dumps(request))

    # Wait for response with timeout
    try:
        response_str = await asyncio.wait_for(websocket.recv(), timeout=timeout)
        return json.loads(response_str)
    except asyncio.TimeoutError:
        raise Exception(f"Request timed out after {timeout} seconds")

async def example_with_timeout():
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        request = {
            "id": "ping-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "ping"
        }

        try:
            response = await send_request_with_timeout(websocket, request, timeout=3.0)
            print(f"Response received: {response}")
        except Exception as e:
            print(f"Request failed: {e}")

asyncio.run(example_with_timeout())
```

### Pattern 2: Reconnection with Exponential Backoff

```python
import asyncio
import json
import websockets
import time
import random

class RobustWebSocketClient:
    def __init__(self, uri):
        self.uri = uri
        self.websocket = None
        self.reconnect_delay = 1.0
        self.max_reconnect_delay = 60.0

    async def connect_with_retry(self):
        while True:
            try:
                self.websocket = await websockets.connect(self.uri)
                print("Connected successfully")
                self.reconnect_delay = 1.0  # Reset delay on successful connection
                return

            except Exception as e:
                print(f"Connection failed: {e}")
                print(f"Retrying in {self.reconnect_delay:.1f} seconds...")

                await asyncio.sleep(self.reconnect_delay)

                # Exponential backoff with jitter
                self.reconnect_delay = min(
                    self.reconnect_delay * 2 + random.uniform(0, 1),
                    self.max_reconnect_delay
                )

    async def send_message(self, message):
        if not self.websocket:
            await self.connect_with_retry()

        try:
            await self.websocket.send(json.dumps(message))
        except websockets.exceptions.ConnectionClosed:
            print("Connection lost, reconnecting...")
            await self.connect_with_retry()
            await self.websocket.send(json.dumps(message))

# Usage example
async def main():
    client = RobustWebSocketClient("ws://localhost:8080/ws")

    while True:
        try:
            await client.send_message({
                "id": f"ping-{time.time()}",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "ping"
            })

            await asyncio.sleep(5)  # Send ping every 5 seconds

        except KeyboardInterrupt:
            break

asyncio.run(main())
```

### Pattern 3: Data Filtering and Processing

```python
import asyncio
import json
import websockets
import time
from typing import Dict, Any, Callable

class DataProcessor:
    def __init__(self):
        self.handlers: Dict[str, Callable] = {}

    def register_handler(self, channel: str, handler: Callable):
        self.handlers[channel] = handler

    def process_message(self, message: Dict[str, Any]):
        if message.get("type") == "data":
            channel = message.get("channel")
            if channel in self.handlers:
                self.handlers[channel](message["data"])

def chassis_handler(data: Dict[str, Any]):
    chassis = data.get("chassis", {})
    speed = chassis.get("speed_mps", 0)

    if speed > 10.0:  # Alert for high speed
        print(f"⚠️  HIGH SPEED ALERT: {speed:.2f} m/s")
    else:
        print(f"Speed: {speed:.2f} m/s")

def localization_handler(data: Dict[str, Any]):
    loc = data.get("localization", {})
    x, y = loc.get("position_x", 0), loc.get("position_y", 0)

    # Check if vehicle is in specific area
    if -10 <= x <= 10 and -5 <= y <= 5:
        print(f"📍 Vehicle in parking area: ({x:.2f}, {y:.2f})")
    else:
        print(f"Position: ({x:.2f}, {y:.2f})")

async def main():
    # Setup data processor
    processor = DataProcessor()
    processor.register_handler("chassis", chassis_handler)
    processor.register_handler("localization", localization_handler)

    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Connect and subscribe
        await websocket.send(json.dumps({
            "id": "connect-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        await websocket.recv()  # Wait for connection response

        # Subscribe with filters
        await websocket.send(json.dumps({
            "id": "sub-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "filtered-sub",
                "channels": ["chassis", "localization"],
                "frequency": 10,
                "filters": [
                    {
                        "channel": "chassis",
                        "conditions": [
                            {
                                "field": "speed_mps",
                                "operator": ">=",
                                "value": 0.1  # Only when moving
                            }
                        ]
                    }
                ]
            }
        }))

        # Process incoming data
        async for message in websocket:
            data = json.loads(message)
            processor.process_message(data)

asyncio.run(main())
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Connection Refused

**Problem**: `ConnectionRefusedError: [Errno 111] Connection refused`

**Solutions**:
- Verify the service is running: `curl http://localhost:8080/health`
- Check if port 8080 is available: `netstat -tlnp | grep 8080`
- Try different port: `websocket-bridge --port 9090`

#### 2. WebSocket Connection Failed

**Problem**: WebSocket connection fails after HTTP connection succeeds

**Solutions**:
- Check WebSocket URL format: `ws://localhost:8080/ws` (not `/websocket`)
- Verify firewall settings
- Test with a WebSocket client tool

#### 3. No Data Received

**Problem**: Subscription successful but no data messages received

**Solutions**:
- Check if service is in mock mode (development)
- Verify Apollo CyberRT is running (production)
- Increase subscription frequency
- Remove restrictive filters

#### 4. High Memory Usage

**Problem**: Memory consumption increases over time

**Solutions**:
- Reduce buffer sizes in subscriptions
- Lower subscription frequencies
- Unsubscribe from unused channels
- Restart service periodically

### Debug Mode

Enable debug logging for troubleshooting:

```bash
export LOG_LEVEL=DEBUG
websocket-bridge
```

### Health Checks

Monitor service health:

```bash
# Basic health check
curl http://localhost:8080/health

# Detailed status
curl http://localhost:8080/status

# Service info
curl http://localhost:8080/
```

## Next Steps

### Advanced Topics

1. **[API Reference](API_REFERENCE.md)** - Complete API documentation
2. **[Architecture Guide](ARCHITECTURE.md)** - System architecture details
3. **[Deployment Guide](DEPLOYMENT.md)** - Production deployment
4. **[Performance Tuning](PERFORMANCE.md)** - Optimization techniques

### Integration Examples

1. **Web Dashboard**: Build a real-time vehicle monitoring dashboard
2. **Mobile App**: Create a mobile app for vehicle control
3. **Data Logger**: Implement a data logging service
4. **Alert System**: Build a vehicle monitoring and alerting system

### Community Resources

- **GitHub Repository**: <repository-url>
- **Documentation**: [docs/](.)
- **Examples**: [examples/](../examples/)
- **Issues**: Report bugs and request features

---

Happy coding! 🚗💨