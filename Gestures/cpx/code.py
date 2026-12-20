import time
import usb_cdc
from random import randint
from adafruit_circuitplayground import cp
import gc

# options for debugging: "line"
DEBUG = "line"

DEFAULT_BRIGHTNESS  = 0.05
#RGB
RED = (255,0,0)
ORANGE = (255,80,0)
YELLOW = (255,255,0)
GREEN = (0,255,0)
BLUE = (0,0,255)
BLUEISH = (0,100,255)
# Purple
PURPLE = (60,0,200)
PINK = (255,0,203)
MAGENTA = (255,0,255)
WHITE = (255,255,255)
# Test colors

OFF = (0,0,0)

INTERVAL = 0.20


serial = usb_cdc.data
if serial is None:

    while True:
        cp.pixels.fill((30, 0, 0))
        time.sleep(0.3)
        cp.pixels.fill(0)
        time.sleep(0.3)


def idle():
    cp.pixels.fill(OFF)


ACTIONS = {
    "idle": OFF,
    "Fist": RED,
    "Peace": PURPLE,
    "Hunger Games": ORANGE,
    "Open Palm": BLUEISH,
    "Three": YELLOW,
    "Gun": GREEN,
    "Puppet": WHITE,
    "Call": BLUE,
    "Okay": MAGENTA,
    "Star Trek": YELLOW,
    "Spiderman": BLUE,
    "Rock n' Roll": RED,
    "Thumb Unknown": GREEN,
    "Thumb Up": GREEN,
    "Thumb Down": RED,
    "Thumb Left": BLUE,
    "Thumb Right": BLUE,
    "Fancy": MAGENTA,
    "Ring": ORANGE,
    "You are so Kind": GREEN,
    "Pointing": BLUE,
    "W": WHITE,
    "Four Fingers": YELLOW,
    "Check": GREEN,
    "ILY": PINK,
    "Unknown33": OFF,

}



serial.timeout = 0  

cp.pixels.brightness = DEFAULT_BRIGHTNESS 
buf = b""
current = -1  
lgesture = None  
rgesture = None
last = time.monotonic()  

print(f"RAM free: {gc.mem_free()} bytes") 
cp.pixels.fill(GREEN)

while True:

    if serial.in_waiting > 0:

        data = serial.read(serial.in_waiting)
        if data:
            buf += data
            while b"\n" in buf:
                
                line, _, buf = buf.partition(b"\n")
                left, _, right = line.partition(b"_")
                right = right.strip().decode()
                left = left.decode()   

                if DEBUG == "line":
                    print(f"Left: {left} Right: {right}")

                if left is "None":
                    idle()

                if left in ACTIONS:
                    cp.pixels.fill(ACTIONS[left])
                else:
                    cp.pixels.fill(OFF)
                    print(f"Unknown gesture: {left}")



                # if  0 <= gesture_id <= 7 and gesture_id != current:
                #     gc.collect()
                #     ACTIONS[current][1]() 
                #     current = gesture_id
                #     ACTIONS[gesture_id][0]()
    now = time.monotonic()

    if current not in (0,-1) and now - last >= INTERVAL:
        last = now
        # ACTIONS[current][0]()

    time.sleep(.001)