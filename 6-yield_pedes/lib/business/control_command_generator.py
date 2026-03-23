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
Control command generator for creating standardized vehicle control commands.
"""

import json
import logging
import time
from typing import Any, Dict, List, Optional

from ..data_models import ActionType, ControlCommand, ControlDecision


class ControlCommandGenerator:
    """
    Generates standardized control commands from control decisions.
    """

    def __init__(
        self,
        enable_logging: bool = True,
        log_file: Optional[str] = None,
    ):
        """
        Initialize control command generator.

        Args:
            enable_logging: Enable command logging
            log_file: Path to log file (if None, logs to default location)
        """
        self.enable_logging = enable_logging
        self.command_history: List[ControlCommand] = []
        self.logger = self._setup_logger(log_file)

    def _setup_logger(self, log_file: Optional[str]) -> logging.Logger:
        """Setup logger for command logging."""
        logger = logging.getLogger("ControlCommandGenerator")
        logger.setLevel(logging.INFO)

        if log_file and self.enable_logging:
            handler = logging.FileHandler(log_file)
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    def generate_from_decision(self, decision: ControlDecision) -> ControlCommand:
        """
        Generate a control command from a control decision.

        Args:
            decision: ControlDecision object

        Returns:
            ControlCommand object
        """
        command = ControlCommand.from_decision(decision)

        # Add to history
        self.command_history.append(command)

        # Log command
        if self.enable_logging:
            self.logger.info(
                f"Command generated: {command.command_type} "
                f"(intensity={command.parameters['intensity']:.2f}, "
                f"reason={command.reason})"
            )

        return command

    def generate_brake_command(
        self,
        intensity: float,
        reason: str = "",
        track_ids: Optional[List[int]] = None,
    ) -> ControlCommand:
        """
        Generate a brake command.

        Args:
            intensity: Brake intensity (0.0 to 1.0)
            reason: Reason for braking
            track_ids: IDs of tracks that triggered this command

        Returns:
            ControlCommand object
        """
        if not 0.0 <= intensity <= 1.0:
            raise ValueError(f"Intensity must be between 0.0 and 1.0, got {intensity}")

        command = ControlCommand(
            command_type="brake",
            parameters={
                "intensity": intensity,
                "action_type": (
                    ActionType.EMERGENCY_BRAKE.value
                    if intensity >= 0.9
                    else ActionType.HARD_BRAKE.value
                ),
            },
            timestamp=time.time(),
            track_ids=track_ids or [],
            reason=reason,
        )

        self.command_history.append(command)

        if self.enable_logging:
            self.logger.info(
                f"Brake command: intensity={intensity:.2f}, reason={reason}"
            )

        return command

    def generate_speed_command(
        self,
        target_speed: float,
        reason: str = "",
        track_ids: Optional[List[int]] = None,
    ) -> ControlCommand:
        """
        Generate a speed adjustment command.

        Args:
            target_speed: Target speed in m/s
            reason: Reason for speed change
            track_ids: IDs of tracks that triggered this command

        Returns:
            ControlCommand object
        """
        command = ControlCommand(
            command_type="speed",
            parameters={
                "target_speed": target_speed,
                "action_type": (
                    ActionType.SLOW_DOWN.value
                    if target_speed < 10.0
                    else ActionType.NORMAL.value
                ),
            },
            timestamp=time.time(),
            track_ids=track_ids or [],
            reason=reason,
        )

        self.command_history.append(command)

        if self.enable_logging:
            self.logger.info(
                f"Speed command: target={target_speed:.2f} m/s, reason={reason}"
            )

        return command

    def generate_warning_command(
        self, reason: str = "", track_ids: Optional[List[int]] = None
    ) -> ControlCommand:
        """
        Generate a warning command.

        Args:
            reason: Warning reason
            track_ids: IDs of tracks that triggered this warning

        Returns:
            ControlCommand object
        """
        command = ControlCommand(
            command_type="warning",
            parameters={"warning_type": "pedestrian_alert"},
            timestamp=time.time(),
            track_ids=track_ids or [],
            reason=reason,
        )

        self.command_history.append(command)

        if self.enable_logging:
            self.logger.warning(f"Warning command: {reason}")

        return command

    def get_command_history(self, last_n: Optional[int] = None) -> List[ControlCommand]:
        """
        Get command history.

        Args:
            last_n: Number of recent commands to return (None for all)

        Returns:
            List of ControlCommand objects
        """
        if last_n is None:
            return self.command_history.copy()
        return self.command_history[-last_n:]

    def export_command(self, command: ControlCommand) -> Dict[str, Any]:
        """
        Export command to dictionary format.

        Args:
            command: ControlCommand object

        Returns:
            Dictionary representation
        """
        return command.to_dict()

    def export_history_to_file(self, file_path: str) -> None:
        """
        Export command history to JSON file.

        Args:
            file_path: Path to output file
        """
        history_data = [cmd.to_dict() for cmd in self.command_history]

        with open(file_path, "w") as f:
            json.dump(history_data, f, indent=2)

        self.logger.info(f"Command history exported to {file_path}")

    def clear_history(self) -> None:
        """Clear command history."""
        self.command_history.clear()
        self.logger.info("Command history cleared")

    def get_last_command(self) -> Optional[ControlCommand]:
        """
        Get the last generated command.

        Returns:
            Last ControlCommand or None
        """
        if self.command_history:
            return self.command_history[-1]
        return None
