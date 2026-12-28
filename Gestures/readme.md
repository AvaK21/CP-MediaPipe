# Gesture Project

## How to use

On a VS Code repo have openCV, numpy, and mediapipe configurations on the virtual environment to be...
```
cv2 5.0.0
numpy 2.4.6
mediapipe 1.0.1
```

Download the hand_landmarker.task from Google MediaPipe (Mentioned in repo's readme)

Make sure circuitpython is downloaded on the CPB circuit playground bluefruit
- This project requires too much RAM for the CPX

Upload the cpx folder files code.py and boot.py on the CPB, unplug, replug, restart it if need for the boot.py to take

Connect the CPB to the computer

On the gestures.py file in pc/ set the CPX_PORT constant the CPB data serial line
```
CPX_PORT = "COM3"  # Change this to your CPX data channel port, or None
```

play the Gestures/pc/main.py file

(The debug skeleton, finger positions, and angle draw is commented out, can uncomment to show on the screen)