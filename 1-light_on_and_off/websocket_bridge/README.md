# Apollo WebSocket Bridge

A modern, high-performance WebSocket bridge service for the Apollo autonomous vehicle platform, providing real-time bidirectional communication between web clients and Apollo's CyberRT system.

## 🚀 Features

- **Real-time Vehicle Data Streaming**: Live chassis, localization, control, perception, and planning data
- **Bidirectional Communication**: Send control commands and receive vehicle feedback
- **Type-safe Protocol**: Comprehensive Pydantic-based message schemas
- **High Performance**: Built with FastAPI and async/await patterns
- **Dual Mode Operation**: Production mode with Apollo CyberRT or mock mode for development
- **Subscription Management**: Flexible channel-based data subscriptions with filtering
- **Health Monitoring**: Built-in health checks and system status endpoints
- **Modern Architecture**: Clean separation of concerns with pluggable adapters

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Reference](#api-reference)
- [Message Protocol](#message-protocol)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🛠 Installation

### Prerequisites

- Python 3.13+
- Apollo Cyber RT (for production mode)
- Apollo control protobuf definitions (for vehicle control)

### Install from Source

```bash
# Clone the repository
git clone <repository-url>
cd websocket_bridge

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .

# For development
pip install -e ".[dev]"
```

### Using uv (Recommended)

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project
uv sync
```

## 🚀 Quick Start

### 1. Start the WebSocket Bridge Service

```bash
# Production mode (requires Apollo CyberRT)
websocket-bridge

# Or using Python module
python -m websocket_bridge

# Development mode with uvicorn
uvicorn websocket_bridge.app:app --host 0.0.0.0 --port 8080 --reload
```

### 2. Connect with a Client

```python
import asyncio
import websockets
import json

async def simple_client():
    uri = "ws://localhost:8080/ws"
    async with websockets.connect(uri) as websocket:
        # Connect
        await websocket.send(json.dumps({
            "id": "req-1",
            "timestamp": 1234567890.0,
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        # Subscribe to chassis data
        await websocket.send(json.dumps({
            "id": "req-2",
            "timestamp": 1234567890.0,
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "sub-1",
                "channels": ["chassis"],
                "frequency": 10
            }
        }))

        # Listen for messages
        async for message in websocket:
            data = json.loads(message)
            print(f"Received: {data}")

asyncio.run(simple_client())
```

### 3. Send Control Commands

```python
# Send vehicle control command
control_command = {
    "id": "req-3",
    "timestamp": 1234567890.0,
    "version": "2.0.0",
    "type": "request",
    "action": "send_control",
    "data": {
        "throttle": 0.1,
        "speed": 2.0,
        "steering_target": 0.0,
        "brake": 0.0,
        "gear_location": 4,
        "low_beam": True
    }
}

await websocket.send(json.dumps(control_command))
```

## 📡 API Reference

### WebSocket Endpoints

#### `/ws`
Main WebSocket endpoint for bidirectional communication.

#### REST Endpoints

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
    "status": "healthy",
    "service": "websocket_bridge_v2",
    "protocol_version": "2.0.0"
}
```

#### `GET /status`
System status endpoint.

**Response:**
```json
{
    "server_time": 1234567890.0,
    "connections": 2,
    "subscriptions": [...],
    "system_health": "healthy",
    "data_channels": [...]
}
```

#### `GET /`
Service information endpoint.

**Response:**
```json
{
    "service": "Apollo WebSocket Bridge",
    "version": "2.0.0",
    "protocol_version": "2.0.0",
    "endpoints": {
        "websocket": "/ws",
        "health": "/health",
        "status": "/status"
    }
}
```

## 📋 Message Protocol

The WebSocket Bridge uses a unified message protocol based on Pydantic schemas for type safety.

### Message Types

#### Client Request Messages
```json
{
    "id": "unique-request-id",
    "timestamp": 1234567890.0,
    "version": "2.0.0",
    "type": "request",
    "action": "connect|subscribe|unsubscribe|send_control|get_status|ping|configure",
    "data": {...}
}
```

#### Server Response Messages
```json
{
    "id": "response-id",
    "timestamp": 1234567890.0,
    "version": "2.0.0",
    "type": "response|data|error|event",
    "request_id": "original-request-id",
    "success": true,
    "data": {...}
}
```

### Supported Actions

#### `connect`
Establish connection with the server.

#### `subscribe`
Subscribe to vehicle data channels.

**Parameters:**
```json
{
    "subscription_id": "unique-sub-id",
    "channels": ["chassis", "localization", "control", "perception", "planning"],
    "frequency": 30,
    "buffer_size": 1000,
    "priority": "high|medium|low",
    "filters": [...]
}
```

#### `unsubscribe`
Unsubscribe from data channels.

**Parameters:**
```json
{
    "subscription_id": "subscription-to-remove"
}
```

#### `send_control`
Send vehicle control commands.

**Parameters:**
```json
{
    "throttle": 0.1,
    "speed": 2.0,
    "steering_target": 0.0,
    "brake": 0.0,
    "gear_location": 4,
    "parking_brake": false,
    "driving_mode": 1,
    "action": 0,
    "turn_signal": 0,
    "high_beam": false,
    "low_beam": true,
    "horn": false,
    "emergency_light": false
}
```

#### `get_status`
Request current system status.

#### `ping`
Send heartbeat to server.

### Data Channels

#### Chassis Data
Vehicle chassis information including speed, steering, gear, etc.

```json
{
    "type": "data",
    "channel": "chassis",
    "data": {
        "chassis": {
            "speed_mps": 5.5,
            "steering_percentage": 10.0,
            "gear_location": 4,
            "throttle_percentage": 20.0,
            "brake_percentage": 0.0,
            "engine_rpm": 1500.0,
            "fuel_level": 0.8
        }
    }
}
```

#### Localization Data
Vehicle position and orientation information.

```json
{
    "type": "data",
    "channel": "localization",
    "data": {
        "localization": {
            "position_x": 12.34,
            "position_y": 56.78,
            "position_z": 0.0,
            "heading": 1.57,
            "linear_velocity_x": 5.0,
            "linear_velocity_y": 0.0,
            "angular_velocity_z": 0.1
        }
    }
}
```

#### Control Data
Current control commands and vehicle control state.

```json
{
    "type": "data",
    "channel": "control",
    "data": {
        "control": {
            "throttle": 0.2,
            "speed": 5.0,
            "steering_target": 0.1,
            "brake": 0.0,
            "gear_location": 4,
            "parking_brake": false,
            "turn_signal": 1,
            "high_beam": false,
            "low_beam": true
        }
    }
}
```

#### Perception Data
Environmental perception information including obstacles and traffic lights.

```json
{
    "type": "data",
    "channel": "perception",
    "data": {
        "perception": {
            "obstacles": [...],
            "traffic_lights": [...],
            "road_boundaries": [...]
        }
    }
}
```

#### Planning Data
Vehicle trajectory and planning information.

```json
{
    "type": "data",
    "channel": "planning",
    "data": {
        "planning": {
            "trajectory": [...],
            "target_speed": 10.0,
            "target_lane": 1
        }
    }
}
```

## ⚙️ Configuration

### Environment Variables

- `WS_BRIDGE_HOST`: Server host (default: `0.0.0.0`)
- `WS_BRIDGE_PORT`: Server port (default: `8080`)
- `WS_BRIDGE_LOG_LEVEL`: Logging level (default: `INFO`)
- `APOLLO_CYBER_PATH`: Path to Apollo Cyber RT installation

### Subscription Filters

You can filter data using conditions:

```json
{
    "filters": [
        {
            "channel": "chassis",
            "conditions": [
                {
                    "field": "speed_mps",
                    "operator": ">",
                    "value": 1.0
                }
            ]
        }
    ]
}
```

Supported operators: `>`, `<`, `=`, `!=`, `>=`, `<=`

## 🧪 Development

### Project Structure

```
websocket_bridge/
├── src/websocket_bridge/
│   ├── __init__.py
│   ├── __main__.py           # CLI entry point
│   ├── app.py               # FastAPI application
│   ├── can_service.py       # CAN/CyberRT service
│   ├── message_schema.py    # Pydantic message schemas
│   ├── ws_endpoints.py      # WebSocket endpoints
│   └── ws_handlers.py       # WebSocket message handlers
├── tests/                   # Test suite
├── examples/               # Usage examples
├── pyproject.toml          # Project configuration
└── README.md              # This file
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=websocket_bridge

# Run specific test file
pytest tests/test_app.py

# Run in verbose mode
pytest -v
```

### Code Quality

```bash
# Format code
ruff format

# Lint code
ruff check

# Type checking
mypy src/
```

### Mock Mode vs Production Mode

The service automatically detects whether Apollo CyberRT is available:

- **Production Mode**: When `whl-can` package and Apollo CyberRT are properly installed
- **Mock Mode**: When Apollo dependencies are not available (for development/testing)

Mock mode generates simulated data for testing and development purposes.

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY . .

RUN pip install -e .

EXPOSE 8080

CMD ["websocket-bridge"]
```

### Systemd Service

```ini
[Unit]
Description=Apollo WebSocket Bridge
After=network.target

[Service]
Type=simple
User=apollo
WorkingDirectory=/opt/apollo/websocket_bridge
ExecStart=/opt/apollo/websocket_bridge/.venv/bin/websocket-bridge
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

### Production Considerations

1. **Performance Tuning**: Adjust buffer sizes and frequencies based on your use case
2. **Security**: Use proper authentication and authorization in production
3. **Monitoring**: Implement proper logging and monitoring
4. **Load Balancing**: Consider using multiple instances behind a load balancer
5. **Resource Limits**: Set appropriate memory and CPU limits

## 🔧 Troubleshooting

### Common Issues

#### Connection Issues

**Problem**: Cannot connect to WebSocket
**Solution**:
- Check if service is running: `curl http://localhost:8080/health`
- Verify firewall settings
- Check logs for error messages

#### Apollo CyberRT Integration

**Problem**: Service falls back to mock mode
**Solution**:
- Ensure Apollo CyberRT is properly installed
- Verify `whl-can` package is available
- Check environment variables

#### High Memory Usage

**Problem**: Memory consumption increases over time
**Solution**:
- Reduce buffer sizes in subscriptions
- Lower subscription frequencies
- Check for memory leaks in long-running connections

### Debugging

Enable debug logging:

```bash
export WS_BRIDGE_LOG_LEVEL=DEBUG
websocket-bridge
```

Check service status:

```bash
curl http://localhost:8080/status
```

### Performance Optimization

1. **Subscription Management**: Unsubscribe from unused channels
2. **Buffer Tuning**: Adjust buffer sizes based on data rates
3. **Frequency Control**: Use appropriate frequencies for your use case
4. **Connection Pooling**: Reuse WebSocket connections when possible

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Style

- Follow PEP 8
- Use type hints
- Write comprehensive docstrings
- Add unit tests for new features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Apollo Autonomous Driving Platform
- FastAPI and Pydantic communities
- WebSocket protocol contributors

## 📞 Support

For support and questions:

- Create an issue on GitHub
- Check the [Troubleshooting](#troubleshooting) section
- Review the [API Reference](#api-reference)

---

Built with ❤️ for the Apollo autonomous vehicle platform.
