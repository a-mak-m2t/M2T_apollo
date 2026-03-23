# Apollo-HK examples

A simple and modular perception pipeline for object detection, tracking, and depth estimation.

## Quickstart

### 1. Installation

Clone the repository and install the required packages.

```bash
git clone https://github.com/wheelos/apollo-hk.git
cd apollo-hk
pip install -e .
```

### 2. Run Examples

#### **Detection & Tracking**

This example identifies and tracks objects in a video.

```bash
python3 examples/tracking.py --video path/to/your/video.mp4
```

#### **Full Perception**

This example detects, tracks, and estimates the distance to objects.

```bash
python3 examples/perception.py --video path/to/your/video.mp4
```
