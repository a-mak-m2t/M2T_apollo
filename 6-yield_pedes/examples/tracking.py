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

import cv2
import argparse
import sys
from collections import defaultdict
import numpy as np

from lib.trackers.yolo_tracker import YoloTracker
from lib.data_models import Track


def main():
    """
    Main function: Demonstrates how to call the wrapped YoloTracker and visualize the tracking paths.
    Parses a command-line argument for the video path.
    """
    # --- 1. Setup Command-Line Argument Parser ---
    parser = argparse.ArgumentParser(
        description="Run the YoloTracker on a video file and visualize the results."
    )
    parser.add_argument(
        "--video",
        type=str,
        default="video.mp4",
        help="Path to the input video file (default: video.mp4)",
    )
    args = parser.parse_args()

    # --- 2. Initialize YoloTracker ---
    print("Initializing YoloTracker...")
    try:
        tracker = YoloTracker(model_path="yolov8n.pt")
    except Exception as e:
        print(f"Error loading YOLO model: {e}", file=sys.stderr)
        print(
            "Please ensure 'ultralytics' is installed (`pip install ultralytics`) and the model file is accessible.",
            file=sys.stderr,
        )
        sys.exit(1)

    # --- 3. Video and Track History Setup ---
    track_history = defaultdict(lambda: [])
    video_path = args.video  # Use the path from command-line arguments

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Cannot open video file '{video_path}'", file=sys.stderr)
        sys.exit(1)

    # --- 4. Main Video Processing Loop ---
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Video ended or failed to read frame.")
            break

        # --- Core Step: Call the YoloTracker's track method ---
        active_tracks: list[Track] = tracker.track(frame)

        # Create a copy to draw visualization results
        annotated_frame = frame.copy()

        # --- 5. Visualize Tracking Results and History Path ---
        if active_tracks:
            for track_obj in active_tracks:
                box = track_obj.box
                track_id = track_obj.track_id

                # a. Draw Bounding Box and Label
                cv2.rectangle(
                    annotated_frame, (box.x1, box.y1), (box.x2, box.y2), (0, 255, 0), 2
                )
                label = f"ID:{track_id} {track_obj.class_name}"
                cv2.putText(
                    annotated_frame,
                    label,
                    (box.x1, box.y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                )

                # b. Update and Draw History Path
                center_x = (box.x1 + box.x2) // 2
                center_y = (box.y1 + box.y2) // 2
                history = track_history[track_id]
                history.append((float(center_x), float(center_y)))

                if len(history) > 30:
                    history.pop(0)

                points = np.array(history, dtype=np.int32).reshape((-1, 1, 2))
                cv2.polylines(
                    annotated_frame,
                    [points],
                    isClosed=False,
                    color=(230, 230, 230),
                    thickness=2,
                )

        # --- 6. Display Result ---
        cv2.imshow("YOLOv8 Tracker with Custom Wrapper", annotated_frame)

        # Press 'q' to exit the loop
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # --- 7. Resource Cleanup ---
    cap.release()
    cv2.destroyAllWindows()
    print("Video processing finished, resources released.")


if __name__ == "__main__":
    main()
