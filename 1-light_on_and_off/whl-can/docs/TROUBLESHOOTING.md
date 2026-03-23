# WHL-CAN Troubleshooting Guide

This comprehensive troubleshooting guide helps diagnose and resolve common issues with WHL-CAN.

## Table of Contents

- [Installation Issues](#installation-issues)
- [Apollo Integration Problems](#apollo-integration-problems)
- [Runtime Errors](#runtime-errors)
- [Performance Issues](#performance-issues)
- [UI Display Problems](#ui-display-problems)
- [Network and Communication Issues](#network-and-communication-issues)
- [Advanced Debugging](#advanced-debugging)
- [Getting Help](#getting-help)

## Installation Issues

### Python Version Compatibility

**Problem:** `SyntaxError` or compatibility errors during installation

**Symptoms:**
```
SyntaxError: invalid syntax
ModuleNotFoundError: No module named 'typing_extensions'
```

**Solutions:**
```bash
# Check Python version
python3 --version

# Must be 3.8 or higher
# Update Python if necessary
sudo apt update
sudo apt install python3.9 python3.9-venv python3.9-pip

# Use specific Python version
python3.9 -m pip install whl-can
```

### Package Installation Failures

**Problem:** `pip install` fails with dependency errors

**Symptoms:**
```
ERROR: Could not find a version that satisfies the requirement
Building wheel for package failed
```

**Solutions:**
```bash
# Update pip and setuptools
python3 -m pip install --upgrade pip setuptools wheel

# Install with verbose output to see exact error
pip install -v whl-can

# Use uv for faster, more reliable installation
curl -LsSf https://astral.sh/uv/install.sh | sh
uv pip install whl-can

# Install system dependencies if needed
sudo apt install python3-dev build-essential
```

### Virtual Environment Issues

**Problem:** Virtual environment activation fails or packages not found

**Solutions:**
```bash
# Create fresh virtual environment
python3 -m venv --clear .venv
source .venv/bin/activate

# Verify activation
which python
which pip

# Install in editable mode for development
pip install -e .

# Check installation
python -c "import whl_can; print('Success')"
```

## Apollo Integration Problems

### Apollo Environment Not Found

**Problem:** `ImportError: No module named 'cyber_py3'`

**Symptoms:**
```
ImportError: No module named 'cyber_py3'
ModuleNotFoundError: No module named 'modules.control.proto'
```

**Solutions:**
```bash
# 1. Source Apollo environment
source /apollo/scripts/apollo.bashrc

# 2. Check if Apollo is properly installed
ls /apollo/cyber/python/
ls /apollo/py_proto/

# 3. Add to shell profile for permanent fix
echo 'source /apollo/scripts/apollo.bashrc' >> ~/.bashrc

# 4. Manual PYTHONPATH setup if needed
export PYTHONPATH=/apollo/cyber/python:/apollo/py_proto:$PYTHONPATH

# 5. Verify Cyber RT availability
python3 -c "
import sys
sys.path.append('/apollo/cyber/python')
import cyber_py3
print('Cyber RT available')
"
```

### Control Protobuf Import Errors

**Problem:** `Failed to import control_cmd_pb2`

**Symptoms:**
```
Failed to import control_cmd_pb2. Please check Apollo protobuf configuration.
AttributeError: module 'modules.control.proto' has no attribute 'control_cmd_pb2'
```

**Solutions:**
```bash
# 1. Build Apollo protobuf messages
cd /apollo
bash apollo.sh build_py_proto

# 2. Build specific control module
bazel build //modules/control/proto:control_cmd_py_pb2

# 3. Check protobuf files exist
ls /apollo/py_proto/modules/control/proto/
ls /apollo/bazel-bin/modules/control/proto/

# 4. Manual protobuf generation if needed
cd /apollo
python3 -m grpc_tools.protoc \
    --proto_path=modules/control/proto \
    --python_out=py_proto/modules/control/proto \
    modules/control/proto/control_cmd.proto

# 5. Verify import works
python3 -c "
import sys
sys.path.append('/apollo/py_proto')
from modules.control.proto import control_cmd_pb2
print('Control protobuf available')
"
```

### Apollo Version Compatibility

**Problem:** Protobuf message structure mismatch

**Symptoms:**
```
AttributeError: 'ControlCommand' object has no attribute 'speed'
TypeError: Can't set composite field
```

**Solutions:**
```bash
# 1. Check Apollo version
cat /apollo/VERSION

# 2. Check protobuf definition
cat /apollo/modules/control/proto/control_cmd.proto | grep -A 20 "message ControlCommand"

# 3. Update WHL-CAN for your Apollo version
# Check the proto_handlers/control_handler.py for field mappings

# 4. Debug field availability
python3 -c "
from modules.control.proto import control_cmd_pb2
cmd = control_cmd_pb2.ControlCommand()
print('Available fields:', [field.name for field in cmd.DESCRIPTOR.fields])
"
```

## Runtime Errors

### Cyber RT Initialization Failures

**Problem:** `Failed to initialize cyber communication`

**Symptoms:**
```
Failed to initialize CyberAPI 'whl_can_controller'
cyber_py3.init() failed
```

**Solutions:**
```bash
# 1. Check if cyber_launch is running
pgrep -f cyber_launch
ps aux | grep cyber

# 2. Start cyber_launch if not running
cyber_launch start

# 3. Check network configuration
export CYBER_IP=127.0.0.1
export CYBER_PORT=8888

# 4. Test basic Cyber RT functionality
python3 -c "
import cyber_py3
cyber_py3.init()
node = cyber_py3.Node('test_node')
print('Node created successfully')
cyber_py3.shutdown()
"

# 5. Check system resources
free -h  # Memory
df -h    # Disk space
ulimit -n  # File descriptors
```

### Publisher/Subscriber Creation Errors

**Problem:** Cannot create publishers or subscribers

**Symptoms:**
```
Failed to create publisher for channel /apollo/control
Failed to create subscriber for channel /apollo/chassis
```

**Solutions:**
```python
# Debug publisher creation
from whl_can.communication import CyberAPI

api = CyberAPI('debug_node')
if api.initialize():
    # Check if channel name is correct
    print("Testing publisher creation...")

    # Try with correct message type
    from modules.control.proto import control_cmd_pb2
    success = api.create_publisher('/apollo/control', control_cmd_pb2.ControlCommand)
    print(f"Publisher creation: {success}")

    # List existing channels
    import cyber_py3
    channels = cyber_py3.ChannelUtils.GetChannels()
    print(f"Existing channels: {channels}")
```

### Message Publishing Failures

**Problem:** `send_by_type()` returns False

**Symptoms:**
```python
success = api.send_by_type(control_message)
# success is False
```

**Solutions:**
```python
# Debug message publishing
def debug_message_publishing():
    from whl_can.communication import CyberAPI
    from whl_can.proto_handlers import ControlCommandBuilder

    api = CyberAPI('debug_publisher')
    if not api.initialize():
        print("Failed to initialize API")
        return

    builder = ControlCommandBuilder()
    cmd = builder.set_speed(1.0).build()

    # Check message validity
    print(f"Message type: {type(cmd)}")
    print(f"Message valid: {cmd.IsInitialized()}")

    # Check channel mapping
    from modules.control.proto import control_cmd_pb2
    channel = api.get_channel_by_type(control_cmd_pb2.ControlCommand)
    print(f"Mapped channel: {channel}")

    # Try direct send
    success = api.send_message('/apollo/control', cmd)
    print(f"Direct send success: {success}")

    # Try type-based send
    success = api.send_by_type(cmd)
    print(f"Type-based send success: {success}")

debug_message_publishing()
```

### Callback Registration Issues

**Problem:** Callbacks not being called

**Solutions:**
```python
# Debug callback registration
def debug_callbacks():
    from whl_can.communication import CyberAPI

    # Simple callback for testing
    def test_callback(channel, message):
        print(f"Callback triggered: {channel}")

    api = CyberAPI('debug_subscriber')
    if api.initialize():
        # Subscribe to a known active channel
        success = api.subscribe_to_type(
            control_cmd_pb2.ControlCommand,
            test_callback
        )
        print(f"Subscription success: {success}")

        # Check subscription list
        subscriptions = api.get_all_subscriptions()
        print(f"Active subscriptions: {subscriptions}")

        # Keep alive to receive messages
        import time
        print("Waiting for messages...")
        time.sleep(10)

debug_callbacks()
```

## Performance Issues

### High CPU Usage

**Problem:** WHL-CAN consuming excessive CPU

**Symptoms:**
```bash
# top shows high CPU usage
top -p $(pgrep -f whl-can)
```

**Solutions:**
```bash
# 1. Profile CPU usage
python3 -m cProfile -o profile.stats whl-can
python3 -c "
import pstats
p = pstats.Stats('profile.stats')
p.sort_stats('cumulative').print_stats(20)
"

# 2. Reduce UI refresh rate
# In code: ui_refresh_rate = 5.0  # Lower value

# 3. Optimize control frequency
# In code: control_frequency = 50.0  # Reasonable value

# 4. Check for infinite loops in callbacks
# Add logging to callback functions

# 5. Monitor specific threads
htop  # Check thread-specific usage
```

### High Memory Usage

**Problem:** Memory consumption keeps growing

**Solutions:**
```python
# Memory profiling
import tracemalloc
import psutil
import time

def monitor_memory():
    tracemalloc.start()
    process = psutil.Process()

    while True:
        # Memory snapshot
        snapshot = tracemalloc.take_snapshot()
        top_stats = snapshot.statistics('lineno')

        # Process memory
        memory_info = process.memory_info()
        print(f"RSS: {memory_info.rss / 1024 / 1024:.1f}MB")

        # Top memory allocations
        for stat in top_stats[:5]:
            print(stat)

        time.sleep(10)

# Run in background thread
import threading
threading.Thread(target=monitor_memory, daemon=True).start()
```

### Message Latency Issues

**Problem:** High latency in control commands

**Solutions:**
```python
# Measure message latency
import time
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder

def measure_latency():
    api = CyberAPI('latency_test')
    api.initialize()

    builder = ControlCommandBuilder()
    latencies = []

    for i in range(100):
        start_time = time.time()

        cmd = builder.reset().set_speed(i * 0.1).build()
        success = api.send_by_type(cmd)

        end_time = time.time()
        latency = (end_time - start_time) * 1000  # ms

        if success:
            latencies.append(latency)

        time.sleep(0.01)

    print(f"Average latency: {sum(latencies)/len(latencies):.2f}ms")
    print(f"Max latency: {max(latencies):.2f}ms")
    print(f"Min latency: {min(latencies):.2f}ms")

measure_latency()
```

## UI Display Problems

### Terminal Compatibility Issues

**Problem:** UI elements not displaying correctly

**Symptoms:**
```
Garbled text, missing colors, layout issues
UnicodeDecodeError, terminal encoding problems
```

**Solutions:**
```bash
# 1. Check terminal capabilities
echo $TERM
tput colors

# 2. Set compatible terminal
export TERM=xterm-256color

# 3. Test Rich library compatibility
python3 -c "
from rich.console import Console
console = Console()
console.print('[bold red]Test[/] [green]Colors[/]')
"

# 4. For SSH sessions
ssh -X user@host  # Enable X11 forwarding

# 5. Alternative terminals
# Try: gnome-terminal, xterm, konsole

# 6. Disable Rich if necessary
export WHL_CAN_SIMPLE_UI=1  # Use simple text UI
```

### TTY Access Issues

**Problem:** `Permission denied: '/dev/tty'`

**Symptoms:**
```
PermissionError: [Errno 13] Permission denied: '/dev/tty'
```

**Solutions:**
```bash
# 1. Add user to tty group
sudo usermod -a -G tty $USER
# Logout and login again

# 2. Check current groups
groups $USER

# 3. Run in proper terminal (not IDE)
# Open native terminal emulator

# 4. Check TTY permissions
ls -l /dev/tty
# Should show: crw-rw-rw-

# 5. Alternative input method
export WHL_CAN_INPUT_METHOD=keyboard  # Use alternative input
```

### Keyboard Input Problems

**Problem:** Keys not being detected

**Solutions:**
```python
# Test keyboard input
def test_keyboard():
    import readchar

    print("Press keys (q to quit):")
    while True:
        try:
            key = readchar.readkey()
            print(f"Key pressed: {repr(key)}")
            if key.lower() == 'q':
                break
        except Exception as e:
            print(f"Error: {e}")

test_keyboard()
```

## Network and Communication Issues

### Cyber RT Network Problems

**Problem:** Nodes cannot communicate

**Solutions:**
```bash
# 1. Check network configuration
ip addr show
netstat -tuln | grep 8888

# 2. Set Cyber RT network variables
export CYBER_IP=127.0.0.1  # For local testing
export CYBER_IP=0.0.0.0    # For network access

# 3. Check firewall settings
sudo ufw status
sudo iptables -L

# 4. Test port connectivity
telnet localhost 8888

# 5. Check Apollo network config
cat /apollo/cyber/conf/cyber.pb.conf
```

### Message Routing Issues

**Problem:** Messages not reaching intended targets

**Solutions:**
```bash
# 1. Use cyber_monitor to check message flow
cyber_monitor

# 2. List active channels
cyber_channel list

# 3. Monitor specific channel
cyber_channel echo /apollo/control

# 4. Check message rates
cyber_channel hz /apollo/control

# 5. Record and playback messages
cyber_recorder record -o test.record -c /apollo/control
cyber_recorder play -f test.record
```

## Advanced Debugging

### Enable Debug Logging

```python
# Enable comprehensive logging
import logging

# Configure root logger
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('whl_can_debug.log'),
        logging.StreamHandler()
    ]
)

# Enable specific loggers
logging.getLogger('whl_can').setLevel(logging.DEBUG)
logging.getLogger('cyber_py3').setLevel(logging.DEBUG)

# Run WHL-CAN with debug output
from whl_can import WhlCanController
controller = WhlCanController()
```

### System Information Collection

```bash
#!/bin/bash
# debug_info.sh - Collect system information for troubleshooting

echo "=== WHL-CAN Debug Information ===" > debug_info.txt
echo "Date: $(date)" >> debug_info.txt
echo "" >> debug_info.txt

echo "=== System Information ===" >> debug_info.txt
uname -a >> debug_info.txt
cat /etc/os-release >> debug_info.txt
echo "" >> debug_info.txt

echo "=== Python Information ===" >> debug_info.txt
python3 --version >> debug_info.txt
which python3 >> debug_info.txt
pip3 list | grep -E "(whl-can|protobuf|rich|readchar)" >> debug_info.txt
echo "" >> debug_info.txt

echo "=== Apollo Information ===" >> debug_info.txt
echo "APOLLO_ROOT_DIR: $APOLLO_ROOT_DIR" >> debug_info.txt
echo "PYTHONPATH: $PYTHONPATH" >> debug_info.txt
ls -la /apollo/cyber/python/ >> debug_info.txt 2>&1
ls -la /apollo/py_proto/modules/control/proto/ >> debug_info.txt 2>&1
echo "" >> debug_info.txt

echo "=== Process Information ===" >> debug_info.txt
pgrep -f cyber_launch >> debug_info.txt 2>&1
pgrep -f whl-can >> debug_info.txt 2>&1
echo "" >> debug_info.txt

echo "=== Network Information ===" >> debug_info.txt
echo "CYBER_IP: $CYBER_IP" >> debug_info.txt
netstat -tuln | grep 8888 >> debug_info.txt 2>&1
echo "" >> debug_info.txt

echo "Debug information saved to debug_info.txt"
```

### Core Dump Analysis

```bash
# Enable core dumps
ulimit -c unlimited
echo 'kernel.core_pattern=/tmp/core.%e.%p.%t' | sudo tee -a /etc/sysctl.conf

# Install debugging tools
sudo apt install gdb python3-dbg

# Analyze core dump
gdb python3 /tmp/core.whl-can.*
# In gdb:
# (gdb) bt
# (gdb) py-bt
# (gdb) info registers
```

### Memory Leak Detection

```python
# memory_leak_detector.py
import gc
import tracemalloc
import time
from whl_can import WhlCanController

def detect_memory_leaks():
    tracemalloc.start()

    controller = WhlCanController()
    controller.initialize()

    initial_snapshot = tracemalloc.take_snapshot()

    # Run for a while
    start_time = time.time()
    while time.time() - start_time < 60:  # 1 minute
        # Simulate normal operation
        state = controller.get_control_state()
        time.sleep(0.1)

    # Take final snapshot
    final_snapshot = tracemalloc.take_snapshot()

    # Compare snapshots
    top_stats = final_snapshot.compare_to(initial_snapshot, 'lineno')

    print("Top 10 memory growth locations:")
    for stat in top_stats[:10]:
        print(stat)

    # Force garbage collection
    gc.collect()

detect_memory_leaks()
```

## Getting Help

### Before Asking for Help

1. **Check this troubleshooting guide** thoroughly
2. **Search existing issues** on GitHub
3. **Collect debug information** using the script above
4. **Create a minimal reproduction case**

### Information to Include

When reporting issues, please include:

```bash
# System information
uname -a
python3 --version
cat /etc/os-release

# Apollo information
echo $APOLLO_ROOT_DIR
cat /apollo/VERSION 2>/dev/null || echo "Apollo version unknown"

# WHL-CAN information
pip list | grep whl-can

# Error messages
# Include complete stack trace and error messages

# Steps to reproduce
# Exact commands and sequence that triggers the issue
```

### Where to Get Help

1. **GitHub Issues**: [https://github.com/wheelos-tools/whl-can/issues](https://github.com/wheelos-tools/whl-can/issues)
2. **Apollo Forums**: For Apollo-specific issues
3. **Email Support**: support@wheelos.cn
4. **Documentation**: Check all docs in the `docs/` directory

### Creating Good Bug Reports

Include:
- Clear, descriptive title
- Steps to reproduce
- Expected vs actual behavior
- Environment information
- Complete error messages
- Minimal code example

### Community Support

- Share solutions that worked for you
- Help others with similar issues
- Contribute to documentation
- Report new issues you discover

Remember: The more detailed information you provide, the faster we can help resolve your issue!