#!/usr/bin/env python3
"""
Topic Mapper Module

Middle-level topic mapping manager that provides mapping functionality from protobuf types to Apollo channels.
For example: ControlCommand -> /apollo/control
"""

import logging
from typing import Dict, List, Optional, Type

from google.protobuf.message import Message

from .cyber_core import CyberCore

logger = logging.getLogger(__name__)


class TopicMapping:
    """Topic mapping configuration class"""

    def __init__(
        self, channel: str, message_type: Type[Message], description: str = ""
    ):
        """
        Initialize topic mapping

        Args:
            channel: Cyber channel name
            message_type: Protobuf message type
            description: Mapping description
        """
        self.channel = channel
        self.message_type = message_type
        self.description = description

    def __repr__(self) -> str:
        return (
            f"TopicMapping(channel='{self.channel}', type={self.message_type.__name__})"
        )


class TopicMapperException(Exception):
    """Topic mapper exception"""

    pass


class TopicMapper:
    """
    Topic mapping manager

    Provides mapping management functionality from protobuf types to channels:
    1. Register mapping relationships between protobuf types and channels
    2. Find corresponding channels through protobuf types
    3. Find corresponding protobuf types through channels
    4. Manage mapping lifecycle
    """

    def __init__(self, cyber_core: CyberCore):
        """
        Initialize topic mapper

        Args:
            cyber_core: Cyber core instance
        """
        self.cyber_core = cyber_core

        # Mapping from type to mapping
        self._type_to_mapping: Dict[Type[Message], TopicMapping] = {}

        # Mapping from channel to mapping
        self._channel_to_mapping: Dict[str, TopicMapping] = {}

        # Mapping from mapping name to mapping (for named mappings)
        self._name_to_mapping: Dict[str, TopicMapping] = {}

    def register_mapping(
        self,
        mapping_name: str,
        channel: str,
        message_type: Type[Message],
        description: str = "",
    ) -> bool:
        """
        Register mapping relationship

        Args:
            mapping_name: Mapping name (for identification)
            channel: Cyber channel name
            message_type: Protobuf message type
            description: Mapping description

        Returns:
            True for success, False for failure
        """
        try:
            # Check if mapping already exists
            if message_type in self._type_to_mapping:
                existing = self._type_to_mapping[message_type]
                if existing.channel != channel:
                    logger.warning(
                        f"Message type {message_type.__name__} already mapped to "
                        f"channel '{existing.channel}', overriding with '{channel}'"
                    )

            if channel in self._channel_to_mapping:
                existing = self._channel_to_mapping[channel]
                if existing.message_type != message_type:
                    logger.warning(
                        f"Channel '{channel}' already mapped to type "
                        f"{existing.message_type.__name__}, overriding with {message_type.__name__}"
                    )

            # Create mapping
            mapping = TopicMapping(channel, message_type, description)

            # Register mapping
            self._type_to_mapping[message_type] = mapping
            self._channel_to_mapping[channel] = mapping
            self._name_to_mapping[mapping_name] = mapping

            logger.info(
                f"Registered mapping '{mapping_name}': {message_type.__name__} -> '{channel}'"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to register mapping '{mapping_name}': {e}")
            return False

    def unregister_mapping(self, mapping_name: str) -> bool:
        """
        Unregister mapping relationship

        Args:
            mapping_name: Mapping name

        Returns:
            True for success, False for failure
        """
        try:
            if mapping_name not in self._name_to_mapping:
                logger.warning(f"Mapping '{mapping_name}' not found")
                return False

            mapping = self._name_to_mapping[mapping_name]

            # Remove mapping
            self._type_to_mapping.pop(mapping.message_type, None)
            self._channel_to_mapping.pop(mapping.channel, None)
            self._name_to_mapping.pop(mapping_name, None)

            logger.info(f"Unregistered mapping '{mapping_name}'")
            return True

        except Exception as e:
            logger.error(f"Failed to unregister mapping '{mapping_name}': {e}")
            return False

    def get_channel_by_type(self, message_type: Type[Message]) -> Optional[str]:
        """
        Get corresponding channel by message type

        Args:
            message_type: Protobuf message type

        Returns:
            Corresponding channel name, None if not found
        """
        mapping = self._type_to_mapping.get(message_type)
        return mapping.channel if mapping else None

    def get_type_by_channel(self, channel: str) -> Optional[Type[Message]]:
        """
        Get corresponding message type by channel

        Args:
            channel: Channel name

        Returns:
            Corresponding protobuf message type, None if not found
        """
        mapping = self._channel_to_mapping.get(channel)
        return mapping.message_type if mapping else None

    def get_mapping_by_name(self, mapping_name: str) -> Optional[TopicMapping]:
        """
        Get mapping configuration by mapping name

        Args:
            mapping_name: Mapping name

        Returns:
            Corresponding TopicMapping, None if not found
        """
        return self._name_to_mapping.get(mapping_name)

    def get_all_mappings(self) -> Dict[str, TopicMapping]:
        """Get all mapping configurations"""
        return self._name_to_mapping.copy()

    def get_channels_by_pattern(self, pattern: str) -> List[str]:
        """
        Get channels matching a pattern

        Args:
            pattern: Pattern to match (supports wildcard *)

        Returns:
            List of matching channels
        """
        import fnmatch

        channels = list(self._channel_to_mapping.keys())
        return [ch for ch in channels if fnmatch.fnmatch(ch, pattern)]

    def create_publisher_for_type(self, message_type: Type[Message]) -> bool:
        """
        Create a publisher for the specified message type

        Args:
            message_type: Protobuf message type

        Returns:
            True for success, False for failure
        """
        channel = self.get_channel_by_type(message_type)
        if not channel:
            raise TopicMapperException(
                f"No channel mapping found for message type {message_type.__name__}"
            )

        return self.cyber_core.create_publisher(channel, message_type)

    def create_subscriber_for_type(
        self, message_type: Type[Message], callback=None
    ) -> bool:
        """
        Create a subscriber for the specified message type

        Args:
            message_type: Protobuf message type
            callback: Message callback function

        Returns:
            True for success, False for failure
        """
        channel = self.get_channel_by_type(message_type)
        if not channel:
            raise TopicMapperException(
                f"No channel mapping found for message type {message_type.__name__}"
            )

        return self.cyber_core.create_subscriber(channel, message_type, callback)

    def publish_by_type(self, message: Message) -> bool:
        """
        Publish a message by type (automatically finds the corresponding channel)

        Args:
            message: Protobuf message object

        Returns:
            True for success, False for failure
        """
        message_type = type(message)
        channel = self.get_channel_by_type(message_type)
        if not channel:
            raise TopicMapperException(
                f"No channel mapping found for message type {message_type.__name__}"
            )

        # Ensure publisher is created
        if not self.cyber_core.is_publisher_created(channel):
            if not self.cyber_core.create_publisher(channel, message_type):
                return False

        return self.cyber_core.publish(channel, message)

    def publish_to_channel(self, channel: str, message: Message) -> bool:
        """
        Directly publish a message to the specified channel

        Args:
            channel: Target channel
            message: Protobuf message object

        Returns:
            True for success, False for failure
        """
        message_type = type(message)

        # Ensure publisher is created
        if not self.cyber_core.is_publisher_created(channel):
            if not self.cyber_core.create_publisher(channel, message_type):
                return False

        return self.cyber_core.publish(channel, message)

    def is_type_mapped(self, message_type: Type[Message]) -> bool:
        """Check if message type is mapped"""
        return message_type in self._type_to_mapping

    def is_channel_mapped(self, channel: str) -> bool:
        """Check if channel is mapped"""
        return channel in self._channel_to_mapping


class DefaultTopicMapper(TopicMapper):
    """Default topic mapper with preconfigured common Apollo mappings"""

    def __init__(self, cyber_core: CyberCore):
        """Initialize the default mapper and register Apollo standard mappings"""
        super().__init__(cyber_core)
        self._register_apollo_mappings()

    def _register_apollo_mappings(self) -> None:
        """Register Apollo standard mappings"""
        try:
            # Import Apollo protobuf types
            from ..config.apollo_config import (
                import_chassis,
                import_control_cmd,
                import_localization,
                import_vehicle_signal,
            )

            # Register control command mapping
            control_cmd_pb2 = import_control_cmd()
            if control_cmd_pb2:
                self.register_mapping(
                    "control_command",
                    "/apollo/control",
                    control_cmd_pb2.ControlCommand,
                    "Vehicle control commands",
                )

            # Register chassis mapping
            chassis_pb2 = import_chassis()
            if chassis_pb2:
                self.register_mapping(
                    "chassis",
                    "/apollo/canbus/chassis",
                    chassis_pb2.Chassis,
                    "Vehicle chassis status",
                )

            # Register localization mapping
            localization_pb2 = import_localization()
            if localization_pb2:
                self.register_mapping(
                    "localization",
                    "/apollo/localization/pose",
                    localization_pb2.LocalizationEstimate,
                    "Vehicle localization estimate",
                )

            # Register vehicle signal mapping
            vehicle_signal_pb2 = import_vehicle_signal()
            if vehicle_signal_pb2:
                self.register_mapping(
                    "vehicle_signal",
                    "/apollo/common/vehicle_signal",
                    vehicle_signal_pb2.VehicleSignal,
                    "Vehicle signal status",
                )

            logger.info("Apollo default mappings registered successfully")

        except Exception as e:
            logger.error(f"Failed to register Apollo default mappings: {e}")
