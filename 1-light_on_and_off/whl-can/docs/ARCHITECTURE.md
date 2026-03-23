# WHL-CAN Architecture Documentation

## Overview

The WHL-CAN library uses a three-layer architecture design, providing more flexible and powerful cyber communication functionality.

## Three-Layer Architecture

### 1. Low-level Interface (CyberCore)
Implements basic cyber communication functionality, supporting sending any protobuf message to any channel.

```python
from whl_can.communication import CyberCore

# Create core instance
cyber_core = CyberCore("my_node")
cyber_core.initialize()

# Create publisher
cyber_core.create_publisher("/custom/channel", MessageType)

# Send message
cyber_core.publish("/custom/channel", message)

# Create subscriber
def callback(channel, message):
    print(f"Received message: {channel}")

cyber_core.create_subscriber("/custom/channel", MessageType, callback)
```

### 2. Middle-level Interface (TopicMapper)
Provides mapping functionality from protobuf types to Apollo channels.

```python
from whl_can.communication import TopicMapper, CyberCore

cyber_core = CyberCore("my_node")
cyber_core.initialize()

topic_mapper = TopicMapper(cyber_core)

# Register mapping
topic_mapper.register_mapping(
    "control_command",
    "/apollo/control", 
    ControlCommand,
    "Vehicle control commands"
)

# Send message by type
topic_mapper.publish_by_type(control_message)

# Create subscriber by type
topic_mapper.create_subscriber_for_type(ControlCommand, callback)
```

### 3. High-level Interface (SubscriptionManager)
Implements on-demand listening and advanced callback functionality.

```python
from whl_can.communication import SubscriptionManager, CyberCore

cyber_core = CyberCore("my_node")
cyber_core.initialize()

sub_manager = SubscriptionManager(cyber_core)

# Subscribe to channel
sub_manager.subscribe("/apollo/chassis", ChassisType)

# Add callback (supports priority, conditions, one-time, etc.)
sub_manager.add_callback(
    "/apollo/chassis",
    callback_function,
    priority=10,
    condition=lambda ch, msg: msg.speed > 5.0
)

# Get latest message
latest_msg = sub_manager.get_latest_message("/apollo/chassis")

# Wait for message
msg = sub_manager.wait_for_message("/apollo/chassis", timeout=5.0)
```

## API (CyberAPI)

The simplest way to use is through the API, which integrates all three layers of functionality:

```python
from whl_can.communication import CyberAPI

# Use context manager for automatic initialization and cleanup
with CyberAPI("my_node") as api:
    
    # Low-level: Send directly to specified channel
    api.send_message("/custom/channel", message)
    
    # Middle-level: Send through mapping
    api.send_by_type(control_message)  # Automatically find corresponding channel
    
    # High-level: On-demand subscription and callbacks
    api.subscribe_to_type(ChassisType, my_callback)
    
    # Convenience methods
    api.subscribe_to_chassis(chassis_callback)
    api.subscribe_to_localization(localization_callback)
    api.publish_control_command(control_msg)
```

## Core Features

### 1. On-demand Listening
Only starts actually listening to messages when callback functions are registered, avoiding resource waste.

### 2. Callback Function Registration
Supports multiple callback modes:
- Multiple callback functions, executed by priority
- Conditional callbacks: only execute when conditions are met
- One-time callbacks: execute only once then automatically removed
- Rate limiting: limit callback execution frequency

### 3. Message Filtering
Supports custom message filters that filter messages before callback execution.

### 4. Message Caching
Automatically caches latest messages, supports retrieving message history.

### 5. Statistics
Provides detailed subscription and message statistics.

## Usage Examples

See `examples/api_example.py` for complete usage examples.

## Compatibility

The architecture maintains compatibility with the old API, existing code can continue to use old interfaces like `CyberManager`. Projects are recommended to use the `CyberAPI` interface.

## Migration Guide

### Migrating from Legacy CyberManager

**Legacy code:**
```python
from whl_can.communication import CyberManager

manager = CyberManager("node_name")
manager.initialize()
manager.create_publisher("/apollo/control", ControlCommand)
manager.publish("/apollo/control", message)
```

**Code:**
```python
from whl_can.communication import CyberAPI

with CyberAPI("node_name") as api:
    api.send_by_type(message)  # Automatically find corresponding channel
```

### Major Improvements

1. **Simpler API**: Interface reduces learning cost
2. **Automatic Mapping**: Pre-configured Apollo standard mappings
3. **Flexible Subscription**: Supports multiple callback modes
4. **Better Error Handling**: Unified exception handling
5. **Resource Management**: Context manager automatically cleans up resources
6. **Extensibility**: Easy to add new message types and channels
