#!/usr/bin/env python3
"""
Apollo Protobuf Configuration Module

This module configures the Python path to use Apollo's compiled protobuf files
instead of requiring separate compilation. It provides a unified interface for
importing all Apollo protobuf types with proper error handling and fallbacks.
"""

import logging
import sys
from typing import Any, Optional

logger = logging.getLogger(__name__)

# Apollo bazel-bin directory containing compiled protobuf files
APOLLO_BAZEL_BIN = "/apollo/bazel-bin"


def setup_apollo_protobuf_path():
    """Setup Python path to include Apollo's compiled protobuf files."""
    if APOLLO_BAZEL_BIN not in sys.path:
        sys.path.insert(0, APOLLO_BAZEL_BIN)
        logger.info(f"Added Apollo protobuf path: {APOLLO_BAZEL_BIN}")
    else:
        logger.debug(f"Apollo protobuf path already configured: {APOLLO_BAZEL_BIN}")


def import_control_cmd() -> Optional[Any]:
    """Import control command protobuf with fallback."""
    try:
        from modules.common_msgs.control_msgs import control_cmd_pb2

        logger.debug("Successfully imported control_cmd_pb2")
        return control_cmd_pb2
    except ImportError as e:
        logger.error(f"Failed to import control_cmd_pb2: {e}")
        return None


def import_chassis() -> Optional[Any]:
    """Import chassis protobuf with fallback."""
    try:
        from modules.common_msgs.chassis_msgs import chassis_pb2

        logger.debug("Successfully imported chassis_pb2")
        return chassis_pb2
    except ImportError as e:
        logger.error(f"Failed to import chassis_pb2: {e}")
        return None


def import_localization() -> Optional[Any]:
    """Import localization protobuf with fallback."""
    try:
        from modules.common_msgs.localization_msgs import localization_pb2

        logger.debug("Successfully imported localization_pb2")
        return localization_pb2
    except ImportError as e:
        logger.error(f"Failed to import localization_pb2: {e}")
        return None


def import_vehicle_signal() -> Optional[Any]:
    """Import vehicle signal protobuf with fallback."""
    try:
        from modules.common_msgs.basic_msgs import vehicle_signal_pb2

        logger.debug("Successfully imported vehicle_signal_pb2")
        return vehicle_signal_pb2
    except ImportError as e:
        logger.error(f"Failed to import vehicle_signal_pb2: {e}")
        return None


def validate_protobuf_imports() -> dict:
    """
    Validate all protobuf imports and return status.

    Returns:
        Dictionary with import status for each protobuf type
    """
    results = {}

    # Test control command
    control_cmd = import_control_cmd()
    results["control_cmd"] = control_cmd is not None

    # Test chassis
    chassis = import_chassis()
    results["chassis"] = chassis is not None

    # Test localization
    localization = import_localization()
    results["localization"] = localization is not None

    # Test vehicle signal
    vehicle_signal = import_vehicle_signal()
    results["vehicle_signal"] = vehicle_signal is not None

    return results


def get_available_protobufs() -> list:
    """
    Get list of available protobuf modules.

    Returns:
        List of available protobuf module names
    """
    available = []
    validation_results = validate_protobuf_imports()

    for proto_name, is_available in validation_results.items():
        if is_available:
            available.append(proto_name)

    return available


# Auto-setup when module is imported
setup_apollo_protobuf_path()

# Test imports
if __name__ == "__main__":
    print("Testing Apollo protobuf imports...")

    # Set up logging for testing
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    # Run validation
    results = validate_protobuf_imports()
    available = get_available_protobufs()

    print("\nImport Results:")
    for proto_name, is_available in results.items():
        status = "✓" if is_available else "✗"
        print(
            f"{status} {proto_name}_pb2: {'imported successfully' if is_available else 'failed to import'}"
        )

    print(
        f"\nAvailable protobuf modules: {', '.join(available) if available else 'None'}"
    )

    if len(available) == len(results):
        print("\n🎉 All protobuf modules imported successfully!")
    else:
        print(f"\n⚠️  Only {len(available)}/{len(results)} protobuf modules available.")
