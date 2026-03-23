# Contributing to WHL-CAN

Thank you for your interest in contributing to WHL-CAN! This guide will help you understand how to contribute effectively to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)
- [Review Process](#review-process)

## Code of Conduct

By participating in this project, you agree to abide by our Code of Conduct:

- **Be respectful**: Treat all contributors with respect and kindness
- **Be collaborative**: Work together constructively
- **Be inclusive**: Welcome newcomers and diverse perspectives
- **Be professional**: Maintain professional standards in all interactions

## Getting Started

### Prerequisites

- Linux development environment (Ubuntu 18.04+ recommended)
- Python 3.8 or higher
- Apollo Cyber RT framework installed
- Git for version control
- Familiarity with Python development

### Finding Issues to Work On

1. **Good First Issues**: Look for issues labeled `good-first-issue`
2. **Help Wanted**: Check issues labeled `help-wanted`
3. **Bug Reports**: Fix bugs labeled as `bug`
4. **Feature Requests**: Implement features labeled as `enhancement`

Browse open issues: [GitHub Issues](https://github.com/wheelos-tools/whl-can/issues)

## Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/whl-can.git
cd whl-can

# Add upstream remote
git remote add upstream https://github.com/wheelos-tools/whl-can.git
```

### 2. Set Up Development Environment

```bash
# Ensure Apollo environment is available
source /apollo/scripts/apollo.bashrc

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install in development mode with all dependencies
pip install -e ".[dev]"

# Or using uv (recommended)
uv sync
source .venv/bin/activate
```

### 3. Verify Setup

```bash
# Run tests to ensure everything works
pytest

# Check code formatting
black --check .

# Run linting
flake8 .

# Type checking
mypy .
```

### 4. Development Tools

Install additional development tools:

```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Install additional tools
pip install pytest-cov pytest-xdist ipython
```

## Contributing Guidelines

### Code Standards

#### Python Style

- Follow [PEP 8](https://peps.python.org/pep-0008/) style guidelines
- Use [Black](https://black.readthedocs.io/) for code formatting
- Maximum line length: 88 characters
- Use type hints for all public functions

#### Example Code Style

```python
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class ExampleClass:
    """Example class following project conventions."""

    def __init__(self, name: str, config: Optional[Dict] = None) -> None:
        """Initialize the example class.

        Args:
            name: The name identifier
            config: Optional configuration dictionary
        """
        self.name = name
        self.config = config or {}
        self._initialized = False

    def process_data(self, data: List[str]) -> Dict[str, int]:
        """Process input data and return results.

        Args:
            data: List of strings to process

        Returns:
            Dictionary mapping strings to their lengths

        Raises:
            ValueError: If data is empty
        """
        if not data:
            raise ValueError("Data cannot be empty")

        results = {}
        for item in data:
            results[item] = len(item)

        logger.info(f"Processed {len(data)} items")
        return results
```

#### Documentation Standards

- Use Google-style docstrings
- Document all public functions and classes
- Include type information in docstrings
- Provide usage examples for complex functions

```python
def send_control_command(
    api: CyberAPI,
    speed: float,
    steering: float,
    timeout: float = 5.0
) -> bool:
    """Send a control command to the vehicle.

    This function creates and sends a control command with the specified
    speed and steering parameters using the Apollo Cyber RT framework.

    Args:
        api: The CyberAPI instance for communication
        speed: Target speed in m/s (range: -5.0 to 5.0)
        steering: Steering angle in percentage (range: -100.0 to 100.0)
        timeout: Command timeout in seconds

    Returns:
        True if command was sent successfully, False otherwise

    Raises:
        ValueError: If speed or steering values are out of range
        CyberAPIException: If API communication fails

    Example:
        >>> api = CyberAPI("controller")
        >>> api.initialize()
        >>> success = send_control_command(api, 2.0, -10.0)
        >>> print(f"Command sent: {success}")
        Command sent: True
    """
    # Implementation here
    pass
```

### Commit Message Guidelines

Use clear, descriptive commit messages following the conventional commit format:

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

#### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or modifying tests
- `chore`: Maintenance tasks

#### Examples

```bash
feat(api): add support for custom topic mappings

- Implement TopicMapper.register_custom_mapping()
- Add configuration validation
- Include usage examples in documentation

Closes #123

fix(ui): resolve keyboard input handling in SSH sessions

The readchar library was not properly handling TTY access
in SSH environments. Added fallback input method and
improved error handling.

Fixes #456

docs(deployment): add Docker deployment guide

- Complete Docker setup instructions
- Add docker-compose configuration
- Include troubleshooting section
```

### Branch Naming

Use descriptive branch names:

- `feature/add-custom-mappings`
- `fix/keyboard-input-ssh`
- `docs/deployment-guide`
- `refactor/communication-layer`

### Code Organization

#### Project Structure

```
whl_can/
├── __init__.py              # Package initialization
├── core/                    # Core functionality
│   ├── __init__.py
│   ├── controller.py        # Main controller
│   └── ui.py               # User interface
├── communication/           # Cyber RT communication
│   ├── __init__.py
│   ├── api.py              # High-level API
│   ├── cyber_core.py       # Low-level interface
│   ├── subscription_manager.py
│   └── topic_mapper.py
├── config/                  # Configuration
│   ├── __init__.py
│   └── apollo_config.py
└── proto_handlers/          # Message builders
    ├── __init__.py
    └── control_handler.py
```

#### Adding New Features

1. **Choose appropriate module**: Add code to the most logical location
2. **Maintain interfaces**: Keep public APIs stable
3. **Add tests**: Include comprehensive test coverage
4. **Update documentation**: Document new functionality

## Testing

### Test Structure

```
tests/
├── conftest.py              # Test configuration
├── unit/                    # Unit tests
│   ├── test_controller.py
│   ├── test_ui.py
│   └── test_communication.py
├── integration/             # Integration tests
│   ├── test_api_integration.py
│   └── test_apollo_integration.py
└── fixtures/                # Test data
    ├── mock_messages.py
    └── test_configs.py
```

### Writing Tests

#### Unit Tests

```python
import pytest
from unittest.mock import Mock, patch
from whl_can.communication import CyberAPI


class TestCyberAPI:
    """Test cases for CyberAPI class."""

    def test_initialization_success(self):
        """Test successful API initialization."""
        api = CyberAPI("test_node")
        assert api.node_name == "test_node"
        assert not api._initialized

    @patch('whl_can.communication.cyber_core.CyberCore')
    def test_initialize_calls_cyber_core(self, mock_cyber_core):
        """Test that initialize calls CyberCore.initialize()."""
        mock_core = Mock()
        mock_core.initialize.return_value = True
        mock_cyber_core.return_value = mock_core

        api = CyberAPI("test_node")
        result = api.initialize()

        assert result is True
        mock_core.initialize.assert_called_once()

    def test_send_message_requires_initialization(self):
        """Test that sending messages requires initialization."""
        api = CyberAPI("test_node")

        with pytest.raises(Exception):  # Should raise CyberAPIException
            api.send_message("/test/channel", Mock())
```

#### Integration Tests

```python
import pytest
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder


@pytest.mark.integration
class TestCyberAPIIntegration:
    """Integration tests requiring Apollo environment."""

    @pytest.fixture
    def api(self):
        """Create and initialize API for testing."""
        api = CyberAPI("integration_test")
        if api.initialize():
            yield api
            api.shutdown()
        else:
            pytest.skip("Cannot initialize Cyber RT")

    def test_message_publishing_flow(self, api):
        """Test complete message publishing flow."""
        builder = ControlCommandBuilder()
        cmd = builder.set_speed(1.0).build()

        success = api.send_by_type(cmd)
        assert success is True

    def test_subscription_callback_flow(self, api):
        """Test message subscription and callback execution."""
        received_messages = []

        def callback(channel, message):
            received_messages.append((channel, message))

        # Subscribe to control commands
        success = api.subscribe_to_type(ControlCommand, callback)
        assert success is True

        # Send a message
        builder = ControlCommandBuilder()
        cmd = builder.set_speed(2.0).build()
        api.send_by_type(cmd)

        # Wait for message
        import time
        time.sleep(0.1)

        # Check callback was called
        assert len(received_messages) > 0
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=whl_can --cov-report=html

# Run specific test categories
pytest -m unit           # Unit tests only
pytest -m integration    # Integration tests only
pytest -m "not slow"     # Skip slow tests

# Run specific test file
pytest tests/unit/test_api.py

# Run with verbose output
pytest -v

# Parallel execution
pytest -n auto
```

### Test Guidelines

1. **Write tests first** (TDD approach recommended)
2. **Test edge cases** and error conditions
3. **Mock external dependencies** in unit tests
4. **Use meaningful test names** that describe what is being tested
5. **Keep tests focused** - one concept per test
6. **Use fixtures** for common setup
7. **Mark slow tests** with `@pytest.mark.slow`

## Documentation

### Documentation Types

1. **Code Documentation**: Docstrings and inline comments
2. **API Documentation**: Complete API reference
3. **User Guides**: Installation, usage, and deployment guides
4. **Developer Documentation**: Contributing and architecture guides

### Documentation Guidelines

#### Docstring Format

Use Google-style docstrings:

```python
def complex_function(
    param1: str,
    param2: Optional[List[int]] = None,
    **kwargs
) -> Dict[str, Any]:
    """One-line summary of the function.

    Longer description explaining the function's purpose,
    behavior, and important details.

    Args:
        param1: Description of the first parameter
        param2: Optional list of integers. Defaults to None.
        **kwargs: Additional keyword arguments:
            - option1 (bool): Description of option1
            - option2 (str): Description of option2

    Returns:
        Dictionary containing the processed results with keys:
        - 'status': Processing status
        - 'data': Processed data

    Raises:
        ValueError: If param1 is empty
        TypeError: If param2 contains non-integer values

    Example:
        >>> result = complex_function("test", [1, 2, 3])
        >>> print(result['status'])
        'success'

    Note:
        This function requires Apollo Cyber RT to be initialized.
    """
```

#### README Updates

When adding features, update the main README.md:

1. **Features section**: Add new functionality
2. **Usage examples**: Include code examples
3. **Installation**: Update if new dependencies added
4. **Configuration**: Document new settings

#### API Documentation

Update `docs/API_REFERENCE.md` for:

- New public classes and methods
- Changed method signatures
- New configuration options
- Usage examples

## Submitting Changes

### Pull Request Process

1. **Update your fork**:
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

2. **Create feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make changes and commit**:
   ```bash
   # Make your changes
   git add .
   git commit -m "feat: add your feature description"
   ```

4. **Run tests and checks**:
   ```bash
   pytest
   black .
   flake8 .
   mypy .
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create Pull Request** on GitHub

### Pull Request Guidelines

#### Title and Description

- **Clear title**: Summarize the change concisely
- **Detailed description**: Explain what and why
- **Link issues**: Reference related issues with `Closes #123`
- **Breaking changes**: Clearly mark breaking changes

#### Example PR Description

```markdown
## Summary

Add support for custom topic mappings to allow users to configure
non-standard Apollo channels.

## Changes

- Implement `TopicMapper.register_custom_mapping()` method
- Add configuration validation for custom mappings
- Update API documentation with usage examples
- Add comprehensive test coverage

## Testing

- [x] Unit tests pass
- [x] Integration tests pass
- [x] Manual testing with custom Apollo setup
- [x] Documentation updated

## Breaking Changes

None

## Closes

Closes #123
```

#### Checklist

Before submitting:

- [ ] Code follows project style guidelines
- [ ] All tests pass
- [ ] New tests added for new functionality
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)
- [ ] Commit messages follow convention
- [ ] Branch is up-to-date with main

## Review Process

### What Reviewers Look For

1. **Code Quality**:
   - Follows style guidelines
   - Proper error handling
   - Clear and readable code

2. **Functionality**:
   - Does what it claims to do
   - Handles edge cases
   - No obvious bugs

3. **Tests**:
   - Adequate test coverage
   - Tests actually test the functionality
   - Edge cases covered

4. **Documentation**:
   - Code is well documented
   - User-facing changes documented
   - Examples provided where helpful

5. **Compatibility**:
   - Doesn't break existing functionality
   - Works with supported Python versions
   - Compatible with Apollo versions

### Addressing Review Feedback

1. **Be responsive**: Address feedback promptly
2. **Ask questions**: If feedback isn't clear, ask for clarification
3. **Make changes**: Update code based on feedback
4. **Test again**: Ensure changes don't break anything
5. **Update PR**: Push new commits to update the PR

### Review Timeline

- **Initial review**: Within 1-2 business days
- **Follow-up reviews**: Within 1 business day
- **Merge**: After approval and all checks pass

## Recognition

Contributors will be:

- Listed in the project's contributors
- Mentioned in release notes for significant contributions
- Invited to join the maintainer team for consistent contributions

## Questions?

If you have questions about contributing:

1. **Check existing documentation** first
2. **Search closed issues** for similar questions
3. **Open a discussion** on GitHub
4. **Contact maintainers** via email: support@wheelos.cn

Thank you for contributing to WHL-CAN! 🚗✨