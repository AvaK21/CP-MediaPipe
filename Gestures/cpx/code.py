import time
import usb_cdc
from random import randint
from adafruit_circuitplayground import cp
import gc
from adafruit_led_animation.animation.rainbowcomet import RainbowComet

cp.pixels.auto_write = False
# declaring the okay animation
okay_comet = RainbowComet(cp.pixels, speed=0.05, tail_length=10, bounce=True)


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
spiderman_state = False

THOR_LEFT_START = 9
THOR_RIGHT_START = 0
thor_left = THOR_LEFT_START
thor_right = THOR_RIGHT_START
thor_direction = 1  

THUMB_DOWN_L_START = 4
THUMB_DOWN_R_START = 5
thumb_down_left = THUMB_DOWN_L_START
thumb_down_right = THUMB_DOWN_R_START
thumb_down_direction = 1


thumb_left_direction = 1
thumb_left_count = 0
thumb_right_direction = 1
thumb_right_count = 0

thumbs_up   = ([[9, 0], [8, 1], [7, 2], [6, 3], [5, 4]], GREEN)   # outer → inner
thumbs_down = ([[4, 5], [3, 6], [2, 7], [1, 8], [0, 9]], RED)     # inner → outer
THUMBS_LEFT_GROUPS = [[7,7], [8,6],[9,5],[0,4],[1,3],[2,2]]
THUMBS_RIGHT_GROUPS = [[2,2],[1,3],[0,4],[9,5],[8,6],[7,7]]
THUMB_LEFT_COLOR = BLUE
THUMB_RIGHT_COLOR = YELLOW

HEART_STEP = 25
heart_color = 255
heart_direction = 1

IRON_MAN_STEP = 30
iron_man_color = 0
iron_man_direction = 1
IRON_MAN_BRIGHTNESS = 0.2

def idle():
    cp.pixels.fill(OFF)
    cp.pixels.brightness = DEFAULT_BRIGHTNESS

def spiderman():
    global spiderman_state
    a,b = (RED,BLUE) if spiderman_state else (BLUE,RED)
    for i in range(10):
        cp.pixels[i] = a if i%2 == 0 else b
    spiderman_state = not spiderman_state

def thumbs_up():
    global thor_left, thor_right, thor_direction
    if thor_direction == 1: 
        cp.pixels[thor_left] = GREEN
        cp.pixels[thor_right] = GREEN
        thor_left -= 1
        thor_right += 1
        if thor_right >= 5 or thor_left < 5:
            thor_direction = -1  
            thor_left = 5
            thor_right = 4
    else:  
        cp.pixels[thor_left] = OFF
        cp.pixels[thor_right] = OFF
        thor_left += 1
        thor_right -= 1
        if thor_left > THOR_LEFT_START or thor_right < THOR_RIGHT_START:
            thor_direction = 1  
            thor_left = THOR_LEFT_START
            thor_right = THOR_RIGHT_START

def thumbs_down():
    global thumb_down_left, thumb_down_right, thumb_down_direction
    if thumb_down_direction == 1: 
        cp.pixels[thumb_down_left] = RED
        cp.pixels[thumb_down_right] = RED
        thumb_down_left -= 1
        thumb_down_right += 1
        if thumb_down_right > 9 or thumb_down_left < 0:
            thumb_down_direction = -1  
            thumb_down_left = 0
            thumb_down_right = 9
            # thumb_down_left = 4
            # thumb_down_right = 5
    else:  
        cp.pixels[thumb_down_left] = OFF
        cp.pixels[thumb_down_right] = OFF
        thumb_down_left += 1
        thumb_down_right -= 1
        if thumb_down_left > THUMB_DOWN_L_START or thumb_down_right < THUMB_DOWN_R_START:
            thumb_down_direction = 1  
            thumb_down_left = THUMB_DOWN_L_START
            thumb_down_right = THUMB_DOWN_R_START

def thumbs_left():
    global thumb_left_direction, thumb_left_count
    if thumb_left_direction == 1: 

        left, right = THUMBS_LEFT_GROUPS[thumb_left_count]      
        cp.pixels[left] = THUMB_LEFT_COLOR
        cp.pixels[right] = THUMB_LEFT_COLOR
        if thumb_left_count >= len(THUMBS_LEFT_GROUPS) - 1:
            thumb_left_direction = -1  
        else:
            thumb_left_count += 1
    else:
        left, right = THUMBS_LEFT_GROUPS[thumb_left_count]
        cp.pixels[left] = OFF
        cp.pixels[right] = OFF  
        if thumb_left_count == 0:
            thumb_left_direction = 1  
        else:
            thumb_left_count -= 1

def thumbs_right():
    global thumb_right_direction, thumb_right_count

    if thumb_right_direction == 1: 

        left, right = THUMBS_RIGHT_GROUPS[thumb_right_count]      
        cp.pixels[left] = THUMB_RIGHT_COLOR
        cp.pixels[right] = THUMB_RIGHT_COLOR
        if thumb_right_count >= len(THUMBS_RIGHT_GROUPS) - 1:
            thumb_right_direction = -1  
        else:
            thumb_right_count += 1
    else:
        left, right = THUMBS_RIGHT_GROUPS[thumb_right_count]
        cp.pixels[left] = OFF
        cp.pixels[right] = OFF  
        if thumb_right_count == 0:
            thumb_right_direction = 1  
        else:
            thumb_right_count -= 1


def heart():
    global heart_color, heart_direction
    heart_color += heart_direction * HEART_STEP
    if heart_color >= 255:
        heart_color = 255
        heart_direction = -1
    elif heart_color <= 75:
        heart_color = 75
        heart_direction = 1
    cp.pixels.fill((heart_color,0,150)) 


def iron_man():
    global iron_man_color, iron_man_direction
    iron_man_color += iron_man_direction * IRON_MAN_STEP
    if iron_man_color >= 255:
        iron_man_color = 255
        iron_man_direction = -1
    elif iron_man_color <= 50:
        iron_man_color = 50
        iron_man_direction = 1
    cp.pixels.fill((0,0,iron_man_color))

def okay():
    okay_comet.animate()

def clear():
    cp.pixels.fill(OFF)


SPECIAL_ANIMATIONS = {
    "Spiderman": spiderman,
    "Thumb Up": thumbs_up, # pixels do thor motion in direction
    "Thumb Down": thumbs_down,
    "Thumb Left": thumbs_left,
    "Thumb Right": thumbs_right,
    "ILY": heart, # beating heart
    "Open Palm": iron_man, # beating blue (iron man)
    "Okay": okay, # rainbow swirl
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
    "Fancy": lambda: cp.pixels.fill(GOLD), # botton right, 2 bottom left, 3 bottom right 2 top left the only botton right and repeat (or like strange sparke)
    "Ring": lambda: cp.pixels.fill(CREAM), # top 2 white, rest gold with pulse brightness
    "You are so Kind": lambda: cp.pixels.fill(RED), # red and white or just red pulse
    "Pointing": lambda: cp.pixels.fill(WHITE), # top 3 and bottom 1 opposite side, turn off repeat in different circle, far away one first, then 2 outer, then inner
    "W": lambda: cp.pixels.fill(TEAL), # 2 center and 2 bottom, then 2 bottom off and 2 top on, 2 top off and repeat
    
}

def clear_spiderman():
    global spiderman_state
    spiderman_state = False
    cp.pixels.fill(OFF)

def clear_thumbs_up():
    global thor_left, thor_right, thor_direction
    thor_left = THOR_LEFT_START
    thor_right = THOR_RIGHT_START
    thor_direction = 1  
    cp.pixels.fill(OFF)

def clear_thumbs_down():
    global thumb_down_left, thumb_down_right, thumb_down_direction
    thumb_down_left = THUMB_DOWN_L_START
    thumb_down_right = THUMB_DOWN_R_START
    thumb_down_direction = 1
    cp.pixels.fill(OFF)

def clear_thumbs_left():
    global thumb_left_count, thumb_left_direction
    thumb_left_count = 0
    thumb_left_direction = 1
    cp.pixels.fill(OFF)

def clear_thumbs_right():
    global thumb_right_count, thumb_right_direction
    thumb_right_count = 0
    thumb_right_direction = 1
    cp.pixels.fill(OFF)

def clear_heart():
    global heart_color, heart_direction
    heart_color = 255
    heart_direction = 1
    cp.pixels.fill(OFF)

def clear_iron_man():
    global iron_man_color, iron_man_direction
    iron_man_color = 0
    iron_man_direction = 1
    cp.pixels.fill(OFF)

CLEAR_ANIMATIONS = {
    "Spiderman": clear_spiderman,
    "idle": clear,
    "Fist": clear,
    "Claw": clear,     
    "Peace": clear,
    "Hunger Games": clear,
    "Open Palm": clear,
    "Three": clear,
    "Gun": clear,
    "Puppet": clear,
    "Call": clear,
    "Okay": clear,
    "Star Trek": clear,
    "Rock n' Roll": clear,
    "Thumb Unknown": clear,
    "Thumb Up": clear_thumbs_up,
    "Thumb Down": clear_thumbs_down,
    "Thumb Left": clear_thumbs_left,
    "Thumb Right": clear_thumbs_right,
    "Fancy": clear,
    "Ring": clear,
    "You are so Kind": clear,
    "Pointing": clear,
    "W": clear,
    "Four": clear,
    "Check": clear,
    "ILY": clear_heart,
    "unknown33": clear,
    "None": clear,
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
    "unknown33": OFF,
    "None": OFF,

}






# Code Loop
serial = usb_cdc.data
if serial == None:

    while True:
        cp.pixels.fill((30, 0, 0))
        time.sleep(0.3)
        cp.pixels.fill(0)
        time.sleep(0.3)


serial.timeout = 0  

cp.pixels.brightness = DEFAULT_BRIGHTNESS 
buf = b""
current = -1  
lgesture = None  
rgesture = None
match = False
solid_interval = 0
clear_check = False
last_state = (None, None)
last = time.monotonic()  

print(f"RAM free: {gc.mem_free()} bytes") 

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

                (last_l, _) = last_state
                if match and last_l in CLEAR_ANIMATIONS:
                    CLEAR_ANIMATIONS[last_l]()
                    cp.pixels.show()

                    match = False
                    solid_interval = 0
                    clear_check = False
               

                if left == "None":
                    if match: clear()
                    idle()
                    match = False
                # There is 1 hand
                if right == "None":
                    if match: clear()
                    cp.pixels.fill(ACTIONS[left])
                    match = False
                # There are 2 hands of the same gesture
                elif left == right and left in ACTIONS:
                    if match: clear()
                    cp.pixels.fill(ACTIONS[left])
                    match = True
                # There are 2 hands of different gestures
                elif left in ACTIONS and right in ACTIONS:
                    if match: clear()
                    for i in range(10):
                        if i < 5:
                            cp.pixels[i] = (ACTIONS[left])
                        else:
                            cp.pixels[i] = (ACTIONS[right])
                    match = False

                else:
                    cp.pixels.fill(OFF)
                    print(f"Unknown gesture: {left}")
                cp.pixels.show()

                solid_interval = True
                clear_check = False
                last_state = (left, right)
                



                # if  0 <= gesture_id <= 7 and gesture_id != current:
                #     gc.collect()
                #     ACTIONS[current][1]() 
                #     current = gesture_id
                #     ACTIONS[gesture_id][0]()
    now = time.monotonic()

    if match and now - last >= INTERVAL:
        # Show the color first, then the animation after a few seconds of holding the gesture
        if solid_interval < 4:
            solid_interval += 1
            clear_check = True
        else:   
            if clear_check:
                clear()
                clear_check = False
            animation = SPECIAL_ANIMATIONS.get(left)
            if animation:
                animation()
                cp.pixels.show()
        last = now
        

    time.sleep(.001)