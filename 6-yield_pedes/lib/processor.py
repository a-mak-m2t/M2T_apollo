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
from typing import Union, Optional

from .detectors.base import BaseDetector
from .trackers.base import BaseTracker, BaseDetectorAndTracker
from .depth_estimators.base import BaseDepthEstimator
from .data_models import Track, Detection

# Type alias for a component that can perform tracking
TrackerComponent = Union[BaseTracker, BaseDetectorAndTracker]


class Processor:
    """
    The core processor of the perception system.
    It supports two operating modes:
    1. Separated: An independent detector + tracker.
    2. Integrated: A single component that handles both detection and tracking.
    Please use the `from_separated_components` or `from_integrated_component`
    class methods to create an instance.
    """

    def __init__(
        self,
        depth_estimator: BaseDepthEstimator,
        detector: Optional[BaseDetector] = None,
        tracker_component: Optional[TrackerComponent] = None,
    ):
        """
        Private constructor. Please do not call this directly.
        """
        is_separated_mode = (
            isinstance(tracker_component, BaseTracker) and detector is not None
        )
        is_integrated_mode = isinstance(tracker_component, BaseDetectorAndTracker)

        if not (is_separated_mode or is_integrated_mode):
            raise ValueError(
                "Invalid component combination. Please use factory class methods "
                "`from_separated_components()` or `from_integrated_component()`."
            )

        self.depth_estimator = depth_estimator
        self.detector = detector
        self.tracker_component = tracker_component

        self.frame_count = 0

        # Pre-bind the processing function to avoid repeated checks in the loop
        if is_separated_mode:
            self._process_tracking = self._run_separated_flow
        else:  # is_integrated_mode
            self._process_tracking = self._run_integrated_flow

    @classmethod
    def from_separated_components(
        cls,
        detector: BaseDetector,
        tracker: BaseTracker,
        depth_estimator: BaseDepthEstimator,
    ) -> "Processor":
        """Factory method: Creates a Processor instance using a separated detector and tracker."""
        return cls(depth_estimator, detector=detector, tracker_component=tracker)

    @classmethod
    def from_integrated_component(
        cls,
        detector_tracker: BaseDetectorAndTracker,
        depth_estimator: BaseDepthEstimator,
    ) -> "Processor":
        """Factory method: Creates a Processor instance using an integrated tracking component."""
        return cls(depth_estimator, tracker_component=detector_tracker)

    def _run_separated_flow(self, image: np.ndarray) -> list[Track]:
        """Executes the separated workflow: detection -> tracking."""
        detections = self.detector.detect(image)
        active_tracks = self.tracker_component.update(detections)
        return active_tracks

    def _run_integrated_flow(self, image: np.ndarray) -> list[Track]:
        """Executes the integrated workflow: direct tracking."""
        active_tracks = self.tracker_component.track(image)
        return active_tracks

    def process_frame(self, image: np.ndarray) -> list[Track]:
        """
        Processes a single video frame.
        It automatically calls the correct workflow that was bound during initialization.
        """
        # 1. Perform tracking
        active_tracks = self._process_tracking(image)

        # 2. Estimate depth for all active tracks
        if active_tracks:
            detections_from_tracks = [
                Detection(
                    box=track.box,
                    class_name=track.class_name,
                    confidence=track.confidence,
                )
                for track in active_tracks
            ]

            distances = self.depth_estimator.estimate(detections_from_tracks)

            # 3. Integrate depth information back into the tracks
            for track, distance in zip(active_tracks, distances):
                track.estimated_distance_m = distance

        self.frame_count += 1
        return active_tracks
