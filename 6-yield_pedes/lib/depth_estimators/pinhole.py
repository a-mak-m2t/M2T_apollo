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

from ..data_models import Detection
from .base import BaseDepthEstimator


class PinholeDepthEstimator(BaseDepthEstimator):
    """Monocular depth estimator based on pinhole imaging model."""

    def __init__(
        self, focal_length_px: float, known_object_dims: dict[str, tuple[float, float]]
    ):
        self.focal_length_px = focal_length_px
        self.known_object_dims = known_object_dims

    def estimate(self, detections: list[Detection]) -> list[float]:
        distances = []
        for det in detections:
            distance = -1.0
            if det.class_name in self.known_object_dims:
                _, known_height_m = self.known_object_dims[det.class_name]
                if det.box.height > 0:
                    # Distance = (Known_Height * Focal_Length) / Pixel_Height
                    distance = (known_height_m * self.focal_length_px) / det.box.height
            distances.append(distance)
        return distances
