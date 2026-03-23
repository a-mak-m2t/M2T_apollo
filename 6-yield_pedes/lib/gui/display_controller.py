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
Display controller for rendering video and visualization.
"""

from typing import List, Optional

import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap

from ..business.safety_assessment import SafetyAssessment
from ..data_models import RiskLevel, SystemStatus, Track


class DisplayController:
    """
    Controls video display and visualization rendering.
    """

    def __init__(self, safety_assessment: Optional[SafetyAssessment] = None):
        """
        Initialize display controller.

        Args:
            safety_assessment: SafetyAssessment instance for risk evaluation
        """
        self.safety_assessment = safety_assessment

    def draw_detection_info(self, frame: np.ndarray, track: Track) -> np.ndarray:
        """
        Draw detection box and information for a single track.

        Args:
            frame: Input frame
            track: Track object

        Returns:
            Frame with drawn information
        """
        # Get risk level
        risk_level = RiskLevel.SAFE
        if self.safety_assessment:
            risk_level = self.safety_assessment.evaluate_pedestrian_risk(track)

        # Get color based on risk level
        color = risk_level.color

        # Draw bounding box
        cv2.rectangle(
            frame,
            (track.box.x1, track.box.y1),
            (track.box.x2, track.box.y2),
            color,
            2,
        )

        # Prepare label text
        distance_str = (
            f"{track.estimated_distance_m:.1f}m"
            if track.estimated_distance_m
            else "N/A"
        )
        label = f"ID:{track.track_id} {track.class_name} {distance_str}"

        # Add risk level
        label += f" [{risk_level.display_name}]"

        # Calculate text size for background
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        (text_width, text_height), baseline = cv2.getTextSize(
            label, font, font_scale, thickness
        )

        # Draw background rectangle for text
        cv2.rectangle(
            frame,
            (track.box.x1, track.box.y1 - text_height - 10),
            (track.box.x1 + text_width, track.box.y1),
            color,
            -1,
        )

        # Draw text
        cv2.putText(
            frame,
            label,
            (track.box.x1, track.box.y1 - 5),
            font,
            font_scale,
            (255, 255, 255),
            thickness,
        )

        return frame

    def draw_all_tracks(self, frame: np.ndarray, tracks: List[Track]) -> np.ndarray:
        """
        Draw all tracks on the frame.

        Args:
            frame: Input frame
            tracks: List of Track objects

        Returns:
            Frame with all tracks drawn
        """
        annotated_frame = frame.copy()

        for track in tracks:
            annotated_frame = self.draw_detection_info(annotated_frame, track)

        return annotated_frame

    def draw_status_overlay(
        self, frame: np.ndarray, status: SystemStatus
    ) -> np.ndarray:
        """
        Draw system status overlay on the frame.

        Args:
            frame: Input frame
            status: SystemStatus object

        Returns:
            Frame with status overlay
        """
        height, width = frame.shape[:2]

        # Draw semi-transparent background for status
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (300, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        # Draw status text
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        color = (255, 255, 255)
        thickness = 1

        y_offset = 30
        cv2.putText(
            frame,
            f"FPS: {status.current_fps:.1f}",
            (20, y_offset),
            font,
            font_scale,
            color,
            thickness,
        )

        y_offset += 25
        cv2.putText(
            frame,
            f"Latency: {status.processing_latency_ms:.1f}ms",
            (20, y_offset),
            font,
            font_scale,
            color,
            thickness,
        )

        y_offset += 25
        cv2.putText(
            frame,
            f"Pedestrians: {status.pedestrian_count}",
            (20, y_offset),
            font,
            font_scale,
            color,
            thickness,
        )

        y_offset += 25
        risk_color = status.highest_risk_level.color
        cv2.putText(
            frame,
            f"Risk: {status.highest_risk_level.display_name}",
            (20, y_offset),
            font,
            font_scale,
            risk_color,
            thickness + 1,
        )

        return frame

    def draw_emergency_alert(self, frame: np.ndarray, message: str) -> np.ndarray:
        """
        Draw emergency alert banner on the frame.

        Args:
            frame: Input frame
            message: Alert message

        Returns:
            Frame with emergency alert
        """
        height, width = frame.shape[:2]

        # Draw red alert banner
        cv2.rectangle(frame, (0, height - 80), (width, height), (0, 0, 255), -1)

        # Draw alert text
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1.0
        color = (255, 255, 255)
        thickness = 2

        text_size = cv2.getTextSize(message, font, font_scale, thickness)[0]
        text_x = (width - text_size[0]) // 2
        text_y = height - 30

        cv2.putText(
            frame, message, (text_x, text_y), font, font_scale, color, thickness
        )

        return frame

    def convert_cv_to_qt(self, cv_image: np.ndarray) -> QPixmap:
        """
        Convert OpenCV image to Qt QPixmap.

        Args:
            cv_image: OpenCV image (BGR format)

        Returns:
            QPixmap object
        """
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)

        height, width, channel = rgb_image.shape
        bytes_per_line = 3 * width

        # Create QImage
        q_image = QImage(
            rgb_image.data,
            width,
            height,
            bytes_per_line,
            QImage.Format_RGB888,
        )

        # Convert to QPixmap
        return QPixmap.fromImage(q_image)

    def render_frame(
        self,
        frame: np.ndarray,
        tracks: List[Track],
        status: SystemStatus,
        show_status: bool = True,
    ) -> QPixmap:
        """
        Render a complete frame with all visualizations.

        Args:
            frame: Input frame
            tracks: List of Track objects
            status: SystemStatus object
            show_status: Whether to show status overlay

        Returns:
            Rendered frame as QPixmap
        """
        rendered_frame = frame.copy()

        # Draw all tracks
        rendered_frame = self.draw_all_tracks(rendered_frame, tracks)

        # Draw status overlay
        if show_status:
            rendered_frame = self.draw_status_overlay(rendered_frame, status)

        # Draw emergency alert if needed
        if status.highest_risk_level == RiskLevel.EMERGENCY:
            rendered_frame = self.draw_emergency_alert(
                rendered_frame, "!!! EMERGENCY BRAKING !!!"
            )

        # Convert to QPixmap
        return self.convert_cv_to_qt(rendered_frame)
