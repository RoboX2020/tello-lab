# Tello Drone Lab

Learn to program Tello EDU drones with Python - a set of interactive learning
modules that go from the very first flight all the way to multi-drone swarms
and AI vision with the drone's camera.

**Live site:** https://tello.prajvalarora.com (preview: see Vercel deployments)

## The modules

1. **Meet the Tello EDU** - hardware tour and connecting over the drone's hotspot
2. **Your first flight** - takeoff, moves and landing with `djitellopy`
3. **Camera, video and mission pads** - streaming frames and reading markers
4. **Join a shared Wi-Fi network** - station mode, the setup that swarms need
5. **Fly multiple drones at once** - addressing several drones on one network
6. **Swarm patterns** - the FlyTello swarm library (TelloEduSwarmSearch)
7. **AI vision** - color following and human following (MobileNet SSD + OpenCV)
8. **Capstone: swarm + vision** - combining everything, plus project ideas

Every module has objectives, step-by-step procedures, checkpoints,
"Your turn" exercises and copyable, runnable code.

## Repository layout

```
index.html            home page with the module directory
modules/              one page per module (module-1.html ... module-8.html)
css/style.css         all styling, heavily commented
js/site.js            copy buttons on code blocks + section scroll-spy
assets/               hand-made SVG diagrams
downloads/code/       the starter Python package (every script from the modules)
downloads/tello-lab-starter-code.zip
                      the starter package as one zip
vercel.json           clean-URL config for deployment
```

## Running locally

It is a static site - no build step. Open `index.html` in a browser, or serve
the folder:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Using the starter code with a real drone

Unzip `downloads/tello-lab-starter-code.zip`, install the dependencies
(`pip install -r requirements.txt` inside the package), connect to your Tello's
Wi-Fi, and start with `test_drone.py`. Module 1 on the site walks through it.

Placeholder drone serial numbers (`0TQ3XXXXXXXXXX`) and Wi-Fi names in the
code are meant to be replaced with your own.

## Credits

Course material and example code by Prajval Arora and Sai Srinivas Tatwik Meesala. The swarm modules build on
the open-source [TelloEduSwarmSearch](https://github.com/dbaldwin/TelloEduSwarmSearch)
project by Dave Walker (see `downloads/code/TelloEduSwarmSearch/LICENSE`).
The person-detection model in Module 7 is Google's SSD MobileNet v2 from the
TensorFlow model zoo.
