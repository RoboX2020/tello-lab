from djitellopy import Tello
import time

SIDE_CM = 80          # length of one side of the square
PAUSE_S = 1           # settle time after every move

drone = Tello()
drone.connect()

battery = drone.get_battery()
print(f"Battery: {battery}%")
if battery < 30:
    print("Charge first - a mission needs more battery than a hop.")
    raise SystemExit

drone.takeoff()
time.sleep(1)

for side in range(4):                 # a square has 4 sides
    print(f"Side {side + 1} of 4")
    drone.move_forward(SIDE_CM)       # fly one side
    time.sleep(PAUSE_S)
    drone.rotate_clockwise(90)        # turn for the next side
    time.sleep(PAUSE_S)

drone.land()
print("Square complete - where did it actually land vs. where it started?")
