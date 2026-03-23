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
from ..data_models import BoundingBox, Detection
from .base import BaseDetector


class YoloDetector(BaseDetector):
    """Detector implementation using a YOLO model."""

    def __init__(self, model_path: str):
        self.model = YOLO(model_path)

    def detect(self, image: np.ndarray) -> list[Detection]:
        """
        Performs detection using the YOLO model.
        For demonstration, this method simulates a model call and uses a mock result.
        """
        results = self.model(image)
        return self._parse_results(results)

    def _parse_results(self, results: list) -> list[Detection]:
        """Parses raw results from the ultralytics YOLO model into a list of Detections."""
        detections = []
        if not results:
            return detections

        # A result object corresponds to a single input image
        for result in results:
            class_names_map = result.names
            boxes_xyxy = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            class_ids = result.boxes.cls.cpu().numpy().astype(int)

            for i in range(len(boxes_xyxy)):
                x1, y1, x2, y2 = boxes_xyxy[i]
                box = BoundingBox(x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2))

                confidence = float(confidences[i])
                class_id = int(class_ids[i])
                class_name = class_names_map.get(class_id, "unknown")

                detections.append(
                    Detection(
                        box=box,
                        class_name=class_name,
                        confidence=confidence,
                        class_id=class_id,
                    )
                )
        return detections
