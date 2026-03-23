"""
Test suite for the communication architecture.
Tests CyberAPI, CyberCore, TopicMapper, and SubscriptionManager.
"""

from whl_can.communication import CyberAPI, CyberCore, TopicMapper


def test_cyber_core_basic_functionality(mock_cyber):
    """Test basic CyberCore functionality."""
    core = CyberCore("test_node")
    assert core.initialize() is True

    # Test publisher creation
    class DummyMsg:
        pass

    assert core.create_publisher("/test_topic", DummyMsg) is True
    assert core.is_publisher_created("/test_topic") is True

    # Test subscriber creation
    assert core.create_subscriber("/test_topic", DummyMsg) is True
    assert core.is_subscriber_created("/test_topic") is True

    # Test message publishing
    message = DummyMsg()
    assert core.publish("/test_topic", message) is True

    core.shutdown()


def test_topic_mapper_functionality(mock_cyber):
    """Test TopicMapper functionality."""
    core = CyberCore("test_node")
    core.initialize()

    mapper = TopicMapper(core)

    class TestMessage:
        pass

    # Test mapping registration
    assert (
        mapper.register_mapping(
            "test_mapping", "/test/channel", TestMessage, "Test mapping"
        )
        is True
    )

    # Test mapping queries
    assert mapper.get_channel_by_type(TestMessage) == "/test/channel"
    assert mapper.get_type_by_channel("/test/channel") == TestMessage
    assert mapper.is_type_mapped(TestMessage) is True
    assert mapper.is_channel_mapped("/test/channel") is True

    # Test publishing by type
    message = TestMessage()
    assert mapper.publish_by_type(message) is True

    core.shutdown()


def test_cyber_api_interface(mock_cyber):
    """Test CyberAPI interface."""
    api = CyberAPI("test_api_node", use_default_mappings=False)
    assert api.initialize() is True

    class TestMessage:
        pass

    # Test bottom layer: direct channel messaging
    assert api.create_publisher("/direct/channel", TestMessage) is True
    message = TestMessage()
    assert api.send_message("/direct/channel", message) is True

    # Test middle layer: type-based messaging
    assert (
        api.register_mapping(
            "test_msg", "/mapped/channel", TestMessage, "Test message mapping"
        )
        is True
    )

    assert api.send_by_type(message) is True

    # Test subscription
    callback_called = {"called": False}

    def test_callback(channel, msg):
        callback_called["called"] = True

    assert (
        api.subscribe_to_channel("/direct/channel", TestMessage, test_callback) is True
    )
    assert api.is_subscribed("/direct/channel") is True

    api.shutdown()


def test_cyber_api_context_manager(mock_cyber):
    """Test CyberAPI as context manager."""
    with CyberAPI("context_test_node") as api:
        assert api._initialized is True

        class TestMessage:
            pass

        # Test functionality within context
        assert api.create_publisher("/context/test", TestMessage) is True

    # Should be shut down after context exit
    assert api._initialized is False
