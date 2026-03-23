"""
WHL-CAN: A Linux terminal-based keyboard controller for autonomous driving.

This package provides a keyboard-based controller for autonomous vehicles
built on the Apollo Cyber RT framework. It allows real-time control of
vehicle parameters through keyboard input in a terminal interface.

Main Components:
- WhlCanController: Main controller class
- KeyboardController: Handles keyboard input
- CyberManager: Manages Apollo Cyber RT communication
- ControlCommandBuilder: Builds control command messages
"""

__version__ = "0.1.0"
__author__ = "Apollo Team"
__email__ = "apollo@example.com"

from .communication import CyberAPI
from .core import ControlCommandBuilder, WhlCanController


# Lazy import to avoid circular dependencies
def get_control_command_handler():
    from .proto_handlers import ControlCommandHandler

    return ControlCommandHandler


__all__ = [
    # Main components
    "WhlCanController",
    "ControlCommandBuilder",
    "CyberAPI",
    # Utility functions
    "get_control_command_handler",
    # Metadata
    "__version__",
    "__author__",
    "__email__",
]
