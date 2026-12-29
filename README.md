# CP MediaPipe
A collection of Adafruit Circuit Playground Express (CPX) projects and eventually, Circuit Playground Bluefruit (CPB), receiving commands related to Google's MediaPipe for real-time hand gestures and poses. A webcam feed runs through MediaPipe on a PC, which classifies the hand information and sends the results over serial (and later BLE) to the microcontroller. The board reacts with NeoPixels animations. Each project builds on the previous to build a wearable microcontroller system that reacts to real-time gestures.

Models: gesture_recognizer.task and hand_landmarker.task from Google's MediaPipe

## Projects

| # | Project| Hardware | Task | Description |
|---|---|---|---|---|
| 1 | Solid | CPX & CPB | gesture_recognizer.task | Hello world of Computer Vision with MediaPipe |
| 2 | Heros | CPX & CPB | gestue_recognizer.task | Add low cost RAM animations and customization with PILLOW |
| 3 | Count-Fingers | CPX & CPB | hand_landmarker.task | Counts the amount of extended fingers |
| 4 | Gestures | CPB | hand_landmarker.task | Detects over 20 custom made gestures: If two hands are doing the same gesture, custom animation |

### Selected Project Result

<table>
<tr>
<td>Solid</td>
<td><img src="Solid/images/pointing_up.png" width="350"/><br>Pointing up</td>
<td><img src="Solid/images/victory.png" width="350"/><br>Victory</td>
<td><img src="Solid/images/none.png" width="350"/><br>None (No hands are present) </td>
</tr>
<tr>
<td>Heros</td>
<td><img src="Heros/media/iron-man.jpg" width="350"/><br>Iron Man (Pulsing Blue)</td>
<td><img src="Heros/media/hulk.jpg" width="350"/><br>Hulk - (Neopixels turn green in order)</td>
<td><img src="Heros/media/spiderman.jpg" width="350"/><br>Spiderman - (Neopixels switch between Red and Blue)</td>
</tr>
<tr>
<td>Count-Fingers</td>
<td><img src="Count-Fingers/media/ten.png" width="350"/><br>Ten</td>
<td><img src="Count-Fingers/media/thumbs_out.png" width="350"/><br>Two: Thumbs pointing outwards</td>
<td><img src="Count-Fingers/media/five_2.png" width="350"/><br>Five: All extended fingers on one of two hands in the frame</td>
</tr>
<tr>
  <td>Gestures</td>
  <td><img src="Gestures\media\claw.png" width="350"/><br>Claw</td>
<td><img src="Gestures\media\2_same\okay.png" width="350"/><br>Okay (same gesture on 2 hands)</td>
<td><img src="Gestures\media\2_dif\up_rnr.png" width="350"/><br>Thumbs Up & Rock 'n Roll</td>
</tr>
</table>


> These are some of the results of each poject. Either pictures or a video is available on each project's LEARNED.md

## Why This Project
This repo exists for me to learn by building and not tutorial-following alone. Each project goes towards an end goal: a wearable, BLE-connected, computer-vision driven, microcontroller. 


If you have gotten into electronices, there is a good chance you have considered Iron Man to be inspiring. That is the case for me at least! This is my version of Iron Man's Arc Reactor!



The more I used embedded systems, the more I enjoy software/hardware interfacing.

Computer Vision fasinates me and having motion causing changes in software state interests me to learn more about interface of movement/software

**Learning Objectives** 
- Wearable electronics 
- Computer vision (MediaPipe and OpenCV) and interface with hardware
- Embedded systems with low RAM
- Microcontrollers
- Combine creativity with engineering
- Posting on linkedin
- Markdown
- Continual use of GitHub
- CircuitPython vs Python

Each Project will be to further my knowledge and get closer to the end goal

*END GOALS:* 
- Use BLE to have the microcontroller communicate with PC for computer vision projects with MediaPipe.
- Use BLE to have an app change the state of the microcontroller
- Mount electronics on a T-shirt with detachable connection, so the shirt stays washable 

## Hardware: CPX vs CPB

| | CPX | CPB |
|---|---|---|
| Name | Circuit Playground Express | Circuit Playground Bluefruit |
| BLE | No | Yes |
| SRAM | 32 KB | 256 KB |
| Flash | 2 MB SPI | 2MB SPI | 

Project that need more room in tbe heap than the 32KB of the SAMD21 has, or needs BLE, will only run of CPB

## Requirements

- **Windows on ARM64** (or any platform where the native architecture lacks
  full MediaPipe/OpenCV wheel coverage) requires an **x64 Python install run
  under emulation** — see setup below. On native x64/x86_64 machines, skip
  the emulation step and just use a normal x64 Python install.
- **Python 3.11.6** — pinned specifically to avoid MediaPipe wheel
  availability issues on newer Python versions.
- An Adafruit **Circuit Playground Express** and/or **Circuit Playground Bluefruit**
- A webcam.

## Setup

### 1. Install an x64 Python 3.11.6

On Windows ARM64 machines, install the **x64** build of Python (not ARM64) —
Windows runs x64 binaries transparently via emulation, and this is what
gives MediaPipe/OpenCV access to their full prebuilt-wheel coverage.
> OpenCV doesn't work at all on ARM64

```powershell
winget install Python.Python.3.11 --architecture x64
```

Verify you actually got x64 after creating the venv (step 2):

```powershell
python -c "import platform; print(platform.machine())"
# incorrect type if print: AMD64
```

If it prints `ARM64`, the venv was built from the wrong interpreter — delete
it and recreate using the explicit path to the x64 install.

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### 3. Clone Project

Replace the placeholder for the url

```
git clone <placeholder for url>
cd CP-MediaPipe
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

`requirements.txt`:

#### requirements.txt
```
# Tested with Python 3.11.6 (so there is no conflict with MediaPipe)
# Tested with ARM64

# Serial communication with the Circuit Playground board
pyserial==3.5

# Hand landmark detection
mediapipe==1.0.1

# Camera input and display. Do not also install opencv-python.
opencv-contrib-python==5.0.0.93

numpy==2.4.6
```
> This is not the original requirement.txt, this is used starting at Gesture project. Not tested with previous projects, however should work. The old requirements.txt is below, just in case.
#### OLD Requirements
``` OLD - Nolonger used after the Gestures Project
# Serial communication support
pyserial==3.5
# MediaPipe needs x64 architecture
# Using Python 3.11.6 to avoid MediaPipe wheel/version issues
mediapipe==0.10.32
opencv-python==4.13.0.92
opencv-contrib-python==4.13.0.92
numpy==2.4.3
```

MediaPipe pulls in its own supporting libraries (absl-py, flatbuffers,
sounddevice, etc.) automatically — no action needed.

### 5. Download the MediaPipe models files in Models/

If not included in repository, download the .task used in the project ex: gesture_recognizer.task

Put the tasks in a folder called Models

Can find it at
[Gesture Recognizer](https://colab.research.google.com/github/googlesamples/mediapipe/blob/main/examples/gesture_recognizer/python/gesture_recognizer.ipynb#scrollTo=OMjuVQiDYJKF) 

[Hand Land Marker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker/index#models)


### 6. Cofirm Desired Project Hardware Requirement

Check the Project table to see if CPX or CPB can be used on the desired project

### 7. Set up the CPX
> Example is using Solid project, can do same steps on the other projects

1. Copy `Solid/cpx/boot.py` and `Solid/cpx/code.py` to the CIRCUITPY drive
   (keep the names as-is — CircuitPython only auto-runs a file named exactly
   `code.py` or `main.py`).
2. **Power-cycle the board** (unplug/replug, or reset button) —
   `boot.py` only takes effect on a hard reset, not on save.
3. After reset, confirm the CPX shows **two** COM ports in Device Manager
   (Windows) — console first, data second. If only one appears, `boot.py`
   didn't take effect; repeat the power-cycle.

### 8. Set the CPX serial port

Open `Solid/pc/gesture_sender.py` or desired project and set `CPX_PORT` to your CPX's **data** CDC
port (not the console/REPL port):

```python
CPX_PORT = "COM3"   # <- change this to your port
```

**Finding your port:**
- Windows: Device Manager → Ports (COM & LPT) — look for two entries under
  the CPX; the data port is *OFTEN* higher-numbered one.
- Or run: `python -m serial.tools.list_ports -v`

Set `CPX_PORT = None` to fall back to automatic detection by USB VID
(`0x239A`) instead of hardcoding.

### 9. Run

run the pc .py, if there is more than one (main.py)

```powershell
python Solid/pc/gesture_sender.py
```

Press `q` in the preview window to quit.



## T-SHIRT

1. Soldered on the flat side of brass sewable snaps on the back of each of the CPX pins
2. Attached the other side of the snaps on the pins I planned to use and added a little fabric glue
3. Pressed it against the t-shirt, and unsnap the CPX, leaving (most) of the pins I wanted to use for support
    - Had to redo this step a few times
    - 4 pins, and same 4 pins used if CPX was positioned 180 degrees different, 2 at top and 2 at the bottom in odd-function positioning
    - Didn't use pins need for UART for future projects
4. Sewed on the snaps with regular thread and checked that the CPX fit correctly throughout the process

> Wash: Remove CPX/CPB from t-shirt before putting in washer

## Notes on tooling

- **Pylint `E1101: Module 'cv2' has no member`** is a known false positive —
  `cv2` is a compiled C extension that Pylint can't statically introspect.
  `pyproject.toml` includes `extension-pkg-allow-list = ["cv2"]` to fix this,
  *provided* your linter is configured to run from the project's venv
  (`"pylint.importStrategy": "fromEnvironment"` in VS Code workspace
  settings). If Pylint is running against a different/global interpreter
  than the venv, no config here will resolve it — check which interpreter
  the linter is actually using first.

## Related Project

The first few projects are in a seperate GitHub as well, when only gesture_recognizer.task was used.

[cp-gestures](https://github.com/AvaK21/cpx-gestures)

## Resources

- MediaPipe GestureRecognizer (task overview): https://ai.google.dev/edge/mediapipe/solutions/vision/gesture_recognizer
- MediaPipe GestureRecognizer (Python API reference): https://ai.google.dev/edge/mediapipe/solutions/vision/gesture_recognizer/python
- pyserial API reference: https://pyserial.readthedocs.io/en/latest/pyserial_api.html
- pyserial short intro (blocking vs. non-blocking reads): https://pyserial.readthedocs.io/en/latest/shortintro.html
- CircuitPython `usb_cdc` reference: https://docs.circuitpython.org/en/latest/shared-bindings/usb_cdc/index.html
- Adafruit Circuit Playground Express guide: https://learn.adafruit.com/adafruit-circuit-playground-express
- Adafruit Circuit Playground Bluefruit: https://learn.adafruit.com/adafruit-circuit-playground-bluefruit/overview


## License
The code in this project is licensed under the MIT License. See [LICENSE](LICENSE).

### Third-party software
These components keep their own licenses:
- MediaPipe (Google): Apache-2.0
- MediaPipe hand landmarker model (Google): Apache-2.0. Downloaded separately
  (see setup); earlier commits may include a copy. See
  [license](third_party/LICENSE-APACHE-2.0.txt).
- Adafruit CircuitPython libraries: MIT