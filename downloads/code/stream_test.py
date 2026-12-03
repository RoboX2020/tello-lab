import cv2
import time
from djitellopy import Tello

drone = Tello()
drone.connect()
drone.streamon()
time.sleep(2)   # give the drone a moment to start streaming

cap = cv2.VideoCapture("udp://@0.0.0.0:11111", cv2.CAP_FFMPEG)

# Warmup: the first h264 frames arrive corrupt until the stream settles.
# Skip frames until a whole valid frame arrives (or 10 s pass).
start = time.time()
frame = None
while time.time() - start < 10:
    ok, frame = cap.read()
    if ok and frame is not None and frame.size > 0:
        break
    time.sleep(0.1)

if frame is None:
    print("No video. Are you on the drone's own hotspot?")
else:
    print(f"Streaming: {frame.shape[1]}x{frame.shape[0]} pixels")
    cv2.imshow("Tello camera - press q to quit", frame)
    while True:
        ok, frame = cap.read()
        if not ok:
            continue            # UDP drops frames sometimes; just skip them
        cv2.imshow("Tello camera - press q to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
drone.streamoff()
cv2.destroyAllWindows()
