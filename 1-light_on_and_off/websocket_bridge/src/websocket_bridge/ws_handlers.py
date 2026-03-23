"""
Apollo WebSocket Message Handler
Type-safe communication protocol implementation for vehicle data streaming
"""

import asyncio
import logging
import time
import uuid
from typing import Any, Dict, Set, Optional

from fastapi import WebSocket

from .message_schema import (
    ClientRequest,
    ResponseMessage,
    DataMessage,
    ErrorMessage,
    EventMessage,
    VehicleData,
    ChassisData,
    LocalizationData,
    ControlData,
    SubscriptionConfig,
    SystemStatus,
    SubscriptionInfo,
    ChannelStatus,
    PROTOCOL_VERSION,
)

logger = logging.getLogger(__name__)

# Error code definitions
ERROR_CODES = {
    "CONNECTION_FAILED": "CONNECTION_FAILED",
    "AUTHENTICATION_FAILED": "AUTHENTICATION_FAILED",
    "SUBSCRIPTION_FAILED": "SUBSCRIPTION_FAILED",
    "INVALID_MESSAGE": "INVALID_MESSAGE",
    "CHANNEL_NOT_AVAILABLE": "CHANNEL_NOT_AVAILABLE",
    "RATE_LIMIT_EXCEEDED": "RATE_LIMIT_EXCEEDED",
    "SYSTEM_OVERLOAD": "SYSTEM_OVERLOAD",
    "UNKNOWN_ERROR": "UNKNOWN_ERROR",
}


class SubscriptionManager:
    """Subscription Manager - Manages client subscriptions and data streams"""

    def __init__(self):
        self.subscriptions: Dict[str, SubscriptionConfig] = {}
        self.client_subscriptions: Dict[WebSocket, Set[str]] = {}
        self.subscription_tasks: Dict[str, asyncio.Task] = {}
        self.message_queues: Dict[str, asyncio.Queue] = {}
        self.stats: Dict[str, Dict[str, Any]] = {}

    def create_subscription(
        self, websocket: WebSocket, config: SubscriptionConfig
    ) -> str:
        """Create new subscription"""
        subscription_id = config.subscription_id

        # Store subscription configuration
        self.subscriptions[subscription_id] = config

        # Associate client
        if websocket not in self.client_subscriptions:
            self.client_subscriptions[websocket] = set()
        self.client_subscriptions[websocket].add(subscription_id)

        # Create message queue
        buffer_size = config.buffer_size or 1000
        self.message_queues[subscription_id] = asyncio.Queue(maxsize=buffer_size)

        # Initialize statistics
        self.stats[subscription_id] = {
            "created_at": time.time(),
            "last_activity": time.time(),
            "message_count": 0,
            "dropped_count": 0,
        }

        logger.info(
            f"Created subscription {subscription_id} for channels: {config.channels}"
        )
        return subscription_id

    def remove_subscription(
        self, subscription_id: str, websocket: WebSocket = None
    ) -> bool:
        """Remove subscription"""
        if subscription_id not in self.subscriptions:
            return False

        # Stop tasks
        if subscription_id in self.subscription_tasks:
            task = self.subscription_tasks.pop(subscription_id)
            if not task.done():
                task.cancel()

        # Clean up data
        self.subscriptions.pop(subscription_id, None)
        self.message_queues.pop(subscription_id, None)
        self.stats.pop(subscription_id, None)

        # Remove from client
        if websocket and websocket in self.client_subscriptions:
            self.client_subscriptions[websocket].discard(subscription_id)

        logger.info(f"Removed subscription {subscription_id}")
        return True

    def cleanup_client(self, websocket: WebSocket):
        """Clean up all subscriptions for client"""
        if websocket in self.client_subscriptions:
            subscription_ids = self.client_subscriptions[websocket].copy()
            for subscription_id in subscription_ids:
                self.remove_subscription(subscription_id, websocket)
            del self.client_subscriptions[websocket]

    def get_queue(self, subscription_id: str) -> Optional[asyncio.Queue]:
        """Get subscription message queue"""
        return self.message_queues.get(subscription_id)

    def put_message(self, channel: str, data: Any) -> int:
        """Push messages to relevant subscriptions"""
        pushed_count = 0

        for subscription_id, config in self.subscriptions.items():
            if channel in config.channels:
                queue = self.message_queues.get(subscription_id)
                if queue:
                    try:
                        # Apply filters
                        if self._should_filter_message(config, channel, data):
                            continue

                        vehicle_data = VehicleData()
                        setattr(vehicle_data, channel, data)

                        message = DataMessage(
                            id=str(uuid.uuid4()),
                            timestamp=time.time(),
                            type="data",
                            channel=channel,
                            data=vehicle_data,
                        )

                        queue.put_nowait(message.model_dump())

                        # Update statistics
                        self.stats[subscription_id]["last_activity"] = time.time()
                        self.stats[subscription_id]["message_count"] += 1
                        pushed_count += 1

                    except asyncio.QueueFull:
                        # When queue is full, remove oldest message
                        try:
                            queue.get_nowait()
                            queue.put_nowait(message.model_dump())
                            self.stats[subscription_id]["dropped_count"] += 1
                            pushed_count += 1
                        except asyncio.QueueEmpty:
                            self.stats[subscription_id]["dropped_count"] += 1

        return pushed_count

    def _should_filter_message(
        self, config: SubscriptionConfig, channel: str, data: Any
    ) -> bool:
        """Check if message should be filtered"""
        if not config.filters:
            return False

        for filter_config in config.filters:
            if filter_config.channel == channel:
                for condition in filter_config.conditions:
                    field_value = getattr(data, condition.field, None)
                    if field_value is None:
                        continue

                    # Apply filter conditions
                    if condition.operator == "=" and field_value != condition.value:
                        return True
                    elif condition.operator == "!=" and field_value == condition.value:
                        return True
                    elif condition.operator == ">" and field_value <= condition.value:
                        return True
                    elif condition.operator == "<" and field_value >= condition.value:
                        return True
                    elif condition.operator == ">=" and field_value < condition.value:
                        return True
                    elif condition.operator == "<=" and field_value > condition.value:
                        return True

        return False

    def get_status(self) -> SystemStatus:
        """Get system status"""
        subscriptions = []
        for sub_id, stats in self.stats.items():
            config = self.subscriptions.get(sub_id)
            if config:
                subscriptions.append(
                    SubscriptionInfo(
                        id=sub_id,
                        channels=config.channels,
                        created_at=stats["created_at"],
                        last_activity=stats["last_activity"],
                        message_count=stats["message_count"],
                    )
                )

        # Simplified channel status
        channels = ["chassis", "localization", "control", "perception", "planning"]
        channel_statuses = []
        for channel in channels:
            channel_statuses.append(
                ChannelStatus(
                    channel=channel,
                    status="active",  # Simplified status
                    message_rate=0,  # Should actually calculate
                    last_message_time=time.time(),
                    error_count=0,
                )
            )

        return SystemStatus(
            server_time=time.time(),
            connections=len(self.client_subscriptions),
            subscriptions=subscriptions,
            system_health="healthy",
            data_channels=channel_statuses,
        )


class WebSocketHandler:
    """WebSocket Message Handler"""

    def __init__(self, can_service):
        self.can_service = can_service
        self.subscription_manager = SubscriptionManager()
        self.protocol_version = PROTOCOL_VERSION

    async def handle_connection(self, websocket: WebSocket):
        """Handle WebSocket connection"""
        await websocket.accept()
        logger.info("WebSocket connection established")

        # Send connection established event
        await self._send_event(
            websocket,
            "connection_established",
            {"protocol_version": self.protocol_version, "server_time": time.time()},
        )

        # Start message streaming tasks
        stream_tasks = []

        try:
            while True:
                raw_text = await websocket.receive_text()
                await self._handle_message(websocket, raw_text, stream_tasks)

        except Exception as e:
            logger.error(f"WebSocket error: {e}")
        finally:
            # Clean up resources
            for task in stream_tasks:
                if not task.done():
                    task.cancel()

            await asyncio.gather(*stream_tasks, return_exceptions=True)
            self.subscription_manager.cleanup_client(websocket)
            logger.info("WebSocket connection closed")

    async def _handle_message(
        self, websocket: WebSocket, raw_text: str, stream_tasks: list
    ):
        """Handle received messages"""
        try:
            # Parse client request
            message = ClientRequest.model_validate_json(raw_text)
            await self._handle_client_request(websocket, message, stream_tasks)

        except Exception as e:
            logger.exception(f"Error handling message: {e}")
            await self._send_error(
                websocket,
                None,
                ERROR_CODES["INVALID_MESSAGE"],
                f"Unable to parse message: {str(e)}",
            )

    async def _handle_client_request(
        self, websocket: WebSocket, message: ClientRequest, stream_tasks: list
    ):
        """Handle client request"""
        logger.debug(f"Handling client request: {message.action}")

        try:
            if message.action == "connect":
                await self._send_response(
                    websocket,
                    message.id,
                    True,
                    {
                        "protocol_version": self.protocol_version,
                        "server_time": time.time(),
                    },
                )

            elif message.action == "subscribe":
                subscription_config = SubscriptionConfig.model_validate(message.data)
                subscription_id = self.subscription_manager.create_subscription(
                    websocket, subscription_config
                )

                # Start data streaming task
                task = asyncio.create_task(
                    self._stream_subscription_data(websocket, subscription_id)
                )
                stream_tasks.append(task)

                # Register CAN service callbacks
                await self._register_can_callbacks(subscription_config)

                await self._send_response(
                    websocket, message.id, True, {"subscription_id": subscription_id}
                )
                await self._send_event(
                    websocket,
                    "subscription_started",
                    {"subscription_id": subscription_id},
                )

            elif message.action == "unsubscribe":
                subscription_id = message.data.get("subscription_id")
                success = self.subscription_manager.remove_subscription(
                    subscription_id, websocket
                )
                await self._send_response(websocket, message.id, success)

                if success:
                    await self._send_event(
                        websocket,
                        "subscription_stopped",
                        {"subscription_id": subscription_id},
                    )

            elif message.action == "send_control":
                control_data = ControlData.model_validate(message.data)
                success = await self.can_service.send_control(control_data.model_dump())
                await self._send_response(websocket, message.id, success)

            elif message.action == "get_status":
                status = self.subscription_manager.get_status()
                await self._send_response(
                    websocket, message.id, True, status.model_dump()
                )

            elif message.action == "ping":
                await self._send_response(
                    websocket, message.id, True, {"pong": time.time()}
                )
                await self._send_event(
                    websocket, "heartbeat", {"timestamp": time.time()}
                )

            elif message.action == "configure":
                # Handle configuration updates
                await self._send_response(
                    websocket, message.id, True, {"configured": True}
                )

            else:
                await self._send_error(
                    websocket,
                    message.id,
                    ERROR_CODES["INVALID_MESSAGE"],
                    f"Unknown action: {message.action}",
                )

        except Exception as e:
            logger.exception(f"Error handling {message.action}: {e}")
            await self._send_error(
                websocket, message.id, ERROR_CODES["UNKNOWN_ERROR"], str(e)
            )

    async def _register_can_callbacks(self, config: SubscriptionConfig):
        """Register CAN service callbacks"""
        for channel in config.channels:
            if channel == "chassis":
                callback = self._create_chassis_callback()
                await self.can_service.subscribe_to_chassis(callback)
            elif channel == "localization":
                callback = self._create_localization_callback()
                await self.can_service.subscribe_to_localization(callback)
            elif channel == "control":
                callback = self._create_control_callback()
                await self.can_service.subscribe_to_control(callback)

    def _create_chassis_callback(self):
        """Create chassis data callback"""

        def callback(channel: str, message: Any) -> None:
            try:
                chassis_data = ChassisData(
                    speed_mps=getattr(message, "speed_mps", 0.0),
                    steering_percentage=getattr(message, "steering_percentage", 0.0),
                    gear_location=getattr(message, "gear_location", 0),
                    throttle_percentage=getattr(message, "throttle_percentage", 0.0),
                    brake_percentage=getattr(message, "brake_percentage", 0.0),
                )
                self.subscription_manager.put_message("chassis", chassis_data)
            except Exception as e:
                logger.warning(f"Failed to process chassis message: {e}")

        return callback

    def _create_localization_callback(self):
        """Create localization data callback"""

        def callback(channel: str, message: Any) -> None:
            try:
                loc_data = LocalizationData(
                    position_x=getattr(message.pose.position, "x", 0.0),
                    position_y=getattr(message.pose.position, "y", 0.0),
                    position_z=getattr(message.pose.position, "z", 0.0),
                    heading=getattr(message.pose, "heading", 0.0),
                    linear_velocity_x=getattr(message.pose.linear_velocity, "x", 0.0),
                    linear_velocity_y=getattr(message.pose.linear_velocity, "y", 0.0),
                    angular_velocity_z=getattr(message.pose.angular_velocity, "z", 0.0),
                )
                self.subscription_manager.put_message("localization", loc_data)
            except Exception as e:
                logger.warning(f"Failed to process localization message: {e}")

        return callback

    def _create_control_callback(self):
        """Create control data callback"""

        def callback(channel: str, message: Any) -> None:
            try:
                control_data = ControlData(
                    throttle=getattr(message, "throttle", 0.0),
                    speed=getattr(message, "speed", 0.0),
                    steering_target=getattr(message, "steering_target", 0.0),
                    brake=getattr(message, "brake", 0.0),
                    gear_location=getattr(message, "gear_location", 0),
                    parking_brake=getattr(message, "parking_brake", False),
                    driving_mode=getattr(message, "driving_mode", 0),
                    action=getattr(message, "action", 0),
                    turn_signal=getattr(message.signal, "turn_signal", 0)
                    if hasattr(message, "signal")
                    else 0,
                    high_beam=getattr(message.signal, "high_beam", False)
                    if hasattr(message, "signal")
                    else False,
                    low_beam=getattr(message.signal, "low_beam", False)
                    if hasattr(message, "signal")
                    else False,
                    horn=getattr(message.signal, "horn", False)
                    if hasattr(message, "signal")
                    else False,
                    emergency_light=getattr(message.signal, "emergency_light", False)
                    if hasattr(message, "signal")
                    else False,
                )
                self.subscription_manager.put_message("control", control_data)
            except Exception as e:
                logger.warning(f"Failed to process control message: {e}")

        return callback

    async def _stream_subscription_data(
        self, websocket: WebSocket, subscription_id: str
    ):
        """Stream subscription data"""
        queue = self.subscription_manager.get_queue(subscription_id)
        if not queue:
            return

        try:
            while True:
                data = await queue.get()
                await websocket.send_json(data)
                queue.task_done()
        except asyncio.CancelledError:
            logger.debug(
                f"Data streaming cancelled for subscription: {subscription_id}"
            )
        except Exception as e:
            logger.error(
                f"Error streaming data for subscription {subscription_id}: {e}"
            )

    async def _send_response(
        self,
        websocket: WebSocket,
        request_id: str,
        success: bool,
        data: Any = None,
        error: str = None,
    ):
        """Send response message"""
        response = ResponseMessage(
            id=str(uuid.uuid4()),
            timestamp=time.time(),
            request_id=request_id,
            success=success,
            data=data,
            error=error,
        )
        await websocket.send_text(response.model_dump_json())

    async def _send_error(
        self,
        websocket: WebSocket,
        request_id: str,
        code: str,
        message: str,
        details: Any = None,
    ):
        """Send error message"""
        error = ErrorMessage(
            id=str(uuid.uuid4()),
            timestamp=time.time(),
            request_id=request_id,
            code=code,
            message=message,
            details=details,
        )
        await websocket.send_text(error.model_dump_json())

    async def _send_event(self, websocket: WebSocket, event: str, data: Any = None):
        """Send event message"""
        event_msg = EventMessage(
            id=str(uuid.uuid4()), timestamp=time.time(), event=event, data=data
        )
        await websocket.send_text(event_msg.model_dump_json())
