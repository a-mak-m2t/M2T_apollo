<div align="center">

<h1>
  <a href="#"><img src="docs/images/logo.jpg" width="100%"/></a>
</h1>

[English](README.md) | [中文](README.zh-cn.md) | [한국어](README.ko.md) | [日本語](README.ja.md)

<p>
  <a href="https://github.com/wheelos/apollo-hk/actions/workflows/ci.yml?query=main" alt="GitHub Actions">
    <img src="https://img.shields.io/github/actions/workflow/status/wheelos/apollo-hk/ci.yml?branch=main" />
  </a>
  <a href="https://github.com/wheelos/apollo-hk/blob/main/LICENSE" alt="License">
    <img src="https://img.shields.io/github/license/wheelos/apollo-hk" />
  </a>
</p>

**Apollo-HK: Autonomous Driving Hacker Kit**

</div>

### 🧬 Project Yang

> Cool! This is your ticket to rewriting urban mobility. In **Python**, You become the digital architects of tomorrow’s rules of the road.

**Apollo-HK** is an edutainment toolkit built for middle and high schoolers. It wields Python + powerful viz libs to unpack the guts of autonomous driving—from raw sensor input to real-time decisions. We focus on **Hong Kong’s wild mix** of steep hills, dense traffic, and custom signal logic to deliver visual, hands-on, staged modules.

### 🛠️ The Feature Matrix: Hack Your Ride

#### 1. 💡 Illumination Awareness: See the Light!

| Sub-Module              | Difficulty | What's the Hack?                                                                                                    |
| :---------------------- | :--------: | :------------------------------------------------------------------------------------------------------------------ |
| 1.1 Basic Auto-Lighting |    Easy    | Simple threshold judgment on ambient light intensity for basic activation.                                          |
| 1.2 Hysteresis Lighting |   Medium   | Implement time-series analysis and hysteresis logic to prevent light-flickering under quick shadows (like bridges). |

#### 2. ⛰️ Incline Mastery: Conquer Gravity!

| Sub-Module          | Difficulty | What's the Hack?                                                                                                  |
| :------------------ | :--------: | :---------------------------------------------------------------------------------------------------------------- |
| 2.0 Hill Start/Stop | Difficult  | Analyze vehicle dynamics and implement torque compensation to achieve zero rollback on steep hills ($>15^\circ$). |

#### 3. 🐍 Track Geometry: Perfect the Curve!

| Sub-Module                            | Difficulty | What's the Hack?                                                                                                   |
| :------------------------------------ | :--------: | :----------------------------------------------------------------------------------------------------------------- |
| 3.1 S-Curve Driving Practice          |   Medium   | Implement path tracking (e.g., Pure Pursuit) by extracting geometric data from a virtual HD Map.                   |
| 3.2 S-Curve Curvature Tuning (Python) | Difficult  | Tune the curvature parameter $\kappa$ (Kappa) to optimize the smoothness and speed profile for S-Bends.            |
| 3.3 Vehicle Steering Control (Python) |   Medium   | Use the `python-can` library to simulate CAN message sending, taking direct control of the virtual steering wheel. |

#### 4. 🚦 Signal Decryptor: Break the Code!

| Sub-Module                                  | Difficulty | What's the Hack?                                                                                         |
| :------------------------------------------ | :--------: | :------------------------------------------------------------------------------------------------------- |
| 4.1 Color/Pattern Recognition               |   Medium   | Use OpenCV to identify Hong Kong's specific light patterns (circles, arrows, human figures).             |
| 4.2 Stop Line Distance Calibration (Python) | Difficult  | Fine-tune the braking distance model to ensure precise stops within $\pm 10 \text{cm}$ of the stop line. |
| 4.3 Multi-Lane Signal Recognition           | Difficult  | Implement Multi-Target Tracking (MTT) to ensure the vehicle only obeys the signal for its current lane.  |

#### 5. 🚗 Collision Matrix: Stay Safe!

| Sub-Module                        | Difficulty | What's the Hack?                                                                                                      |
| :-------------------------------- | :--------: | :-------------------------------------------------------------------------------------------------------------------- |
| 5.1 Vehicle Distance Estimation   |   Medium   | Use triangulation/visual odometry to stream and visualize real-time distance data to the vehicle ahead.               |
| 5.2 Auto-Deceleration/Lane Change | Difficult  | Implement Model Predictive Control (MPC) for smooth braking and use Time Headway logic for safe overtaking decisions. |

#### 6. 🚶 Digital Courtesy: Mind the Pedestrians!

| Sub-Module                                | Difficulty | What's the Hack?                                                                                                 |
| :---------------------------------------- | :--------: | :--------------------------------------------------------------------------------------------------------------- |
| 6.1 Human Detection                       |   Medium   | Integrate a streamlined YOLO model for high-frame-rate, real-time pedestrian detection.                          |
| 6.2 Distance Calculation & Emergency Stop | Difficult  | Map 3D pedestrian coordinates to the 2D image plane and implement a dynamic safety buffer for emergency braking. |

#### 7/8. 🅿️ Spatial Magician: Master the Park!

> The Optimization: Our parking algorithms introduce a Cost Function to teach the vehicle to choose the easiest and safest spot—prioritizing minimal maneuvers and the shortest/safest path.

| Sub-Module                         | Difficulty | What's the Hack?                                                                                              |
| :--------------------------------- | :--------: | :------------------------------------------------------------------------------------------------------------ |
| 7.1 Auto-Parking (L-Type)          |   Medium   | Simple geometric and reverse path planning for perpendicular parking.                                         |
| 7.2 Auto-Parking (S-Type/Parallel) | Difficult  | Use the Hybrid A\* algorithm for complex parallel parking, including obstacle avoidance and multi-step turns. |
| 8.0 Reverse Parking (L-Type)       |   Medium   | Implement sensor fusion for millimeter-level accuracy during the backing maneuver.                            |

### 💻 Quick Start: Booting Up Yang

Ready to roll? Get the environment set up and execute your first command.

#### Environment Setup (Prerequisite Matrix)

```bash
# 0. Clone the Core Repository
git clone https://github.com/wheelos/apollo-hk
cd apollo-hk

chmod +x setup.sh
./setup.sh
```

#### Docker

Follow the DockerGuide.md; If you use the setup.sh to pull the images, skip the first step for building the images.

#### Example: Engaging the Signal Decryptor (4.1)

See how your code deciphers different traffic light patterns in real-time\!

```bash
python 4_traffic_light/4_1_pattern_recognition.py
```

### 💡 What's Next? (The Roadmap)

You've successfully activated the Project Yang! Which of the modules above is calling to you? Would you like to **deep-dive into the source code structure** of the **Incline Mastery (2.0)** module, or perhaps begin setting up the **real-time simulation environment**?
