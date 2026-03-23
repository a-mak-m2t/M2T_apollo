"""
Apollo WebSocket Bridge Message Schema
Defines type-safe message structures for vehicle communication protocol
"""

from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel

# === Protocol Version and Constants ===
PROTOCOL_VERSION = "2.0.0"


# === Base Message Structure ===
class BaseMessage(BaseModel):
    id: str
    timestamp: float
    version: str = PROTOCOL_VERSION


# === Client Request Messages ===
class ClientRequest(BaseMessage):
    type: Literal["request"] = "request"
    action: Literal[
        "connect",
        "subscribe",
        "unsubscribe",
        "send_control",
        "get_status",
        "ping",
        "configure",
    ]
    data: Optional[Dict[str, Any]] = None


# === Server Response Messages ===
class ServerResponse(BaseMessage):
    type: Literal["response", "data", "error", "event"]
    request_id: Optional[str] = None


class ResponseMessage(ServerResponse):
    type: Literal["response"] = "response"
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None


class DataMessage(ServerResponse):
    type: Literal["data"] = "data"
    channel: Literal["chassis", "localization", "control", "perception", "planning"]
    data: "VehicleData"


class ErrorMessage(ServerResponse):
    type: Literal["error"] = "error"
    code: str
    message: str
    details: Optional[Any] = None


class EventMessage(ServerResponse):
    type: Literal["event"] = "event"
    event: Literal[
        "connection_established",
        "subscription_started",
        "subscription_stopped",
        "data_channel_error",
        "system_status_change",
        "heartbeat",
    ]
    data: Optional[Any] = None


# === Geometric and Physical Data Types ===
class Point3D(BaseModel):
    x: float
    y: float
    z: float


class Vector3D(BaseModel):
    x: float
    y: float
    z: float


class Dimensions3D(BaseModel):
    length: float
    width: float
    height: float


# === Vehicle Data Types ===
class ChassisData(BaseModel):
    speed_mps: float
    steering_percentage: float
    gear_location: int
    throttle_percentage: float
    brake_percentage: float
    engine_rpm: Optional[float] = None
    fuel_level: Optional[float] = None


class LocalizationData(BaseModel):
    position_x: float
    position_y: float
    position_z: float
    heading: float
    linear_velocity_x: float
    linear_velocity_y: float
    angular_velocity_z: float
    accuracy: Optional[float] = None


class ControlData(BaseModel):
    throttle: float
    speed: float
    steering_target: float
    brake: float
    gear_location: int
    parking_brake: bool
    driving_mode: int
    action: int
    # Signal lights
    turn_signal: int
    high_beam: bool
    low_beam: bool
    horn: bool
    emergency_light: bool


class Obstacle(BaseModel):
    id: str
    type: Literal["vehicle", "pedestrian", "cyclist", "static"]
    position: Point3D
    velocity: Vector3D
    dimensions: Dimensions3D
    confidence: float


class TrafficLight(BaseModel):
    id: str
    color: Literal["red", "yellow", "green"]
    position: Point3D
    remaining_time: Optional[float] = None


class RoadBoundary(BaseModel):
    points: List[Point3D]
    type: Literal["solid", "dashed", "double"]


class PerceptionData(BaseModel):
    obstacles: Optional[List[Obstacle]] = None
    traffic_lights: Optional[List[TrafficLight]] = None
    road_boundaries: Optional[List[RoadBoundary]] = None


class TrajectoryPoint(BaseModel):
    position: Point3D
    velocity: float
    acceleration: float
    timestamp: float


class PlanningData(BaseModel):
    trajectory: Optional[List[TrajectoryPoint]] = None
    target_speed: float
    target_lane: int


class VehicleData(BaseModel):
    chassis: Optional[ChassisData] = None
    localization: Optional[LocalizationData] = None
    control: Optional[ControlData] = None
    perception: Optional[PerceptionData] = None
    planning: Optional[PlanningData] = None


# === Subscription Configuration ===
class FilterCondition(BaseModel):
    field: str
    operator: Literal[">", "<", "=", "!=", ">=", "<="]
    value: Union[float, str, bool]


class DataFilter(BaseModel):
    channel: Literal["chassis", "localization", "control", "perception", "planning"]
    conditions: List[FilterCondition]


class SubscriptionConfig(BaseModel):
    subscription_id: str
    channels: List[
        Literal["chassis", "localization", "control", "perception", "planning"]
    ]
    frequency: Optional[int] = None
    buffer_size: Optional[int] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    filters: Optional[List[DataFilter]] = None


# === Status Information ===
class SubscriptionInfo(BaseModel):
    id: str
    channels: List[str]
    created_at: float
    last_activity: float
    message_count: int


class ChannelStatus(BaseModel):
    channel: str
    status: Literal["active", "inactive", "error"]
    message_rate: float
    last_message_time: float
    error_count: int


class SystemStatus(BaseModel):
    server_time: float
    connections: int
    subscriptions: List[SubscriptionInfo]
    system_health: Literal["healthy", "warning", "error"]
    data_channels: List[ChannelStatus]
