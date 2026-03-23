# Apollo WebSocket Bridge Examples

This document provides comprehensive examples for different use cases of the Apollo WebSocket Bridge.

## Table of Contents

- [Basic Examples](#basic-examples)
- [Advanced Examples](#advanced-examples)
- [Integration Examples](#integration-examples)
- [Language-Specific Examples](#language-specific-examples)
- [Real-World Use Cases](#real-world-use-cases)
- [Performance Examples](#performance-examples)

## Basic Examples

### Example 1: Simple Connection Test

```python
#!/usr/bin/env python3
"""
Simple connection test to verify WebSocket Bridge is working
"""

import asyncio
import json
import websockets
import time

async def test_connection():
    uri = "ws://localhost:8080/ws"

    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Connected to WebSocket Bridge")

            # Send ping
            ping_msg = {
                "id": "ping-test",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "ping"
            }

            await websocket.send(json.dumps(ping_msg))
            response = await websocket.recv()

            print(f"✅ Ping response: {json.loads(response)}")

    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_connection())
```

### Example 2: Subscribe to Single Channel

```python
#!/usr/bin/env python3
"""
Subscribe to chassis data and display vehicle speed
"""

import asyncio
import json
import websockets
import time

async def monitor_speed():
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Connect
        await websocket.send(json.dumps({
            "id": "connect-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        await websocket.recv()  # Wait for connection response

        # Subscribe to chassis data
        await websocket.send(json.dumps({
            "id": "sub-chassis",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "speed-monitor",
                "channels": ["chassis"],
                "frequency": 5  # 5 Hz
            }
        }))

        print("📊 Monitoring vehicle speed (press Ctrl+C to stop)...")

        try:
            async for message in websocket:
                data = json.loads(message)

                if (data.get("type") == "data" and
                    data.get("channel") == "chassis" and
                    "chassis" in data.get("data", {})):

                    chassis = data["data"]["chassis"]
                    speed_mps = chassis.get("speed_mps", 0)
                    speed_kmh = speed_mps * 3.6

                    print(f"🚗 Speed: {speed_mps:.2f} m/s ({speed_kmh:.1f} km/h)")

        except KeyboardInterrupt:
            print("\n🛑 Stopping speed monitor...")

if __name__ == "__main__":
    asyncio.run(monitor_speed())
```

### Example 3: Send Control Commands

```python
#!/usr/bin/env python3
"""
Send basic control commands to the vehicle
"""

import asyncio
import json
import websockets
import time

async def basic_control_demo():
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        # Connect
        await websocket.send(json.dumps({
            "id": "connect-1",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        await websocket.recv()

        print("🚗 Starting basic control demo...")

        # Sequence of control commands
        commands = [
            {
                "name": "Start Engine",
                "data": {
                    "throttle": 0.0,
                    "speed": 0.0,
                    "steering_target": 0.0,
                    "brake": 0.0,
                    "gear_location": 1,  # Park
                    "parking_brake": True,
                    "low_beam": True
                }
            },
            {
                "name": "Prepare to Drive",
                "data": {
                    "gear_location": 4,  # Drive
                    "parking_brake": False,
                    "throttle": 0.1,
                    "speed": 1.0
                }
            },
            {
                "name": "Accelerate",
                "data": {
                    "throttle": 0.3,
                    "speed": 5.0,
                    "turn_signal": 1  # Left turn signal
                }
            },
            {
                "name": "Brake and Stop",
                "data": {
                    "throttle": 0.0,
                    "speed": 0.0,
                    "brake": 1.0,
                    "turn_signal": 0,
                    "emergency_light": True
                }
            }
        ]

        for i, cmd in enumerate(commands):
            print(f"📡 Step {i+1}: {cmd['name']}")

            await websocket.send(json.dumps({
                "id": f"ctrl-{i}",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "send_control",
                "data": cmd["data"]
            }))

            # Wait for response
            response = await websocket.recv()
            resp_data = json.loads(response)

            if resp_data.get("success"):
                print(f"✅ Command sent successfully")
            else:
                print(f"❌ Command failed: {resp_data.get('error')}")

            await asyncio.sleep(2)  # Wait between commands

        print("✅ Control demo completed")

if __name__ == "__main__":
    asyncio.run(basic_control_demo())
```

## Advanced Examples

### Example 4: Multi-Channel Data Logger

```python
#!/usr/bin/env python3
"""
Advanced data logger that subscribes to multiple channels
and saves data to CSV files
"""

import asyncio
import json
import websockets
import time
import csv
import os
from datetime import datetime
from typing import Dict, Any

class VehicleDataLogger:
    def __init__(self, output_dir="vehicle_logs"):
        self.output_dir = output_dir
        self.csv_writers: Dict[str, csv.DictWriter] = {}
        self.csv_files: Dict[str, Any] = {}

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Setup CSV files for each channel
        self.setup_csv_files()

    def setup_csv_files(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Chassis data CSV
        chassis_file = open(f"{self.output_dir}/chassis_{timestamp}.csv", "w", newline="")
        chassis_fieldnames = [
            "timestamp", "speed_mps", "steering_percentage", "gear_location",
            "throttle_percentage", "brake_percentage", "engine_rpm", "fuel_level"
        ]
        self.csv_writers["chassis"] = csv.DictWriter(chassis_file, fieldnames=chassis_fieldnames)
        self.csv_writers["chassis"].writeheader()
        self.csv_files["chassis"] = chassis_file

        # Localization data CSV
        loc_file = open(f"{self.output_dir}/localization_{timestamp}.csv", "w", newline="")
        loc_fieldnames = [
            "timestamp", "position_x", "position_y", "position_z", "heading",
            "linear_velocity_x", "linear_velocity_y", "angular_velocity_z"
        ]
        self.csv_writers["localization"] = csv.DictWriter(loc_file, fieldnames=loc_fieldnames)
        self.csv_writers["localization"].writeheader()
        self.csv_files["localization"] = loc_file

    def log_data(self, channel: str, data: Dict[str, Any], timestamp: float):
        if channel in self.csv_writers and channel in data:
            row_data = {"timestamp": timestamp}
            row_data.update(data[channel])

            self.csv_writers[channel].writerow(row_data)
            self.csv_files[channel].flush()  # Ensure data is written

    def close(self):
        for file in self.csv_files.values():
            file.close()

async def data_logging_demo():
    logger = VehicleDataLogger()
    uri = "ws://localhost:8080/ws"

    try:
        async with websockets.connect(uri) as websocket:
            # Connect
            await websocket.send(json.dumps({
                "id": "connect-logger",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "connect"
            }))

            await websocket.recv()

            # Subscribe to multiple channels
            await websocket.send(json.dumps({
                "id": "sub-logger",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "subscribe",
                "data": {
                    "subscription_id": "data-logger",
                    "channels": ["chassis", "localization"],
                    "frequency": 20,  # 20 Hz
                    "priority": "high"
                }
            }))

            print("📊 Data logging started. Press Ctrl+C to stop and save data.")

            message_count = 0
            start_time = time.time()

            async for message in websocket:
                data = json.loads(message)

                if data.get("type") == "data":
                    channel = data.get("channel")
                    vehicle_data = data.get("data", {})
                    timestamp = data.get("timestamp", time.time())

                    logger.log_data(channel, vehicle_data, timestamp)

                    message_count += 1
                    if message_count % 100 == 0:
                        elapsed = time.time() - start_time
                        rate = message_count / elapsed
                        print(f"📈 Logged {message_count} messages ({rate:.1f} msg/sec)")

    except KeyboardInterrupt:
        print("\n🛑 Stopping data logger...")

    finally:
        logger.close()
        print(f"💾 Data saved to {logger.output_dir}/")

if __name__ == "__main__":
    asyncio.run(data_logging_demo())
```

### Example 5: Real-time Vehicle Dashboard

```python
#!/usr/bin/env python3
"""
Real-time vehicle dashboard with live updates
"""

import asyncio
import json
import websockets
import time
import os
from datetime import datetime

class VehicleDashboard:
    def __init__(self):
        self.chassis_data = {}
        self.localization_data = {}
        self.control_data = {}
        self.last_update = {}

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def format_speed(self, speed_mps):
        speed_kmh = speed_mps * 3.6
        speed_mph = speed_mps * 2.237
        return f"{speed_mps:.2f} m/s ({speed_kmh:.1f} km/h, {speed_mph:.1f} mph)"

    def format_position(self, x, y, z):
        return f"({x:.2f}, {y:.2f}, {z:.2f})"

    def format_gear(self, gear_location):
        gear_map = {1: "P", 2: "R", 3: "N", 4: "D", 5: "L"}
        return gear_map.get(gear_location, "?")

    def render_dashboard(self):
        self.clear_screen()

        print("=" * 60)
        print("🚗 APOLLO VEHICLE DASHBOARD")
        print("=" * 60)
        print(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

        # Chassis Information
        print("🔧 CHASSIS")
        print("-" * 20)
        if self.chassis_data:
            speed = self.chassis_data.get("speed_mps", 0)
            steering = self.chassis_data.get("steering_percentage", 0)
            gear = self.chassis_data.get("gear_location", 1)
            throttle = self.chassis_data.get("throttle_percentage", 0)
            brake = self.chassis_data.get("brake_percentage", 0)
            rpm = self.chassis_data.get("engine_rpm", 0)
            fuel = self.chassis_data.get("fuel_level", 1.0)

            print(f"Speed:    {self.format_speed(speed)}")
            print(f"Steering: {steering:+.1f}%")
            print(f"Gear:     {self.format_gear(gear)}")
            print(f"Throttle: {throttle:.1f}%")
            print(f"Brake:    {brake:.1f}%")
            print(f"RPM:      {rpm:.0f}")
            print(f"Fuel:     {fuel:.1%}")
        else:
            print("No data available")

        print()

        # Location Information
        print("📍 LOCALIZATION")
        print("-" * 20)
        if self.localization_data:
            x = self.localization_data.get("position_x", 0)
            y = self.localization_data.get("position_y", 0)
            z = self.localization_data.get("position_z", 0)
            heading = self.localization_data.get("heading", 0)
            vel_x = self.localization_data.get("linear_velocity_x", 0)
            vel_y = self.localization_data.get("linear_velocity_y", 0)
            ang_vel = self.localization_data.get("angular_velocity_z", 0)

            print(f"Position: {self.format_position(x, y, z)}")
            print(f"Heading:  {heading:.3f} rad ({heading * 180 / 3.14159:.1f}°)")
            print(f"Velocity: ({vel_x:.2f}, {vel_y:.2f}) m/s")
            print(f"Ang Vel:  {ang_vel:.3f} rad/s")
        else:
            print("No data available")

        print()

        # Control Information
        print("🎮 CONTROL")
        print("-" * 20)
        if self.control_data:
            speed = self.control_data.get("speed", 0)
            throttle = self.control_data.get("throttle", 0)
            brake = self.control_data.get("brake", 0)
            steering = self.control_data.get("steering_target", 0)
            turn_signal = self.control_data.get("turn_signal", 0)
            high_beam = self.control_data.get("high_beam", False)
            low_beam = self.control_data.get("low_beam", False)

            signal_map = {0: "None", 1: "Left", 2: "Right"}

            print(f"Target Speed: {speed:.2f} m/s")
            print(f"Throttle:     {throttle:.2f}")
            print(f"Brake:        {brake:.2f}")
            print(f"Steering:     {steering:+.2f}")
            print(f"Turn Signal:  {signal_map.get(turn_signal, 'Unknown')}")
            print(f"Headlights:   High={high_beam}, Low={low_beam}")
        else:
            print("No data available")

        print()
        print("Press Ctrl+C to exit")

    def update_data(self, channel: str, data: dict):
        self.last_update[channel] = time.time()

        if channel == "chassis" and "chassis" in data:
            self.chassis_data = data["chassis"]
        elif channel == "localization" and "localization" in data:
            self.localization_data = data["localization"]
        elif channel == "control" and "control" in data:
            self.control_data = data["control"]

        self.render_dashboard()

async def dashboard_demo():
    dashboard = VehicleDashboard()
    uri = "ws://localhost:8080/ws"

    try:
        async with websockets.connect(uri) as websocket:
            # Connect
            await websocket.send(json.dumps({
                "id": "dashboard-connect",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "connect"
            }))

            await websocket.recv()

            # Subscribe to all relevant channels
            await websocket.send(json.dumps({
                "id": "dashboard-sub",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "subscribe",
                "data": {
                    "subscription_id": "dashboard",
                    "channels": ["chassis", "localization", "control"],
                    "frequency": 10,  # 10 Hz for smooth updates
                    "priority": "medium"
                }
            }))

            dashboard.render_dashboard()

            async for message in websocket:
                data = json.loads(message)

                if data.get("type") == "data":
                    channel = data.get("channel")
                    vehicle_data = data.get("data", {})
                    dashboard.update_data(channel, vehicle_data)

    except KeyboardInterrupt:
        print("\n🛑 Dashboard closed")

if __name__ == "__main__":
    asyncio.run(dashboard_demo())
```

### Example 6: Autonomous Driving Simulation

```python
#!/usr/bin/env python3
"""
Autonomous driving simulation with basic path following
"""

import asyncio
import json
import websockets
import time
import math

class AutonomousDriver:
    def __init__(self):
        self.current_position = {"x": 0, "y": 0, "heading": 0}
        self.target_path = [
            {"x": 0, "y": 0},
            {"x": 10, "y": 0},
            {"x": 20, "y": 10},
            {"x": 30, "y": 10},
            {"x": 40, "y": 0},
        ]
        self.current_target_index = 0
        self.websocket = None

    def calculate_steering(self, target_x, target_y):
        # Simple steering calculation
        dx = target_x - self.current_position["x"]
        dy = target_y - self.current_position["y"]

        target_heading = math.atan2(dy, dx)
        heading_error = target_heading - self.current_position["heading"]

        # Normalize heading error to [-pi, pi]
        while heading_error > math.pi:
            heading_error -= 2 * math.pi
        while heading_error < -math.pi:
            heading_error += 2 * math.pi

        # Simple proportional control
        steering = max(-1.0, min(1.0, heading_error * 0.5))
        return steering

    def calculate_speed(self, target_x, target_y):
        distance = math.sqrt(
            (target_x - self.current_position["x"]) ** 2 +
            (target_y - self.current_position["y"]) ** 2
        )

        # Slow down when approaching target
        if distance < 5.0:
            return max(1.0, distance * 0.5)
        else:
            return 5.0  # Normal speed

    def get_current_target(self):
        if self.current_target_index >= len(self.target_path):
            return None
        return self.target_path[self.current_target_index]

    def check_target_reached(self, target_x, target_y, threshold=2.0):
        distance = math.sqrt(
            (target_x - self.current_position["x"]) ** 2 +
            (target_y - self.current_position["y"]) ** 2
        )
        return distance < threshold

    async def send_control_command(self, throttle, speed, steering):
        if not self.websocket:
            return

        command = {
            "id": f"auto-ctrl-{time.time()}",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "send_control",
            "data": {
                "throttle": throttle,
                "speed": speed,
                "steering_target": steering,
                "brake": 0.0,
                "gear_location": 4,  # Drive
                "driving_mode": 1,   # Auto mode
                "low_beam": True
            }
        }

        await self.websocket.send(json.dumps(command))

    def update_position(self, localization_data):
        if "localization" in localization_data:
            loc = localization_data["localization"]
            self.current_position = {
                "x": loc.get("position_x", 0),
                "y": loc.get("position_y", 0),
                "heading": loc.get("heading", 0)
            }

    async def run_autonomous_mode(self):
        while self.current_target_index < len(self.target_path):
            target = self.get_current_target()
            if not target:
                break

            target_x, target_y = target["x"], target["y"]

            print(f"🎯 Target {self.current_target_index + 1}: ({target_x}, {target_y})")
            print(f"📍 Current: ({self.current_position['x']:.2f}, {self.current_position['y']:.2f})")

            # Calculate control commands
            steering = self.calculate_steering(target_x, target_y)
            speed = self.calculate_speed(target_x, target_y)
            throttle = min(0.5, speed / 10.0)  # Simple throttle mapping

            print(f"🎮 Control: Speed={speed:.2f}, Steering={steering:.2f}, Throttle={throttle:.2f}")

            # Send control command
            await self.send_control_command(throttle, speed, steering)

            # Check if target reached
            if self.check_target_reached(target_x, target_y):
                print(f"✅ Target {self.current_target_index + 1} reached!")
                self.current_target_index += 1

            await asyncio.sleep(0.5)  # Control loop frequency

        # Stop the vehicle
        print("🏁 Path completed, stopping vehicle")
        await self.send_control_command(0.0, 0.0, 0.0)

async def autonomous_driving_demo():
    driver = AutonomousDriver()
    uri = "ws://localhost:8080/ws"

    async with websockets.connect(uri) as websocket:
        driver.websocket = websocket

        # Connect
        await websocket.send(json.dumps({
            "id": "auto-connect",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "connect"
        }))

        await websocket.recv()

        # Subscribe to localization data
        await websocket.send(json.dumps({
            "id": "auto-sub",
            "timestamp": time.time(),
            "version": "2.0.0",
            "type": "request",
            "action": "subscribe",
            "data": {
                "subscription_id": "autonomous-driver",
                "channels": ["localization"],
                "frequency": 20,
                "priority": "high"
            }
        }))

        print("🤖 Starting autonomous driving demo...")
        print("🛣️  Path:", " → ".join([f"({p['x']}, {p['y']})" for p in driver.target_path]))

        # Start autonomous driving task
        auto_task = asyncio.create_task(driver.run_autonomous_mode())

        try:
            # Listen for localization updates
            async for message in websocket:
                data = json.loads(message)

                if (data.get("type") == "data" and
                    data.get("channel") == "localization"):
                    driver.update_position(data.get("data", {}))

                # Check if autonomous driving is complete
                if auto_task.done():
                    break

        except KeyboardInterrupt:
            print("\n🛑 Autonomous driving interrupted")
            auto_task.cancel()

if __name__ == "__main__":
    asyncio.run(autonomous_driving_demo())
```

## Integration Examples

### Example 7: Web Dashboard (HTML + JavaScript)

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Apollo Vehicle Dashboard</title>
    <style>
        body {
            font-family: 'Courier New', monospace;
            background-color: #0a0a0a;
            color: #00ff00;
            margin: 0;
            padding: 20px;
        }

        .dashboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            max-width: 1200px;
            margin: 0 auto;
        }

        .panel {
            background-color: #1a1a1a;
            border: 2px solid #00ff00;
            border-radius: 10px;
            padding: 20px;
        }

        .panel h2 {
            margin-top: 0;
            color: #00ffff;
            text-align: center;
        }

        .metric {
            display: flex;
            justify-content: space-between;
            margin: 10px 0;
            padding: 5px;
            background-color: #0f0f0f;
            border-radius: 5px;
        }

        .metric.alert {
            background-color: #ff0000;
            color: #ffffff;
        }

        .status {
            text-align: center;
            font-size: 18px;
            margin: 10px 0;
        }

        .connected {
            color: #00ff00;
        }

        .disconnected {
            color: #ff0000;
        }

        .controls {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-top: 20px;
        }

        button {
            background-color: #003300;
            color: #00ff00;
            border: 1px solid #00ff00;
            padding: 10px;
            border-radius: 5px;
            cursor: pointer;
        }

        button:hover {
            background-color: #006600;
        }

        button:disabled {
            background-color: #333;
            color: #666;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <h1 style="text-align: center; color: #00ffff;">🚗 Apollo Vehicle Dashboard</h1>

    <div class="status" id="connectionStatus">
        <span class="disconnected">⚠️ Disconnected</span>
    </div>

    <div class="dashboard">
        <!-- Chassis Panel -->
        <div class="panel">
            <h2>🔧 Chassis</h2>
            <div class="metric">
                <span>Speed:</span>
                <span id="speed">0.00 m/s</span>
            </div>
            <div class="metric">
                <span>Steering:</span>
                <span id="steering">0.0%</span>
            </div>
            <div class="metric">
                <span>Gear:</span>
                <span id="gear">P</span>
            </div>
            <div class="metric">
                <span>Throttle:</span>
                <span id="throttle">0.0%</span>
            </div>
            <div class="metric">
                <span>Brake:</span>
                <span id="brake">0.0%</span>
            </div>
            <div class="metric">
                <span>RPM:</span>
                <span id="rpm">0</span>
            </div>
        </div>

        <!-- Localization Panel -->
        <div class="panel">
            <h2>📍 Localization</h2>
            <div class="metric">
                <span>Position X:</span>
                <span id="posX">0.00 m</span>
            </div>
            <div class="metric">
                <span>Position Y:</span>
                <span id="posY">0.00 m</span>
            </div>
            <div class="metric">
                <span>Heading:</span>
                <span id="heading">0.000 rad</span>
            </div>
            <div class="metric">
                <span>Velocity X:</span>
                <span id="velX">0.00 m/s</span>
            </div>
            <div class="metric">
                <span>Velocity Y:</span>
                <span id="velY">0.00 m/s</span>
            </div>
        </div>

        <!-- Controls Panel -->
        <div class="panel">
            <h2>🎮 Vehicle Controls</h2>
            <div class="controls">
                <button onclick="sendControlCommand('start')" id="startBtn">🚀 Start</button>
                <button onclick="sendControlCommand('stop')" id="stopBtn">🛑 Stop</button>
                <button onclick="sendControlCommand('forward')" id="forwardBtn">⬆️ Forward</button>
                <button onclick="sendControlCommand('backward')" id="backwardBtn">⬇️ Backward</button>
                <button onclick="sendControlCommand('left')" id="leftBtn">⬅️ Left</button>
                <button onclick="sendControlCommand('right')" id="rightBtn">➡️ Right</button>
                <button onclick="toggleLights()" id="lightsBtn">💡 Lights</button>
                <button onclick="honkHorn()" id="hornBtn">📯 Horn</button>
            </div>
        </div>

        <!-- System Status Panel -->
        <div class="panel">
            <h2>⚙️ System Status</h2>
            <div class="metric">
                <span>Messages/sec:</span>
                <span id="messageRate">0</span>
            </div>
            <div class="metric">
                <span>Last Update:</span>
                <span id="lastUpdate">Never</span>
            </div>
            <div class="metric">
                <span>Subscriptions:</span>
                <span id="subscriptions">0</span>
            </div>
        </div>
    </div>

    <script>
        class VehicleDashboard {
            constructor() {
                this.ws = null;
                this.connected = false;
                this.messageCount = 0;
                this.startTime = Date.now();
                this.lightsOn = false;

                this.connect();
                this.startMessageRateCalculation();
            }

            connect() {
                try {
                    this.ws = new WebSocket('ws://localhost:8080/ws');

                    this.ws.onopen = () => {
                        console.log('Connected to WebSocket');
                        this.connected = true;
                        this.updateConnectionStatus();
                        this.sendConnectRequest();
                        this.subscribeToData();
                    };

                    this.ws.onmessage = (event) => {
                        const data = JSON.parse(event.data);
                        this.handleMessage(data);
                        this.messageCount++;
                    };

                    this.ws.onclose = () => {
                        console.log('WebSocket connection closed');
                        this.connected = false;
                        this.updateConnectionStatus();

                        // Attempt to reconnect after 3 seconds
                        setTimeout(() => this.connect(), 3000);
                    };

                    this.ws.onerror = (error) => {
                        console.error('WebSocket error:', error);
                    };

                } catch (error) {
                    console.error('Failed to connect:', error);
                }
            }

            sendConnectRequest() {
                this.sendMessage({
                    id: 'dashboard-connect',
                    timestamp: Date.now() / 1000,
                    version: '2.0.0',
                    type: 'request',
                    action: 'connect'
                });
            }

            subscribeToData() {
                this.sendMessage({
                    id: 'dashboard-subscribe',
                    timestamp: Date.now() / 1000,
                    version: '2.0.0',
                    type: 'request',
                    action: 'subscribe',
                    data: {
                        subscription_id: 'web-dashboard',
                        channels: ['chassis', 'localization'],
                        frequency: 10,
                        priority: 'medium'
                    }
                });
            }

            sendMessage(message) {
                if (this.ws && this.ws.readyState === WebSocket.OPEN) {
                    this.ws.send(JSON.stringify(message));
                }
            }

            handleMessage(data) {
                if (data.type === 'data') {
                    if (data.channel === 'chassis' && data.data.chassis) {
                        this.updateChassisData(data.data.chassis);
                    } else if (data.channel === 'localization' && data.data.localization) {
                        this.updateLocalizationData(data.data.localization);
                    }

                    document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString();
                }
            }

            updateChassisData(chassis) {
                document.getElementById('speed').textContent =
                    `${chassis.speed_mps?.toFixed(2) || 0} m/s`;
                document.getElementById('steering').textContent =
                    `${chassis.steering_percentage?.toFixed(1) || 0}%`;
                document.getElementById('gear').textContent =
                    this.formatGear(chassis.gear_location || 1);
                document.getElementById('throttle').textContent =
                    `${chassis.throttle_percentage?.toFixed(1) || 0}%`;
                document.getElementById('brake').textContent =
                    `${chassis.brake_percentage?.toFixed(1) || 0}%`;
                document.getElementById('rpm').textContent =
                    `${chassis.engine_rpm?.toFixed(0) || 0}`;

                // Alert for high speed
                const speedElement = document.getElementById('speed').parentElement;
                if ((chassis.speed_mps || 0) > 15) {
                    speedElement.classList.add('alert');
                } else {
                    speedElement.classList.remove('alert');
                }
            }

            updateLocalizationData(localization) {
                document.getElementById('posX').textContent =
                    `${localization.position_x?.toFixed(2) || 0} m`;
                document.getElementById('posY').textContent =
                    `${localization.position_y?.toFixed(2) || 0} m`;
                document.getElementById('heading').textContent =
                    `${localization.heading?.toFixed(3) || 0} rad`;
                document.getElementById('velX').textContent =
                    `${localization.linear_velocity_x?.toFixed(2) || 0} m/s`;
                document.getElementById('velY').textContent =
                    `${localization.linear_velocity_y?.toFixed(2) || 0} m/s`;
            }

            formatGear(gearLocation) {
                const gearMap = {1: 'P', 2: 'R', 3: 'N', 4: 'D', 5: 'L'};
                return gearMap[gearLocation] || '?';
            }

            updateConnectionStatus() {
                const statusElement = document.getElementById('connectionStatus');
                if (this.connected) {
                    statusElement.innerHTML = '<span class="connected">✅ Connected</span>';
                } else {
                    statusElement.innerHTML = '<span class="disconnected">⚠️ Disconnected</span>';
                }

                // Enable/disable control buttons
                const buttons = document.querySelectorAll('button');
                buttons.forEach(btn => {
                    btn.disabled = !this.connected;
                });
            }

            startMessageRateCalculation() {
                setInterval(() => {
                    const elapsed = (Date.now() - this.startTime) / 1000;
                    const rate = (this.messageCount / elapsed).toFixed(1);
                    document.getElementById('messageRate').textContent = rate;
                }, 1000);
            }

            sendControlCommand(command) {
                const commands = {
                    start: {
                        throttle: 0.1,
                        speed: 1.0,
                        gear_location: 4,
                        parking_brake: false,
                        low_beam: true
                    },
                    stop: {
                        throttle: 0.0,
                        speed: 0.0,
                        brake: 1.0,
                        parking_brake: true,
                        emergency_light: true
                    },
                    forward: {
                        throttle: 0.2,
                        speed: 3.0,
                        steering_target: 0.0
                    },
                    backward: {
                        gear_location: 2,  // Reverse
                        throttle: 0.1,
                        speed: -1.0
                    },
                    left: {
                        steering_target: -0.3,
                        turn_signal: 1
                    },
                    right: {
                        steering_target: 0.3,
                        turn_signal: 2
                    }
                };

                if (commands[command]) {
                    this.sendMessage({
                        id: `ctrl-${Date.now()}`,
                        timestamp: Date.now() / 1000,
                        version: '2.0.0',
                        type: 'request',
                        action: 'send_control',
                        data: commands[command]
                    });
                }
            }

            toggleLights() {
                this.lightsOn = !this.lightsOn;
                this.sendMessage({
                    id: `lights-${Date.now()}`,
                    timestamp: Date.now() / 1000,
                    version: '2.0.0',
                    type: 'request',
                    action: 'send_control',
                    data: {
                        high_beam: this.lightsOn,
                        low_beam: !this.lightsOn
                    }
                });

                document.getElementById('lightsBtn').textContent =
                    this.lightsOn ? '🔆 High Beam' : '💡 Low Beam';
            }

            honkHorn() {
                this.sendMessage({
                    id: `horn-${Date.now()}`,
                    timestamp: Date.now() / 1000,
                    version: '2.0.0',
                    type: 'request',
                    action: 'send_control',
                    data: {
                        horn: true
                    }
                });

                // Turn off horn after 1 second
                setTimeout(() => {
                    this.sendMessage({
                        id: `horn-off-${Date.now()}`,
                        timestamp: Date.now() / 1000,
                        version: '2.0.0',
                        type: 'request',
                        action: 'send_control',
                        data: {
                            horn: false
                        }
                    });
                }, 1000);
            }
        }

        // Global functions for button clicks
        let dashboard;

        function sendControlCommand(command) {
            dashboard.sendControlCommand(command);
        }

        function toggleLights() {
            dashboard.toggleLights();
        }

        function honkHorn() {
            dashboard.honkHorn();
        }

        // Initialize dashboard when page loads
        window.addEventListener('load', () => {
            dashboard = new VehicleDashboard();
        });
    </script>
</body>
</html>
```

## Language-Specific Examples

### Example 8: Node.js Client

```javascript
// apollo-websocket-client.js
const WebSocket = require('ws');

class ApolloWebSocketClient {
    constructor(uri = 'ws://localhost:8080/ws') {
        this.uri = uri;
        this.ws = null;
        this.connected = false;
        this.requestId = 0;
        this.pendingRequests = new Map();
    }

    async connect() {
        return new Promise((resolve, reject) => {
            this.ws = new WebSocket(this.uri);

            this.ws.on('open', async () => {
                console.log('Connected to Apollo WebSocket Bridge');
                this.connected = true;

                try {
                    await this.sendConnectRequest();
                    resolve();
                } catch (error) {
                    reject(error);
                }
            });

            this.ws.on('message', (data) => {
                this.handleMessage(JSON.parse(data.toString()));
            });

            this.ws.on('close', () => {
                console.log('Connection closed');
                this.connected = false;
            });

            this.ws.on('error', (error) => {
                console.error('WebSocket error:', error);
                reject(error);
            });
        });
    }

    async sendConnectRequest() {
        return this.sendRequest('connect', {});
    }

    async sendRequest(action, data = {}, timeout = 5000) {
        const requestId = `req-${++this.requestId}`;

        const message = {
            id: requestId,
            timestamp: Date.now() / 1000,
            version: '2.0.0',
            type: 'request',
            action: action,
            data: data
        };

        return new Promise((resolve, reject) => {
            const timer = setTimeout(() => {
                this.pendingRequests.delete(requestId);
                reject(new Error(`Request timeout: ${action}`));
            }, timeout);

            this.pendingRequests.set(requestId, { resolve, reject, timer });
            this.ws.send(JSON.stringify(message));
        });
    }

    handleMessage(data) {
        if (data.type === 'response' && data.id) {
            const pending = this.pendingRequests.get(data.id);
            if (pending) {
                clearTimeout(pending.timer);
                this.pendingRequests.delete(data.id);

                if (data.success) {
                    pending.resolve(data);
                } else {
                    pending.reject(new Error(data.error || 'Request failed'));
                }
            }
        } else if (data.type === 'data') {
            this.handleDataMessage(data);
        } else if (data.type === 'error') {
            console.error('Server error:', data.message);
        } else if (data.type === 'event') {
            this.handleEventMessage(data);
        }
    }

    handleDataMessage(data) {
        const channel = data.channel;
        const vehicleData = data.data;

        console.log(`[${channel.toUpperCase()}]`, vehicleData);
    }

    handleEventMessage(data) {
        console.log(`Event: ${data.event}`, data.data);
    }

    async subscribe(channels, options = {}) {
        const subscriptionData = {
            subscription_id: `sub-${Date.now()}`,
            channels: channels,
            frequency: options.frequency || 10,
            priority: options.priority || 'medium',
            ...options
        };

        return this.sendRequest('subscribe', subscriptionData);
    }

    async sendControl(controlData) {
        return this.sendRequest('send_control', controlData);
    }

    async ping() {
        return this.sendRequest('ping');
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }
}

// Example usage
async function main() {
    const client = new ApolloWebSocketClient();

    try {
        await client.connect();

        // Subscribe to vehicle data
        await client.subscribe(['chassis', 'localization']);

        // Send control commands
        setInterval(async () => {
            try {
                await client.sendControl({
                    throttle: 0.1,
                    speed: 2.0,
                    low_beam: true
                });
                console.log('Control command sent');
            } catch (error) {
                console.error('Failed to send control:', error.message);
            }
        }, 5000);

        // Keep alive with ping
        setInterval(async () => {
            try {
                await client.ping();
                console.log('Ping successful');
            } catch (error) {
                console.error('Ping failed:', error.message);
            }
        }, 30000);

    } catch (error) {
        console.error('Failed to connect:', error.message);
    }
}

// Handle shutdown
process.on('SIGINT', () => {
    console.log('\nShutting down...');
    process.exit(0);
});

if (require.main === module) {
    main();
}

module.exports = ApolloWebSocketClient;
```

Save this as a package.json file for the Node.js example:

```json
{
    "name": "apollo-websocket-client",
    "version": "1.0.0",
    "description": "Apollo WebSocket Bridge client for Node.js",
    "main": "apollo-websocket-client.js",
    "dependencies": {
        "ws": "^8.14.0"
    },
    "scripts": {
        "start": "node apollo-websocket-client.js"
    }
}
```

## Real-World Use Cases

### Example 9: Fleet Management System

```python
#!/usr/bin/env python3
"""
Fleet management system that monitors multiple vehicles
"""

import asyncio
import json
import websockets
import time
import sqlite3
from datetime import datetime
from typing import Dict, List

class FleetManager:
    def __init__(self, db_path="fleet.db"):
        self.vehicles: Dict[str, dict] = {}
        self.db_path = db_path
        self.setup_database()

    def setup_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vehicle_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id TEXT,
                timestamp REAL,
                channel TEXT,
                data TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id TEXT,
                alert_type TEXT,
                message TEXT,
                timestamp REAL,
                resolved BOOLEAN DEFAULT FALSE
            )
        """)

        conn.commit()
        conn.close()

    def log_vehicle_data(self, vehicle_id: str, channel: str, data: dict):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO vehicle_data (vehicle_id, timestamp, channel, data)
            VALUES (?, ?, ?, ?)
        """, (vehicle_id, time.time(), channel, json.dumps(data)))

        conn.commit()
        conn.close()

    def create_alert(self, vehicle_id: str, alert_type: str, message: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO alerts (vehicle_id, alert_type, message, timestamp)
            VALUES (?, ?, ?, ?)
        """, (vehicle_id, alert_type, message, time.time()))

        conn.commit()
        conn.close()

        print(f"🚨 ALERT [{vehicle_id}] {alert_type}: {message}")

    def update_vehicle_data(self, vehicle_id: str, channel: str, data: dict):
        if vehicle_id not in self.vehicles:
            self.vehicles[vehicle_id] = {
                "chassis": {},
                "localization": {},
                "control": {},
                "last_seen": time.time(),
                "alerts": []
            }

        self.vehicles[vehicle_id][channel] = data
        self.vehicles[vehicle_id]["last_seen"] = time.time()

        # Log to database
        self.log_vehicle_data(vehicle_id, channel, data)

        # Check for alerts
        self.check_vehicle_alerts(vehicle_id, channel, data)

    def check_vehicle_alerts(self, vehicle_id: str, channel: str, data: dict):
        if channel == "chassis" and "chassis" in data:
            chassis = data["chassis"]

            # Speed alerts
            speed = chassis.get("speed_mps", 0)
            if speed > 20:  # 20 m/s = 72 km/h
                self.create_alert(vehicle_id, "SPEED_VIOLATION", f"Excessive speed: {speed:.1f} m/s")

            # Fuel alerts
            fuel = chassis.get("fuel_level", 1.0)
            if fuel < 0.2:  # 20% fuel
                self.create_alert(vehicle_id, "LOW_FUEL", f"Low fuel level: {fuel:.1%}")

        elif channel == "localization" and "localization" in data:
            loc = data["localization"]

            # Geofence alerts (example: outside safe area)
            x, y = loc.get("position_x", 0), loc.get("position_y", 0)
            if abs(x) > 100 or abs(y) > 100:  # 100m radius
                self.create_alert(vehicle_id, "GEOFENCE_VIOLATION",
                                f"Vehicle outside safe area: ({x:.1f}, {y:.1f})")

    def get_fleet_status(self) -> dict:
        active_vehicles = 0
        total_alerts = 0

        for vehicle_id, vehicle in self.vehicles.items():
            # Consider vehicle active if seen in last 30 seconds
            if time.time() - vehicle["last_seen"] < 30:
                active_vehicles += 1

        # Count unresolved alerts
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM alerts WHERE resolved = FALSE")
        total_alerts = cursor.fetchone()[0]
        conn.close()

        return {
            "total_vehicles": len(self.vehicles),
            "active_vehicles": active_vehicles,
            "total_alerts": total_alerts,
            "timestamp": time.time()
        }

    def print_fleet_summary(self):
        status = self.get_fleet_status()

        print("\n" + "="*60)
        print("🚛 FLEET MANAGEMENT DASHBOARD")
        print("="*60)
        print(f"Total Vehicles: {status['total_vehicles']}")
        print(f"Active Vehicles: {status['active_vehicles']}")
        print(f"Unresolved Alerts: {status['total_alerts']}")
        print(f"Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-"*60)

        for vehicle_id, vehicle in self.vehicles.items():
            last_seen = time.time() - vehicle["last_seen"]
            status_icon = "🟢" if last_seen < 30 else "🔴"

            chassis = vehicle.get("chassis", {})
            speed = chassis.get("speed_mps", 0)

            loc = vehicle.get("localization", {})
            x, y = loc.get("position_x", 0), loc.get("position_y", 0)

            print(f"{status_icon} {vehicle_id}: Speed={speed:.1f}m/s, "
                  f"Pos=({x:.1f},{y:.1f}), Last={last_seen:.0f}s ago")

class VehicleConnection:
    def __init__(self, vehicle_id: str, uri: str, fleet_manager: FleetManager):
        self.vehicle_id = vehicle_id
        self.uri = uri
        self.fleet_manager = fleet_manager
        self.websocket = None
        self.running = False

    async def connect_and_monitor(self):
        try:
            async with websockets.connect(self.uri) as websocket:
                self.websocket = websocket

                # Connect
                await websocket.send(json.dumps({
                    "id": f"fleet-{self.vehicle_id}-connect",
                    "timestamp": time.time(),
                    "version": "2.0.0",
                    "type": "request",
                    "action": "connect"
                }))

                await websocket.recv()

                # Subscribe to all channels
                await websocket.send(json.dumps({
                    "id": f"fleet-{self.vehicle_id}-sub",
                    "timestamp": time.time(),
                    "version": "2.0.0",
                    "type": "request",
                    "action": "subscribe",
                    "data": {
                        "subscription_id": f"fleet-{self.vehicle_id}",
                        "channels": ["chassis", "localization", "control"],
                        "frequency": 5,
                        "priority": "medium"
                    }
                }))

                print(f"✅ Connected to vehicle {self.vehicle_id}")
                self.running = True

                # Listen for data
                async for message in websocket:
                    if not self.running:
                        break

                    data = json.loads(message)

                    if data.get("type") == "data":
                        channel = data.get("channel")
                        vehicle_data = data.get("data", {})

                        self.fleet_manager.update_vehicle_data(
                            self.vehicle_id, channel, vehicle_data
                        )

        except Exception as e:
            print(f"❌ Vehicle {self.vehicle_id} connection error: {e}")
        finally:
            self.running = False

async def fleet_management_demo():
    fleet_manager = FleetManager()

    # Simulate multiple vehicles (in reality, these would be different endpoints)
    vehicles = [
        {"id": "VEHICLE_001", "uri": "ws://localhost:8080/ws"},
        {"id": "VEHICLE_002", "uri": "ws://localhost:8081/ws"},  # Different instances
        {"id": "VEHICLE_003", "uri": "ws://localhost:8082/ws"},
    ]

    # For demo, we'll just use one instance for all vehicles
    vehicles = [{"id": f"VEHICLE_{i:03d}", "uri": "ws://localhost:8080/ws"} for i in range(1, 4)]

    # Create vehicle connections
    vehicle_tasks = []
    for vehicle in vehicles:
        connection = VehicleConnection(vehicle["id"], vehicle["uri"], fleet_manager)
        task = asyncio.create_task(connection.connect_and_monitor())
        vehicle_tasks.append(task)

    # Fleet status reporting
    async def fleet_status_reporter():
        while True:
            fleet_manager.print_fleet_summary()
            await asyncio.sleep(10)  # Update every 10 seconds

    status_task = asyncio.create_task(fleet_status_reporter())

    try:
        # Wait for all tasks
        await asyncio.gather(*vehicle_tasks, status_task)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down fleet management system...")

        # Cancel all tasks
        for task in vehicle_tasks + [status_task]:
            task.cancel()

if __name__ == "__main__":
    asyncio.run(fleet_management_demo())
```

### Example 10: Emergency Response System

```python
#!/usr/bin/env python3
"""
Emergency response system that monitors vehicle safety
and automatically responds to emergency situations
"""

import asyncio
import json
import websockets
import time
import smtplib
from email.mime.text import MimeText
from datetime import datetime
from typing import Dict, List, Callable
from dataclasses import dataclass
from enum import Enum

class EmergencyLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class EmergencyEvent:
    vehicle_id: str
    event_type: str
    level: EmergencyLevel
    message: str
    timestamp: float
    location: tuple = None
    resolved: bool = False

class EmergencyResponseSystem:
    def __init__(self):
        self.active_emergencies: List[EmergencyEvent] = []
        self.emergency_handlers: Dict[str, Callable] = {}
        self.vehicle_websockets: Dict[str, object] = {}

        # Register emergency handlers
        self.register_handlers()

    def register_handlers(self):
        self.emergency_handlers = {
            "collision_detected": self.handle_collision,
            "system_failure": self.handle_system_failure,
            "high_speed": self.handle_high_speed,
            "geofence_violation": self.handle_geofence_violation,
            "communication_lost": self.handle_communication_lost,
            "low_battery": self.handle_low_battery,
            "manual_emergency": self.handle_manual_emergency
        }

    def detect_emergency(self, vehicle_id: str, channel: str, data: dict) -> List[EmergencyEvent]:
        emergencies = []
        current_time = time.time()

        if channel == "chassis" and "chassis" in data:
            chassis = data["chassis"]

            # High speed emergency
            speed = chassis.get("speed_mps", 0)
            if speed > 25:  # 25 m/s = 90 km/h
                emergencies.append(EmergencyEvent(
                    vehicle_id=vehicle_id,
                    event_type="high_speed",
                    level=EmergencyLevel.HIGH,
                    message=f"Excessive speed detected: {speed:.1f} m/s",
                    timestamp=current_time
                ))

            # System failure detection
            if chassis.get("engine_rpm", 0) == 0 and chassis.get("speed_mps", 0) > 1:
                emergencies.append(EmergencyEvent(
                    vehicle_id=vehicle_id,
                    event_type="system_failure",
                    level=EmergencyLevel.CRITICAL,
                    message="Engine failure while moving detected",
                    timestamp=current_time
                ))

        elif channel == "localization" and "localization" in data:
            loc = data["localization"]
            x, y = loc.get("position_x", 0), loc.get("position_y", 0)

            # Geofence violation
            if abs(x) > 200 or abs(y) > 200:  # 200m radius
                emergencies.append(EmergencyEvent(
                    vehicle_id=vehicle_id,
                    event_type="geofence_violation",
                    level=EmergencyLevel.MEDIUM,
                    message=f"Vehicle outside authorized area: ({x:.1f}, {y:.1f})",
                    timestamp=current_time,
                    location=(x, y)
                ))

        return emergencies

    async def handle_collision(self, event: EmergencyEvent):
        print(f"🚨 COLLISION ALERT: {event.message}")

        # Immediate stop command
        await self.send_emergency_stop(event.vehicle_id)

        # Activate emergency lights and horn
        await self.send_emergency_control(event.vehicle_id, {
            "emergency_light": True,
            "horn": True,
            "parking_brake": True
        })

        # Notify emergency services
        await self.notify_emergency_services(event)

    async def handle_system_failure(self, event: EmergencyEvent):
        print(f"⚠️ SYSTEM FAILURE: {event.message}")

        # Gradual stop with hazard lights
        await self.send_emergency_control(event.vehicle_id, {
            "brake": 0.5,
            "emergency_light": True,
            "throttle": 0.0
        })

        # Notify maintenance team
        await self.notify_maintenance_team(event)

    async def handle_high_speed(self, event: EmergencyEvent):
        print(f"🏎️ SPEED VIOLATION: {event.message}")

        # Send speed reduction command
        await self.send_emergency_control(event.vehicle_id, {
            "speed": 10.0,  # Reduce to 10 m/s
            "throttle": 0.1
        })

        # Log violation
        await self.log_violation(event)

    async def handle_geofence_violation(self, event: EmergencyEvent):
        print(f"🗺️ GEOFENCE VIOLATION: {event.message}")

        # Send return-to-base command
        await self.send_return_to_base(event.vehicle_id, event.location)

        # Alert security team
        await self.notify_security_team(event)

    async def handle_communication_lost(self, event: EmergencyEvent):
        print(f"📡 COMMUNICATION LOST: {event.message}")

        # This would typically trigger a search procedure
        await self.initiate_vehicle_search(event.vehicle_id)

    async def handle_low_battery(self, event: EmergencyEvent):
        print(f"🔋 LOW BATTERY: {event.message}")

        # Send to nearest charging station
        await self.send_to_charging_station(event.vehicle_id)

    async def handle_manual_emergency(self, event: EmergencyEvent):
        print(f"🆘 MANUAL EMERGENCY: {event.message}")

        # Immediate stop and full emergency response
        await self.send_emergency_stop(event.vehicle_id)
        await self.notify_emergency_services(event)

    async def send_emergency_stop(self, vehicle_id: str):
        if vehicle_id in self.vehicle_websockets:
            websocket = self.vehicle_websockets[vehicle_id]

            stop_command = {
                "id": f"emergency-stop-{time.time()}",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "send_control",
                "data": {
                    "throttle": 0.0,
                    "speed": 0.0,
                    "brake": 1.0,
                    "parking_brake": True,
                    "emergency_light": True,
                    "horn": True
                }
            }

            try:
                await websocket.send(json.dumps(stop_command))
                print(f"✅ Emergency stop sent to {vehicle_id}")
            except Exception as e:
                print(f"❌ Failed to send emergency stop to {vehicle_id}: {e}")

    async def send_emergency_control(self, vehicle_id: str, control_data: dict):
        if vehicle_id in self.vehicle_websockets:
            websocket = self.vehicle_websockets[vehicle_id]

            control_command = {
                "id": f"emergency-ctrl-{time.time()}",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "send_control",
                "data": control_data
            }

            try:
                await websocket.send(json.dumps(control_command))
                print(f"✅ Emergency control sent to {vehicle_id}: {control_data}")
            except Exception as e:
                print(f"❌ Failed to send emergency control to {vehicle_id}: {e}")

    async def notify_emergency_services(self, event: EmergencyEvent):
        # In a real system, this would contact actual emergency services
        print(f"📞 NOTIFYING EMERGENCY SERVICES")
        print(f"   Vehicle: {event.vehicle_id}")
        print(f"   Emergency: {event.event_type}")
        print(f"   Level: {event.level.value}")
        print(f"   Location: {event.location}")
        print(f"   Time: {datetime.fromtimestamp(event.timestamp)}")

        # Simulate emergency service notification
        await asyncio.sleep(1)
        print("✅ Emergency services notified")

    async def notify_maintenance_team(self, event: EmergencyEvent):
        print(f"🔧 NOTIFYING MAINTENANCE TEAM: {event.message}")
        # Implementation would send actual notifications

    async def notify_security_team(self, event: EmergencyEvent):
        print(f"🔒 NOTIFYING SECURITY TEAM: {event.message}")
        # Implementation would send actual notifications

    async def log_violation(self, event: EmergencyEvent):
        print(f"📝 LOGGING VIOLATION: {event.message}")
        # Implementation would log to database

    async def send_return_to_base(self, vehicle_id: str, current_location: tuple):
        print(f"🏠 SENDING {vehicle_id} BACK TO BASE from {current_location}")
        # Implementation would calculate route back to base

    async def initiate_vehicle_search(self, vehicle_id: str):
        print(f"🔍 INITIATING SEARCH FOR {vehicle_id}")
        # Implementation would start search procedures

    async def send_to_charging_station(self, vehicle_id: str):
        print(f"⚡ DIRECTING {vehicle_id} TO CHARGING STATION")
        # Implementation would find nearest charging station

    async def process_emergency(self, event: EmergencyEvent):
        # Add to active emergencies
        self.active_emergencies.append(event)

        # Get handler for this emergency type
        handler = self.emergency_handlers.get(event.event_type)
        if handler:
            try:
                await handler(event)
            except Exception as e:
                print(f"❌ Error handling emergency {event.event_type}: {e}")
        else:
            print(f"⚠️ No handler for emergency type: {event.event_type}")

    def register_vehicle_websocket(self, vehicle_id: str, websocket):
        self.vehicle_websockets[vehicle_id] = websocket

    def unregister_vehicle_websocket(self, vehicle_id: str):
        if vehicle_id in self.vehicle_websockets:
            del self.vehicle_websockets[vehicle_id]

    async def monitor_vehicle(self, vehicle_id: str, uri: str):
        try:
            async with websockets.connect(uri) as websocket:
                self.register_vehicle_websocket(vehicle_id, websocket)

                # Connect and subscribe
                await websocket.send(json.dumps({
                    "id": f"emergency-{vehicle_id}-connect",
                    "timestamp": time.time(),
                    "version": "2.0.0",
                    "type": "request",
                    "action": "connect"
                }))

                await websocket.recv()

                await websocket.send(json.dumps({
                    "id": f"emergency-{vehicle_id}-sub",
                    "timestamp": time.time(),
                    "version": "2.0.0",
                    "type": "request",
                    "action": "subscribe",
                    "data": {
                        "subscription_id": f"emergency-{vehicle_id}",
                        "channels": ["chassis", "localization", "control"],
                        "frequency": 20,  # High frequency for emergency detection
                        "priority": "critical"
                    }
                }))

                print(f"🚨 Emergency monitoring started for {vehicle_id}")

                # Monitor for emergencies
                async for message in websocket:
                    data = json.loads(message)

                    if data.get("type") == "data":
                        channel = data.get("channel")
                        vehicle_data = data.get("data", {})

                        # Detect emergencies
                        emergencies = self.detect_emergency(vehicle_id, channel, vehicle_data)

                        # Process any detected emergencies
                        for emergency in emergencies:
                            await self.process_emergency(emergency)

        except Exception as e:
            print(f"❌ Emergency monitoring error for {vehicle_id}: {e}")

            # Communication lost is an emergency itself
            comm_lost_event = EmergencyEvent(
                vehicle_id=vehicle_id,
                event_type="communication_lost",
                level=EmergencyLevel.HIGH,
                message=f"Lost communication with vehicle: {e}",
                timestamp=time.time()
            )
            await self.process_emergency(comm_lost_event)

        finally:
            self.unregister_vehicle_websocket(vehicle_id)

async def emergency_response_demo():
    emergency_system = EmergencyResponseSystem()

    # Monitor multiple vehicles
    vehicles = [
        {"id": "EMERGENCY_UNIT_001", "uri": "ws://localhost:8080/ws"},
        {"id": "EMERGENCY_UNIT_002", "uri": "ws://localhost:8080/ws"},
    ]

    # Create monitoring tasks
    monitoring_tasks = []
    for vehicle in vehicles:
        task = asyncio.create_task(
            emergency_system.monitor_vehicle(vehicle["id"], vehicle["uri"])
        )
        monitoring_tasks.append(task)

    # Emergency status reporter
    async def emergency_status_reporter():
        while True:
            active_count = len(emergency_system.active_emergencies)
            if active_count > 0:
                print(f"\n🚨 ACTIVE EMERGENCIES: {active_count}")
                for i, emergency in enumerate(emergency_system.active_emergencies[-5:]):  # Show last 5
                    print(f"  {i+1}. [{emergency.level.value.upper()}] {emergency.vehicle_id}: {emergency.message}")
            else:
                print("\n✅ All systems normal - No active emergencies")

            await asyncio.sleep(15)  # Report every 15 seconds

    status_task = asyncio.create_task(emergency_status_reporter())

    try:
        await asyncio.gather(*monitoring_tasks, status_task)
    except KeyboardInterrupt:
        print("\n🛑 Emergency response system shutting down...")

        # Cancel all tasks
        for task in monitoring_tasks + [status_task]:
            task.cancel()

if __name__ == "__main__":
    asyncio.run(emergency_response_demo())
```

## Performance Examples

### Example 11: High-Frequency Data Streaming

```python
#!/usr/bin/env python3
"""
High-performance data streaming example with optimizations
"""

import asyncio
import json
import websockets
import time
import statistics
from collections import deque
from typing import Deque, Dict
import orjson  # Faster JSON library

class HighPerformanceClient:
    def __init__(self, uri: str):
        self.uri = uri
        self.websocket = None
        self.stats = {
            "messages_received": 0,
            "bytes_received": 0,
            "latencies": deque(maxlen=1000),  # Keep last 1000 latency measurements
            "start_time": time.time()
        }
        self.message_buffer: Deque[dict] = deque(maxlen=10000)  # Buffer for processing

    async def connect_high_frequency(self):
        # Use orjson for faster JSON processing
        extra_headers = {
            "User-Agent": "Apollo-HighPerf-Client/1.0"
        }

        async with websockets.connect(
            self.uri,
            extra_headers=extra_headers,
            max_size=2**20,  # 1MB max message size
            max_queue=100,   # Buffer up to 100 messages
            ping_interval=10,
            ping_timeout=5
        ) as websocket:
            self.websocket = websocket

            # Connect
            await websocket.send(orjson.dumps({
                "id": "perf-connect",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "connect"
            }).decode())

            await websocket.recv()

            # Subscribe with high frequency
            await websocket.send(orjson.dumps({
                "id": "perf-sub",
                "timestamp": time.time(),
                "version": "2.0.0",
                "type": "request",
                "action": "subscribe",
                "data": {
                    "subscription_id": "high-perf",
                    "channels": ["chassis", "localization"],
                    "frequency": 100,  # 100 Hz
                    "buffer_size": 5000,
                    "priority": "critical"
                }
            }).decode())

            # Start processing task
            process_task = asyncio.create_task(self.process_messages())
            stats_task = asyncio.create_task(self.print_stats())

            try:
                # Receive messages
                async for message in websocket:
                    receive_time = time.time()

                    try:
                        # Use orjson for faster parsing
                        data = orjson.loads(message)

                        # Calculate latency if timestamp is available
                        if "timestamp" in data:
                            latency = receive_time - data["timestamp"]
                            self.stats["latencies"].append(latency)

                        # Update stats
                        self.stats["messages_received"] += 1
                        self.stats["bytes_received"] += len(message)

                        # Add to buffer for processing
                        if len(self.message_buffer) < self.message_buffer.maxlen:
                            self.message_buffer.append(data)
                        else:
                            # Buffer full, drop oldest message
                            self.message_buffer.popleft()
                            self.message_buffer.append(data)

                    except Exception as e:
                        print(f"Error processing message: {e}")

            finally:
                process_task.cancel()
                stats_task.cancel()

    async def process_messages(self):
        """Process messages from buffer in batches for better performance"""
        while True:
            if self.message_buffer:
                batch_size = min(100, len(self.message_buffer))
                batch = []

                for _ in range(batch_size):
                    if self.message_buffer:
                        batch.append(self.message_buffer.popleft())

                if batch:
                    await self.process_batch(batch)

            await asyncio.sleep(0.01)  # 10ms processing interval

    async def process_batch(self, batch: list):
        """Process a batch of messages efficiently"""
        chassis_data = []
        localization_data = []

        for message in batch:
            if message.get("type") == "data":
                channel = message.get("channel")
                data = message.get("data", {})

                if channel == "chassis" and "chassis" in data:
                    chassis_data.append(data["chassis"])
                elif channel == "localization" and "localization" in data:
                    localization_data.append(data["localization"])

        # Process chassis batch
        if chassis_data:
            await self.process_chassis_batch(chassis_data)

        # Process localization batch
        if localization_data:
            await self.process_localization_batch(localization_data)

    async def process_chassis_batch(self, chassis_batch: list):
        """Efficiently process chassis data batch"""
        speeds = [c.get("speed_mps", 0) for c in chassis_batch]
        if speeds:
            avg_speed = statistics.mean(speeds)
            max_speed = max(speeds)

            # Only print if significant change
            if max_speed > 10 or avg_speed > 5:
                print(f"📊 Chassis batch: avg_speed={avg_speed:.2f}, max_speed={max_speed:.2f}")

    async def process_localization_batch(self, loc_batch: list):
        """Efficiently process localization data batch"""
        positions = [(l.get("position_x", 0), l.get("position_y", 0)) for l in loc_batch]
        if positions:
            # Calculate movement
            if len(positions) > 1:
                start_pos = positions[0]
                end_pos = positions[-1]
                distance = ((end_pos[0] - start_pos[0])**2 + (end_pos[1] - start_pos[1])**2)**0.5

                if distance > 1:  # Only print if moved more than 1m
                    print(f"📍 Location batch: moved {distance:.2f}m from {start_pos} to {end_pos}")

    async def print_stats(self):
        """Print performance statistics"""
        while True:
            await asyncio.sleep(5)  # Print every 5 seconds

            elapsed = time.time() - self.stats["start_time"]
            msg_rate = self.stats["messages_received"] / elapsed
            byte_rate = self.stats["bytes_received"] / elapsed / 1024  # KB/s

            latency_stats = ""
            if self.stats["latencies"]:
                avg_latency = statistics.mean(self.stats["latencies"]) * 1000  # ms
                max_latency = max(self.stats["latencies"]) * 1000  # ms
                latency_stats = f", Latency: avg={avg_latency:.1f}ms max={max_latency:.1f}ms"

            buffer_usage = len(self.message_buffer)

            print(f"⚡ Performance: {msg_rate:.1f} msg/s, {byte_rate:.1f} KB/s, "
                  f"Buffer: {buffer_usage}/10000{latency_stats}")

async def high_performance_demo():
    client = HighPerformanceClient("ws://localhost:8080/ws")

    try:
        await client.connect_high_frequency()
    except KeyboardInterrupt:
        print("\n🛑 High performance demo stopped")

if __name__ == "__main__":
    asyncio.run(high_performance_demo())
```

---

These examples cover a wide range of use cases from basic connection testing to complex fleet management and emergency response systems. Each example demonstrates different aspects of the Apollo WebSocket Bridge API and can serve as a starting point for your specific application needs.

For production use, consider:

1. **Error Handling**: Add comprehensive error handling and retry logic
2. **Authentication**: Implement proper authentication mechanisms
3. **Logging**: Add structured logging for debugging and monitoring
4. **Configuration**: Use configuration files for endpoints, credentials, etc.
5. **Testing**: Write unit and integration tests for your implementations
6. **Documentation**: Document your specific use case and customizations

Refer to the [API Reference](API_REFERENCE.md) for detailed information about all available endpoints and message formats.