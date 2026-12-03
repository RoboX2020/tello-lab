"""human_follow.py

Demo: Track a human (person) with the Tello-Edu camera and make the drone follow the person.

The script works as follows:
1.  Connect to the drone via the `FlyTello` context manager (same library you used for the demo scripts).
2.  Turn the video stream on - the Tello streams UDP video on port 11111.
3.  Grab frames with OpenCV (`cv2.VideoCapture('udp://@0.0.0.0:11111')`).
4.  Run MobileNet SSD v2 person detection via OpenCV DNN.
5.  Pick the **largest** detection (closest person) and compute its center.
6.  Compare the center X-coordinate to the frame centre.
    * If the person is left of centre -> send a small yaw left command.
    * If the person is right of centre -> send a yaw right command.
7.  Use the width of the bounding box as a proxy for distance:
    * Too small -> move forward.
    * Too large -> move backward.
    * Within a tolerance -> hover.
8.  Press **q** to quit - the script will safely land the drone.

**Prerequisites** (already installed in the workspace):
- `opencv-python` (installed via the `djitellopy` dependency install)
- `fly_tello` library (the custom Tello-Edu SDK you already have)
- SSD MobileNet v2 model files (in ssd_mobilenet_v2_coco_2018_03_29/)
- A powered-on Tello-Edu connected to the same Wi-Fi network as your Mac.

Run the demo with:
```bash
cd "/Users/dr.arora/tello edu"
venv/bin/python human_follow.py
```
"""

import cv2
import time
import sys
import os
import numpy as np

# Add the TelloEduSwarmSearch directory to the Python path so we can import fly_tello
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "TelloEduSwarmSearch"))

from fly_tello import FlyTello

# ---------------------------------------------------------------------------
# Configuration - adjust these values for your environment
# ---------------------------------------------------------------------------
# Serial number of the Tello you want to control. Replace with your own SN.
TELLO_SERIAL = "0TQ3XXXXXXXXXX"
# Desired width of the person bounding box (in pixels) when the drone is at the
# preferred following distance. Tune experimentally - 120-150 works for a
# typical 720p stream at ~1 m distance.
TARGET_WIDTH = 130
# Tolerance around TARGET_WIDTH (± pixels) before we consider the distance OK.
WIDTH_TOLERANCE = 30
# How many pixels away from the frame centre before we start yawing.
X_TOLERANCE = 30
# Step size for each command - small values keep the motion smooth.
YAW_STEP = 10   # degrees per command
MOVE_STEP = 20  # cm per command
# Minimum confidence for person detection (0.0 - 1.0).
DETECTION_CONFIDENCE = 0.5
# ---------------------------------------------------------------------------

# Path to the SSD MobileNet v2 model files (relative to this script).
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PB = os.path.join(SCRIPT_DIR, "ssd_mobilenet_v2_coco_2018_03_29", "frozen_inference_graph.pb")
MODEL_PBTXT = os.path.join(SCRIPT_DIR, "ssd_mobilenet_v2_coco_2018_03_29.pbtxt")

# COCO class ID for "person" is 1.
PERSON_CLASS_ID = 1


def main():
    # Load the DNN model once, before connecting to the drone.
    if not os.path.isfile(MODEL_PB) or not os.path.isfile(MODEL_PBTXT):
        print("[human_follow] ERROR: MobileNet SSD model files not found.")
        print("  Expected:")
        print("   ", MODEL_PB)
        print("   ", MODEL_PBTXT)
        return
    net = cv2.dnn.readNetFromTensorflow(MODEL_PB, MODEL_PBTXT)
    print("[human_follow] MobileNet SSD model loaded.")

    # Initialise the drone and start the video stream
    with FlyTello([TELLO_SERIAL]) as fly:
        print("[human_follow] Turning video stream on ...")
        fly.streamon()

        # Give the Tello a moment to start streaming before we open the capture.
        time.sleep(2)

        # The Tello streams UDP video on port 11111. OpenCV can read directly.
        cap = cv2.VideoCapture("udp://@0.0.0.0:11111", cv2.CAP_FFMPEG)
        if not cap.isOpened():
            raise RuntimeError("Failed to open video stream - are you on the Tello's Wi-Fi?")

        # Warmup: skip initial corrupt h264 frames (PPS/SPS not yet received).
        print("[human_follow] Waiting for valid video frames ...")
        warmup_start = time.time()
        warmup_ok = False
        while time.time() - warmup_start < 10:  # up to 10 seconds
            ret, frame = cap.read()
            if ret and frame is not None and frame.size > 0:
                warmup_ok = True
                break
            time.sleep(0.1)
        if not warmup_ok:
            print("[human_follow] Could not get a valid frame in 10 s - exiting.")
            fly.streamoff()
            cap.release()
            return

        frame_h, frame_w = frame.shape[:2]
        frame_center_x = frame_w // 2
        print(f"[human_follow] Stream ready ({frame_w}x{frame_h}).")

        # Take off before entering the control loop!
        print("[human_follow] Taking off ...")
        fly.takeoff()
        time.sleep(2)  # let it stabilise after takeoff

        print("[human_follow] Following – press 'q' in the video window to quit.")

        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                # Occasionally a frame is lost over UDP - just skip it.
                continue

            # --- Person detection via DNN ----------------------------------------
            blob = cv2.dnn.blobFromImage(frame, size=(300, 300), swapRB=True, crop=False)
            net.setInput(blob)
            detections = net.forward()

            # detections shape: [1, 1, N, 7]
            # Each detection: [batch_id, class_id, confidence, x1, y1, x2, y2]
            best = None  # (x, y, w, h, confidence)
            for i in range(detections.shape[2]):
                class_id = int(detections[0, 0, i, 1])
                confidence = float(detections[0, 0, i, 2])
                if class_id == PERSON_CLASS_ID and confidence >= DETECTION_CONFIDENCE:
                    x1 = int(detections[0, 0, i, 3] * frame_w)
                    y1 = int(detections[0, 0, i, 4] * frame_h)
                    x2 = int(detections[0, 0, i, 5] * frame_w)
                    y2 = int(detections[0, 0, i, 6] * frame_h)
                    w = x2 - x1
                    h = y2 - y1
                    area = w * h
                    if best is None or area > best[2] * best[3]:
                        best = (x1, y1, w, h, confidence)

            if best is not None:
                (x, y, w, h, conf) = best
                # Draw bounding box & centre point for visual feedback.
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cx = x + w // 2
                cy = y + h // 2
                cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
                label = f"person {conf:.0%}"
                cv2.putText(frame, label, (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                # ---- Control logic ------------------------------------------------
                # Horizontal offset -> yaw adjustments
                offset_x = cx - frame_center_x
                if abs(offset_x) > X_TOLERANCE:
                    if offset_x < 0:
                        print("[human_follow] Yaw left")
                        fly.rotate_ccw(YAW_STEP)
                    else:
                        print("[human_follow] Yaw right")
                        fly.rotate_cw(YAW_STEP)

                # Width (size) -> forward/backward adjustments
                if w < TARGET_WIDTH - WIDTH_TOLERANCE:
                    print("[human_follow] Move forward")
                    fly.forward(MOVE_STEP)
                elif w > TARGET_WIDTH + WIDTH_TOLERANCE:
                    print("[human_follow] Move backward")
                    fly.back(MOVE_STEP)
                # else: within tolerance -> hover (do nothing)
                # -----------------------------------------------------------------

            # Show the frame with detection overlay.
            cv2.imshow("Human Follow (press q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Clean-up
        print("[human_follow] Landing and shutting down ...")
        fly.land()
        fly.streamoff()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
