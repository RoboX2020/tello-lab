"""color_follow.py

Demo: Track a brightly coloured object with the Tello-Edu camera and make the
drone follow it in real time.

Detection uses fast HSV colour thresholding (< 1 ms per frame) instead of a
neural network, and flight control uses the RC (joystick) interface so the
drone responds smoothly without waiting for each command to complete.

A settings window with trackbars lets you tune the HSV range live.

Default colour: **bright red**.  Hold up any red object (phone case, ball,
piece of paper) and the drone will yaw toward it and move forward/backward
to maintain a set distance.

Run:
    cd "/Users/dr.arora/tello edu"
    venv/bin/python color_follow.py
"""

import cv2
import time
import sys
import os
import numpy as np

# Add the TelloEduSwarmSearch directory to the Python path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "TelloEduSwarmSearch"))
from fly_tello import FlyTello

# ---------------------------------------------------------------------------
# Drone config
# ---------------------------------------------------------------------------
TELLO_SERIAL = "0TQ3XXXXXXXXXX"

# ---------------------------------------------------------------------------
# Colour tracking config  (HSV ranges for RED by default)
# Red wraps around H=0/180, so we use two ranges and OR them.
# ---------------------------------------------------------------------------
# Range 1: low reds (H ≈ 0-10)
H_LOW1, S_LOW1, V_LOW1 = 0, 120, 70
H_HIGH1, S_HIGH1, V_HIGH1 = 10, 255, 255
# Range 2: high reds (H ≈ 170-180)
H_LOW2, S_LOW2, V_LOW2 = 170, 120, 70
H_HIGH2, S_HIGH2, V_HIGH2 = 180, 255, 255

# Minimum contour area (pixels²) to count as a valid detection.
MIN_AREA = 800

# ---------------------------------------------------------------------------
# Control config
# ---------------------------------------------------------------------------
# How far (pixels) the object centre can be from the frame centre before we
# start correcting.  Expressed as a fraction of frame width/height.
DEAD_ZONE_X = 0.08   # ~8 % of frame width
DEAD_ZONE_Y = 0.10   # ~10 % of frame height

# Desired object width as a fraction of the frame width.
# When the object is at the right distance it occupies roughly this much.
TARGET_WIDTH_FRAC = 0.15
WIDTH_TOL_FRAC = 0.04

# RC speed caps (−100 … +100)
MAX_YAW = 40
MAX_FB = 30
MAX_UD = 25


def nothing(_):
    """Trackbar callback (no-op)."""
    pass


def create_trackbars():
    """Create an OpenCV window with HSV range trackbars for live tuning."""
    cv2.namedWindow("HSV Settings", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("HSV Settings", 400, 300)
    cv2.createTrackbar("H Low1",  "HSV Settings", H_LOW1,  180, nothing)
    cv2.createTrackbar("H High1", "HSV Settings", H_HIGH1, 180, nothing)
    cv2.createTrackbar("S Low",   "HSV Settings", S_LOW1,  255, nothing)
    cv2.createTrackbar("S High",  "HSV Settings", S_HIGH1, 255, nothing)
    cv2.createTrackbar("V Low",   "HSV Settings", V_LOW1,  255, nothing)
    cv2.createTrackbar("V High",  "HSV Settings", V_HIGH1, 255, nothing)
    cv2.createTrackbar("H Low2",  "HSV Settings", H_LOW2,  180, nothing)
    cv2.createTrackbar("H High2", "HSV Settings", H_HIGH2, 180, nothing)


def read_trackbars():
    """Read current trackbar values and return two HSV range tuples."""
    hl1 = cv2.getTrackbarPos("H Low1",  "HSV Settings")
    hh1 = cv2.getTrackbarPos("H High1", "HSV Settings")
    sl  = cv2.getTrackbarPos("S Low",   "HSV Settings")
    sh  = cv2.getTrackbarPos("S High",  "HSV Settings")
    vl  = cv2.getTrackbarPos("V Low",   "HSV Settings")
    vh  = cv2.getTrackbarPos("V High",  "HSV Settings")
    hl2 = cv2.getTrackbarPos("H Low2",  "HSV Settings")
    hh2 = cv2.getTrackbarPos("H High2", "HSV Settings")
    lower1 = np.array([hl1, sl, vl])
    upper1 = np.array([hh1, sh, vh])
    lower2 = np.array([hl2, sl, vl])
    upper2 = np.array([hh2, sh, vh])
    return lower1, upper1, lower2, upper2


def clamp(val, lo, hi):
    return max(lo, min(hi, int(val)))


def main():
    create_trackbars()

    with FlyTello([TELLO_SERIAL]) as fly:
        print("[color_follow] Turning video stream on ...")
        fly.streamon()
        time.sleep(2)

        cap = cv2.VideoCapture("udp://@0.0.0.0:11111", cv2.CAP_FFMPEG)
        if not cap.isOpened():
            raise RuntimeError("Failed to open video stream.")

        # Warmup — skip corrupt h264 frames
        print("[color_follow] Waiting for valid frames ...")
        warmup_start = time.time()
        frame = None
        while time.time() - warmup_start < 10:
            ret, frame = cap.read()
            if ret and frame is not None and frame.size > 0:
                break
            time.sleep(0.1)
        if frame is None:
            print("[color_follow] No valid frame received — exiting.")
            fly.streamoff()
            cap.release()
            return

        frame_h, frame_w = frame.shape[:2]
        cx_frame = frame_w // 2
        cy_frame = frame_h // 2
        print(f"[color_follow] Stream ready ({frame_w}x{frame_h}).")

        # Take off
        print("[color_follow] Taking off ...")
        fly.takeoff()
        time.sleep(2)
        print("[color_follow] Airborne — tracking colour.  Press 'q' to land.")

        prev_time = time.time()

        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                continue

            # --- HSV colour detection -------------------------------------------
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            lower1, upper1, lower2, upper2 = read_trackbars()
            mask1 = cv2.inRange(hsv, lower1, upper1)
            mask2 = cv2.inRange(hsv, lower2, upper2)
            mask = mask1 | mask2

            # Clean up the mask
            mask = cv2.erode(mask, None, iterations=2)
            mask = cv2.dilate(mask, None, iterations=2)

            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                           cv2.CHAIN_APPROX_SIMPLE)

            # RC defaults — hover
            yaw_rc = 0
            fb_rc = 0
            ud_rc = 0
            lr_rc = 0

            if contours:
                # Pick the largest contour
                c = max(contours, key=cv2.contourArea)
                area = cv2.contourArea(c)

                if area >= MIN_AREA:
                    x, y, w, h = cv2.boundingRect(c)
                    cx = x + w // 2
                    cy = y + h // 2

                    # Visual feedback
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

                    # --- Proportional control -----------------------------------
                    # Yaw: horizontal offset
                    err_x = (cx - cx_frame) / cx_frame  # −1 … +1
                    if abs(err_x) > DEAD_ZONE_X:
                        yaw_rc = clamp(err_x * MAX_YAW / 0.5, -MAX_YAW, MAX_YAW)

                    # Up/Down: vertical offset
                    err_y = (cy - cy_frame) / cy_frame  # −1 … +1 (positive = below centre)
                    if abs(err_y) > DEAD_ZONE_Y:
                        ud_rc = clamp(-err_y * MAX_UD / 0.5, -MAX_UD, MAX_UD)

                    # Forward/Back: object size
                    obj_frac = w / frame_w
                    if obj_frac < TARGET_WIDTH_FRAC - WIDTH_TOL_FRAC:
                        # Object too small → move forward
                        fb_rc = MAX_FB
                    elif obj_frac > TARGET_WIDTH_FRAC + WIDTH_TOL_FRAC:
                        # Object too large → move backward
                        fb_rc = -MAX_FB
                    # else hover

            # Send RC command (non-blocking!)
            fly.set_rc(lr_rc, fb_rc, ud_rc, yaw_rc)

            # FPS overlay
            now = time.time()
            fps = 1.0 / max(now - prev_time, 0.001)
            prev_time = now
            cv2.putText(frame, f"FPS: {fps:.0f}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            # Show the mask in a small inset for debugging
            mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            inset_h, inset_w = frame_h // 4, frame_w // 4
            mask_small = cv2.resize(mask_bgr, (inset_w, inset_h))
            frame[0:inset_h, frame_w - inset_w:frame_w] = mask_small

            cv2.imshow("Color Follow (press q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Stop RC and land
        fly.set_rc(0, 0, 0, 0)
        print("[color_follow] Landing ...")
        fly.land()
        fly.streamoff()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
