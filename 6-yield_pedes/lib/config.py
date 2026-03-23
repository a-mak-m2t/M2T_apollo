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


# Camera intrinsic parameters
CAMERA_PARAMS = {
    "focal_length_px": 800.0,
}

# Known object dimensions for depth estimation: class_name -> (width_m, height_m)
KNOWN_OBJECT_DIMS = {
    "car": (1.8, 1.5),
    "person": (0.6, 1.8),
    "truck": (2.5, 3.5),
}

# Model paths
YOLO_MODEL_PATH = "path/to/your/yolov8n.pt"
