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

from abc import ABC, abstractmethod
import numpy as np
from ..data_models import Detection


class BaseDetector(ABC):
    """Abstract base class for all detector implementations."""

    @abstractmethod
    def detect(self, image: np.ndarray) -> list[Detection]:
        """Detects objects in an image and returns a list of Detection objects."""
        pass
