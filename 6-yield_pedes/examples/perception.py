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

# Created Date: 2025-10-12
# Author: daohu527

import cv2
import argparse
from collections import defaultdict
import numpy as np
import sys

from lib.config import CAMERA_PARAMS, KNOWN_OBJECT_DIMS
from lib.depth_estimators.pinhole import PinholeDepthEstimator
from lib.processor import Processor

from lib.trackers.yolo_tracker import YoloTracker
from lib.detectors.yolo import YoloDetector
from lib.trackers.sort import SortTracker


def run_pipeline(processor: Processor, video_path: str):
    """
    Receives a configured Processor instance and runs the perception and
    visualization pipeline on the specified video.
    """
    track_history = defaultdict(lambda: [])
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video file at '{video_path}'")
        return

    print("Processing video frames...")
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("End of video or failed to read frame.")
            break

        # Core step: Process the frame using the configured Processor.
        # The calling convention is identical regardless of the internal mode.
        tracked_objects = processor.process_frame(frame)

        annotated_frame = frame.copy()

        # --- Visualize Results and Trajectories ---
        if tracked_objects:
            for obj in tracked_objects:
                box, track_id = obj.box, obj.track_id

                # Draw bounding box
                cv2.rectangle(
                    annotated_frame, (box.x1, box.y1), (box.x2, box.y2), (0, 255, 0), 2
                )

                # Prepare label text
                distance_str = (
                    f"{obj.estimated_distance_m:.2f}m"
                    if obj.estimated_distance_m and obj.estimated_distance_m > 0
                    else ""
                )
                label = f"ID:{track_id} {obj.class_name} {distance_str}"
                cv2.putText(
                    annotated_frame,
                    label,
                    (box.x1, box.y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                )

                # Draw trajectory
                center_x, center_y = (box.x1 + box.x2) // 2, (box.y1 + box.y2) // 2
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

        cv2.imshow("Perception Pipeline", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # --- Cleanup ---
    cap.release()
    cv2.destroyAllWindows()
    print("Video processing finished and resources released.")


def main():
    """
    The main function to configure and launch the perception system.
    Parses command-line arguments to select the mode and video source.
    """
    parser = argparse.ArgumentParser(
        description="Run the perception pipeline with different tracking modes.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--video",
        type=str,
        default="video.mp4",
        help="Path to the input video file (default: video.mp4)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="integrated",
        choices=["integrated", "separated"],
        help=(
            "Set the processing mode:\n"
            "'integrated': Use YoloTracker for combined detection and tracking.\n"
            "'separated': Use YoloDetector and SortTracker as distinct components."
        ),
    )
    args = parser.parse_args()

    # --- Shared Component Initialization ---
    try:
        depth_estimator = PinholeDepthEstimator(
            focal_length_px=CAMERA_PARAMS["focal_length_px"],
            known_object_dims=KNOWN_OBJECT_DIMS,
        )
    except Exception as e:
        print(f"Error initializing PinholeDepthEstimator: {e}", file=sys.stderr)
        sys.exit(1)

    # --- Configure and Build Processor Based on Mode ---
    processor = None
    print(f"--- Configuring mode: '{args.mode}' ---")

    try:
        if args.mode == "integrated":
            integrated_tracker = YoloTracker(model_path="yolov8n.pt")
            processor = Processor.from_integrated_component(
                detector_tracker=integrated_tracker, depth_estimator=depth_estimator
            )

        elif args.mode == "separated":
            detector = YoloDetector(model_path="yolov8n.pt")
            tracker = SortTracker()
            processor = Processor.from_separated_components(
                detector=detector, tracker=tracker, depth_estimator=depth_estimator
            )

    except Exception as e:
        print(f"Error configuring '{args.mode}' mode: {e}", file=sys.stderr)
        print(
            "Please ensure 'ultralytics' and 'sort-py' are installed and model files are accessible.",
            file=sys.stderr,
        )
        sys.exit(1)

    if processor:
        print("System assembled and ready.")
        run_pipeline(processor, args.video)
    else:
        # This case should not be reached due to argument choices, but it's good practice
        print(f"Error: Unknown mode '{args.mode}'.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
