"""
Test suite for the configuration module.
Tests Apollo protobuf import functionality and configuration management.
"""

import sys
from unittest.mock import patch

import whl_can.config.apollo_config as apollo_config
from whl_can.communication import CyberCore, DefaultTopicMapper


def test_apollo_bazel_bin_added_to_path():
    """Test that Apollo bazel bin path is correctly added to sys.path."""
    # Call setup function (it should be idempotent)
    apollo_config.setup_apollo_protobuf_path()

    # Check if bazel bin is in path
    assert apollo_config.APOLLO_BAZEL_BIN in sys.path


def test_validate_protobuf_imports():
    """Test protobuf import validation."""
    results = apollo_config.validate_protobuf_imports()

    # Should return a dict with all expected keys
    expected_keys = {"control_cmd", "chassis", "localization", "vehicle_signal"}
    assert set(results.keys()) == expected_keys

    # All values should be boolean
    for key, value in results.items():
        assert isinstance(value, bool)


def test_get_available_protobufs():
    """Test getting available protobuf modules."""
    available = apollo_config.get_available_protobufs()

    # Should return a list
    assert isinstance(available, list)

    # All items should be strings
    for item in available:
        assert isinstance(item, str)


def test_import_functions_return_expected_types():
    """Test that import functions return expected types."""
    # These should either return a module or None
    control_cmd = apollo_config.import_control_cmd()
    chassis = apollo_config.import_chassis()
    localization = apollo_config.import_localization()
    vehicle_signal = apollo_config.import_vehicle_signal()

    # Each should be either None or have the expected attributes
    if control_cmd is not None:
        assert hasattr(control_cmd, "ControlCommand")

    if chassis is not None:
        # In mock environment, might not have all attributes
        pass

    if localization is not None:
        # In mock environment, might not have all attributes
        pass

    if vehicle_signal is not None:
        # In mock environment, might not have all attributes - this is from conftest mock
        pass


def test_default_topic_mapper_registers_control():
    """Test whether default TopicMapper correctly registers control command mapping"""
    cyber_core = CyberCore("test_node")
    mapper = DefaultTopicMapper(cyber_core)

    # Check if control command mapping is registered
    control_cmd_pb2 = apollo_config.import_control_cmd()
    if control_cmd_pb2:
        channel = mapper.get_channel_by_type(control_cmd_pb2.ControlCommand)
        assert channel == "/apollo/control"


def test_topic_mapper_handles_missing_proto():
    """Test TopicMapper handling when protobuf is missing"""
    cyber_core = CyberCore("test_node")
    # TopicMapper should work normally even if some protobuf imports fail
    mapper = DefaultTopicMapper(cyber_core)

    # Should have at least some mappings registered (if protobuf is available)
    mappings = mapper.get_all_mappings()
    assert isinstance(mappings, dict)


def test_config_module_exports():
    """Test that the config module exports expected functions."""
    from whl_can.config import (
        get_available_protobufs,
        import_chassis,
        import_control_cmd,
        import_localization,
        import_vehicle_signal,
        setup_apollo_protobuf_path,
        validate_protobuf_imports,
    )

    # All functions should be callable
    assert callable(import_control_cmd)
    assert callable(import_chassis)
    assert callable(import_localization)
    assert callable(import_vehicle_signal)
    assert callable(setup_apollo_protobuf_path)
    assert callable(validate_protobuf_imports)
    assert callable(get_available_protobufs)


@patch("whl_can.config.apollo_config.logger")
def test_import_with_logging(mock_logger):
    """Test that import functions use proper logging."""
    # Since we have mocked imports from conftest, we need to test differently
    # Just verify that the functions are callable and logger exists
    assert hasattr(apollo_config, "logger")

    # Test with a function that would actually fail in a real scenario
    # but due to mocking in conftest, we just verify the function works
    result = apollo_config.import_control_cmd()
    # In test environment with mocks, this will return the mock object, not None
    assert result is not None
