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


from typing import Optional

import numpy as np
from sort_tracker import Sort

from ..data_models import BoundingBox, Detection, Track
from .base import BaseTracker


class SortTracker(BaseTracker):
    """Tracker implementation using the SORT algorithm."""

    def __init__(
        self, max_age: int = 30, min_hits: int = 3, iou_threshold: float = 0.3
    ):
        """
        Initialize SORT tracker.

        Args:
            max_age: Maximum frames to keep track alive without detections
            min_hits: Minimum consecutive detections before track is confirmed
            iou_threshold: Minimum IOU for matching detections to tracks
        """
        self.tracker = Sort(
            max_age=max_age, min_hits=min_hits, iou_threshold=iou_threshold
        )

    def update(self, detections: list[Detection]) -> list[Track]:
        if not detections:
            self.tracker.update(np.empty((0, 5)))
            return []

        # 1. Convert detections to the format required by SORT: [x1, y1, x2, y2, score]
        dets_for_sort = np.array(
            [[d.box.x1, d.box.y1, d.box.x2, d.box.y2, d.confidence] for d in detections]
        )

        # 2. Call the tracker's update method
        # Returns: [[x1, y1, x2, y2, confidence, track_id], ...]
        tracked_results = self.tracker.update(dets_for_sort)

        # 3. Convert tracker output back to our `Track` data model
        active_tracks = []
        for res in tracked_results:
            x1, y1, x2, y2, confidence, track_id = res

            matched_detection = self._find_detection_for_track(res, detections)

            if matched_detection:
                active_tracks.append(
                    Track(
                        track_id=int(track_id),
                        box=BoundingBox(int(x1), int(y1), int(x2), int(y2)),
                        class_name=matched_detection.class_name,
                        confidence=float(confidence),
                    )
                )
        return active_tracks

    def _find_detection_for_track(
        self, track_res: np.ndarray, detections: list[Detection]
    ) -> Optional[Detection]:
        """Associates a SORT track output with its original detection using IoU matching."""
        tx1, ty1, tx2, ty2, _, _ = track_res

        best_match = None
        best_iou = 0.3  # Minimum IoU threshold for matching

        for det in detections:
            iou = self._calculate_iou(
                (tx1, ty1, tx2, ty2), (det.box.x1, det.box.y1, det.box.x2, det.box.y2)
            )
            if iou > best_iou:
                best_iou = iou
                best_match = det

        return best_match

    def _calculate_iou(self, box1: tuple, box2: tuple) -> float:
        """Calculate Intersection over Union between two boxes."""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2

        # Calculate intersection area
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)

        if x2_i < x1_i or y2_i < y1_i:
            return 0.0

        intersection = (x2_i - x1_i) * (y2_i - y1_i)

        # Calculate union area
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection

        if union == 0:
            return 0.0

        return intersection / union
