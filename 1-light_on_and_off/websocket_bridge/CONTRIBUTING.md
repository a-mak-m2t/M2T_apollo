# Contributing to Apollo WebSocket Bridge

Thank you for your interest in contributing to the Apollo WebSocket Bridge! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Code Style](#code-style)
- [Testing](#testing)
- [Documentation](#documentation)
- [Release Process](#release-process)

## Code of Conduct

### Our Pledge

We are committed to making participation in this project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, sex characteristics, gender identity and expression, level of experience, education, socio-economic status, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

Examples of behavior that contributes to creating a positive environment include:

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

### Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported by contacting the project team. All complaints will be reviewed and investigated promptly and fairly.

## Getting Started

### Prerequisites

- Python 3.13+
- Git
- Apollo Cyber RT (for production features)
- Basic understanding of WebSockets and async programming

### Areas for Contribution

We welcome contributions in the following areas:

1. **Bug Fixes**: Fix reported issues and improve stability
2. **Feature Development**: Add new features and capabilities
3. **Performance Optimization**: Improve speed and efficiency
4. **Documentation**: Enhance guides, examples, and API docs
5. **Testing**: Add test coverage and improve test quality
6. **Examples**: Create new usage examples and demos
7. **Integration**: Add support for new platforms or protocols

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/websocket_bridge.git
cd websocket_bridge

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/websocket_bridge.git
```

### 2. Set Up Development Environment

```bash
# Install uv package manager (recommended)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync --dev

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Pre-commit Hooks (Optional)

```bash
# Install pre-commit
uv add --dev pre-commit

# Install hooks
pre-commit install
```

### 4. Verify Setup

```bash
# Run tests
pytest

# Run linting
ruff check

# Start development server
uv run websocket-bridge
```

## Contributing Guidelines

### Types of Contributions

#### Bug Reports

When filing a bug report, please include:

- **Clear description** of the issue
- **Steps to reproduce** the problem
- **Expected behavior** vs actual behavior
- **Environment details** (OS, Python version, etc.)
- **Error messages** and stack traces
- **Minimal code example** if applicable

Use this template:

```markdown
## Bug Description
Brief description of the issue

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- OS: [e.g., Ubuntu 20.04]
- Python: [e.g., 3.13.0]
- Package Version: [e.g., 2.0.0]

## Additional Context
Any other relevant information
```

#### Feature Requests

For feature requests, please provide:

- **Clear description** of the proposed feature
- **Use case** and motivation
- **Proposed solution** or implementation ideas
- **Alternatives considered**

#### Pull Requests

- **Focus on one feature** or bug fix per PR
- **Write clear commit messages**
- **Include tests** for new functionality
- **Update documentation** as needed
- **Follow code style** guidelines

### Branch Naming

Use descriptive branch names:

- `feature/add-authentication`
- `bugfix/fix-connection-timeout`
- `docs/update-api-reference`
- `refactor/improve-message-handling`

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Types:
- `feat`: New features
- `fix`: Bug fixes
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Adding or modifying tests
- `chore`: Maintenance tasks

Examples:

```
feat(websocket): add authentication support

Add JWT-based authentication for WebSocket connections.
Includes token validation and user session management.

Closes #123
```

```
fix(handlers): resolve memory leak in subscription manager

Fixed issue where subscription callbacks were not being
properly cleaned up on client disconnect.

Fixes #456
```

## Pull Request Process

### 1. Before Submitting

- [ ] Ensure your fork is up to date with upstream
- [ ] Create a feature branch from `main`
- [ ] Write or update tests for your changes
- [ ] Run the full test suite
- [ ] Update documentation if needed
- [ ] Run linting and formatting tools

### 2. Submit Pull Request

1. **Push your branch** to your fork
2. **Create a pull request** on GitHub
3. **Fill out the PR template** completely
4. **Link related issues** using keywords (e.g., "Fixes #123")

### 3. Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added tests for new functionality
- [ ] Manual testing completed

## Documentation
- [ ] Updated API documentation
- [ ] Updated user guide
- [ ] Added/updated examples

## Checklist
- [ ] My code follows the project's style guidelines
- [ ] I have performed a self-review of my code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] My changes generate no new warnings
- [ ] Any dependent changes have been merged and published
```

### 4. Review Process

1. **Automated checks** must pass (CI/CD)
2. **Code review** by maintainers
3. **Address feedback** and make requested changes
4. **Final approval** and merge

## Code Style

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some specific conventions:

#### Formatting

```python
# Use ruff for formatting
ruff format

# Line length: 88 characters (Black default)
# Use double quotes for strings
# Use trailing commas in multi-line structures
```

#### Type Hints

Always use type hints:

```python
from typing import Dict, List, Optional, Union
import asyncio

async def process_message(
    message: Dict[str, Any],
    client_id: str,
    timeout: Optional[float] = None
) -> bool:
    """Process incoming WebSocket message.

    Args:
        message: The message data
        client_id: Unique client identifier
        timeout: Optional timeout in seconds

    Returns:
        True if message was processed successfully

    Raises:
        ValueError: If message format is invalid
        TimeoutError: If processing times out
    """
    # Implementation here
    return True
```

#### Error Handling

Use specific exception types:

```python
# Good
try:
    result = await websocket.send(data)
except websockets.exceptions.ConnectionClosed:
    logger.warning("WebSocket connection closed")
    await self.reconnect()
except json.JSONDecodeError as e:
    logger.error(f"Invalid JSON: {e}")
    raise ValueError("Message must be valid JSON")

# Avoid broad exception catching
try:
    risky_operation()
except Exception:  # Too broad
    pass
```

#### Async/Await

Use async/await properly:

```python
# Good
async def handle_client(websocket, path):
    try:
        async for message in websocket:
            await process_message(message)
    except websockets.exceptions.ConnectionClosed:
        pass

# Use asyncio.gather for concurrent operations
results = await asyncio.gather(
    operation1(),
    operation2(),
    operation3(),
    return_exceptions=True
)
```

#### Logging

Use structured logging:

```python
import logging

logger = logging.getLogger(__name__)

# Good
logger.info(
    "WebSocket connection established",
    extra={
        "client_id": client_id,
        "remote_addr": remote_addr,
        "protocol_version": version
    }
)

# Use appropriate log levels
logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Something unexpected happened")
logger.error("Error occurred but application continues")
logger.critical("Serious error, application may abort")
```

### Documentation Style

#### Docstrings

Use Google-style docstrings:

```python
class VehicleDataProcessor:
    """Processes vehicle data messages from Apollo system.

    This class handles incoming vehicle data, performs validation,
    and distributes data to registered subscribers.

    Attributes:
        subscribers: List of active data subscribers
        message_count: Total number of messages processed

    Example:
        processor = VehicleDataProcessor()
        await processor.start()

        # Process a message
        result = await processor.process_chassis_data(chassis_msg)
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize the processor.

        Args:
            config: Configuration dictionary containing processor settings.
                Must include 'buffer_size' and 'timeout' keys.

        Raises:
            ValueError: If required configuration keys are missing.
        """
        pass

    async def process_message(
        self,
        message: VehicleMessage,
        priority: MessagePriority = MessagePriority.NORMAL
    ) -> ProcessingResult:
        """Process a vehicle data message.

        Args:
            message: The vehicle message to process
            priority: Processing priority level

        Returns:
            Processing result containing success status and any errors

        Raises:
            InvalidMessageError: If message format is invalid
            ProcessingTimeoutError: If processing exceeds timeout
        """
        pass
```

## Testing

### Test Structure

Organize tests by functionality:

```
tests/
├── unit/
│   ├── test_message_schema.py
│   ├── test_can_service.py
│   └── test_ws_handlers.py
├── integration/
│   ├── test_websocket_endpoints.py
│   └── test_end_to_end.py
├── performance/
│   ├── test_high_frequency_data.py
│   └── test_memory_usage.py
└── fixtures/
    ├── sample_messages.json
    └── mock_data.py
```

### Writing Tests

#### Unit Tests

```python
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from websocket_bridge.message_schema import ClientRequest, ServerResponse

class TestMessageSchema:
    """Test message schema validation."""

    def test_client_request_validation(self):
        """Test client request message validation."""
        # Valid request
        request = ClientRequest(
            id="test-123",
            timestamp=1234567890.0,
            action="connect"
        )
        assert request.id == "test-123"
        assert request.action == "connect"

        # Invalid action
        with pytest.raises(ValueError):
            ClientRequest(
                id="test-123",
                timestamp=1234567890.0,
                action="invalid_action"
            )

    @pytest.mark.asyncio
    async def test_message_processing(self):
        """Test asynchronous message processing."""
        processor = MessageProcessor()

        message = {
            "id": "test-1",
            "timestamp": 1234567890.0,
            "type": "request",
            "action": "ping"
        }

        result = await processor.process_message(message)
        assert result.success is True
```

#### Integration Tests

```python
import pytest
import websockets
import json
import asyncio

@pytest.mark.asyncio
async def test_websocket_connection():
    """Test WebSocket connection and basic communication."""
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Send connect request
        connect_msg = {
            "id": "test-connect",
            "timestamp": 1234567890.0,
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }

        await websocket.send(json.dumps(connect_msg))
        response = await websocket.recv()

        data = json.loads(response)
        assert data["type"] == "response"
        assert data["success"] is True

@pytest.mark.asyncio
async def test_data_subscription():
    """Test data subscription workflow."""
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Connect first
        await send_connect_request(websocket)

        # Subscribe to chassis data
        sub_msg = {
            "id": "test-sub",
            "timestamp": 1234567890.0,
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "test-subscription",
                "channels": ["chassis"],
                "frequency": 1
            }
        }

        await websocket.send(json.dumps(sub_msg))

        # Wait for subscription confirmation
        response = await websocket.recv()
        data = json.loads(response)
        assert data["success"] is True

        # Wait for data message
        data_msg = await asyncio.wait_for(websocket.recv(), timeout=5.0)
        data = json.loads(data_msg)
        assert data["type"] == "data"
        assert data["channel"] == "chassis"
```

#### Performance Tests

```python
import pytest
import time
import asyncio
import statistics

@pytest.mark.performance
@pytest.mark.asyncio
async def test_high_frequency_data():
    """Test system performance with high-frequency data."""
    uri = "ws://localhost:8080/ws"
    message_count = 0
    latencies = []

    async with websockets.connect(uri) as websocket:
        await setup_subscription(websocket, frequency=100)  # 100 Hz

        start_time = time.time()
        timeout = 10.0  # Test for 10 seconds

        while time.time() - start_time < timeout:
            try:
                message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                receive_time = time.time()

                data = json.loads(message)
                if "timestamp" in data:
                    latency = receive_time - data["timestamp"]
                    latencies.append(latency)

                message_count += 1

            except asyncio.TimeoutError:
                break

        # Performance assertions
        elapsed = time.time() - start_time
        message_rate = message_count / elapsed

        assert message_rate >= 50, f"Message rate too low: {message_rate:.1f} msg/s"

        if latencies:
            avg_latency = statistics.mean(latencies)
            max_latency = max(latencies)

            assert avg_latency < 0.1, f"Average latency too high: {avg_latency:.3f}s"
            assert max_latency < 0.5, f"Max latency too high: {max_latency:.3f}s"
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test types
pytest tests/unit/
pytest tests/integration/
pytest -m performance

# Run with coverage
pytest --cov=websocket_bridge

# Run with verbose output
pytest -v

# Run specific test
pytest tests/unit/test_message_schema.py::TestMessageSchema::test_client_request_validation
```

### Test Configuration

Create `pytest.ini`:

```ini
[tool:pytest]
minversion = 6.0
addopts =
    -ra
    --strict-markers
    --disable-warnings
    --cov=websocket_bridge
    --cov-report=term-missing
    --cov-report=html
    --cov-fail-under=80

testpaths = tests

markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
    integration: marks tests as integration tests
    performance: marks tests as performance tests
    asyncio: marks tests as async tests
```

## Documentation

### Documentation Types

1. **API Documentation**: Auto-generated from docstrings
2. **User Guides**: Step-by-step tutorials and examples
3. **Reference Documentation**: Comprehensive API reference
4. **Architecture Documentation**: System design and architecture

### Documentation Guidelines

#### Writing Style

- **Clear and concise**: Use simple language
- **Action-oriented**: Use active voice
- **Consistent terminology**: Use the same terms throughout
- **Code examples**: Include practical examples
- **Up-to-date**: Keep documentation current with code changes

#### Structure

```markdown
# Clear, descriptive title

Brief description of what this document covers.

## Table of Contents
- Link to major sections

## Prerequisites
What users need before starting

## Step-by-step Instructions
1. Numbered steps
2. With code examples
3. And expected outputs

## Troubleshooting
Common issues and solutions

## Related Documentation
Links to related docs
```

#### Code Examples

Always provide complete, runnable examples:

```python
# Good: Complete example
import asyncio
import websockets
import json

async def example_client():
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Send connect request
        await websocket.send(json.dumps({
            "id": "example-1",
            "timestamp": 1234567890.0,
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        response = await websocket.recv()
        print(f"Response: {response}")

if __name__ == "__main__":
    asyncio.run(example_client())
```

### Building Documentation

```bash
# Install documentation dependencies
uv add --dev sphinx sphinx-rtd-theme

# Build HTML documentation
cd docs
make html

# Open documentation
open _build/html/index.html
```

## Release Process

### Version Numbers

We use [Semantic Versioning](https://semver.org/):

- **MAJOR.MINOR.PATCH** (e.g., 2.1.0)
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Steps

1. **Update version** in `pyproject.toml`
2. **Update CHANGELOG.md** with new features and fixes
3. **Run full test suite** and ensure all tests pass
4. **Update documentation** if needed
5. **Create release branch** (`release/v2.1.0`)
6. **Submit pull request** for review
7. **Merge to main** after approval
8. **Create git tag** (`git tag v2.1.0`)
9. **Push tag** (`git push origin v2.1.0`)
10. **Create GitHub release** with release notes
11. **Build and publish** to PyPI (if applicable)

### Release Notes Template

```markdown
# Release v2.1.0

## 🚀 New Features

- Added authentication support for WebSocket connections (#123)
- Implemented message filtering for subscriptions (#145)
- Added support for batch message processing (#167)

## 🐛 Bug Fixes

- Fixed memory leak in subscription manager (#134)
- Resolved connection timeout issues (#156)
- Fixed JSON serialization for large messages (#178)

## 🔧 Improvements

- Improved error handling and logging (#142)
- Enhanced performance for high-frequency data (#159)
- Updated documentation and examples (#163)

## 💥 Breaking Changes

- Changed default WebSocket endpoint from `/websocket` to `/ws`
- Updated message schema version to 2.1.0
- Removed deprecated `legacy_mode` parameter

## 📝 Migration Guide

For users upgrading from v2.0.x:

1. Update WebSocket endpoint URLs from `/websocket` to `/ws`
2. Update message schema version to "2.1.0"
3. Remove any usage of `legacy_mode` parameter

## 🙏 Contributors

Thanks to all contributors who made this release possible:

- @contributor1
- @contributor2
- @contributor3
```

## Questions and Support

### Getting Help

- **Documentation**: Check [docs/](docs/) for guides and examples
- **GitHub Issues**: Search existing issues or create a new one
- **Discussions**: Use GitHub Discussions for questions and ideas

### Contact

For questions about contributing:

- **Email**: [maintainer-email]
- **GitHub**: [@maintainer-username]
- **Discord**: [discord-server-link] (if applicable)

---

Thank you for contributing to the Apollo WebSocket Bridge! Your contributions help make autonomous vehicle development more accessible and efficient. 🚗✨