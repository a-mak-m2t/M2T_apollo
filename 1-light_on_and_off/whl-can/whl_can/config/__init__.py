#!/usr/bin/env python3
"""
Configuration module for WHL-CAN.

This module provides unified configuration management for Apollo protobuf imports,
communication settings, and system configuration.
"""

from .apollo_config import (
    get_available_protobufs,
    import_chassis,
    import_control_cmd,
    import_localization,
    import_vehicle_signal,
    setup_apollo_protobuf_path,
    validate_protobuf_imports,
)

__all__ = [
    # Apollo protobuf imports
    "import_control_cmd",
    "import_chassis",
    "import_localization",
    "import_vehicle_signal",
    # Configuration utilities
    "setup_apollo_protobuf_path",
    "validate_protobuf_imports",
    "get_available_protobufs",
]
