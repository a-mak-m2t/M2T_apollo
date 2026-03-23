from __future__ import annotations

import asyncio
import logging
from typing import Any, AsyncIterator, Callable, Optional

import anyio


class _MockAdapter:
    def __init__(self) -> None:
        self._running = False
        self._message_callbacks: dict[str, list[Callable[[str, Any], None]]] = {}

    async def start(self) -> None:
        self._running = True

    async def stop(self) -> None:
        self._running = False

    async def send_frame(
        self,
        frame_id: int,
        data: list[int],
        extended: bool = False,
        channel: Optional[str] = None,
    ) -> None:
        await anyio.sleep(0)

    async def send_control(self, control: dict) -> bool:
        await anyio.sleep(0)
        return True

    async def subscribe_to_chassis(self, callback: Callable[[str, Any], None]) -> bool:
        self._message_callbacks.setdefault("chassis", []).append(callback)
        return True

    async def subscribe_to_localization(
        self, callback: Callable[[str, Any], None]
    ) -> bool:
        self._message_callbacks.setdefault("localization", []).append(callback)
        return True

    async def subscribe_to_control(self, callback: Callable[[str, Any], None]) -> bool:
        self._message_callbacks.setdefault("control", []).append(callback)
        return True

    async def frames(self) -> AsyncIterator[list[int]]:
        while self._running:
            await anyio.sleep(1)
            yield [0]


class _WhlCanAdapter:
    def __init__(self) -> None:
        from whl_can.communication import CyberAPI
        from whl_can.config.apollo_config import (
            import_chassis,
            import_control_cmd,
            import_localization,
        )
        from whl_can.proto_handlers import ControlCommandBuilder

        self._api: Optional[CyberAPI] = None
        self._control_cmd_pb2 = import_control_cmd()
        self._localization_pb2 = import_localization()
        self._chassis_pb2 = import_chassis()
        self._builder = ControlCommandBuilder() if self._control_cmd_pb2 else None
        self._running = False
        self._message_queues: dict[str, asyncio.Queue[Any]] = {}

    async def start(self) -> None:
        def _init() -> bool:
            try:
                from whl_can.communication import CyberAPI

                self._api = CyberAPI(node_name="websocket_bridge")
                return self._api.initialize()
            except Exception:
                return False

        ok = await anyio.to_thread.run_sync(_init)
        if not ok or not self._api:
            raise RuntimeError("Failed to initialize CyberAPI")
        self._running = True

    async def stop(self) -> None:
        if not self._running or not self._api:
            return

        def _shutdown() -> None:
            if self._api:
                self._api.shutdown()

        await anyio.to_thread.run_sync(_shutdown)
        self._running = False

    async def send_frame(
        self,
        frame_id: int,
        data: list[int],
        extended: bool = False,
        channel: Optional[str] = None,
    ) -> None:
        if not self._api or not self._builder:
            return

        def _publish() -> None:
            if self._builder and self._api:
                self._builder.reset()
                msg = self._builder.build()
                self._api.send_by_type(msg)

        await anyio.to_thread.run_sync(_publish)

    async def send_control(self, control: dict) -> bool:
        if not self._api or not self._builder:
            return False

        def _publish() -> bool:
            try:
                if not self._builder or not self._api:
                    return False

                self._builder.reset()
                self._builder.set_header(module_name="websocket_bridge", sequence_num=0)

                if "throttle" in control:
                    self._builder.set_throttle(float(control["throttle"]))
                if "speed" in control:
                    self._builder.set_speed(float(control["speed"]))
                if "steering" in control:
                    self._builder.set_steering_target(float(control["steering"]))
                if "gear" in control:
                    self._builder.set_gear_location(int(control["gear"]))
                if "brake" in control:
                    self._builder.set_brake(float(control["brake"]))
                if "parking_brake" in control:
                    self._builder.set_parking_brake(bool(control["parking_brake"]))
                if "driving_mode" in control:
                    self._builder.set_driving_mode(int(control["driving_mode"]))
                if "action" in control:
                    self._builder.set_action(int(control["action"]))
                if "turn_signal" in control:
                    self._builder.set_turn_signal(int(control["turn_signal"]))
                if "high_beam" in control:
                    self._builder.set_high_beam(bool(control["high_beam"]))
                if "low_beam" in control:
                    self._builder.set_low_beam(bool(control["low_beam"]))
                if "horn" in control:
                    self._builder.set_horn(bool(control["horn"]))
                if "emergency_light" in control:
                    self._builder.set_emergency_light(bool(control["emergency_light"]))

                msg = self._builder.build()
                return self._api.send_by_type(msg)
            except Exception:
                return False

        return await anyio.to_thread.run_sync(_publish)

    async def subscribe_to_chassis(self, callback: Callable[[str, Any], None]) -> bool:
        if not self._api or not self._chassis_pb2:
            return False

        def _subscribe() -> bool:
            try:
                if self._api and self._chassis_pb2:
                    return self._api.subscribe_to_chassis(callback)
                return False
            except Exception:
                return False

        return await anyio.to_thread.run_sync(_subscribe)

    async def subscribe_to_localization(
        self, callback: Callable[[str, Any], None]
    ) -> bool:
        if not self._api or not self._localization_pb2:
            return False

        def _subscribe() -> bool:
            try:
                if self._api and self._localization_pb2:
                    return self._api.subscribe_to_localization(callback)
                return False
            except Exception:
                return False

        return await anyio.to_thread.run_sync(_subscribe)

    async def subscribe_to_control(self, callback: Callable[[str, Any], None]) -> bool:
        """Subscribe to control commands (used for echoing commands we send)"""
        if not self._api or not self._control_cmd_pb2:
            return False

        def _subscribe() -> bool:
            try:
                if self._api and self._control_cmd_pb2:
                    return self._api.subscribe_to_type(
                        self._control_cmd_pb2.ControlCommand, callback
                    )
                return False
            except Exception:
                return False

        return await anyio.to_thread.run_sync(_subscribe)

    async def frames(self) -> AsyncIterator[list[int]]:
        while self._running:
            await anyio.sleep(1)
            yield []


logger = logging.getLogger(__name__)


class CanService:
    def __init__(self) -> None:
        self._running = False
        self._message_queues: dict[str, asyncio.Queue[Any]] = {}
        self._queue_stats: dict[str, dict[str, int]] = {}
        try:
            self._adapter = _WhlCanAdapter()
            logger.info("whl-can detected. Using real adapter.")
        except Exception as exc:
            logger.warning(
                "whl-can unavailable (%s). Falling back to Mock adapter. "
                "Install Apollo Cyber RT and control protos to enable real mode.",
                exc,
            )
            self._adapter = _MockAdapter()

    async def start(self) -> None:
        self._running = True
        await self._adapter.start()

    async def stop(self) -> None:
        self._running = False
        await self._adapter.stop()

    async def send_frame(
        self,
        frame_id: int,
        data: list[int],
        extended: bool = False,
        channel: Optional[str] = None,
    ) -> None:
        await self._adapter.send_frame(
            frame_id=frame_id, data=data, extended=extended, channel=channel
        )

    async def send_control(self, control: dict) -> bool:
        if hasattr(self._adapter, "send_control"):
            return await self._adapter.send_control(control)  # type: ignore[attr-defined]
        return True

    async def subscribe_to_chassis(self, callback: Callable[[str, Any], None]) -> bool:
        if hasattr(self._adapter, "subscribe_to_chassis"):
            return await self._adapter.subscribe_to_chassis(callback)  # type: ignore[attr-defined]
        return False

    async def subscribe_to_localization(
        self, callback: Callable[[str, Any], None]
    ) -> bool:
        if hasattr(self._adapter, "subscribe_to_localization"):
            return await self._adapter.subscribe_to_localization(callback)  # type: ignore[attr-defined]
        return False

    async def subscribe_to_control(self, callback: Callable[[str, Any], None]) -> bool:
        if hasattr(self._adapter, "subscribe_to_control"):
            return await self._adapter.subscribe_to_control(callback)  # type: ignore[attr-defined]
        return False

    def create_message_queue(
        self, message_type: str, maxsize: int = 500
    ) -> asyncio.Queue[Any]:
        """Create message queue for WebSocket streaming"""
        if message_type not in self._message_queues:
            self._message_queues[message_type] = asyncio.Queue(maxsize=maxsize)
        return self._message_queues[message_type]

    def get_message_queue(self, message_type: str) -> Optional[asyncio.Queue[Any]]:
        """Get message queue of specified type"""
        return self._message_queues.get(message_type)

    def get_queue_stats(self, message_type: str) -> dict[str, int]:
        """Get queue statistics for specified message type"""
        return self._queue_stats.get(message_type, {"dropped": 0, "processed": 0})

    def _update_queue_stats(self, message_type: str, dropped: bool = False) -> None:
        """Update queue statistics"""
        if message_type not in self._queue_stats:
            self._queue_stats[message_type] = {"dropped": 0, "processed": 0}

        if dropped:
            self._queue_stats[message_type]["dropped"] += 1
        else:
            self._queue_stats[message_type]["processed"] += 1

    async def frames(self) -> AsyncIterator[list[int]]:
        async for item in self._adapter.frames():
            yield item
