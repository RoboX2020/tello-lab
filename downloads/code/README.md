# Tello Drone Lab - starter code

Every script from the course, ready to run. The course modules explain each one:
https://tello.prajvalarora.com

## Layout

```
code/
  test_drone.py            Module 2 - first flight (connect, battery, takeoff, hover, land)
  moves_practice.py        Module 3 - one of each basic move
  square_mission.py        Module 3 - fly a square
  stream_test.py           Module 7 - open the video stream and show it
  color_follow.py          Module 7 - follow a colored object (HSV tracking)
  human_follow.py          Module 7 - follow a person (MobileNet SSD detection)
  ssd_mobilenet_v2_coco_2018_03_29.pbtxt   Config for the person-detection model
  TelloEduSwarmSearch/     The multi-drone library (MIT, Dave Walker) + demos
    fly_tello.py             <- the FlyTello class you import in Modules 4-6
    comms_manager.py, tello.py
    connect_wifi.py        Module 4 - teach a drone your router's Wi-Fi
    verify_network.py      Module 4 - check drones answer on the shared network
    first_swarm.py         Module 5 - two drones take off and move together
    sync_dance.py          Module 5 - synchronized mirror moves and flips
    demo_single.py         Module 6 - one drone + one mission pad routine
    demo_search.py         Module 6 - two drones independently search for pads
    demo_all_functions.py  Module 5/6 - full capability demo
    demo_status.py         Module 6 - read drone state messages
    emergency_stop.py      Module 6 - standalone all-drones motor kill (drill it!)
    LICENSE, README.md     original project license (MIT) and docs
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Serial numbers

Every swarm script has a `my_tellos` list at the top. Replace the
`0TQ3XXXXXXXXXX` placeholders with your drones' real serial numbers (sticker
inside the battery compartment). The list order is the drone numbering.

## Person-detection model (Module 7)

`human_follow.py` also needs the ~200 MB MobileNet model files:

```bash
curl -O http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
tar -xzf ssd_mobilenet_v2_coco_2018_03_29.tar.gz
```

Keep the resulting `ssd_mobilenet_v2_coco_2018_03_29/` folder next to
`human_follow.py` (the `.pbtxt` config is already here).

## Credits

Multi-drone library: TelloEduSwarmSearch by Dave Walker (MIT, see
TelloEduSwarmSearch/LICENSE). Single-drone control: djitellopy
(https://github.com/damiafuentes/DJITelloPy). Course: Prajval Arora and Sai Srinivas Tatwik Meesala.
