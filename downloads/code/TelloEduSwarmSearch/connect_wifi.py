from fly_tello import FlyTello

# 1. Replace with your actual drone's serial number
my_tellos = ['0TQ3XXXXXXXXXX']

with FlyTello(my_tellos) as fly:
    print("Sending Wi-Fi credentials to the drone...")
    
    # 2. Replace with your home Wi-Fi name (SSID) and password
    fly.set_ap_wifi(ssid='YourNetworkName', password='YourNetworkPassword')
    
    print("Done! abhi aayega majja.")