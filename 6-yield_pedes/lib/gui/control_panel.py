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
Control panel widget for user interaction and configuration.
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..data_models import RiskLevel, SafetyThresholds, SystemStatus


class ControlPanel(QWidget):
    """
    Control panel for user interaction and system configuration.
    """

    # Signals
    model_changed = Signal(str)  # model name
    input_source_changed = Signal(str, str)  # source_type, source_value
    start_requested = Signal()
    stop_requested = Signal()
    pause_requested = Signal()
    resume_requested = Signal()
    thresholds_changed = Signal(SafetyThresholds)

    def __init__(self, parent=None):
        """Initialize control panel."""
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        """Setup UI components."""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)

        # Input source group
        input_group = self._create_input_source_group()
        main_layout.addWidget(input_group)

        # Model selection group
        model_group = self._create_model_selection_group()
        main_layout.addWidget(model_group)

        # Safety thresholds group
        safety_group = self._create_safety_thresholds_group()
        main_layout.addWidget(safety_group)

        # Control buttons group
        control_group = self._create_control_buttons_group()
        main_layout.addWidget(control_group)

        # System status group
        status_group = self._create_system_status_group()
        main_layout.addWidget(status_group)

        main_layout.addStretch()
        self.setLayout(main_layout)

    def _create_input_source_group(self) -> QGroupBox:
        """Create input source selection group."""
        group = QGroupBox("Input Source")
        layout = QVBoxLayout()

        # Source type selection
        source_type_layout = QHBoxLayout()
        source_type_layout.addWidget(QLabel("Type:"))
        self.source_type_combo = QComboBox()
        self.source_type_combo.addItems(["Camera", "Video File"])
        self.source_type_combo.currentTextChanged.connect(self._on_source_type_changed)
        source_type_layout.addWidget(self.source_type_combo)
        layout.addLayout(source_type_layout)

        # Camera selection
        self.camera_layout = QHBoxLayout()
        self.camera_layout.addWidget(QLabel("Camera ID:"))
        self.camera_combo = QComboBox()
        self.camera_combo.addItems(["0", "1", "2"])
        self.camera_layout.addWidget(self.camera_combo)
        camera_widget = QWidget()
        camera_widget.setLayout(self.camera_layout)
        self.camera_widget = camera_widget
        layout.addWidget(camera_widget)

        # Video file selection
        self.video_layout = QHBoxLayout()
        self.video_path_label = QLabel("No file selected")
        self.video_layout.addWidget(self.video_path_label)
        self.browse_button = QPushButton("Browse...")
        self.browse_button.clicked.connect(self._on_browse_video)
        self.video_layout.addWidget(self.browse_button)
        video_widget = QWidget()
        video_widget.setLayout(self.video_layout)
        self.video_widget = video_widget
        layout.addWidget(video_widget)
        video_widget.hide()  # Hide by default

        group.setLayout(layout)
        return group

    def _create_model_selection_group(self) -> QGroupBox:
        """Create model selection group."""
        group = QGroupBox("Detection Model")
        layout = QHBoxLayout()

        layout.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        self.model_combo.addItems(["yolov8n.pt", "yolov8s.pt", "yolov8m.pt"])
        self.model_combo.currentTextChanged.connect(self.model_changed.emit)
        layout.addWidget(self.model_combo)

        group.setLayout(layout)
        return group

    def _create_safety_thresholds_group(self) -> QGroupBox:
        """Create safety thresholds configuration group."""
        group = QGroupBox("Safety Thresholds")
        layout = QVBoxLayout()

        # Warning distance
        warning_layout = QHBoxLayout()
        warning_layout.addWidget(QLabel("Warning (m):"))
        self.warning_spinbox = QDoubleSpinBox()
        self.warning_spinbox.setRange(0.0, 50.0)
        self.warning_spinbox.setValue(10.0)
        self.warning_spinbox.setSingleStep(0.5)
        self.warning_spinbox.valueChanged.connect(self._on_thresholds_changed)
        warning_layout.addWidget(self.warning_spinbox)
        layout.addLayout(warning_layout)

        # Danger distance
        danger_layout = QHBoxLayout()
        danger_layout.addWidget(QLabel("Danger (m):"))
        self.danger_spinbox = QDoubleSpinBox()
        self.danger_spinbox.setRange(0.0, 20.0)
        self.danger_spinbox.setValue(5.0)
        self.danger_spinbox.setSingleStep(0.5)
        self.danger_spinbox.valueChanged.connect(self._on_thresholds_changed)
        danger_layout.addWidget(self.danger_spinbox)
        layout.addLayout(danger_layout)

        # Emergency distance
        emergency_layout = QHBoxLayout()
        emergency_layout.addWidget(QLabel("Emergency (m):"))
        self.emergency_spinbox = QDoubleSpinBox()
        self.emergency_spinbox.setRange(0.0, 10.0)
        self.emergency_spinbox.setValue(2.0)
        self.emergency_spinbox.setSingleStep(0.1)
        self.emergency_spinbox.valueChanged.connect(self._on_thresholds_changed)
        emergency_layout.addWidget(self.emergency_spinbox)
        layout.addLayout(emergency_layout)

        group.setLayout(layout)
        return group

    def _create_control_buttons_group(self) -> QGroupBox:
        """Create control buttons group."""
        group = QGroupBox("Control")
        layout = QVBoxLayout()

        # Start button
        self.start_button = QPushButton("Start")
        self.start_button.clicked.connect(self._on_start_clicked)
        layout.addWidget(self.start_button)

        # Pause/Resume button
        self.pause_button = QPushButton("Pause")
        self.pause_button.clicked.connect(self._on_pause_clicked)
        self.pause_button.setEnabled(False)
        layout.addWidget(self.pause_button)

        # Stop button
        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self._on_stop_clicked)
        self.stop_button.setEnabled(False)
        layout.addWidget(self.stop_button)

        group.setLayout(layout)
        return group

    def _create_system_status_group(self) -> QGroupBox:
        """Create system status display group."""
        group = QGroupBox("System Status")
        layout = QVBoxLayout()

        # Status label
        self.status_label = QLabel("Status: Ready")
        layout.addWidget(self.status_label)

        # FPS label
        self.fps_label = QLabel("FPS: 0.0")
        layout.addWidget(self.fps_label)

        # Pedestrian count label
        self.pedestrian_label = QLabel("Pedestrians: 0")
        layout.addWidget(self.pedestrian_label)

        # Risk level label
        self.risk_label = QLabel("Risk: SAFE")
        layout.addWidget(self.risk_label)

        group.setLayout(layout)
        return group

    def _on_source_type_changed(self, source_type: str):
        """Handle source type change."""
        if source_type == "Camera":
            self.camera_widget.show()
            self.video_widget.hide()
        else:
            self.camera_widget.hide()
            self.video_widget.show()

    def _on_browse_video(self):
        """Handle browse video button click."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Video File",
            "",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)",
        )

        if file_path:
            self.video_path_label.setText(file_path)
            self.input_source_changed.emit("video", file_path)

    def _on_thresholds_changed(self):
        """Handle threshold value change."""
        thresholds = self.get_safety_thresholds()
        self.thresholds_changed.emit(thresholds)

    def _on_start_clicked(self):
        """Handle start button click."""
        # Validate input source
        if self.source_type_combo.currentText() == "Camera":
            camera_id = self.camera_combo.currentText()
            self.input_source_changed.emit("camera", camera_id)
        else:
            video_path = self.video_path_label.text()
            if video_path == "No file selected":
                QMessageBox.warning(
                    self, "Warning", "Please select a video file first."
                )
                return
            self.input_source_changed.emit("video", video_path)

        self.start_requested.emit()
        self.start_button.setEnabled(False)
        self.pause_button.setEnabled(True)
        self.stop_button.setEnabled(True)

    def _on_pause_clicked(self):
        """Handle pause/resume button click."""
        if self.pause_button.text() == "Pause":
            self.pause_requested.emit()
            self.pause_button.setText("Resume")
        else:
            self.resume_requested.emit()
            self.pause_button.setText("Pause")

    def _on_stop_clicked(self):
        """Handle stop button click."""
        self.stop_requested.emit()
        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.stop_button.setEnabled(False)
        self.pause_button.setText("Pause")

    def get_selected_model(self) -> str:
        """Get selected model name."""
        return self.model_combo.currentText()

    def get_safety_thresholds(self) -> SafetyThresholds:
        """Get current safety thresholds."""
        return SafetyThresholds(
            warning_distance=self.warning_spinbox.value(),
            danger_distance=self.danger_spinbox.value(),
            emergency_distance=self.emergency_spinbox.value(),
        )

    def update_system_status(self, status: SystemStatus):
        """
        Update system status display.

        Args:
            status: SystemStatus object
        """
        status_text = "Running" if status.is_running else "Stopped"
        self.status_label.setText(f"Status: {status_text}")
        self.fps_label.setText(f"FPS: {status.current_fps:.1f}")
        self.pedestrian_label.setText(f"Pedestrians: {status.pedestrian_count}")
        self.risk_label.setText(f"Risk: {status.highest_risk_level.display_name}")

        # Change risk label color based on risk level
        risk_color_map = {
            RiskLevel.SAFE: "green",
            RiskLevel.WARNING: "orange",
            RiskLevel.DANGER: "darkorange",
            RiskLevel.EMERGENCY: "red",
        }
        color = risk_color_map[status.highest_risk_level]
        self.risk_label.setStyleSheet(f"color: {color}; font-weight: bold;")

    def show_emergency_alert(self, message: str):
        """
        Show emergency alert message.

        Args:
            message: Alert message
        """
        QMessageBox.critical(self, "Emergency Alert", message)
