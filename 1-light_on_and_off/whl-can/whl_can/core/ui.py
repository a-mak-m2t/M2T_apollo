#!/usr/bin/env python3
"""
Modern UI module using Rich library for better terminal display.
"""

import logging
import threading
import time
from typing import Any, Callable, Dict, Optional

import readchar
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

logger = logging.getLogger(__name__)


class RichUI:
    """Modern UI controller using Rich library."""

    def __init__(self, control_callback: Optional[Callable] = None):
        self.console = Console()
        self.control_callback = control_callback
        self.running = True
        self.lock = threading.Lock()

        # Control state
        self.throttle = 0.0
        self.speed = 0.0
        self.steering = 0.0
        self.brake = 0.0
        self.gear_index = 0
        self.epb = 0
        self.turn_signal_threshold = 0.0
        self.driving_mode = 1  # Default driving mode
        self.action = 1  # Default action

        # Light control state
        self.high_beam = False
        self.low_beam = False
        self.horn = False
        self.emergency_light = False

        # Manual turn signal control (0=none, 1=left, 2=right, 3=hazard)
        self.manual_turn_signal = 0

        # Control limits
        self.throttle_min, self.throttle_max = 0.0, 100.0
        self.speed_min, self.speed_max = -5.0, 5.0
        self.steering_min, self.steering_max = -100.0, 100.0
        self.brake_min, self.brake_max = 0.0, 100.0

        # Control deltas
        self.throttle_delta = 1.0
        self.speed_delta = 0.1
        self.steering_delta = 1.0
        self.brake_delta = 1.0
        self.turn_signal_threshold_delta = 1.0

        # Gear configuration
        self.gear_list = [3, 2, 0, 1]  # P, R, N, D
        self.gear_str = ["P", "R", "N", "D"]
        self.gear = self.gear_list[self.gear_index]

        # UI components
        self.layout = Layout()
        self._setup_layout()
        self._setup_key_mapping()

    def _setup_layout(self) -> None:
        """Setup the Rich layout."""
        self.layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main", ratio=1),
            Layout(name="footer", size=3),
        )

        self.layout["main"].split_row(
            Layout(name="status", ratio=2), Layout(name="right_panel", ratio=1)
        )

        self.layout["right_panel"].split_column(
            Layout(name="controls", ratio=1), Layout(name="help", ratio=1)
        )

        # Header
        self.layout["header"].update(
            Panel(
                Text(
                    "🚗 whl-can Controller - Vehicle Control System", style="bold blue"
                ),
                style="blue",
            )
        )

        # Footer
        self.layout["footer"].update(
            Panel(
                Text(
                    "Press 'q' to quit | Use keyboard controls for vehicle operation",
                    style="dim",
                ),
                style="dim",
            )
        )

    def _setup_key_mapping(self) -> None:
        """Setup key mapping for controls."""
        self.control_map = {
            "w": self.move_forward,
            "s": self.move_backward,
            "a": self.turn_left,
            "d": self.turn_right,
            "m": self.loop_gear,
            "b": self.brake_inc,
            "B": self.brake_dec,
            "p": self.toggle_epb,
            "o": self.turn_signal_threshold_inc,
            "O": self.turn_signal_threshold_dec,
            "h": self.toggle_high_beam,
            "l": self.toggle_low_beam,
            "H": self.toggle_horn,
            "e": self.toggle_emergency_light,
            "t": self.turn_signal_left,
            "T": self.turn_signal_right,
            "y": self.toggle_hazard_warning,
            "r": self.throttle_inc,
            "R": self.throttle_dec,
            "n": self.cycle_driving_mode,
            "N": self.cycle_action,
            " ": self.emergency_stop,  # space key
        }

    def _listen_keyboard(self) -> None:
        """Main keyboard listening loop using readchar for TTY environments."""
        while self.running:
            try:
                key = readchar.readkey()

                if key.lower() == "q":
                    self.stop()
                    break

                if key in self.control_map:
                    with self.lock:
                        self.control_map[key]()
                    self._notify_control_change()

            except Exception as e:
                logger.error(f"Error reading keyboard input: {e}")
                # Short sleep to avoid tight error loop
                time.sleep(0.05)

    def get_control_state(self) -> Dict[str, Any]:
        """Get current control state."""
        with self.lock:
            return {
                "throttle": self.throttle,
                "speed": self.speed,
                "steering": self.steering,
                "brake": self.brake,
                "gear": self.gear,
                "epb": self.epb,
                "turn_signal_threshold": self.turn_signal_threshold,
                "driving_mode": self.driving_mode,
                "action": self.action,
                "high_beam": self.high_beam,
                "low_beam": self.low_beam,
                "horn": self.horn,
                "emergency_light": self.emergency_light,
                "manual_turn_signal": self.manual_turn_signal,
            }

    def start(self) -> None:
        """Start the UI and keyboard listening."""
        self.thread = threading.Thread(target=self._listen_keyboard, daemon=True)
        self.thread.start()

        self._ui_loop()

    def _ui_loop(self) -> None:
        """Main UI update loop."""
        with Live(self.layout, refresh_per_second=10, screen=True) as live:
            self.live = live
            while self.running:
                self._update_display()
                time.sleep(0.1)

    def stop(self) -> None:
        """Stop the UI."""
        with self.lock:
            self.running = False

    def _update_display(self) -> None:
        """Update the display with current control values."""
        with self.lock:
            status_table = Table(
                title="Vehicle Status", show_header=True, header_style="bold magenta"
            )
            status_table.add_column("Parameter", style="cyan", width=20)
            status_table.add_column("Value", style="green", width=15)
            status_table.add_column("Range", style="dim", width=20)

            status_table.add_row(
                "Throttle",
                f"{self.throttle:.2f}%",
                f"[{self.throttle_min}, {self.throttle_max}]",
            )
            status_table.add_row(
                "Speed",
                f"{self.speed:.2f} m/s",
                f"[{self.speed_min}, {self.speed_max}]",
            )
            status_table.add_row(
                "Steering",
                f"{self.steering:.2f}%",
                f"[{self.steering_min}, {self.steering_max}]",
            )
            status_table.add_row("Gear", self.gear_str[self.gear_index], "P/R/N/D")
            status_table.add_row(
                "Brake", f"{self.brake:.2f}%", f"[{self.brake_min}, {self.brake_max}]"
            )
            status_table.add_row("EPB", "ON" if self.epb == 1 else "OFF", "0/1")
            status_table.add_row("Driving Mode", f"Mode {self.driving_mode}", "1/2/3")
            status_table.add_row("Action", f"Action {self.action}", "1/2/3")
            status_table.add_row(
                "Turn Signal Threshold",
                f"{self.turn_signal_threshold:.2f}",
                f"[0, {self.steering_max}]",
            )

            self.layout["status"].update(
                Panel(status_table, title="📊 Status", border_style="green")
            )

            controls_table = Table(
                title="Light Controls", show_header=True, header_style="bold yellow"
            )
            controls_table.add_column("Control", style="cyan", width=15)
            controls_table.add_column("Status", style="green", width=10)
            controls_table.add_column("Key", style="dim", width=5)

            controls_table.add_row(
                "High Beam", "🔆 ON" if self.high_beam else "🌙 OFF", "h"
            )
            controls_table.add_row(
                "Low Beam", "💡 ON" if self.low_beam else "🌑 OFF", "l"
            )
            controls_table.add_row("Horn", "📢 ON" if self.horn else "🔇 OFF", "H")
            controls_table.add_row(
                "Emergency Light", "🚨 ON" if self.emergency_light else "💤 OFF", "e"
            )

            turn_signal_text = "NONE"
            turn_signal_icon = "➖"
            if self.manual_turn_signal == 1:
                turn_signal_text = "LEFT"
                turn_signal_icon = "⬅️"
            elif self.manual_turn_signal == 2:
                turn_signal_text = "RIGHT"
                turn_signal_icon = "➡️"
            elif self.manual_turn_signal == 3:
                turn_signal_text = "HAZARD"
                turn_signal_icon = "⚠️"

            controls_table.add_row(
                "Turn Signal", f"{turn_signal_icon} {turn_signal_text}", "t/T/y"
            )

            self.layout["controls"].update(
                Panel(controls_table, title="💡 Controls", border_style="yellow")
            )

            help_table = Table(
                title="Keyboard Controls", show_header=True, header_style="bold cyan"
            )
            help_table.add_column("Action", style="cyan", width=15)
            help_table.add_column("Key", style="green", width=5)

            help_table.add_row("Forward", "w")
            help_table.add_row("Backward", "s")
            help_table.add_row("Left", "a")
            help_table.add_row("Right", "d")
            help_table.add_row("Throttle +", "r")
            help_table.add_row("Throttle -", "R")
            help_table.add_row("Gear", "m")
            help_table.add_row("Brake +", "b")
            help_table.add_row("Brake -", "B")
            help_table.add_row("EPB", "p")
            help_table.add_row("Drive Mode", "n")
            help_table.add_row("Action", "N")
            help_table.add_row("Emergency Stop", "Space")
            help_table.add_row("Quit", "q")

            self.layout["help"].update(
                Panel(help_table, title="⌨️ Help", border_style="cyan")
            )

    def _notify_control_change(self) -> None:
        """Notify about control state changes."""
        if self.control_callback:
            try:
                self.control_callback(self.get_control_state())
            except Exception as e:
                logger.error(f"Error in control callback: {e}")

    def move_forward(self) -> None:
        """Increase speed."""
        self.speed = min(self.speed + self.speed_delta, self.speed_max)

    def move_backward(self) -> None:
        """Decrease speed."""
        self.speed = max(self.speed - self.speed_delta, self.speed_min)

    def turn_left(self) -> None:
        """Turn left (increase steering angle)."""
        self.steering = min(self.steering + self.steering_delta, self.steering_max)

    def turn_right(self) -> None:
        """Turn right (decrease steering angle)."""
        self.steering = max(self.steering - self.steering_delta, self.steering_min)

    def brake_inc(self) -> None:
        """Increase brake."""
        self.brake = min(self.brake + self.brake_delta, self.brake_max)

    def brake_dec(self) -> None:
        """Decrease brake."""
        self.brake = max(self.brake - self.brake_delta, self.brake_min)

    def loop_gear(self) -> None:
        """Cycle through gears."""
        self.gear_index = (self.gear_index + 1) % len(self.gear_list)
        self.gear = self.gear_list[self.gear_index]

    def toggle_epb(self) -> None:
        """Toggle Electronic Parking Brake (EPB) state."""
        self.epb = 1 if self.epb == 0 else 0

    def turn_signal_threshold_inc(self) -> None:
        """Increase turn signal threshold."""
        self.turn_signal_threshold = min(
            self.turn_signal_threshold + self.turn_signal_threshold_delta,
            self.steering_max,
        )

    def turn_signal_threshold_dec(self) -> None:
        """Decrease turn signal threshold."""
        self.turn_signal_threshold = max(
            self.turn_signal_threshold - self.turn_signal_threshold_delta, 0.0
        )

    def toggle_high_beam(self) -> None:
        """Toggle high beam light."""
        self.high_beam = not self.high_beam

    def toggle_low_beam(self) -> None:
        """Toggle low beam light."""
        self.low_beam = not self.low_beam

    def toggle_horn(self) -> None:
        """Toggle horn."""
        self.horn = not self.horn

    def toggle_emergency_light(self) -> None:
        """Toggle emergency light."""
        self.emergency_light = not self.emergency_light

    def turn_signal_left(self) -> None:
        """Set left turn signal."""
        if self.manual_turn_signal == 1:
            self.manual_turn_signal = 0  # Turn off if already on
        else:
            self.manual_turn_signal = 1  # Turn on left

    def turn_signal_right(self) -> None:
        """Set right turn signal."""
        if self.manual_turn_signal == 2:
            self.manual_turn_signal = 0  # Turn off if already on
        else:
            self.manual_turn_signal = 2  # Turn on right

    def toggle_hazard_warning(self) -> None:
        """Toggle hazard warning (both turn signals)."""
        if self.manual_turn_signal == 3:
            self.manual_turn_signal = 0  # Turn off if already on
        else:
            self.manual_turn_signal = 3  # Turn on hazard

    def throttle_inc(self) -> None:
        """Increase throttle."""
        self.throttle = min(self.throttle + self.throttle_delta, self.throttle_max)

    def throttle_dec(self) -> None:
        """Decrease throttle."""
        self.throttle = max(self.throttle - self.throttle_delta, self.throttle_min)

    def cycle_driving_mode(self) -> None:
        """Cycle through driving modes (1, 2, 3)."""
        self.driving_mode = (self.driving_mode % 3) + 1

    def cycle_action(self) -> None:
        """Cycle through actions (1, 2, 3)."""
        self.action = (self.action % 3) + 1

    def emergency_stop(self) -> None:
        """Emergency stop - set speed to 0, throttle to 0, and brake to max."""
        self.speed = 0
        self.throttle = 0
        self.brake = self.brake_max
