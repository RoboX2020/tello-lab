from fly_tello import FlyTello

my_tellos = ['0TQ3XXXXXXXXXX',  # 1 - your first drone's serial
             '0TQ3YYYYYYYYYY']  # 2 - your second drone's serial

# The "with" block is a safety net: if anything raises an exception inside it,
# FlyTello lands every drone before exiting.
with FlyTello(my_tellos) as fly:
    fly.takeoff()          # both drones take off
    fly.forward(dist=50)   # both fly forward 50 cm
    fly.back(dist=50)      # both come back
    fly.land()             # both land
