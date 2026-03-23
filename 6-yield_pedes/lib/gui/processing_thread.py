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
Processing thread for running perception pipeline in background.
"""

import time
from typing import List

import numpy as np
from PySide6.QtCore import QThread, Signal

from ..business.control_command_generator import ControlCommandGenerator
from ..business.decision_engine import DecisionEngine
from ..business.safety_assessment import SafetyAssessment
from ..data_models import ControlCommand, SystemStatus
from ..processor import Processor
from .input_manager import InputManager


class ProcessingThread(QThread):
    """
    QThread for running video processing pipeline.
    """

    # Signals
    frame_processed = Signal(np.ndarray, list, SystemStatus)  # frame, tracks, status
    control_command = Signal(ControlCommand)  # control command
    error_occurred = Signal(str)  # error message
    processing_finished = Signal()  # processing finished

    def __init__(
        self,
        input_manager: InputManager,
        processor: Processor,
        safety_assessment: SafetyAssessment,
        decision_engine: DecisionEngine,
        command_generator: ControlCommandGenerator,
    ):
        """
        Initialize processing thread.

        Args:
            input_manager: InputManager instance
            processor: Processor instance
            safety_assessment: SafetyAssessment instance
            decision_engine: DecisionEngine instance
            command_generator: ControlCommandGenerator instance
        """
        super().__init__()
        self.input_manager = input_manager
        self.processor = processor
        self.safety_assessment = safety_assessment
        self.decision_engine = decision_engine
        self.command_generator = command_generator

        self.running = False
        self.paused = False

        # Performance tracking
        self.frame_times: List[float] = []
        self.max_frame_times = 30  # Track last 30 frames

    def run(self):
        """Main thread execution loop."""
        self.running = True

        try:
            while self.running:
                if self.paused:
                    time.sleep(0.1)
                    continue

                # Start timing
                start_time = time.time()

                # Get frame
                frame = self.input_manager.get_frame()
                if frame is None:
                    self.error_occurred.emit("Failed to read frame from input source")
                    break

                # Process frame through perception pipeline
                try:
                    tracks = self.processor.process_frame(frame)
                except Exception as e:
                    self.error_occurred.emit(f"Perception processing error: {str(e)}")
                    continue

                # Safety assessment and decision making
                try:
                    # Make control decision
                    decision = self.decision_engine.process_tracks(tracks)

                    # Generate control command
                    command = self.command_generator.generate_from_decision(decision)

                    # Emit control command
                    self.control_command.emit(command)

                except Exception as e:
                    self.error_occurred.emit(f"Decision engine error: {str(e)}")
                    continue

                # Calculate processing time
                end_time = time.time()
                processing_time = end_time - start_time

                # Update frame time history
                self.frame_times.append(processing_time)
                if len(self.frame_times) > self.max_frame_times:
                    self.frame_times.pop(0)

                # Calculate FPS and latency
                avg_frame_time = sum(self.frame_times) / len(self.frame_times)
                current_fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
                latency_ms = processing_time * 1000

                # Get highest risk level
                highest_risk = self.safety_assessment.get_highest_risk_level(tracks)

                # Create system status
                status = SystemStatus(
                    is_running=self.running,
                    current_fps=current_fps,
                    processing_latency_ms=latency_ms,
                    pedestrian_count=len(tracks),
                    highest_risk_level=highest_risk,
                    last_command=command,
                    frame_count=self.processor.frame_count,
                )

                # Emit processed frame
                self.frame_processed.emit(frame, tracks, status)

                # Small sleep to prevent overwhelming the GUI
                time.sleep(0.001)

        except Exception as e:
            self.error_occurred.emit(f"Processing thread error: {str(e)}")

        finally:
            self.running = False
            self.processing_finished.emit()

    def stop(self):
        """Stop the processing thread."""
        self.running = False

    def pause(self):
        """Pause processing."""
        self.paused = True

    def resume(self):
        """Resume processing."""
        self.paused = False

    def is_running(self) -> bool:
        """Check if thread is running."""
        return self.running

    def is_paused(self) -> bool:
        """Check if thread is paused."""
        return self.paused
