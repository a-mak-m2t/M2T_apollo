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
# Author: daohu527

import numpy as np
from ultralytics import YOLO
from ..data_models import BoundingBox, Track
from .base import BaseDetectorAndTracker


class YoloTracker(BaseDetectorAndTracker):
    """
    An integrated detector and tracker that uses the `track()` method
    from an ultralytics YOLO model.
    """

    def __init__(self, model_path: str):
        """Initializes the YOLO model."""
        self.model = YOLO(model_path)
        print(f"YOLOv8 model with tracking enabled loaded from: {model_path}")

    def track(self, image: np.ndarray) -> list[Track]:
        """
        Runs YOLOv8 tracking on the frame and parses the output into Track objects.
        """
        # Setting persist=True tells YOLO to remember tracks between frames.
        results = self.model.track(image, persist=True)
        return self._parse_tracking_results(results)

    def _parse_tracking_results(self, results: list) -> list[Track]:
        """
        Parses the output of `model.track()` into our standardized `Track` data model.
        """
        tracks = []
        if not results or results[0].boxes is None:
            return tracks

        result = results[0]

        # Check if tracking was successful and track_ids are available
        if result.boxes.id is None:
            return tracks

        class_names_map = result.names
        boxes_xyxy = result.boxes.xyxy.cpu().numpy()
        confidences = result.boxes.conf.cpu().numpy()
        class_ids = result.boxes.cls.cpu().numpy().astype(int)
        track_ids = result.boxes.id.cpu().numpy().astype(int)

        for i in range(len(track_ids)):
            x1, y1, x2, y2 = boxes_xyxy[i]
            box = BoundingBox(x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2))

            track_id = track_ids[i]
            confidence = float(confidences[i])
            class_id = int(class_ids[i])
            class_name = class_names_map.get(class_id, "unknown")

            tracks.append(
                Track(
                    track_id=track_id,
                    box=box,
                    class_name=class_name,
                    confidence=confidence,
                )
            )
        return tracks
