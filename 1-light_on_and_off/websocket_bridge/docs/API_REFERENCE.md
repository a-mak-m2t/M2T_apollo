# Apollo WebSocket Bridge API Reference

This document provides comprehensive API reference for the Apollo WebSocket Bridge service.

## Table of Contents

- [HTTP Endpoints](#http-endpoints)
- [WebSocket Protocol](#websocket-protocol)
- [Message Schemas](#message-schemas)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Authentication](#authentication)
- [Rate Limiting](#rate-limiting)

## HTTP Endpoints

### Base URL

```
http://localhost:8080
```

### Health Check

#### `GET /health`

Returns the health status of the WebSocket Bridge service.

**Response:**

```json
{
    "status": "healthy",
    "service": "websocket_bridge_v2",
    "protocol_version": "2.0.0"
}
```

**Status Codes:**
- `200 OK`: Service is healthy
- `503 Service Unavailable`: Service is unhealthy

---

### System Status

#### `GET /status`

Returns detailed system status information including active connections, subscriptions, and data channel health.

**Response:**

```json
{
    "server_time": 1726570123.456,
    "connections": 3,
    "subscriptions": [
        {
            "id": "sub-12345",
            "channels": ["chassis", "localization"],
            "created_at": 1726570100.123,
            "last_activity": 1726570120.456,
            "message_count": 245
        }
    ],
    "system_health": "healthy",
    "data_channels": [
        {
            "channel": "chassis",
            "status": "active",
            "message_rate": 30.5,
            "last_message_time": 1726570123.400,
            "error_count": 0
        },
        {
            "channel": "localization",
            "status": "active",
            "message_rate": 10.2,
            "last_message_time": 1726570123.350,
            "error_count": 0
        }
    ]
}
```

**Status Codes:**
- `200 OK`: Status retrieved successfully
- `503 Service Unavailable`: WebSocket handler not initialized

---

### Service Information

#### `GET /`

Returns basic service information and available endpoints.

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

**Status Codes:**
- `200 OK`: Information retrieved successfully

## WebSocket Protocol

### Connection

#### `WS /ws`

Main WebSocket endpoint for bidirectional communication.

**Connection Process:**

1. Establish WebSocket connection to `/ws`
2. Send `connect` request
3. Wait for connection confirmation
4. Begin sending requests and receiving data

**Connection URL:**
```
ws://localhost:8080/ws
```

### Message Structure

All WebSocket messages follow a standardized JSON structure based on Pydantic schemas.

#### Base Message Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique message identifier |
| `timestamp` | number | Yes | Unix timestamp (seconds) |
| `version` | string | Yes | Protocol version (e.g., "2.0.0") |
| `type` | string | Yes | Message type |

#### Message Types

- **Client → Server**: `request`
- **Server → Client**: `response`, `data`, `error`, `event`

## Message Schemas

### Client Request Messages

#### Base Request Schema

```json
{
    "id": "unique-request-id",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "action_name",
    "data": {}
}
```

#### Supported Actions

##### 1. Connect

Establishes connection with the server.

```json
{
    "id": "req-001",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "connect",
    "data": {}
}
```

##### 2. Subscribe

Subscribes to vehicle data channels.

```json
{
    "id": "req-002",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "subscribe",
    "data": {
        "subscription_id": "sub-12345",
        "channels": ["chassis", "localization", "control"],
        "frequency": 30,
        "buffer_size": 1000,
        "priority": "high",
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
}
```

**Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `subscription_id` | string | Yes | Unique subscription identifier |
| `channels` | array[string] | Yes | Data channels to subscribe to |
| `frequency` | number | No | Target message frequency (Hz) |
| `buffer_size` | number | No | Buffer size for queuing messages |
| `priority` | string | No | Subscription priority: "low", "medium", "high" |
| `filters` | array[Filter] | No | Data filtering conditions |

**Supported Channels:**
- `chassis` - Vehicle chassis data
- `localization` - Vehicle position/orientation
- `control` - Control commands/state
- `perception` - Environmental perception
- `planning` - Path planning data

##### 3. Unsubscribe

Removes subscription to data channels.

```json
{
    "id": "req-003",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "unsubscribe",
    "data": {
        "subscription_id": "sub-12345"
    }
}
```

##### 4. Send Control

Sends vehicle control commands.

```json
{
    "id": "req-004",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "send_control",
    "data": {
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
}
```

**Control Parameters:**

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `throttle` | number | 0.0-1.0 | Throttle percentage |
| `speed` | number | 0.0+ | Target speed (m/s) |
| `steering_target` | number | -1.0 to 1.0 | Steering angle (-1=full left, 1=full right) |
| `brake` | number | 0.0-1.0 | Brake pressure percentage |
| `gear_location` | integer | 1-5 | Gear position (1=P, 2=R, 3=N, 4=D, 5=L) |
| `parking_brake` | boolean | - | Parking brake state |
| `driving_mode` | integer | 0-2 | Driving mode (0=manual, 1=auto, 2=emergency) |
| `action` | integer | 0-3 | Vehicle action (0=none, 1=start, 2=stop, 3=reset) |
| `turn_signal` | integer | 0-2 | Turn signal (0=none, 1=left, 2=right) |
| `high_beam` | boolean | - | High beam headlights |
| `low_beam` | boolean | - | Low beam headlights |
| `horn` | boolean | - | Horn activation |
| `emergency_light` | boolean | - | Emergency/hazard lights |

##### 5. Get Status

Requests current system status.

```json
{
    "id": "req-005",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "get_status",
    "data": {}
}
```

##### 6. Ping

Sends heartbeat to maintain connection.

```json
{
    "id": "req-006",
    "timestamp": 1726570123.456,
    "version": "2.0.0",
    "type": "request",
    "action": "ping",
    "data": {}
}
```

### Server Response Messages

#### Response Message

Acknowledgment of client requests.

```json
{
    "id": "resp-001",
    "timestamp": 1726570123.789,
    "version": "2.0.0",
    "type": "response",
    "request_id": "req-001",
    "success": true,
    "data": {
        "connection_id": "conn-12345",
        "server_version": "2.0.0"
    },
    "error": null
}
```

#### Data Message

Vehicle data pushed to subscribed clients.

```json
{
    "id": "data-001",
    "timestamp": 1726570123.789,
    "version": "2.0.0",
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

#### Error Message

Error notifications.

```json
{
    "id": "error-001",
    "timestamp": 1726570123.789,
    "version": "2.0.0",
    "type": "error",
    "request_id": "req-002",
    "code": "INVALID_CHANNEL",
    "message": "Channel 'invalid_channel' is not supported",
    "details": {
        "supported_channels": ["chassis", "localization", "control", "perception", "planning"]
    }
}
```

#### Event Message

System events and notifications.

```json
{
    "id": "event-001",
    "timestamp": 1726570123.789,
    "version": "2.0.0",
    "type": "event",
    "event": "connection_established",
    "data": {
        "connection_id": "conn-12345",
        "client_ip": "192.168.1.100"
    }
}
```

**Event Types:**
- `connection_established` - Client connected
- `subscription_started` - Subscription activated
- `subscription_stopped` - Subscription deactivated
- `data_channel_error` - Data channel error
- `system_status_change` - System health change
- `heartbeat` - Server heartbeat

## Data Types

### Vehicle Data Structures

#### Chassis Data

```json
{
    "speed_mps": 5.5,
    "steering_percentage": 10.0,
    "gear_location": 4,
    "throttle_percentage": 20.0,
    "brake_percentage": 0.0,
    "engine_rpm": 1500.0,
    "fuel_level": 0.8
}
```

#### Localization Data

```json
{
    "position_x": 12.34,
    "position_y": 56.78,
    "position_z": 0.0,
    "heading": 1.57,
    "linear_velocity_x": 5.0,
    "linear_velocity_y": 0.0,
    "angular_velocity_z": 0.1,
    "accuracy": 0.95
}
```

#### Control Data

```json
{
    "throttle": 0.2,
    "speed": 5.0,
    "steering_target": 0.1,
    "brake": 0.0,
    "gear_location": 4,
    "parking_brake": false,
    "driving_mode": 1,
    "action": 0,
    "turn_signal": 1,
    "high_beam": false,
    "low_beam": true,
    "horn": false,
    "emergency_light": false
}
```

#### Perception Data

```json
{
    "obstacles": [
        {
            "id": "obs-001",
            "type": "vehicle",
            "position": {"x": 10.0, "y": 5.0, "z": 0.0},
            "velocity": {"x": 2.0, "y": 0.0, "z": 0.0},
            "dimensions": {"length": 4.5, "width": 2.0, "height": 1.8},
            "confidence": 0.95
        }
    ],
    "traffic_lights": [
        {
            "id": "tl-001",
            "color": "green",
            "position": {"x": 50.0, "y": 0.0, "z": 5.0},
            "remaining_time": 30.5
        }
    ],
    "road_boundaries": [
        {
            "points": [
                {"x": 0.0, "y": -1.5, "z": 0.0},
                {"x": 100.0, "y": -1.5, "z": 0.0}
            ],
            "type": "solid"
        }
    ]
}
```

#### Planning Data

```json
{
    "trajectory": [
        {
            "position": {"x": 0.0, "y": 0.0, "z": 0.0},
            "velocity": 5.0,
            "acceleration": 1.0,
            "timestamp": 1726570123.789
        }
    ],
    "target_speed": 10.0,
    "target_lane": 1
}
```

### Geometric Types

#### Point3D

```json
{
    "x": 12.34,
    "y": 56.78,
    "z": 0.0
}
```

#### Vector3D

```json
{
    "x": 1.0,
    "y": 0.0,
    "z": 0.0
}
```

#### Dimensions3D

```json
{
    "length": 4.5,
    "width": 2.0,
    "height": 1.8
}
```

### Filter Types

#### Filter Condition

```json
{
    "field": "speed_mps",
    "operator": ">",
    "value": 1.0
}
```

**Supported Operators:**
- `>` - Greater than
- `<` - Less than
- `=` - Equal to
- `!=` - Not equal to
- `>=` - Greater than or equal
- `<=` - Less than or equal

#### Data Filter

```json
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
```

## Error Handling

### Error Codes

| Code | Description |
|------|-------------|
| `INVALID_MESSAGE` | Message format is invalid |
| `INVALID_ACTION` | Action not supported |
| `INVALID_CHANNEL` | Data channel not supported |
| `SUBSCRIPTION_NOT_FOUND` | Subscription ID not found |
| `SUBSCRIPTION_EXISTS` | Subscription already exists |
| `RATE_LIMIT_EXCEEDED` | Too many requests |
| `INTERNAL_ERROR` | Server internal error |
| `CONNECTION_ERROR` | Connection establishment failed |
| `AUTHENTICATION_FAILED` | Authentication failed |
| `PERMISSION_DENIED` | Insufficient permissions |

### Error Response Format

```json
{
    "id": "error-001",
    "timestamp": 1726570123.789,
    "version": "2.0.0",
    "type": "error",
    "request_id": "req-002",
    "code": "INVALID_CHANNEL",
    "message": "Human-readable error description",
    "details": {
        "additional": "error details"
    }
}
```

## Authentication

> **Note**: The current version does not implement authentication. This section describes the planned authentication mechanism for future versions.

### Planned Authentication Methods

1. **API Key Authentication**
2. **JWT Token Authentication**
3. **Client Certificate Authentication**

### Authentication Flow (Planned)

1. Client connects to WebSocket endpoint
2. Server sends authentication challenge
3. Client responds with credentials
4. Server validates and establishes session

## Rate Limiting

### Current Limits

- **Connection Rate**: 10 connections per minute per IP
- **Message Rate**: 100 messages per second per connection
- **Subscription Limit**: 10 active subscriptions per connection

### Rate Limit Headers

Future versions will include rate limit information in HTTP responses:

```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1726570183
```

### Rate Limit Exceeded Response

```json
{
    "id": "error-002",
    "timestamp": 1726570123.789,
    "version": "2.0.0",
    "type": "error",
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Rate limit exceeded. Please slow down your requests.",
    "details": {
        "limit": 100,
        "window": 60,
        "retry_after": 30
    }
}
```

## Best Practices

### Connection Management

1. **Heartbeat**: Send periodic `ping` requests to maintain connection
2. **Reconnection**: Implement exponential backoff for reconnection attempts
3. **Clean Shutdown**: Send unsubscribe requests before closing connection

### Subscription Management

1. **Unique IDs**: Use UUIDs for subscription IDs
2. **Cleanup**: Unsubscribe from unused channels
3. **Error Handling**: Handle subscription errors gracefully

### Performance Optimization

1. **Frequency Tuning**: Use appropriate frequencies for your use case
2. **Buffer Management**: Adjust buffer sizes based on data rate
3. **Filtering**: Use filters to reduce unnecessary data transmission

### Error Handling

1. **Retry Logic**: Implement retry logic for transient errors
2. **Logging**: Log all errors for debugging
3. **Fallback**: Provide fallback mechanisms for critical operations

---

For more information, see the [README](../README.md) and [examples](../examples/).