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
INDIGO = (60,0,255)
PURPLE = (100,0,255)
MAGENTA = (200,0,40)
PINK = (255,0,203)
CREAM = (255, 140,  40)
WHITE = (255,255,255)
GRAY = (35,35,35)
CANDLE = (255, 90, 20)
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

def spiderman():
    # Change to be the alternate red and blue colors
    for i in range(10):
        cp.pixels[i] = BLUEISH
        time.sleep(0.05)
    for i in range(10):
        cp.pixels[i] = OFF
        time.sleep(0.05)

SPECIAL_ANIMATIONS = {
    "Spiderman": spiderman,
    "Thumb Up": lambda: cp.pixels.fill(GREEN), # pixels do thor motion in direction
    "Thumb Down": lambda: cp.pixels.fill(RED),
    "Thumb Left": lambda: cp.pixels.fill(BLUE),
    "Thumb Right": lambda: cp.pixels.fill(YELLOW),
    "ILY": lambda: cp.pixels.fill(PINK), # beating heart 
    "Open Palm": lambda: cp.pixels.fill(SKY), # beating blue (iron man)
    "Okay": lambda: cp.pixels.fill(CREAM), # rainbow swirl
    "Four": lambda: cp.pixels.fill(INDIGO), # top, left, right, bottom light up
    "Three": lambda: cp.pixels.fill(YELLOW), # three are lighted up
    "Puppet": lambda: cp.pixels.fill(MAGENTA), # open and close mouth (2 leds out on left side, the 2 again one one each side of the already off, the close mouth then repeat)
    "Check": lambda: cp.pixels.fill(CYAN), # slowly fill up pixels in circle
    "Fist": lambda: cp.pixels.fill(RED), # og idea of hulk in red
    "Call": lambda: cp.pixels.fill(MINT), # spin a light in circle (captain america)
    "Claw": lambda: cp.pixels.fill(CANDLE), # claw motion (wolverine)? top 4/5 pixel go out or like thanos animation
    "Peace": lambda: cp.pixels.fill(PURPLE), # rainbow something
    "Hunger Games": lambda: cp.pixels.fill(ORANGE), # idk fill pixels in circle and then go over of them going out
    "Gun": lambda: cp.pixels.fill(LIME), # flash light on and off
    "Star Trek": lambda: cp.pixels.fill(PEACH), # first 2 yellow, the next 2 white, repeat? slow move up
    "Rock n' Roll": lambda: cp.pixels.fill(GRAY), # pulse?
    "Fancy": lambda: cp.pixels.fill(GOLD), # botton right, 2 bottom left, 3 bottom right 2 top left the only botton right and repeat
    "Ring": lambda: cp.pixels.fill(CREAM), # top 2 white, rest gold with pulse brightness
    "You are so Kind": lambda: cp.pixels.fill(RED), # red and white or just red pulse
    "Pointing": lambda: cp.pixels.fill(WHITE), # top 3 and bottom 1 opposite side, turn off repeat in different circle, far away one first, then 2 outer, then inner
    "W": lambda: cp.pixels.fill(TEAL), # 2 center and 2 bottom, then 2 bottom off and 2 top on, 2 top off and repeat
    
}


ACTIONS = {
    "idle": OFF,
    "Fist": RED,
    "Claw": CANDLE,     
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
                        if i < 5:
                            cp.pixels[i] = (ACTIONS[left])
                        else:
                            cp.pixels[i] = (ACTIONS[right])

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