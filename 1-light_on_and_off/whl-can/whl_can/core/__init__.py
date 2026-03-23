"""
Core functionality for WHL-CAN controller.

This module contains the main controller classes and core control logic.
"""

from ..proto_handlers import ControlCommandBuilder
from .controller import WhlCanController


# Lazy import to avoid circular dependencies
def get_control_command_handler():
    from ..proto_handlers import ControlCommandHandler

    return ControlCommandHandler


__all__ = [
    "WhlCanController",
    "ControlCommandBuilder",
    "get_control_command_handler",
]
