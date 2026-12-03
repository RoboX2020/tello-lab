from djitellopy import Tello
import time

def main():
    print("Initializing Tello drone...")
    drone = Tello()
    
    print("Connecting to drone...")
    # This requires your computer to be connected to the Tello's Wi-Fi network
    drone.connect()
    
    # Check the battery level
    battery = drone.get_battery()
    print(f"Battery Life: {battery}%")
    
    if battery < 20:
        print("Battery too low for safe takeoff. Exiting.")
        return

    print("Taking off...")
    drone.takeoff()
    
    # Hover for 3 seconds
    time.sleep(3)
    
    print("Landing...")
    drone.land()
    
    print("Test complete!")

if __name__ == "__main__":
    main()
