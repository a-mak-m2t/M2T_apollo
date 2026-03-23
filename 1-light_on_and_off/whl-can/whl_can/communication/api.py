#!/usr/bin/env python3
"""
API Module

Cyber communication API that integrates all layers of functionality, providing a simple and easy-to-use interface.
This is the main API exposed to users, through which all cyber communication operations are performed.
"""

import logging
from typing import Any, Callable, Dict, List, Optional, Type

from google.protobuf.message import Message

from .cyber_core import CyberCore, MessageFilter
from .subscription_manager import ConditionalCallback, SubscriptionManager
from .topic_mapper import DefaultTopicMapper, TopicMapper

logger = logging.getLogger(__name__)


class CyberAPIException(Exception):
    """Cyber API exception"""

    pass


class CyberAPI:
    """
    Cyber Communication API

    Provides complete cyber communication functionality:
    1. Low-level: Send any protobuf to any channel
    2. Middle-level: Mapping from protobuf type to channel
    3. High-level: On-demand listening and callback registration
    """

    def __init__(self, node_name: str, use_default_mappings: bool = True):
        """
        Initialize Cyber API

        Args:
            node_name: Cyber node name
            use_default_mappings: Whether to use default Apollo mappings
        """
        self.node_name = node_name

        # Initialize various components
        self.cyber_core = CyberCore(node_name)

        if use_default_mappings:
            self.topic_mapper = DefaultTopicMapper(self.cyber_core)
        else:
            self.topic_mapper = TopicMapper(self.cyber_core)

        self.subscription_manager = SubscriptionManager(
            self.cyber_core, self.topic_mapper
        )

        self._initialized = False

    def initialize(self) -> bool:
        """
        Initialize cyber communication

        Returns:
            True for success, False for failure
        """
        if self._initialized:
            logger.warning("CyberAPI already initialized")
            return True

        if self.cyber_core.initialize():
            self._initialized = True
            logger.info(f"CyberAPI '{self.node_name}' initialized successfully")
            return True
        else:
            logger.error(f"Failed to initialize CyberAPI '{self.node_name}'")
            return False

    def shutdown(self) -> None:
        """Shutdown cyber communication"""
        if self._initialized:
            self.cyber_core.shutdown()
            self._initialized = False
            logger.info(f"CyberAPI '{self.node_name}' shutdown successfully")

    # =============================================================================
    # Low-level interface: Directly send protobuf to channel
    # =============================================================================

    def send_message(self, channel: str, message: Message) -> bool:
        """
        Send message to specified channel (low-level interface)

        Args:
            channel: Target channel
            message: Protobuf message object

        Returns:
            True for success, False for failure
        """
        if not self._initialized:
            raise CyberAPIException("CyberAPI not initialized")

        # Ensure publisher is created
        if not self.cyber_core.is_publisher_created(channel):
            message_type = type(message)
            if not self.cyber_core.create_publisher(channel, message_type):
                return False

        return self.cyber_core.publish(channel, message)

    def create_publisher(self, channel: str, message_type: Type[Message]) -> bool:
        """
        Create publisher (low-level interface)

        Args:
            channel: Channel name
            message_type: Protobuf message type

        Returns:
            True for success, False for failure
        """
        if not self._initialized:
            raise CyberAPIException("CyberAPI not initialized")

        return self.cyber_core.create_publisher(channel, message_type)

    def create_subscriber(
        self,
        channel: str,
        message_type: Type[Message],
        callback: Optional[Callable[[str, Message], None]] = None,
    ) -> bool:
        """
        Create subscriber (low-level interface)

        Args:
            channel: Channel name
            message_type: Protobuf message type
            callback: Message callback function

        Returns:
            True for success, False for failure
        """
        if not self._initialized:
            raise CyberAPIException("CyberAPI not initialized")

        return self.cyber_core.create_subscriber(channel, message_type, callback)

    # =============================================================================
    # Middle-level interface: Mapping-based sending and receiving
    # =============================================================================

    def register_mapping(
        self,
        mapping_name: str,
        channel: str,
        message_type: Type[Message],
        description: str = "",
    ) -> bool:
        """
        Register mapping from protobuf type to channel

        Args:
            mapping_name: Mapping name
            channel: Channel name
            message_type: Protobuf message type
            description: Mapping description

        Returns:
            True for success, False for failure
        """
        return self.topic_mapper.register_mapping(
            mapping_name, channel, message_type, description
        )

    def send_by_type(self, message: Message) -> bool:
        """
        Send message by message type (automatically find corresponding channel)

        Args:
            message: Protobuf message object

        Returns:
            True for success, False for failure
        """
        if not self._initialized:
            raise CyberAPIException("CyberAPI not initialized")

        return self.topic_mapper.publish_by_type(message)

    def get_channel_by_type(self, message_type: Type[Message]) -> Optional[str]:
        """
        Get corresponding channel by message type

        Args:
            message_type: Protobuf message type

        Returns:
            Corresponding channel name, None if not found
        """
        return self.topic_mapper.get_channel_by_type(message_type)

    def get_type_by_channel(self, channel: str) -> Optional[Type[Message]]:
        """
        Get corresponding message type by channel

        Args:
            channel: Channel name

        Returns:
            Corresponding protobuf message type, None if not found
        """
        return self.topic_mapper.get_type_by_channel(channel)

    def get_all_mappings(self) -> Dict[str, Any]:
        """Get all mapping configurations"""
        return self.topic_mapper.get_all_mappings()

    # =============================================================================
    # High-level interface: On-demand listening and callback registration
    # =============================================================================

    def subscribe_to_channel(
        self,
        channel: str,
        message_type: Type[Message],
        callback: Optional[Callable[[str, Message], None]] = None,
        auto_start: bool = True,
        buffer_size: int = 100,
    ) -> bool:
        """
        Subscribe to channel (high-level interface)

        Args:
            channel: Channel name
            message_type: Protobuf message type
            callback: Message callback function
            auto_start: Whether to automatically start listening
            buffer_size: Message buffer size

        Returns:
            True for success, False for failure
        """
        if not self._initialized:
            raise CyberAPIException("CyberAPI not initialized")

        # Create subscription
        success = self.subscription_manager.subscribe(
            channel, message_type, auto_start, buffer_size
        )

        # Add callback
        if success and callback:
            success = self.subscription_manager.add_callback(channel, callback)

        return success

    def subscribe_to_type(
        self,
        message_type: Type[Message],
        callback: Optional[Callable[[str, Message], None]] = None,
        auto_start: bool = True,
        buffer_size: int = 100,
    ) -> bool:
        """
        Subscribe by message type (requires registered mapping)

        Args:
            message_type: Protobuf message type
            callback: Message callback function
            auto_start: Whether to automatically start listening
            buffer_size: Message buffer size

        Returns:
            True for success, False for failure
        """
        if not self._initialized:
            raise CyberAPIException("CyberAPI not initialized")

        # Create subscription
        success = self.subscription_manager.subscribe_by_type(
            message_type, auto_start, buffer_size
        )

        # Add callback
        if success and callback:
            channel = self.topic_mapper.get_channel_by_type(message_type)
            if channel:
                success = self.subscription_manager.add_callback(channel, callback)

        return success

    def add_callback(
        self,
        channel: str,
        callback: Callable[[str, Message], None],
        priority: int = 0,
        once: bool = False,
        condition: Optional[Callable[[str, Message], bool]] = None,
    ) -> bool:
        """
        Add callback function

        Args:
            channel: Channel name
            callback: Callback function
            priority: Callback priority
            once: Whether to execute only once
            condition: Execution condition function

        Returns:
            True for success, False for failure
        """
        return self.subscription_manager.add_callback(
            channel, callback, priority, once, condition
        )

    def add_callback_by_type(
        self,
        message_type: Type[Message],
        callback: Callable[[str, Message], None],
        priority: int = 0,
        once: bool = False,
        condition: Optional[Callable[[str, Message], bool]] = None,
    ) -> bool:
        """
        Add callback function by message type

        Args:
            message_type: Protobuf message type
            callback: Callback function
            priority: Callback priority
            once: Whether to execute only once
            condition: Execution condition function

        Returns:
            True for success, False for failure
        """
        channel = self.topic_mapper.get_channel_by_type(message_type)
        if not channel:
            raise CyberAPIException(
                f"No channel mapping found for message type {message_type.__name__}"
            )

        return self.add_callback(channel, callback, priority, once, condition)

    def remove_callback(self, channel: str, callback: Callable) -> bool:
        """
        Remove callback function

        Args:
            channel: Channel name
            callback: Callback function to remove

        Returns:
            True for success, False for failure
        """
        return self.subscription_manager.remove_callback(channel, callback)

    def unsubscribe(self, channel: str) -> bool:
        """
        Unsubscribe from channel

        Args:
            channel: Channel name

        Returns:
            True for success, False for failure
        """
        return self.subscription_manager.unsubscribe(channel)

    def unsubscribe_by_type(self, message_type: Type[Message]) -> bool:
        """
        Unsubscribe by message type

        Args:
            message_type: Protobuf message type

        Returns:
            True for success, False for failure
        """
        channel = self.topic_mapper.get_channel_by_type(message_type)
        if not channel:
            return False

        return self.unsubscribe(channel)

    # =============================================================================
    # Message filtering interface
    # =============================================================================

    def add_message_filter(self, channel: str, message_filter: MessageFilter) -> bool:
        """
        Add message filter

        Args:
            channel: Channel name
            message_filter: Message filter

        Returns:
            True for success, False for failure
        """
        return self.subscription_manager.add_message_filter(channel, message_filter)

    def remove_message_filter(
        self, channel: str, message_filter: MessageFilter
    ) -> bool:
        """
        Remove message filter

        Args:
            channel: Channel name
            message_filter: Message filter

        Returns:
            True for success, False for failure
        """
        return self.subscription_manager.remove_message_filter(channel, message_filter)

    # =============================================================================
    # Message query interface
    # =============================================================================

    def get_latest_message(self, channel: str) -> Optional[Message]:
        """
        Get latest message for specified channel

        Args:
            channel: Channel name

        Returns:
            Latest message, None if no messages
        """
        return self.subscription_manager.get_latest_message(channel)

    def get_latest_message_by_type(
        self, message_type: Type[Message]
    ) -> Optional[Message]:
        """
        Get latest message by message type

        Args:
            message_type: Protobuf message type

        Returns:
            Latest message, None if no messages
        """
        channel = self.topic_mapper.get_channel_by_type(message_type)
        if not channel:
            return None

        return self.get_latest_message(channel)

    def get_message_history(self, channel: str, count: int = 10) -> List[Message]:
        """
        Get message history for specified channel

        Args:
            channel: Channel name
            count: Number of messages to retrieve

        Returns:
            Message history list
        """
        return self.subscription_manager.get_message_history(channel, count)

    def wait_for_message(self, channel: str, timeout: float = 5.0) -> Optional[Message]:
        """
        Wait for message from specified channel

        Args:
            channel: Channel name
            timeout: Timeout in seconds

        Returns:
            Received message, None on timeout
        """
        return self.subscription_manager.wait_for_message(channel, timeout)

    def wait_for_message_by_type(
        self, message_type: Type[Message], timeout: float = 5.0
    ) -> Optional[Message]:
        """
        Wait for message by message type

        Args:
            message_type: Protobuf message type
            timeout: Timeout in seconds

        Returns:
            Received message, None on timeout
        """
        channel = self.topic_mapper.get_channel_by_type(message_type)
        if not channel:
            return None

        return self.wait_for_message(channel, timeout)

    # =============================================================================
    # Status query interface
    # =============================================================================

    def get_subscription_stats(self, channel: str) -> Optional[Dict[str, Any]]:
        """
        Get subscription statistics

        Args:
            channel: Channel name

        Returns:
            Statistics dictionary
        """
        return self.subscription_manager.get_subscription_stats(channel)

    def get_all_subscriptions(self) -> List[str]:
        """Get list of all subscribed channels"""
        return self.subscription_manager.get_all_subscriptions()

    def get_active_subscriptions(self) -> List[str]:
        """Get list of all active channels"""
        return self.subscription_manager.get_active_subscriptions()

    def is_subscribed(self, channel: str) -> bool:
        """Check if specified channel is subscribed"""
        return self.subscription_manager.is_subscribed(channel)

    def is_subscribed_to_type(self, message_type: Type[Message]) -> bool:
        """Check if specified message type is subscribed"""
        channel = self.topic_mapper.get_channel_by_type(message_type)
        if not channel:
            return False

        return self.is_subscribed(channel)

    def is_active(self, channel: str) -> bool:
        """Check if specified channel is active"""
        return self.subscription_manager.is_active(channel)

    def get_published_channels(self) -> List[str]:
        """Get list of all channels with created publishers"""
        return self.cyber_core.get_published_channels()

    def get_subscribed_channels(self) -> List[str]:
        """Get list of all channels with created subscribers"""
        return self.cyber_core.get_subscribed_channels()

    # =============================================================================
    # Convenience methods
    # =============================================================================

    def publish_control_command(self, message: Message) -> bool:
        """
        Publish control command (convenience method)

        Args:
            message: Control command message

        Returns:
            True for success, False for failure
        """
        return self.send_by_type(message)

    def subscribe_to_chassis(self, callback: Callable[[str, Message], None]) -> bool:
        """
        Subscribe to chassis information (convenience method)

        Args:
            callback: Message callback function

        Returns:
            True for success, False for failure
        """
        try:
            from ..config.apollo_config import import_chassis

            chassis_pb2 = import_chassis()
            if chassis_pb2:
                return self.subscribe_to_type(chassis_pb2.Chassis, callback)
            return False
        except ImportError:
            logger.error("Failed to import chassis protobuf")
            return False

    def subscribe_to_localization(
        self, callback: Callable[[str, Message], None]
    ) -> bool:
        """
        Subscribe to localization information (convenience method)

        Args:
            callback: Message callback function

        Returns:
            True for success, False for failure
        """
        try:
            from ..config.apollo_config import import_localization

            localization_pb2 = import_localization()
            if localization_pb2:
                return self.subscribe_to_type(
                    localization_pb2.LocalizationEstimate, callback
                )
            return False
        except ImportError:
            logger.error("Failed to import localization protobuf")
            return False

    # =============================================================================
    # Context manager support
    # =============================================================================

    def __enter__(self):
        """Enter context manager"""
        if not self.initialize():
            raise CyberAPIException("Failed to initialize CyberAPI")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context manager"""
        self.shutdown()


# =============================================================================
# Convenient conditional callback creation functions
# =============================================================================


def create_field_condition(
    field_path: str, value: Any
) -> Callable[[str, Message], bool]:
    """
    Create field value matching condition

    Args:
        field_path: Field path, e.g. 'header.timestamp_sec'
        value: Matching value

    Returns:
        Condition function
    """
    return ConditionalCallback.message_field_equals(field_path, value)


def create_range_condition(
    field_path: str, min_val: Any, max_val: Any
) -> Callable[[str, Message], bool]:
    """
    Create field value range condition

    Args:
        field_path: Field path
        min_val: Minimum value
        max_val: Maximum value

    Returns:
        Condition function
    """
    return ConditionalCallback.message_field_range(field_path, min_val, max_val)


def create_rate_limit_condition(
    max_calls_per_second: float,
) -> Callable[[str, Message], bool]:
    """
    Create rate limit condition

    Args:
        max_calls_per_second: Maximum calls per second

    Returns:
        Condition function
    """
    return ConditionalCallback.rate_limit(max_calls_per_second)
