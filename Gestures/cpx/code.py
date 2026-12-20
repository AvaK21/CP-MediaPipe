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
PEACH = (255,40,40)
ORANGE = (255,80,0)
GOLD = (255,170,0)
YELLOW = (255,255,0)
LIME = (100,255,0)
MINT = (10,255,100)
GREEN = (0,255,0)
TEAL = (0,255,100)
CYAN = (0,255,50)
BLUE = (0,0,255)
SKY = (0,100,255)
# Purple
INDIGO = (60,0,255)
PURPLE = (100,0,255)
MAGENTA = (200,0,40)
PINK = (255,0,203)
CREAM = (255, 140,  40)
WHITE = (255,255,255)
GRAY = (35,35,35)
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
    "Open Palm": SKY,
    "Three": YELLOW,
    "Gun": LIME,
    "Puppet": MAGENTA,
    "Call": MINT,
    "Okay": CREAM,
    "Star Trek": PEACH,
    "Spiderman": BLUE,
    "Rock n' Roll": GRAY,
    "Thumb Unknown": GREEN,
    "Thumb Up": GREEN,
    "Thumb Down": RED,
    "Thumb Left": BLUE,
    "Thumb Right": YELLOW,
    "Fancy": GOLD,
    "Ring": CREAM,
    "You are so Kind": RED,
    "Pointing": WHITE,
    "W": TEAL,
    "Four": INDIGO,
    "Check": CYAN,
    "ILY": PINK,
    "Unknown33": OFF,
    "None": OFF,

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
                # There is 1 hand
                if right is "None":
                    cp.pixels.fill(ACTIONS[left])
                # There are 2 hands of the same gesture
                elif left is right and left in ACTIONS:
                    cp.pixels.fill(ACTIONS[left])
                # There are 2 hands of different gestures
                elif left in ACTIONS and right in ACTIONS:
                    for i in range(10):
                        if i <=5:
                            cp.pixels[i] = (ACTIONS[left])
                        else:
                            cp.pixels.fill(ACTIONS[right])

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