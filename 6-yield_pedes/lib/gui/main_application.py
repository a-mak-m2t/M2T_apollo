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
Main application window for pedestrian yielding system.
"""

import sys
from typing import Optional

import numpy as np
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from ..business.control_command_generator import ControlCommandGenerator
from ..business.decision_engine import DecisionEngine
from ..business.safety_assessment import SafetyAssessment
from ..config import CAMERA_PARAMS, KNOWN_OBJECT_DIMS
from ..data_models import ControlCommand, SafetyThresholds, SystemStatus
from ..depth_estimators.pinhole import PinholeDepthEstimator
from ..detectors.yolo import YoloDetector
from ..processor import Processor
from ..trackers.sort import SortTracker
from .control_panel import ControlPanel
from .display_controller import DisplayController
from .input_manager import InputManager
from .processing_thread import ProcessingThread


class MainApplication(QMainWindow):
    """
    Main application window for pedestrian yielding system.
    """

    def __init__(self):
        """Initialize main application."""
        super().__init__()

        # Initialize components
        self.input_manager: Optional[InputManager] = None
        self.processor: Optional[Processor] = None
        self.safety_assessment: Optional[SafetyAssessment] = None
        self.decision_engine: Optional[DecisionEngine] = None
        self.command_generator: Optional[ControlCommandGenerator] = None
        self.display_controller: Optional[DisplayController] = None
        self.processing_thread: Optional[ProcessingThread] = None

        # Current configuration
        self.current_model = "yolov8n.pt"
        self.current_thresholds = SafetyThresholds()

        self.setup_ui()
        self.setup_connections()

    def setup_ui(self):
        """Setup UI components."""
        self.setWindowTitle("Pedestrian Yielding Safety System")
        self.setGeometry(100, 100, 1400, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout()

        # Left panel - Control panel
        self.control_panel = ControlPanel()
        self.control_panel.setMaximumWidth(350)
        main_layout.addWidget(self.control_panel)

        # Right panel - Video display
        video_layout = QVBoxLayout()

        # Video display label
        self.video_label = QLabel("Video will appear here")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(800, 600)
        self.video_label.setStyleSheet(
            "QLabel { background-color: black; color: white; }"
        )
        video_layout.addWidget(self.video_label)

        main_layout.addLayout(video_layout, stretch=1)

        central_widget.setLayout(main_layout)

    def setup_connections(self):
        """Setup signal-slot connections."""
        # Control panel signals
        self.control_panel.model_changed.connect(self.on_model_changed)
        self.control_panel.input_source_changed.connect(self.on_input_source_changed)
        self.control_panel.start_requested.connect(self.on_start_requested)
        self.control_panel.stop_requested.connect(self.on_stop_requested)
        self.control_panel.pause_requested.connect(self.on_pause_requested)
        self.control_panel.resume_requested.connect(self.on_resume_requested)
        self.control_panel.thresholds_changed.connect(self.on_thresholds_changed)

    @Slot(str)
    def on_model_changed(self, model_name: str):
        """Handle model change."""
        self.current_model = model_name

    @Slot(str, str)
    def on_input_source_changed(self, source_type: str, source_value: str):
        """Handle input source change."""
        # This will be used when starting
        pass

    @Slot(SafetyThresholds)
    def on_thresholds_changed(self, thresholds: SafetyThresholds):
        """Handle safety thresholds change."""
        self.current_thresholds = thresholds
        # Update safety assessment if running
        if self.safety_assessment:
            self.safety_assessment.thresholds = thresholds

    @Slot()
    def on_start_requested(self):
        """Handle start request."""
        try:
            # Initialize components
            self.initialize_components()

            # Start processing thread
            if self.processing_thread:
                self.processing_thread.start()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start system: {str(e)}")

    @Slot()
    def on_stop_requested(self):
        """Handle stop request."""
        if self.processing_thread:
            self.processing_thread.stop()
            self.processing_thread.wait()
            self.processing_thread = None

        if self.input_manager:
            self.input_manager.release()

        self.video_label.setText("Video stopped")

    @Slot()
    def on_pause_requested(self):
        """Handle pause request."""
        if self.processing_thread:
            self.processing_thread.pause()

    @Slot()
    def on_resume_requested(self):
        """Handle resume request."""
        if self.processing_thread:
            self.processing_thread.resume()

    def initialize_components(self):
        """Initialize all system components."""
        # Initialize input manager
        self.input_manager = InputManager()

        # Set input source based on control panel selection
        source_type = self.control_panel.source_type_combo.currentText()
        if source_type == "Camera":
            camera_id = int(self.control_panel.camera_combo.currentText())
            if not self.input_manager.select_camera(camera_id):
                raise RuntimeError(f"Failed to open camera {camera_id}")
        else:
            video_path = self.control_panel.video_path_label.text()
            if not self.input_manager.select_video_file(video_path):
                raise RuntimeError(f"Failed to open video file: {video_path}")

        # Get frame size for safety assessment
        frame_width, frame_height = self.input_manager.get_frame_size()

        # Initialize processor
        try:
            detector = YoloDetector(model_path=self.current_model)
            # Tracker parameters optimized for pedestrian tracking:
            # - max_age=10: Keep track alive for 10 frames without detection (0.3s @ 30fps)
            # - min_hits=1: Show track immediately (important for safety)
            # - iou_threshold=0.3: Standard IoU threshold for matching
            tracker = SortTracker(max_age=10, min_hits=1, iou_threshold=0.3)
            depth_estimator = PinholeDepthEstimator(
                focal_length_px=CAMERA_PARAMS["focal_length_px"],
                known_object_dims=KNOWN_OBJECT_DIMS,
            )

            self.processor = Processor.from_separated_components(
                detector=detector,
                tracker=tracker,
                depth_estimator=depth_estimator,
            )
        except Exception as e:
            raise RuntimeError(f"Failed to initialize processor: {str(e)}")

        # Initialize business logic components
        self.safety_assessment = SafetyAssessment(
            thresholds=self.current_thresholds,
            image_width=frame_width,
            focal_length=CAMERA_PARAMS["focal_length_px"],
        )

        self.decision_engine = DecisionEngine(safety_assessment=self.safety_assessment)

        self.command_generator = ControlCommandGenerator(
            enable_logging=True, log_file="control_commands.log"
        )

        # Initialize display controller
        self.display_controller = DisplayController(
            safety_assessment=self.safety_assessment
        )

        # Initialize processing thread
        self.processing_thread = ProcessingThread(
            input_manager=self.input_manager,
            processor=self.processor,
            safety_assessment=self.safety_assessment,
            decision_engine=self.decision_engine,
            command_generator=self.command_generator,
        )

        # Connect processing thread signals
        self.processing_thread.frame_processed.connect(self.on_frame_processed)
        self.processing_thread.control_command.connect(self.on_control_command)
        self.processing_thread.error_occurred.connect(self.on_error_occurred)
        self.processing_thread.processing_finished.connect(self.on_processing_finished)

    @Slot(np.ndarray, list, SystemStatus)
    def on_frame_processed(self, frame: np.ndarray, tracks: list, status: SystemStatus):
        """Handle processed frame."""
        # Update control panel status
        self.control_panel.update_system_status(status)

        # Render frame with visualizations
        pixmap = self.display_controller.render_frame(frame, tracks, status)

        # Display frame
        self.video_label.setPixmap(
            pixmap.scaled(
                self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )

    @Slot(ControlCommand)
    def on_control_command(self, command: ControlCommand):
        """Handle control command."""
        # TODO: 发送控制指令到实际车辆控制系统
        # 这里是发送停车/制动决策到机器的最佳位置
        #
        # 实现建议:
        # 1. 通过网络发送 (TCP/UDP/ROS/CAN总线等)
        #    示例: self.send_command_to_vehicle(command)
        #
        # 2. 根据指令类型执行不同动作:
        #    if command.command_type == "brake":
        #        if command.parameters["action_type"] == "emergency_brake":
        #            # 发送紧急制动指令
        #            self.vehicle_controller.emergency_brake(command.parameters["intensity"])
        #        else:
        #            # 发送普通制动指令
        #            self.vehicle_controller.brake(command.parameters["intensity"])
        #    elif command.command_type == "speed":
        #        # 发送速度调整指令
        #        self.vehicle_controller.set_speed(command.parameters["target_speed"])
        #
        # 3. 可用的命令信息:
        #    - command.command_type: "brake", "speed", "warning"
        #    - command.parameters: 包含强度、速度等参数
        #    - command.track_ids: 触发该指令的行人ID列表
        #    - command.reason: 决策原因
        #    - command.timestamp: 时间戳
        #
        # For now, just log it (already logged by command_generator)
        pass

    @Slot(str)
    def on_error_occurred(self, error_msg: str):
        """Handle processing error."""
        QMessageBox.warning(self, "Processing Error", error_msg)

    @Slot()
    def on_processing_finished(self):
        """Handle processing finished."""
        self.video_label.setText("Processing finished")

    def closeEvent(self, event: QCloseEvent):
        """Handle window close event."""
        # Stop processing thread if running
        if self.processing_thread and self.processing_thread.is_running():
            self.processing_thread.stop()
            self.processing_thread.wait()

        # Release input source
        if self.input_manager:
            self.input_manager.release()

        event.accept()


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    window = MainApplication()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
