#!/usr/bin/env python3
"""
Subscription Manager Module

High-level subscription manager that implements on-demand listening and callback function registration functionality.
Provides flexible subscription management and message processing mechanisms.
"""

import logging
import threading
import time
from collections import defaultdict
from typing import Any, Callable, Dict, List, Optional, Type

from google.protobuf.message import Message

from .cyber_core import CyberCore, MessageFilter
from .topic_mapper import TopicMapper

logger = logging.getLogger(__name__)


class SubscriptionConfig:
    """Subscription configuration class"""

    def __init__(
        self,
        channel: str,
        message_type: Type[Message],
        auto_start: bool = True,
        buffer_size: int = 100,
    ):
        """
        Initialize subscription configuration

        Args:
            channel: Cyber channel name
            message_type: Protobuf message type
            auto_start: Whether to automatically start listening
            buffer_size: Message buffer size
        """
        self.channel = channel
        self.message_type = message_type
        self.auto_start = auto_start
        self.buffer_size = buffer_size
        self.active = False
        self.last_message: Optional[Message] = None
        self.last_timestamp: Optional[float] = None
        self.message_count = 0


class CallbackInfo:
    """Callback information class"""

    def __init__(
        self,
        callback: Callable,
        priority: int = 0,
        once: bool = False,
        condition: Optional[Callable] = None,
    ):
        """
        Initialize callback information

        Args:
            callback: Callback function
            priority: Callback priority (higher numbers have higher priority)
            once: Whether to execute only once
            condition: Execution condition function, callback only executes when True is returned
        """
        self.callback = callback
        self.priority = priority
        self.once = once
        self.condition = condition
        self.call_count = 0
        self.last_call_time: Optional[float] = None


class SubscriptionManagerException(Exception):
    """Subscription manager exception"""

    pass


class SubscriptionManager:
    """
    Subscription manager

    Provides advanced subscription management functionality:
    1. On-demand listening - Only starts listening when callbacks are registered
    2. Callback function registration - Supports multiple callback functions with priority
    3. Message filtering - Supports custom message filters
    4. Message caching - Caches latest messages, supports retrieving message history
    5. Conditional callbacks - Supports conditionally triggered callbacks
    """

    def __init__(
        self, cyber_core: CyberCore, topic_mapper: Optional[TopicMapper] = None
    ):
        """
        Initialize subscription manager

        Args:
            cyber_core: Cyber core instance
            topic_mapper: Topic mapper (optional)
        """
        self.cyber_core = cyber_core
        self.topic_mapper = topic_mapper

        # Subscription configuration management
        self._subscriptions: Dict[str, SubscriptionConfig] = {}

        # Callback management
        self._callbacks: Dict[str, List[CallbackInfo]] = defaultdict(list)

        # Message caching
        self._message_buffers: Dict[str, List[Message]] = defaultdict(list)
        self._buffer_locks: Dict[str, threading.Lock] = defaultdict(threading.Lock)

        # Statistics
        self._stats: Dict[str, Dict[str, Any]] = defaultdict(dict)

        # Global lock
        self._global_lock = threading.RLock()

    def subscribe(
        self,
        channel: str,
        message_type: Type[Message],
        auto_start: bool = True,
        buffer_size: int = 100,
    ) -> bool:
        """
        Subscribe to channel

        Args:
            channel: Cyber channel name
            message_type: Protobuf message type
            auto_start: Whether to automatically start listening
            buffer_size: Message buffer size

        Returns:
            True for success, False for failure
        """
        with self._global_lock:
            try:
                if channel in self._subscriptions:
                    logger.warning(f"Channel '{channel}' already subscribed")
                    return True

                # Create subscription configuration
                config = SubscriptionConfig(
                    channel, message_type, auto_start, buffer_size
                )
                self._subscriptions[channel] = config

                # Create message processing callback
                def message_handler(ch: str, msg: Message):
                    self._handle_message(ch, msg)

                # Create cyber subscriber
                success = self.cyber_core.create_subscriber(
                    channel, message_type, message_handler
                )
                if not success:
                    del self._subscriptions[channel]
                    return False

                # Initialize statistics
                self._stats[channel] = {
                    "message_count": 0,
                    "callback_count": 0,
                    "last_message_time": None,
                    "start_time": time.time(),
                }

                logger.info(
                    f"Subscribed to channel '{channel}' with type {message_type.__name__}"
                )
                return True

            except Exception as e:
                logger.error(f"Failed to subscribe to channel '{channel}': {e}")
                return False

    def subscribe_by_type(
        self,
        message_type: Type[Message],
        auto_start: bool = True,
        buffer_size: int = 100,
    ) -> bool:
        """
        Subscribe by message type (requires topic_mapper)

        Args:
            message_type: Protobuf message type
            auto_start: Whether to automatically start listening
            buffer_size: Message buffer size

        Returns:
            True for success, False for failure
        """
        if not self.topic_mapper:
            raise SubscriptionManagerException(
                "TopicMapper is required for subscribe_by_type"
            )

        channel = self.topic_mapper.get_channel_by_type(message_type)
        if not channel:
            raise SubscriptionManagerException(
                f"No channel mapping found for message type {message_type.__name__}"
            )

        return self.subscribe(channel, message_type, auto_start, buffer_size)

    def unsubscribe(self, channel: str) -> bool:
        """
        Unsubscribe from channel

        Args:
            channel: Channel name

        Returns:
            True for success, False for failure
        """
        with self._global_lock:
            try:
                if channel not in self._subscriptions:
                    logger.warning(f"Channel '{channel}' not subscribed")
                    return False

                # Clean up callbacks
                self._callbacks.pop(channel, None)

                # Clean up message cache
                with self._buffer_locks[channel]:
                    self._message_buffers.pop(channel, None)

                # Clean up statistics
                self._stats.pop(channel, None)

                # Remove subscription configuration
                del self._subscriptions[channel]

                logger.info(f"Unsubscribed from channel '{channel}'")
                return True

            except Exception as e:
                logger.error(f"Failed to unsubscribe from channel '{channel}': {e}")
                return False

    def add_callback(
        self,
        channel: str,
        callback: Callable[[str, Message], None],
        priority: int = 0,
        once: bool = False,
        condition: Optional[Callable[[str, Message], bool]] = None,
    ) -> bool:
        """
        Add a callback function

        Args:
            channel: channel name
            callback: Callback function that receives (channel, message) parameters
            priority: Callback priority (higher number means higher priority)
            once: Whether to execute only once
            condition: Execution condition function, receives (channel, message) and executes callback only when it returns True
        """
        with self._global_lock:
            try:
                if channel not in self._subscriptions:
                    logger.error(f"Channel '{channel}' not subscribed")
                    return False

                callback_info = CallbackInfo(callback, priority, once, condition)
                self._callbacks[channel].append(callback_info)

                # Sort by priority
                self._callbacks[channel].sort(key=lambda x: x.priority, reverse=True)

                logger.debug(
                    f"Added callback to channel '{channel}' with priority {priority}"
                )
                return True

            except Exception as e:
                logger.error(f"Failed to add callback to channel '{channel}': {e}")
                return False

    def remove_callback(self, channel: str, callback: Callable) -> bool:
        """
        Remove a callback function

        Args:
            channel: channel name
            callback: Callback function to remove

        Returns:
            True for success, False for failure
        """
        with self._global_lock:
            try:
                if channel not in self._callbacks:
                    return False

                # Find and remove callbacks
                original_count = len(self._callbacks[channel])
                self._callbacks[channel] = [
                    cb_info
                    for cb_info in self._callbacks[channel]
                    if cb_info.callback != callback
                ]

                removed_count = original_count - len(self._callbacks[channel])
                if removed_count > 0:
                    logger.debug(
                        f"Removed {removed_count} callback(s) from channel '{channel}'"
                    )
                    return True
                else:
                    logger.warning(f"Callback not found for channel '{channel}'")
                    return False

            except Exception as e:
                logger.error(f"Failed to remove callback from channel '{channel}': {e}")
                return False

    def add_message_filter(self, channel: str, message_filter: MessageFilter) -> bool:
        """
        Add a message filter

        Args:
            channel: channel name
            message_filter: Message filter

        Returns:
            True for success, False for failure
        """
        if channel not in self._subscriptions:
            logger.error(f"Channel '{channel}' not subscribed")
            return False

        return self.cyber_core.add_message_filter(channel, message_filter)

    def remove_message_filter(
        self, channel: str, message_filter: MessageFilter
    ) -> bool:
        """
        Remove a message filter

        Args:
            channel: channel name
            message_filter: Message filter

        Returns:
            True for success, False for failure
        """
        return self.cyber_core.remove_message_filter(channel, message_filter)

    def get_latest_message(self, channel: str) -> Optional[Message]:
        """
        Get the latest message for a specified channel

        Args:
            channel: channel name

        Returns:
            Latest message, or None if no message is available
        """
        config = self._subscriptions.get(channel)
        return config.last_message if config else None

    def get_message_history(self, channel: str, count: int = 10) -> List[Message]:
        """
        Get message history for a specified channel

        Args:
            channel: channel name
            count: Number of messages to retrieve

        Returns:
            List of message history (in reverse chronological order)
        """
        with self._buffer_locks[channel]:
            buffer = self._message_buffers.get(channel, [])
            return list(reversed(buffer[-count:]))

    def get_subscription_stats(self, channel: str) -> Optional[Dict[str, Any]]:
        """
        Get subscription statistics

        Args:
            channel: channel name

        Returns:
            Dictionary of statistics, or None if channel does not exist
        """
        return self._stats.get(channel)

    def get_all_subscriptions(self) -> List[str]:
        """Get a list of all subscribed channels"""
        with self._global_lock:
            return list(self._subscriptions.keys())

    def get_active_subscriptions(self) -> List[str]:
        """Get a list of all active channels"""
        with self._global_lock:
            return [
                channel
                for channel, config in self._subscriptions.items()
                if config.active
            ]

    def is_subscribed(self, channel: str) -> bool:
        """Check if a channel is subscribed"""
        return channel in self._subscriptions

    def is_active(self, channel: str) -> bool:
        """Check if a channel is active"""
        config = self._subscriptions.get(channel)
        return config.active if config else False

    def wait_for_message(self, channel: str, timeout: float = 5.0) -> Optional[Message]:
        """
        Wait for a message on a specified channel

        Args:
            channel: channel name
            timeout: Timeout in seconds

        Returns:
            Received message, or None if timeout occurs
        """
        if not self.is_subscribed(channel):
            logger.error(f"Channel '{channel}' not subscribed")
            return None

        start_time = time.time()
        original_count = self._stats[channel]["message_count"]

        while time.time() - start_time < timeout:
            current_count = self._stats[channel]["message_count"]
            if current_count > original_count:
                return self.get_latest_message(channel)
            time.sleep(0.01)  # 10ms polling

        logger.warning(f"Timeout waiting for message on channel '{channel}'")
        return None

    def _handle_message(self, channel: str, message: Message) -> None:
        """
        Internal method: handle received messages

        Args:
            channel: channel name
            message: Protobuf message
        """
        try:
            # Update subscription configuration
            config = self._subscriptions.get(channel)
            if config:
                config.last_message = message
                config.last_timestamp = time.time()
                config.message_count += 1
                config.active = True

            # Update statistics
            stats = self._stats[channel]
            stats["message_count"] += 1
            stats["last_message_time"] = time.time()

            # Cache message
            self._cache_message(channel, message)

            # Execute callbacks
            self._execute_callbacks(channel, message)

        except Exception as e:
            logger.error(f"Error handling message for channel '{channel}': {e}")

    def _cache_message(self, channel: str, message: Message) -> None:
        """
        Cache a message

        Args:
            channel: channel name
            message: Protobuf message
        """
        try:
            config = self._subscriptions.get(channel)
            if not config:
                return

            with self._buffer_locks[channel]:
                buffer = self._message_buffers[channel]
                buffer.append(message)

                # Limit buffer size
                if len(buffer) > config.buffer_size:
                    buffer.pop(0)

        except Exception as e:
            logger.error(f"Error caching message for channel '{channel}': {e}")

    def _execute_callbacks(self, channel: str, message: Message) -> None:
        """
        Execute callbacks

        Args:
            channel: channel name
            message: Protobuf message
        """
        try:
            callbacks = self._callbacks.get(channel, [])
            callbacks_to_remove = []

            for callback_info in callbacks:
                try:
                    # Check execution condition
                    if callback_info.condition:
                        if not callback_info.condition(channel, message):
                            continue

                    # Execute callback
                    callback_info.callback(channel, message)
                    callback_info.call_count += 1
                    callback_info.last_call_time = time.time()

                    # Update statistics
                    self._stats[channel]["callback_count"] += 1

                    # Check if to execute only once
                    if callback_info.once:
                        callbacks_to_remove.append(callback_info)

                except Exception as e:
                    logger.error(f"Error in callback for channel '{channel}': {e}")

            # Remove one-time callbacks
            for callback_info in callbacks_to_remove:
                self._callbacks[channel].remove(callback_info)

        except Exception as e:
            logger.error(f"Error executing callbacks for channel '{channel}': {e}")


class ConditionalCallback:
    """Helper class for conditional callbacks"""

    @staticmethod
    def message_field_equals(
        field_path: str, value: Any
    ) -> Callable[[str, Message], bool]:
        """
        Create a field equality condition

        Args:
            field_path: Field path, e.g., 'header.timestamp_sec'
            value: Value to match

        Returns:
            Condition function
        """

        def condition(channel: str, message: Message) -> bool:
            try:
                obj = message
                for field in field_path.split("."):
                    obj = getattr(obj, field)
                return obj == value
            except (AttributeError, TypeError):
                return False

        return condition

    @staticmethod
    def message_field_range(
        field_path: str, min_val: Any, max_val: Any
    ) -> Callable[[str, Message], bool]:
        """
        Create a field range condition

        Args:
            field_path: Field path
            min_val: Minimum value
            max_val: Maximum value

        Returns:
            Condition function
        """

        def condition(channel: str, message: Message) -> bool:
            try:
                obj = message
                for field in field_path.split("."):
                    obj = getattr(obj, field)
                return min_val <= obj <= max_val
            except (AttributeError, TypeError):
                return False

        return condition

    @staticmethod
    def rate_limit(max_calls_per_second: float) -> Callable[[str, Message], bool]:
        """
        Create a rate limit condition

        Args:
            max_calls_per_second: Maximum calls per second

        Returns:
            Condition function
        """
        last_call_time = [0.0]
        min_interval = 1.0 / max_calls_per_second

        def condition(channel: str, message: Message) -> bool:
            current_time = time.time()
            if current_time - last_call_time[0] >= min_interval:
                last_call_time[0] = current_time
                return True
            return False

        return condition
