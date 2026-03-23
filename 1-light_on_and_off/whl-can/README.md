# WHL-CAN: Apollo Cyber RT Keyboard Controller

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Apollo](https://img.shields.io/badge/Apollo-Cyber%20RT-green.svg)](https://cyber-rt.readthedocs.io/)

A sophisticated Linux terminal-based keyboard controller for autonomous driving vehicles, built on the Apollo Cyber RT framework. WHL-CAN provides real-time vehicle control through an intuitive keyboard interface with a rich terminal UI.

## 🌟 Features

### 🚗 Vehicle Control
- **Speed Control**: Accelerate/decelerate with keyboard inputs
- **Steering Control**: Real-time steering angle adjustment
- **Gear Management**: Cycle through P/R/N/D gear positions
- **Brake Control**: Proportional brake control with emergency stop
- **Electronic Parking Brake (EPB)**: Toggle parking brake functionality

### 💡 Lighting & Signals
- **High/Low Beam Control**: Toggle headlight beams
- **Turn Signals**: Left/right indicators with hazard warning mode
- **Horn Control**: Audio signal activation
- **Emergency Lights**: Emergency flasher control
- **Automatic Turn Signals**: Steering-angle based turn signal activation

### 🖥️ Rich Terminal Interface
- **Real-time Status Display**: Live vehicle parameter monitoring
- **Interactive Controls Panel**: Visual feedback for all inputs
- **Help System**: Built-in keyboard shortcuts reference
- **Modern UI**: Rich library-powered terminal interface with colors and tables

### 🔌 Apollo Integration
- **Three-Layer Architecture**: Low, middle, and high-level API abstractions
- **Cyber RT Communication**: Native Apollo Cyber RT message publishing
- **Standard Topic Mapping**: Pre-configured Apollo channel mappings
- **Protobuf Support**: Full Apollo protobuf message compatibility

## 📋 Table of Contents

- [Installation](#-installation)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Examples](#-examples)
- [Configuration](#-configuration)
- [Development](#-development)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

## 🚀 Installation

### Option 1: Using pip (Recommended)

```bash
pip install whl-can
```

### Option 2: Using uv (Fast)

```bash
uv add whl-can
```

### Option 3: From Source (Development)

```bash
git clone https://github.com/wheelos-tools/whl-can.git
cd whl-can
pip install -e .
```

### Option 4: Development with uv

```bash
git clone https://github.com/wheelos-tools/whl-can.git
cd whl-can
uv sync
source .venv/bin/activate
```

## 🔧 Prerequisites

### System Requirements
- **Operating System**: Linux (Ubuntu 18.04+ recommended)
- **Python**: 3.8 or higher
- **Apollo Cyber RT**: Properly installed and sourced
- **Terminal**: TTY-compatible terminal emulator

### Apollo Environment Setup

Before using WHL-CAN, ensure your Apollo environment is properly configured:

```bash
# Source Apollo environment
source /apollo/scripts/apollo.bashrc

# Verify Cyber RT is available
python3 -c "import cyber_py3; print('Cyber RT available')"

# Check for control protobuf messages
python3 -c "
try:
    from modules.control.proto import control_cmd_pb2
    print('Control protobuf available')
except ImportError:
    print('Control protobuf not found - please build Apollo')
"
```

### Dependencies Verification

```bash
# Check required Python packages
python3 -c "
import readchar, rich, protobuf
print('All dependencies available')
"
```

## ⚡ Quick Start

### 1. Command Line Interface

Launch the keyboard controller:

```bash
whl-can
```

### 2. Python API Usage

```python
from whl_can import WhlCanController

def main():
    controller = WhlCanController()
    if controller.initialize():
        print("Controller initialized successfully")
        controller.start()  # Starts the UI and control loop
    else:
        print("Failed to initialize controller")

if __name__ == "__main__":
    main()
```

### 3. Advanced API Usage

```python
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder

# Use the three-layer API architecture
with CyberAPI("my_controller") as api:
    builder = ControlCommandBuilder()

    # Build a control command
    cmd = builder.set_speed(5.0).set_steering_target(0.2).build()

    # Send via Apollo standard channels
    api.send_by_type(cmd)
```

## 🎮 Usage

### Keyboard Controls

| Key | Action | Description |
|-----|--------|-------------|
| `w` | Accelerate | Increase forward speed |
| `s` | Decelerate | Decrease speed (reverse when negative) |
| `a` | Turn Left | Increase steering angle (positive) |
| `d` | Turn Right | Decrease steering angle (negative) |
| `m` | Change Gear | Cycle through P → R → N → D |
| `b` | Brake+ | Increase brake pressure |
| `B` | Brake- | Decrease brake pressure |
| `p` | EPB Toggle | Toggle Electronic Parking Brake |
| `Space` | Emergency Stop | Set speed to 0, max brake |
| `h` | High Beam | Toggle high beam headlights |
| `l` | Low Beam | Toggle low beam headlights |
| `H` | Horn | Toggle horn |
| `e` | Emergency Light | Toggle emergency flashers |
| `t` | Left Turn Signal | Toggle left turn indicator |
| `T` | Right Turn Signal | Toggle right turn indicator |
| `y` | Hazard Warning | Toggle hazard warning lights |
| `o` | Turn Signal Threshold+ | Increase auto-signal threshold |
| `O` | Turn Signal Threshold- | Decrease auto-signal threshold |
| `q` | Quit | Exit the application |

### Control Ranges

| Parameter | Range | Unit | Description |
|-----------|-------|------|-------------|
| Speed | -5.0 to 5.0 | m/s | Vehicle longitudinal speed |
| Steering | -100.0 to 100.0 | % | Steering wheel angle percentage |
| Brake | 0.0 to 100.0 | % | Brake pedal pressure percentage |
| Gear | P, R, N, D | - | Transmission gear position |
| EPB | 0, 1 | - | Electronic Parking Brake state |

## 📚 API Documentation

### Core Classes

#### `WhlCanController`
Main controller class that integrates keyboard input with Cyber RT communication.

```python
from whl_can import WhlCanController

controller = WhlCanController()
```

**Methods:**
- `initialize() -> bool`: Initialize Cyber RT communication
- `start() -> None`: Start the UI and control loop
- `stop() -> None`: Stop the controller
- `get_control_state() -> Dict`: Get current control parameters

#### `CyberAPI`
Three-layer communication API for Apollo Cyber RT.

```python
from whl_can.communication import CyberAPI

api = CyberAPI("node_name", use_default_mappings=True)
```

**Methods:**
- `initialize() -> bool`: Initialize Cyber communication
- `send_message(channel: str, message) -> bool`: Low-level message sending
- `send_by_type(message) -> bool`: Send via type mapping
- `subscribe_to_type(msg_type, callback) -> bool`: Subscribe with callback
- `subscribe_to_chassis(callback) -> bool`: Subscribe to chassis data
- `subscribe_to_localization(callback) -> bool`: Subscribe to localization

#### `RichUI`
Modern terminal user interface using the Rich library.

```python
from whl_can.core.ui import RichUI

ui = RichUI()
ui.start()  # Starts the interactive UI
```

### Message Builders

#### `ControlCommandBuilder`
Builder pattern for creating Apollo control commands.

```python
from whl_can.proto_handlers import ControlCommandBuilder

builder = ControlCommandBuilder()
cmd = (builder
       .set_speed(5.0)
       .set_steering_target(0.2)
       .set_low_beam(True)
       .set_turn_signal(1)  # LEFT
       .build())
```

**Available Methods:**
- `set_speed(speed: float)`: Set target speed
- `set_steering_target(angle: float)`: Set steering angle
- `set_throttle(throttle: float)`: Set throttle percentage
- `set_brake(brake: float)`: Set brake percentage
- `set_gear(gear: int)`: Set gear position
- `set_turn_signal(signal: int)`: Set turn signal (0=none, 1=left, 2=right)
- `set_high_beam(enabled: bool)`: Set high beam state
- `set_low_beam(enabled: bool)`: Set low beam state
- `set_horn(enabled: bool)`: Set horn state
- `set_header(module_name: str, sequence_num: int)`: Set message header
- `build()`: Build the final control command
- `reset()`: Reset builder to default state

## 💻 Examples

The `examples/` directory contains comprehensive usage examples:

### 1. Basic API Usage (`examples/api_example.py`)

Demonstrates all three layers of the API architecture:

```bash
cd examples
python3 api_example.py
```

Features demonstrated:
- Low-level direct channel communication
- Middle-level type-based messaging
- High-level subscription with callbacks
- Advanced callback features (conditional, rate-limited, one-time)
- Statistics and monitoring

### 2. Bidirectional Communication (`examples/bidirectional_example.py`)

Shows real-time communication with Apollo:

```bash
cd examples
python3 bidirectional_example.py
```

Features demonstrated:
- Publishing control commands to Apollo
- Subscribing to chassis and localization data
- Handling message parsing errors
- Graceful shutdown procedures

### 3. Running Examples

Ensure Apollo is running before executing examples:

```bash
# Terminal 1: Start Apollo (example)
cyber_launch start modules/control/launch/control.launch

# Terminal 2: Run example
cd /path/to/whl-can
python3 examples/api_example.py
```

## ⚙️ Configuration

### Environment Variables

```bash
# Optional: Set custom Apollo workspace
export APOLLO_ROOT_DIR=/path/to/apollo

# Optional: Set custom protobuf paths
export PYTHONPATH=$PYTHONPATH:/path/to/apollo/py_proto
```

### Topic Configuration

Default Apollo topic mappings (configurable):

```python
DEFAULT_TOPIC_MAPPINGS = {
    "control_command": "/apollo/control",
    "chassis": "/apollo/chassis",
    "localization": "/apollo/localization/pose",
    "planning": "/apollo/planning",
}
```

### Custom Topic Mapping

```python
from whl_can.communication import CyberAPI, TopicMapper

api = CyberAPI("custom_node", use_default_mappings=False)
mapper = api.topic_mapper

# Add custom mapping
mapper.register_mapping(
    "custom_control",
    "/custom/control/channel",
    ControlCommand,
    "Custom control channel"
)
```

## 🛠️ Development

### Setting up Development Environment

```bash
# Clone repository
git clone https://github.com/wheelos-tools/whl-can.git
cd whl-can

# Create virtual environment with uv (recommended)
uv sync

# Or with pip/venv
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Code Quality Tools

```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .

# Run all quality checks
uv run pytest --cov=whl_can tests/
```

### Project Structure

```
whl-can/
├── whl_can/                 # Main package
│   ├── core/               # Core controller and UI
│   │   ├── controller.py   # Main controller class
│   │   └── ui.py          # Rich-based terminal UI
│   ├── communication/      # Cyber RT communication layer
│   │   ├── api.py         # High-level API
│   │   ├── cyber_core.py  # Low-level Cyber RT interface
│   │   ├── subscription_manager.py  # Message subscription
│   │   └── topic_mapper.py          # Topic mapping
│   ├── config/            # Configuration
│   │   └── apollo_config.py  # Apollo protobuf imports
│   └── proto_handlers/    # Protobuf message builders
│       └── control_handler.py  # Control command builder
├── examples/              # Usage examples
├── tests/                # Test suite
├── docs/                 # Documentation
└── pyproject.toml        # Project configuration
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=whl_can --cov-report=html

# Run specific test categories
pytest -m unit        # Unit tests only
pytest -m integration # Integration tests only
pytest -m cyber       # Cyber RT tests only
```

### Test Categories

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **GUI Tests**: Test user interface components
- **Cyber Tests**: Test Cyber RT communication (requires Apollo)

### Test Structure

```
tests/
├── conftest.py              # Test configuration and fixtures
├── test_controller.py       # Controller tests
├── test_ui.py              # UI component tests
├── test_communication.py   # Communication layer tests
├── test_config.py          # Configuration tests
└── test_control.py         # Control logic tests
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Apollo Environment Not Found

**Error:** `ImportError: No module named 'cyber_py3'`

**Solutions:**
```bash
# Source Apollo environment
source /apollo/scripts/apollo.bashrc

# Or add to your shell profile
echo 'source /apollo/scripts/apollo.bashrc' >> ~/.bashrc

# Verify installation
which cyber_launch
python3 -c "import cyber_py3"
```

#### 2. Control Protobuf Import Error

**Error:** `Failed to import control_cmd_pb2`

**Solutions:**
```bash
# Build Apollo protobuf messages
cd /apollo
bash apollo.sh build_py_proto

# Or build specific modules
bazel build //modules/control/proto:control_cmd_py_pb2

# Check PYTHONPATH
export PYTHONPATH=$PYTHONPATH:/apollo/py_proto
```

#### 3. Permission Denied on /dev/tty

**Error:** `PermissionError: [Errno 13] Permission denied: '/dev/tty'`

**Solutions:**
```bash
# Add user to tty group
sudo usermod -a -G tty $USER

# Or run in proper terminal (not IDE terminal)
# Restart terminal session after group change
```

#### 4. Cyber RT Node Connection Issues

**Error:** `Failed to initialize cyber communication`

**Solutions:**
```bash
# Check if cyber_launch is running
pgrep -f cyber_launch

# Start cyber_launch if not running
cyber_launch start

# Check network configuration
export CYBER_IP=127.0.0.1  # For local testing

# Verify node can be created
python3 -c "
import cyber_py3
cyber_py3.init()
node = cyber_py3.Node('test_node')
print('Node created successfully')
"
```

#### 5. Rich Terminal Display Issues

**Error:** Garbled or missing UI elements

**Solutions:**
```bash
# Check terminal capabilities
echo $TERM
tput colors

# Use compatible terminal
export TERM=xterm-256color

# For SSH sessions, enable X11 forwarding
ssh -X user@host

# Test Rich in your terminal
python3 -c "from rich.console import Console; Console().print('[bold red]Test[/]')"
```

### Debug Mode

Enable debug logging for troubleshooting:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

from whl_can import WhlCanController
controller = WhlCanController()
# Debug output will show detailed operation logs
```

### Performance Issues

Monitor resource usage:

```bash
# Check CPU and memory usage
top -p $(pgrep -f whl-can)

# Monitor Cyber RT topics
cyber_monitor

# Check message frequencies
cyber_recorder info -f your_bag_file.record
```

### Getting Help

1. **Check Documentation**: Review this README and `docs/` directory
2. **Search Issues**: Look through [GitHub Issues](https://github.com/wheelos-tools/whl-can/issues)
3. **Apollo Documentation**: Consult [Apollo Cyber RT docs](https://cyber-rt.readthedocs.io/)
4. **Create Issue**: Report bugs with:
   - System information (`uname -a`)
   - Python version (`python3 --version`)
   - Apollo version
   - Complete error messages
   - Steps to reproduce

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and add tests
4. Ensure all tests pass: `pytest`
5. Format code: `black .`
6. Commit changes: `git commit -m "Add amazing feature"`
7. Push to your fork: `git push origin feature/amazing-feature`
8. Create a Pull Request

### Code Standards

- Follow PEP 8 style guidelines
- Add type hints for all public functions
- Write comprehensive docstrings
- Include unit tests for new features
- Update documentation as needed

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🏆 Acknowledgments

- **Apollo Team**: For the robust Cyber RT framework
- **Rich Library**: For beautiful terminal interfaces
- **WheelOS Team**: For project development and maintenance

## 📞 Support

- **Documentation**: [GitHub README](https://github.com/wheelos-tools/whl-can#readme)
- **Issues**: [GitHub Issues](https://github.com/wheelos-tools/whl-can/issues)
- **Email**: support@wheelos.cn

---

**Made with ❤️ by the WheelOS Team**