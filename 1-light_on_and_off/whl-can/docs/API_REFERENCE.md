# WHL-CAN API Reference

This document provides comprehensive API documentation for the WHL-CAN library.

## Table of Contents

- [Overview](#overview)
- [Core Classes](#core-classes)
- [Communication Layer](#communication-layer)
- [Message Builders](#message-builders)
- [Configuration](#configuration)
- [Error Handling](#error-handling)
- [Examples](#examples)

## Overview

WHL-CAN provides a three-layer architecture for Apollo Cyber RT communication:

1. **Low-level**: Direct channel communication (`CyberCore`)
2. **Middle-level**: Type-based messaging with topic mapping (`TopicMapper`)
3. **High-level**: On-demand subscription and advanced callbacks (`SubscriptionManager`)

The main entry point is the `CyberAPI` class, which integrates all three layers.

## Core Classes

### `WhlCanController`

Main controller class that integrates keyboard input with Cyber RT communication.

#### Constructor

```python
WhlCanController()
```

Creates a new controller instance with default configuration.

#### Methods

##### `initialize() -> bool`

Initialize Cyber RT communication and create publishers.

**Returns:**
- `bool`: True if initialization successful, False otherwise

**Example:**
```python
controller = WhlCanController()
if controller.initialize():
    print("Ready to start")
else:
    print("Initialization failed")
```

##### `start() -> None`

Start the UI and control loop. This method blocks until the user quits.

**Example:**
```python
controller = WhlCanController()
if controller.initialize():
    controller.start()  # Blocks until 'q' is pressed
```

##### `stop() -> None`

Stop the controller and cleanup resources.

**Example:**
```python
controller.stop()
```

##### `get_control_state() -> Dict[str, Any]`

Get current control state as a dictionary.

**Returns:**
- `Dict[str, Any]`: Dictionary containing current control parameters

**Keys:**
- `speed`: Current speed (float)
- `steering`: Current steering angle (float)
- `brake`: Current brake pressure (float)
- `gear`: Current gear position (int)
- `epb`: Electronic parking brake state (int)
- `turn_signal_threshold`: Auto turn signal threshold (float)
- `high_beam`: High beam state (bool)
- `low_beam`: Low beam state (bool)
- `horn`: Horn state (bool)
- `emergency_light`: Emergency light state (bool)
- `manual_turn_signal`: Manual turn signal state (int)

**Example:**
```python
state = controller.get_control_state()
print(f"Current speed: {state['speed']} m/s")
print(f"Current steering: {state['steering']}%")
```

### `CyberAPI`

High-level API that integrates all communication layers.

#### Constructor

```python
CyberAPI(node_name: str, use_default_mappings: bool = True)
```

**Parameters:**
- `node_name`: Unique name for the Cyber RT node
- `use_default_mappings`: Whether to load default Apollo topic mappings

#### Context Manager Support

```python
with CyberAPI("my_node") as api:
    # API is automatically initialized and cleaned up
    api.send_by_type(message)
```

#### Methods

##### `initialize() -> bool`

Initialize the API and Cyber RT communication.

**Returns:**
- `bool`: True if successful, False otherwise

##### `shutdown() -> None`

Shutdown the API and cleanup resources.

##### `send_message(channel: str, message: Message) -> bool`

Send a protobuf message to a specific channel (low-level interface).

**Parameters:**
- `channel`: Target channel name
- `message`: Protobuf message object

**Returns:**
- `bool`: True if successful, False otherwise

**Example:**
```python
success = api.send_message("/apollo/control", control_message)
```

##### `send_by_type(message: Message) -> bool`

Send a message using type-based channel mapping (middle-level interface).

**Parameters:**
- `message`: Protobuf message object

**Returns:**
- `bool`: True if successful, False otherwise

**Example:**
```python
control_cmd = builder.build()
success = api.send_by_type(control_cmd)  # Automatically routed to /apollo/control
```

##### `subscribe_to_type(message_type: Type[Message], callback: Callable) -> bool`

Subscribe to messages of a specific type (high-level interface).

**Parameters:**
- `message_type`: Protobuf message class
- `callback`: Function to call when message received

**Returns:**
- `bool`: True if subscription successful, False otherwise

**Callback Signature:**
```python
def callback(channel: str, message: Message) -> None:
    pass
```

**Example:**
```python
def on_chassis(channel: str, message):
    print(f"Speed: {message.speed_mps}")

api.subscribe_to_type(ChassisType, on_chassis)
```

##### `subscribe_to_chassis(callback: Callable) -> bool`

Convenience method to subscribe to chassis messages.

**Parameters:**
- `callback`: Function to call when chassis message received

**Returns:**
- `bool`: True if subscription successful, False otherwise

##### `subscribe_to_localization(callback: Callable) -> bool`

Convenience method to subscribe to localization messages.

**Parameters:**
- `callback`: Function to call when localization message received

**Returns:**
- `bool`: True if subscription successful, False otherwise

##### `add_callback(channel: str, callback: Callable, **kwargs) -> bool`

Add advanced callback with conditions and options.

**Parameters:**
- `channel`: Channel name
- `callback`: Callback function
- `priority`: Callback priority (higher = executed first)
- `condition`: Function that returns bool to filter messages
- `once`: If True, callback is removed after first execution
- `rate_limit`: Maximum callback rate (calls per second)

**Returns:**
- `bool`: True if callback added successfully

**Example:**
```python
# Conditional callback - only for high speed
api.add_callback(
    "/apollo/chassis",
    lambda ch, msg: print("High speed!"),
    condition=lambda ch, msg: msg.speed_mps > 10.0,
    priority=10
)

# Rate-limited callback
api.add_callback(
    "/apollo/control",
    lambda ch, msg: print("Control update"),
    rate_limit=2.0  # Max 2 calls per second
)

# One-time callback
api.add_callback(
    "/apollo/chassis",
    lambda ch, msg: print("First chassis message"),
    once=True
)
```

##### `get_latest_message(channel: str) -> Optional[Message]`

Get the most recent message from a channel.

**Parameters:**
- `channel`: Channel name

**Returns:**
- `Optional[Message]`: Latest message or None if no messages received

##### `wait_for_message(channel: str, timeout: float = 5.0) -> Optional[Message]`

Wait for a message on a channel with timeout.

**Parameters:**
- `channel`: Channel name
- `timeout`: Maximum wait time in seconds

**Returns:**
- `Optional[Message]`: Message received or None if timeout

**Example:**
```python
# Wait up to 10 seconds for a chassis message
chassis_msg = api.wait_for_message("/apollo/chassis", timeout=10.0)
if chassis_msg:
    print(f"Received speed: {chassis_msg.speed_mps}")
else:
    print("No chassis message received")
```

##### `get_subscription_stats(channel: str) -> Optional[Dict]`

Get statistics for a subscription.

**Parameters:**
- `channel`: Channel name

**Returns:**
- `Optional[Dict]`: Statistics dictionary or None if channel not subscribed

**Statistics Keys:**
- `message_count`: Total messages received
- `callback_count`: Total callbacks executed
- `start_time`: Subscription start timestamp
- `last_message_time`: Last message timestamp

##### `get_all_subscriptions() -> List[str]`

Get list of all subscribed channels.

**Returns:**
- `List[str]`: List of channel names

##### `get_published_channels() -> List[str]`

Get list of all published channels.

**Returns:**
- `List[str]`: List of channel names

##### `get_subscribed_channels() -> List[str]`

Get list of all subscribed channels.

**Returns:**
- `List[str]`: List of channel names

##### `get_all_mappings() -> Dict[str, str]`

Get all registered topic mappings.

**Returns:**
- `Dict[str, str]`: Mapping from message type names to channels

##### `get_channel_by_type(message_type: Type[Message]) -> Optional[str]`

Get channel name for a message type.

**Parameters:**
- `message_type`: Protobuf message class

**Returns:**
- `Optional[str]`: Channel name or None if not mapped

### `RichUI`

Modern terminal user interface using the Rich library.

#### Constructor

```python
RichUI(control_callback: Optional[Callable] = None)
```

**Parameters:**
- `control_callback`: Function to call when control state changes

#### Methods

##### `start() -> None`

Start the UI and keyboard input handling. This method blocks until the user quits.

##### `stop() -> None`

Stop the UI and cleanup resources.

##### `get_control_state() -> Dict[str, Any]`

Get current control state (same format as `WhlCanController.get_control_state()`).

## Communication Layer

### `CyberCore`

Low-level Cyber RT communication interface.

#### Constructor

```python
CyberCore(node_name: str)
```

#### Methods

##### `initialize() -> bool`

Initialize Cyber RT node.

##### `shutdown() -> None`

Shutdown Cyber RT node.

##### `create_publisher(channel: str, message_type: Type[Message]) -> bool`

Create a publisher for a channel.

##### `create_subscriber(channel: str, message_type: Type[Message], callback: Callable) -> bool`

Create a subscriber for a channel.

##### `publish(channel: str, message: Message) -> bool`

Publish a message to a channel.

### `TopicMapper`

Middle-level interface providing type-to-channel mapping.

#### Constructor

```python
TopicMapper(cyber_core: CyberCore)
```

#### Methods

##### `register_mapping(name: str, channel: str, message_type: Type[Message], description: str = "") -> None`

Register a mapping from message type to channel.

**Parameters:**
- `name`: Mapping name (for reference)
- `channel`: Channel name
- `message_type`: Protobuf message class
- `description`: Optional description

##### `get_channel_by_type(message_type: Type[Message]) -> Optional[str]`

Get channel for a message type.

##### `publish_by_type(message: Message) -> bool`

Publish message using type mapping.

##### `create_subscriber_for_type(message_type: Type[Message], callback: Callable) -> bool`

Create subscriber using type mapping.

### `SubscriptionManager`

High-level subscription management with advanced callback features.

#### Constructor

```python
SubscriptionManager(cyber_core: CyberCore, topic_mapper: TopicMapper = None)
```

#### Methods

##### `subscribe(channel: str, message_type: Type[Message]) -> bool`

Subscribe to a channel.

##### `add_callback(channel: str, callback: Callable, **options) -> bool`

Add callback with advanced options.

**Options:**
- `priority`: Execution priority (int)
- `condition`: Filter function
- `once`: One-time execution (bool)
- `rate_limit`: Rate limiting (float)

##### `remove_callback(channel: str, callback: Callable) -> bool`

Remove a specific callback.

##### `get_latest_message(channel: str) -> Optional[Message]`

Get latest message from channel.

##### `wait_for_message(channel: str, timeout: float) -> Optional[Message]`

Wait for message with timeout.

## Message Builders

### `ControlCommandBuilder`

Builder for creating Apollo control commands.

#### Constructor

```python
ControlCommandBuilder()
```

#### Methods

##### `set_header(module_name: str, sequence_num: int) -> 'ControlCommandBuilder'`

Set message header information.

##### `set_speed(speed: float) -> 'ControlCommandBuilder'`

Set target speed in m/s.

##### `set_steering_target(angle: float) -> 'ControlCommandBuilder'`

Set steering angle in percentage (-100 to 100).

##### `set_throttle(throttle: float) -> 'ControlCommandBuilder'`

Set throttle percentage (0 to 100).

##### `set_brake(brake: float) -> 'ControlCommandBuilder'`

Set brake percentage (0 to 100).

##### `set_gear(gear: int) -> 'ControlCommandBuilder'`

Set gear position.

**Gear Values:**
- `0`: Neutral
- `1`: Drive
- `2`: Reverse
- `3`: Park

##### `set_turn_signal(signal: int) -> 'ControlCommandBuilder'`

Set turn signal state.

**Signal Values:**
- `0`: None
- `1`: Left
- `2`: Right
- `3`: Hazard

##### `set_high_beam(enabled: bool) -> 'ControlCommandBuilder'`

Set high beam headlight state.

##### `set_low_beam(enabled: bool) -> 'ControlCommandBuilder'`

Set low beam headlight state.

##### `set_horn(enabled: bool) -> 'ControlCommandBuilder'`

Set horn state.

##### `build() -> Message`

Build the final control command message.

**Returns:**
- `Message`: Apollo control command protobuf

##### `reset() -> 'ControlCommandBuilder'`

Reset builder to default values.

#### Example Usage

```python
builder = ControlCommandBuilder()

# Method chaining
cmd = (builder
       .set_header("my_module", 1)
       .set_speed(5.0)
       .set_steering_target(-10.0)  # Turn right
       .set_brake(0.0)
       .set_gear(1)  # Drive
       .set_turn_signal(2)  # Right turn signal
       .set_low_beam(True)
       .build())

# Send the command
api.send_by_type(cmd)

# Reset for next command
builder.reset()
```

## Configuration

### Apollo Configuration

The `apollo_config` module handles dynamic import of Apollo protobuf messages.

#### Functions

##### `import_control_cmd() -> Optional[Module]`

Import Apollo control command protobuf module.

**Returns:**
- `Optional[Module]`: Module containing `ControlCommand` class or None if import fails

##### `import_chassis() -> Optional[Module]`

Import Apollo chassis protobuf module.

##### `import_localization() -> Optional[Module]`

Import Apollo localization protobuf module.

#### Example

```python
from whl_can.config.apollo_config import import_control_cmd

control_pb2 = import_control_cmd()
if control_pb2:
    # Use control_pb2.ControlCommand
    cmd = control_pb2.ControlCommand()
else:
    print("Apollo control protobuf not available")
```

### Default Topic Mappings

The `DefaultTopicMapper` provides pre-configured Apollo topic mappings:

```python
DEFAULT_MAPPINGS = {
    "control_command": "/apollo/control",
    "chassis": "/apollo/chassis",
    "localization": "/apollo/localization/pose",
    "planning": "/apollo/planning",
    "prediction": "/apollo/prediction",
    "routing": "/apollo/routing_response",
    "monitor": "/apollo/monitor",
}
```

## Error Handling

### Exceptions

#### `CyberAPIException`

Base exception for API errors.

```python
try:
    api.send_message("/invalid/channel", message)
except CyberAPIException as e:
    print(f"API error: {e}")
```

### Error Patterns

#### Initialization Errors

```python
api = CyberAPI("my_node")
if not api.initialize():
    print("Failed to initialize - check Apollo environment")
    sys.exit(1)
```

#### Message Send Errors

```python
success = api.send_by_type(message)
if not success:
    print("Failed to send message - check channel and message type")
```

#### Subscription Errors

```python
def error_handler(channel: str, message):
    try:
        # Process message
        speed = message.speed_mps
    except AttributeError as e:
        print(f"Message parsing error: {e}")

api.subscribe_to_chassis(error_handler)
```

### Best Practices

1. **Always check return values** for initialization and send operations
2. **Use context managers** when possible for automatic cleanup
3. **Handle message parsing errors** in callback functions
4. **Verify Apollo environment** before starting applications
5. **Use appropriate log levels** for debugging

## Examples

### Basic Publisher

```python
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder

with CyberAPI("publisher_example") as api:
    builder = ControlCommandBuilder()

    for i in range(10):
        cmd = (builder
               .reset()
               .set_header("example", i)
               .set_speed(i * 0.5)
               .set_steering_target(i * 2.0)
               .build())

        if api.send_by_type(cmd):
            print(f"Sent command {i}")
        else:
            print(f"Failed to send command {i}")

        time.sleep(0.1)
```

### Subscriber with Callbacks

```python
from whl_can.communication import CyberAPI

def on_chassis(channel: str, message):
    print(f"Speed: {message.speed_mps:.2f} m/s")

def on_high_speed(channel: str, message):
    print("WARNING: High speed detected!")

with CyberAPI("subscriber_example") as api:
    # Basic subscription
    api.subscribe_to_chassis(on_chassis)

    # Conditional callback for high speed
    api.add_callback(
        "/apollo/chassis",
        on_high_speed,
        condition=lambda ch, msg: msg.speed_mps > 20.0
    )

    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")
```

### Bidirectional Communication

```python
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder

def adaptive_control(chassis_channel: str, chassis_msg):
    """Adjust control based on current chassis state"""
    current_speed = chassis_msg.speed_mps

    # Slow down if going too fast
    if current_speed > 10.0:
        cmd = (builder
               .reset()
               .set_speed(5.0)  # Reduce speed
               .set_brake(20.0)  # Apply light brake
               .build())
        api.send_by_type(cmd)

with CyberAPI("adaptive_controller") as api:
    builder = ControlCommandBuilder()

    # Subscribe to chassis for feedback
    api.subscribe_to_chassis(adaptive_control)

    # Send initial control command
    initial_cmd = (builder
                   .set_speed(8.0)
                   .set_gear(1)  # Drive
                   .build())
    api.send_by_type(initial_cmd)

    # Keep running
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Stopping adaptive controller...")
```

### Message Filtering and Statistics

```python
from whl_can.communication import CyberAPI, create_rate_limit_condition

def log_stats():
    stats = api.get_subscription_stats("/apollo/chassis")
    if stats:
        print(f"Chassis messages: {stats['message_count']}")
        print(f"Callbacks executed: {stats['callback_count']}")

with CyberAPI("stats_example") as api:
    # Rate-limited logging
    rate_limit = create_rate_limit_condition(1.0)  # 1 Hz
    api.add_callback(
        "/apollo/chassis",
        lambda ch, msg: log_stats(),
        condition=rate_limit
    )

    # Subscribe to chassis
    api.subscribe_to_chassis(lambda ch, msg: None)  # Silent subscription

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        # Print final statistics
        for channel in api.get_all_subscriptions():
            stats = api.get_subscription_stats(channel)
            if stats:
                print(f"\nFinal stats for {channel}:")
                print(f"  Messages: {stats['message_count']}")
                print(f"  Runtime: {time.time() - stats['start_time']:.1f}s")
```

This API reference covers the complete WHL-CAN library interface. For more examples, see the `examples/` directory in the repository.