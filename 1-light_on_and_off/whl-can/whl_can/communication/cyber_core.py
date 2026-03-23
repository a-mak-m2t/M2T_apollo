#!/usr/bin/env python3
"""
Cyber Core Communication Module

This is the low-level core module for Cyber communication, providing general protobuf message sending and receiving functionality.
Implements the basic interface for sending any protobuf message to any channel.
"""

import logging
import threading
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Optional, Type

from cyber.python.cyber_py3 import cyber
from google.protobuf.message import Message

logger = logging.getLogger(__name__)


class CyberCoreException(Exception):
    """Cyber core communication exception."""

    pass


class MessageFilter(ABC):
    """Message filter base class for implementing message filtering logic"""

    @abstractmethod
    def filter(self, message: Message) -> bool:
        """
        Filter message

        Args:
            message: Protobuf message

        Returns:
            True means pass filter, False means filtered out
        """
        pass


class CyberCore:
    """
    Cyber communication core class

    Provides low-level cyber communication functionality:
    1. Send any protobuf message to any channel
    2. Receive protobuf messages from any channel
    3. Manage cyber node lifecycle
    """

    def __init__(self, node_name: str):
        """
        Initialize cyber core

        Args:
            node_name: Cyber node name
        """
        self.node_name = node_name
        self.node: Optional[cyber.Node] = None
        self.initialized = False

        # Publisher management
        self._publishers: Dict[str, Any] = {}
        self._publisher_types: Dict[str, Type[Message]] = {}

        # Subscriber management
        self._subscribers: Dict[str, Any] = {}
        self._subscriber_types: Dict[str, Type[Message]] = {}
        self._subscriber_callbacks: Dict[str, List[Callable]] = {}
        self._message_filters: Dict[str, List[MessageFilter]] = {}

        # Thread safety lock
        self._lock = threading.RLock()

    def initialize(self) -> bool:
        """
        Initialize cyber node

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if self.initialized:
                logger.warning(f"Cyber node '{self.node_name}' already initialized")
                return True

            try:
                cyber.init()
                self.node = cyber.Node(self.node_name)
                self.initialized = True
                logger.info(f"Cyber node '{self.node_name}' initialized successfully")
                return True
            except Exception as e:
                logger.error(f"Failed to initialize cyber node '{self.node_name}': {e}")
                return False

    def shutdown(self) -> None:
        """Shutdown cyber node"""
        with self._lock:
            if not self.initialized:
                return

            try:
                # Clean up resources
                self._publishers.clear()
                self._publisher_types.clear()
                self._subscribers.clear()
                self._subscriber_types.clear()
                self._subscriber_callbacks.clear()
                self._message_filters.clear()

                # Shutdown cyber
                cyber.shutdown()
                self.initialized = False
                self.node = None
                logger.info(f"Cyber node '{self.node_name}' shutdown successfully")
            except Exception as e:
                logger.error(f"Error during cyber node shutdown: {e}")

    def create_publisher(self, channel: str, message_type: Type[Message]) -> bool:
        """
        Create publisher

        Args:
            channel: Published channel name
            message_type: Protobuf message type

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if not self.initialized or not self.node:
                raise CyberCoreException("Cyber node not initialized")

            if channel in self._publishers:
                logger.warning(f"Publisher for channel '{channel}' already exists")
                return True

            try:
                writer = self.node.create_writer(channel, message_type)
                self._publishers[channel] = writer
                self._publisher_types[channel] = message_type
                logger.info(
                    f"Created publisher for channel '{channel}' with type {message_type.__name__}"
                )
                return True
            except Exception as e:
                logger.error(f"Failed to create publisher for channel '{channel}': {e}")
                return False

    def create_subscriber(
        self,
        channel: str,
        message_type: Type[Message],
        callback: Optional[Callable[[str, Message], None]] = None,
    ) -> bool:
        """
        Create subscriber

        Args:
            channel: Subscribed channel name
            message_type: Protobuf message type
            callback: Message callback function, receives (channel, message) parameters

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if not self.initialized or not self.node:
                raise CyberCoreException("Cyber node not initialized")

            if channel in self._subscribers:
                # If subscriber already exists, only add callback
                if callback:
                    self._add_callback(channel, callback)
                return True

            try:
                # Create message callback wrapper
                def message_wrapper(msg: Message):
                    self._handle_received_message(channel, msg)

                reader = self.node.create_reader(channel, message_type, message_wrapper)
                self._subscribers[channel] = reader
                self._subscriber_types[channel] = message_type
                self._subscriber_callbacks[channel] = []
                self._message_filters[channel] = []

                # Add callback
                if callback:
                    self._add_callback(channel, callback)

                logger.info(
                    f"Created subscriber for channel '{channel}' with type {message_type.__name__}"
                )
                return True
            except Exception as e:
                logger.error(
                    f"Failed to create subscriber for channel '{channel}': {e}"
                )
                return False

    def publish(self, channel: str, message: Message) -> bool:
        """
        Publish message to specified channel

        Args:
            channel: Target channel
            message: Protobuf message object

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if channel not in self._publishers:
                raise CyberCoreException(f"No publisher found for channel '{channel}'")

            try:
                # Type checking
                expected_type = self._publisher_types[channel]
                if not isinstance(message, expected_type):
                    raise CyberCoreException(
                        f"Message type mismatch for channel '{channel}': "
                        f"expected {expected_type.__name__}, got {type(message).__name__}"
                    )

                self._publishers[channel].write(message)
                logger.debug(f"Published message to channel '{channel}'")
                return True
            except Exception as e:
                logger.error(f"Failed to publish message to channel '{channel}': {e}")
                return False

    def add_callback(
        self, channel: str, callback: Callable[[str, Message], None]
    ) -> bool:
        """
        Add message callback for specified channel

        Args:
            channel: Channel name
            callback: Callback function

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if channel not in self._subscribers:
                logger.error(f"No subscriber found for channel '{channel}'")
                return False

            return self._add_callback(channel, callback)

    def remove_callback(
        self, channel: str, callback: Callable[[str, Message], None]
    ) -> bool:
        """
        Remove message callback for specified channel

        Args:
            channel: Channel name
            callback: Callback function to remove

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if channel not in self._subscriber_callbacks:
                return False

            try:
                self._subscriber_callbacks[channel].remove(callback)
                logger.debug(f"Removed callback from channel '{channel}'")
                return True
            except ValueError:
                logger.warning(f"Callback not found for channel '{channel}'")
                return False

    def add_message_filter(self, channel: str, message_filter: MessageFilter) -> bool:
        """
        Add message filter for specified channel

        Args:
            channel: Channel name
            message_filter: Message filter

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if channel not in self._subscribers:
                logger.error(f"No subscriber found for channel '{channel}'")
                return False

            self._message_filters[channel].append(message_filter)
            logger.debug(f"Added message filter to channel '{channel}'")
            return True

    def remove_message_filter(
        self, channel: str, message_filter: MessageFilter
    ) -> bool:
        """
        Remove message filter for specified channel

        Args:
            channel: Channel name
            message_filter: Message filter to remove

        Returns:
            True for success, False for failure
        """
        with self._lock:
            if channel not in self._message_filters:
                return False

            try:
                self._message_filters[channel].remove(message_filter)
                logger.debug(f"Removed message filter from channel '{channel}'")
                return True
            except ValueError:
                logger.warning(f"Message filter not found for channel '{channel}'")
                return False

    def get_published_channels(self) -> List[str]:
        """Get list of all channels with created publishers"""
        with self._lock:
            return list(self._publishers.keys())

    def get_subscribed_channels(self) -> List[str]:
        """Get list of all channels with created subscribers"""
        with self._lock:
            return list(self._subscribers.keys())

    def is_publisher_created(self, channel: str) -> bool:
        """Check if publisher is created for specified channel"""
        with self._lock:
            return channel in self._publishers

    def is_subscriber_created(self, channel: str) -> bool:
        """Check if subscriber is created for specified channel"""
        with self._lock:
            return channel in self._subscribers

    def get_publisher_type(self, channel: str) -> Optional[Type[Message]]:
        """Get message type of publisher for specified channel"""
        with self._lock:
            return self._publisher_types.get(channel)

    def get_subscriber_type(self, channel: str) -> Optional[Type[Message]]:
        """Get message type of subscriber for specified channel"""
        with self._lock:
            return self._subscriber_types.get(channel)

    def _add_callback(
        self, channel: str, callback: Callable[[str, Message], None]
    ) -> bool:
        """Internal method: Add callback function"""
        try:
            self._subscriber_callbacks[channel].append(callback)
            logger.debug(f"Added callback to channel '{channel}'")
            return True
        except Exception as e:
            logger.error(f"Failed to add callback to channel '{channel}': {e}")
            return False

    def _handle_received_message(self, channel: str, message: Message) -> None:
        """Internal method: Handle received message"""
        try:
            # Apply message filters
            for msg_filter in self._message_filters.get(channel, []):
                if not msg_filter.filter(message):
                    logger.debug(f"Message filtered out for channel '{channel}'")
                    return

            # Call all callback functions
            callbacks = self._subscriber_callbacks.get(channel, [])
            for callback in callbacks:
                try:
                    callback(channel, message)
                except Exception as e:
                    logger.error(f"Error in callback for channel '{channel}': {e}")

        except Exception as e:
            logger.error(f"Error handling message for channel '{channel}': {e}")
