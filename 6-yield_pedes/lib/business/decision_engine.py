# Copyright 2025 The WheelOS Team. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Created Date: 2025-10-15
# Author: SakuraPuare

"""
Decision engine for determining control actions based on safety assessment.
"""

import time
from typing import List, Optional

from ..data_models import ActionType, ControlDecision, RiskLevel, Track
from .safety_assessment import SafetyAssessment


class DecisionEngine:
    """
    Makes control decisions based on safety assessment results.
    """

    def __init__(self, safety_assessment: SafetyAssessment):
        """
        Initialize decision engine.

        Args:
            safety_assessment: SafetyAssessment instance
        """
        self.safety_assessment = safety_assessment
        self.last_decision: Optional[ControlDecision] = None

    def process_tracks(
        self, tracks: List[Track], vehicle_speed: float = 0.0
    ) -> ControlDecision:
        """
        Process all tracks and make a control decision.

        Args:
            tracks: List of Track objects
            vehicle_speed: Current vehicle speed in m/s

        Returns:
            ControlDecision object
        """
        if not tracks:
            # No pedestrians detected
            return self._make_decision(
                ActionType.NORMAL, 0.0, "No pedestrians detected", []
            )

        # Evaluate all tracks
        evaluated_tracks = self.safety_assessment.evaluate_all_tracks(
            tracks, vehicle_speed
        )

        # Get highest risk level
        highest_risk = RiskLevel.SAFE
        critical_tracks = []

        for track, risk_level, ttc in evaluated_tracks:
            # Only consider tracks in vehicle path
            if self.safety_assessment.is_in_vehicle_path(track):
                if risk_level.value > highest_risk.value:
                    highest_risk = risk_level
                    critical_tracks = [track]
                elif risk_level.value == highest_risk.value:
                    critical_tracks.append(track)

        # Make decision based on highest risk
        if highest_risk == RiskLevel.EMERGENCY:
            return self._make_decision(
                ActionType.EMERGENCY_BRAKE,
                1.0,
                f"Pedestrian in emergency zone (<{self.safety_assessment.thresholds.emergency_distance}m)",
                [t.track_id for t in critical_tracks],
            )
        elif highest_risk == RiskLevel.DANGER:
            return self._make_decision(
                ActionType.HARD_BRAKE,
                0.7,
                f"Pedestrian in danger zone (<{self.safety_assessment.thresholds.danger_distance}m)",
                [t.track_id for t in critical_tracks],
            )
        elif highest_risk == RiskLevel.WARNING:
            return self._make_decision(
                ActionType.SLOW_DOWN,
                0.3,
                f"Pedestrian in warning zone (<{self.safety_assessment.thresholds.warning_distance}m)",
                [t.track_id for t in critical_tracks],
            )
        else:
            return self._make_decision(
                ActionType.NORMAL, 0.0, "No immediate threat", []
            )

    def should_brake(self, tracks: List[Track]) -> bool:
        """
        Quick check if braking is required.

        Args:
            tracks: List of Track objects

        Returns:
            True if braking is required
        """
        decision = self.process_tracks(tracks)
        return decision.action_type in [
            ActionType.HARD_BRAKE,
            ActionType.EMERGENCY_BRAKE,
        ]

    def get_recommended_speed(self, tracks: List[Track], current_speed: float) -> float:
        """
        Get recommended speed based on current situation.

        Args:
            tracks: List of Track objects
            current_speed: Current vehicle speed in m/s

        Returns:
            Recommended speed in m/s
        """
        decision = self.process_tracks(tracks, current_speed)

        if decision.action_type == ActionType.EMERGENCY_BRAKE:
            return 0.0  # Full stop
        elif decision.action_type == ActionType.HARD_BRAKE:
            return current_speed * 0.3  # Reduce to 30% of current speed
        elif decision.action_type == ActionType.SLOW_DOWN:
            return current_speed * 0.7  # Reduce to 70% of current speed
        else:
            return current_speed  # Maintain speed

    def _make_decision(
        self,
        action_type: ActionType,
        intensity: float,
        reason: str,
        affected_tracks: List[int],
    ) -> ControlDecision:
        """
        Create a control decision.

        Args:
            action_type: Type of action
            intensity: Action intensity (0.0 to 1.0)
            reason: Reason for the decision
            affected_tracks: List of track IDs that triggered this decision

        Returns:
            ControlDecision object
        """
        decision = ControlDecision(
            action_type=action_type,
            intensity=intensity,
            reason=reason,
            affected_tracks=affected_tracks,
            timestamp=time.time(),
        )

        self.last_decision = decision
        return decision

    def get_last_decision(self) -> Optional[ControlDecision]:
        """
        Get the last decision made.

        Returns:
            Last ControlDecision or None
        """
        return self.last_decision
