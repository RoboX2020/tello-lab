from fly_tello import FlyTello

my_tellos = ['0TQ3XXXXXXXXXX',  # 1 - your first drone's serial
             '0TQ3YYYYYYYYYY']  # 2 - your second drone's serial

with FlyTello(my_tellos) as fly:
    fly.takeoff()
    fly.forward(dist=50)
    fly.back(dist=50)

    # Mirror image: drone 1 goes left while drone 2 goes right.
    # sync_these() makes both moves start at the same moment.
    with fly.sync_these():
        fly.left(dist=50, tello=1)
        fly.right(dist=50, tello=2)

    # Mirror flips: away from each other.
    with fly.sync_these():
        fly.flip(direction='right', tello=1)
        fly.flip(direction='left', tello=2)

    # Counter-rotating full spins.
    with fly.sync_these():
        fly.rotate_cw(angle=360, tello=1)
        fly.rotate_ccw(angle=360, tello=2)

    fly.land()
