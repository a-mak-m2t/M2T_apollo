# Copyright 2025 The WheelOS Team. All Rights Reserved.

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Created Date: 2025-10-12
# Update Date: 2025-10-15
# Author: daohu527, SakuraPuare

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class BoundingBox:
    """
    Defines an immutable bounding box with integer coordinates (x1, y1, x2, y2).
    """

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1


@dataclass
class Detection:
    """
    Encapsulates a single detection result, including the bounding box,
    class information, and confidence score. This is the primary output of a detector.
    """

    box: BoundingBox
    class_name: str
    confidence: float
    class_id: Optional[int] = None


@dataclass
class Track:
    """
    Represents the state of a tracked object over time.
    It is managed by the tracker and updated each frame.
    """

    track_id: int
    box: BoundingBox
    class_name: str
    confidence: float
    # --- Additional state information ---
    estimated_distance_m: Optional[float] = None
    age: int = 1  # Number of frames since first detection
    hits: int = 1  # Number of consecutive frames the track was updated
    last_seen_frame: int = 0


# ============================================================================
# New data models for pedestrian yielding system
# ============================================================================


class RiskLevel(Enum):
    """
    Risk level classification based on pedestrian distance.
    """

    SAFE = 0  # > 10m
    WARNING = 1  # 5-10m
    DANGER = 2  # 2-5m
    EMERGENCY = 3  # < 2m

    @property
    def color(self) -> tuple:
        """Returns BGR color for visualization."""
        color_map = {
            RiskLevel.SAFE: (0, 255, 0),  # Green
            RiskLevel.WARNING: (0, 255, 255),  # Yellow
            RiskLevel.DANGER: (0, 165, 255),  # Orange
            RiskLevel.EMERGENCY: (0, 0, 255),  # Red
        }
        return color_map[self]

    @property
    def display_name(self) -> str:
        """Returns display-friendly name."""
        return self.name


class ActionType(Enum):
    """
    Type of control action to be taken.
    """

    NORMAL = "normal"
    SLOW_DOWN = "slow_down"
    HARD_BRAKE = "hard_brake"
    EMERGENCY_BRAKE = "emergency_brake"


@dataclass
class SafetyThresholds:
    """
    Safety distance thresholds for risk evaluation.
    """

    warning_distance: float = 10.0  # meters
    danger_distance: float = 5.0  # meters
    emergency_distance: float = 2.0  # meters
    vehicle_width: float = 1.8  # meters
    reaction_time: float = 0.2  # seconds


@dataclass
class SystemStatus:
    """
    Current system running status and statistics.
    """

    is_running: bool = False
    current_fps: float = 0.0
    processing_latency_ms: float = 0.0
    pedestrian_count: int = 0
    highest_risk_level: RiskLevel = RiskLevel.SAFE
    last_command: Optional["ControlCommand"] = None
    frame_count: int = 0


@dataclass
class ControlDecision:
    """
    Decision made by the decision engine.
    """

    action_type: ActionType
    intensity: float  # 0.0 to 1.0
    reason: str
    affected_tracks: List[int]
    timestamp: float

    def __post_init__(self):
        """Validate intensity range."""
        if not 0.0 <= self.intensity <= 1.0:
            raise ValueError(
                f"Intensity must be between 0.0 and 1.0, got {self.intensity}"
            )


@dataclass
class ControlCommand:
    """
    Standardized control command for vehicle control system.
    """

    command_type: str  # "brake", "speed", "warning"
    parameters: Dict[str, Any]
    timestamp: float
    track_ids: List[int]
    reason: str = ""

    @classmethod
    def from_decision(cls, decision: ControlDecision) -> "ControlCommand":
        """Create a control command from a control decision."""
        command_type_map = {
            ActionType.NORMAL: "speed",
            ActionType.SLOW_DOWN: "speed",
            ActionType.HARD_BRAKE: "brake",
            ActionType.EMERGENCY_BRAKE: "brake",
        }

        command_type = command_type_map[decision.action_type]

        parameters = {
            "intensity": decision.intensity,
            "action_type": decision.action_type.value,
        }

        return cls(
            command_type=command_type,
            parameters=parameters,
            timestamp=decision.timestamp,
            track_ids=decision.affected_tracks,
            reason=decision.reason,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for export/logging."""
        return {
            "command_type": self.command_type,
            "parameters": self.parameters,
            "timestamp": self.timestamp,
            "track_ids": self.track_ids,
            "reason": self.reason,
        }
