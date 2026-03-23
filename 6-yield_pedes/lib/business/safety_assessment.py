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
Safety assessment module for evaluating pedestrian risks.
"""

from typing import List, Optional

from ..data_models import RiskLevel, SafetyThresholds, Track


class SafetyAssessment:
    """
    Evaluates pedestrian threat level based on distance and position.
    """

    def __init__(
        self,
        thresholds: SafetyThresholds,
        image_width: int = 640,
        focal_length: float = 800.0,
    ):
        """
        Initialize safety assessment module.

        Args:
            thresholds: Safety distance thresholds
            image_width: Width of the input image in pixels
            focal_length: Camera focal length in pixels
        """
        self.thresholds = thresholds
        self.image_width = image_width
        self.focal_length = focal_length

    def evaluate_pedestrian_risk(self, track: Track) -> RiskLevel:
        """
        Evaluate the risk level of a single pedestrian track.

        Args:
            track: Track object with distance information

        Returns:
            RiskLevel enum value
        """
        distance = track.estimated_distance_m

        if distance is None or distance < 0:
            # If distance is unknown, assume safe
            return RiskLevel.SAFE

        # Risk level based on distance thresholds
        if distance < self.thresholds.emergency_distance:
            return RiskLevel.EMERGENCY
        elif distance < self.thresholds.danger_distance:
            return RiskLevel.DANGER
        elif distance < self.thresholds.warning_distance:
            return RiskLevel.WARNING
        else:
            return RiskLevel.SAFE

    def is_in_vehicle_path(self, track: Track, tolerance_factor: float = 1.2) -> bool:
        """
        Determine if a pedestrian is in the vehicle's forward path.

        Args:
            track: Track object with bounding box
            tolerance_factor: Multiplier for vehicle width to allow margin

        Returns:
            True if pedestrian is in the path, False otherwise
        """
        # Get bounding box center x coordinate
        bbox_center_x = (track.box.x1 + track.box.x2) / 2
        image_center_x = self.image_width / 2

        # Calculate offset from image center
        offset = abs(bbox_center_x - image_center_x)

        # Calculate vehicle width in pixels at this distance
        distance = track.estimated_distance_m
        if distance is None or distance <= 0:
            # If distance unknown, use conservative estimate
            return True

        # Project vehicle width to image plane
        # pixel_width = (real_width / distance) * focal_length
        pixel_width = (
            self.thresholds.vehicle_width * tolerance_factor / distance
        ) * self.focal_length

        # Check if pedestrian is within vehicle path
        return offset < pixel_width / 2

    def calculate_collision_time(
        self, track: Track, vehicle_speed: float
    ) -> Optional[float]:
        """
        Calculate Time-To-Collision (TTC) for a pedestrian.

        Args:
            track: Track object with distance
            vehicle_speed: Current vehicle speed in m/s

        Returns:
            TTC in seconds, or None if no collision risk
        """
        if not self.is_in_vehicle_path(track):
            return None

        distance = track.estimated_distance_m
        if distance is None or distance <= 0:
            return 0.0

        if vehicle_speed <= 0:
            return float("inf")

        # TTC = distance / speed - reaction_time
        ttc = distance / vehicle_speed - self.thresholds.reaction_time

        return max(0.0, ttc)

    def evaluate_all_tracks(
        self, tracks: List[Track], vehicle_speed: float = 0.0
    ) -> List[tuple[Track, RiskLevel, Optional[float]]]:
        """
        Evaluate risk for all tracks and return sorted by priority.

        Args:
            tracks: List of Track objects
            vehicle_speed: Current vehicle speed in m/s

        Returns:
            List of tuples (track, risk_level, ttc) sorted by risk priority
        """
        results = []

        for track in tracks:
            risk_level = self.evaluate_pedestrian_risk(track)
            ttc = self.calculate_collision_time(track, vehicle_speed)

            # Increase risk if pedestrian is in vehicle path
            if self.is_in_vehicle_path(track) and risk_level != RiskLevel.SAFE:
                results.append((track, risk_level, ttc))
            else:
                results.append((track, risk_level, ttc))

        # Sort by risk level (higher first), then by distance (closer first)
        results.sort(
            key=lambda x: (
                -x[1].value,  # Higher risk first
                x[0].estimated_distance_m
                if x[0].estimated_distance_m
                else float("inf"),  # Closer first
            )
        )

        return results

    def get_highest_risk_level(self, tracks: List[Track]) -> RiskLevel:
        """
        Get the highest risk level among all tracks.

        Args:
            tracks: List of Track objects

        Returns:
            Highest RiskLevel found
        """
        if not tracks:
            return RiskLevel.SAFE

        highest_risk = RiskLevel.SAFE
        for track in tracks:
            risk = self.evaluate_pedestrian_risk(track)
            if risk.value > highest_risk.value:
                highest_risk = risk

        return highest_risk
