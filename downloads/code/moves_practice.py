from djitellopy import Tello
import time

drone = Tello()
drone.connect()
print(f"Battery: {drone.get_battery()}%")

drone.takeoff()
time.sleep(1)

drone.set_speed(30)          # gentle speed while learning (cm/s)

drone.move_up(40)            # climb to ~90 cm
time.sleep(1)
drone.move_forward(50)       # 50 cm the way the camera points
time.sleep(1)
drone.move_right(50)         # 50 cm to the drone's right
time.sleep(1)
drone.rotate_clockwise(90)   # quarter turn to the right
time.sleep(1)
drone.move_back(30)
time.sleep(1)
drone.move_down(40)          # back to hover height

drone.land()
print("Done.")
