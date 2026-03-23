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
Input source manager for handling camera and video file inputs.
"""

from typing import List, Optional

import cv2
import numpy as np


class InputManager:
    """
    Manages video input sources (camera or video file).
    """

    def __init__(self):
        """Initialize input manager."""
        self.capture: Optional[cv2.VideoCapture] = None
        self.input_type: Optional[str] = None  # "camera" or "video"
        self.source_name: str = ""

    def get_available_cameras(self, max_test: int = 10) -> List[int]:
        """
        Get list of available camera device IDs.

        Args:
            max_test: Maximum number of camera indices to test

        Returns:
            List of available camera IDs
        """
        available_cameras = []

        for i in range(max_test):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()

        return available_cameras

    def select_camera(self, camera_id: int = 0) -> bool:
        """
        Select and open a camera device.

        Args:
            camera_id: Camera device ID

        Returns:
            True if successful, False otherwise
        """
        # Release existing capture if any
        self.release()

        self.capture = cv2.VideoCapture(camera_id)

        if not self.capture.isOpened():
            self.capture = None
            return False

        self.input_type = "camera"
        self.source_name = f"Camera {camera_id}"
        return True

    def select_video_file(self, file_path: str) -> bool:
        """
        Select and open a video file.

        Args:
            file_path: Path to video file

        Returns:
            True if successful, False otherwise
        """
        # Release existing capture if any
        self.release()

        self.capture = cv2.VideoCapture(file_path)

        if not self.capture.isOpened():
            self.capture = None
            return False

        self.input_type = "video"
        self.source_name = file_path
        return True

    def get_frame(self) -> Optional[np.ndarray]:
        """
        Read the next frame from the input source.

        Returns:
            Frame as numpy array, or None if failed
        """
        if self.capture is None or not self.capture.isOpened():
            return None

        ret, frame = self.capture.read()

        if not ret:
            # If it's a video file, loop back to the beginning
            if self.input_type == "video":
                self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.capture.read()
                if not ret:
                    return None

            else:
                return None

        return frame

    def get_fps(self) -> float:
        """
        Get the FPS of the input source.

        Returns:
            FPS value, or 30.0 as default
        """
        if self.capture is None:
            return 30.0

        fps = self.capture.get(cv2.CAP_PROP_FPS)
        return fps if fps > 0 else 30.0

    def get_frame_size(self) -> tuple:
        """
        Get the frame size of the input source.

        Returns:
            Tuple of (width, height)
        """
        if self.capture is None:
            return (640, 480)

        width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

        return (width, height) if width > 0 and height > 0 else (640, 480)

    def is_opened(self) -> bool:
        """
        Check if input source is opened.

        Returns:
            True if opened, False otherwise
        """
        return self.capture is not None and self.capture.isOpened()

    def get_source_info(self) -> dict:
        """
        Get information about the current input source.

        Returns:
            Dictionary with source information
        """
        if not self.is_opened():
            return {
                "type": None,
                "name": "",
                "fps": 0,
                "width": 0,
                "height": 0,
            }

        width, height = self.get_frame_size()

        return {
            "type": self.input_type,
            "name": self.source_name,
            "fps": self.get_fps(),
            "width": width,
            "height": height,
        }

    def release(self) -> None:
        """Release the input source."""
        if self.capture is not None:
            self.capture.release()
            self.capture = None
            self.input_type = None
            self.source_name = ""
