from fly_tello import FlyTello

my_tellos = ['0TQ3XXXXXXXXXX']   # your serial number

with FlyTello(my_tellos) as fly:
    # No flying - just ask questions. If these answer, the network link works.
    fly.get_battery()   # prints the battery level
    fly.get_wifi()      # prints Wi-Fi signal strength
    fly.get_sdk()       # prints the SDK version
