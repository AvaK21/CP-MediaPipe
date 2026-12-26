import time
import usb_cdc
from random import randint
from adafruit_circuitplayground import cp
import gc
from adafruit_led_animation.animation.rainbowcomet import RainbowComet
from adafruit_led_animation.animation.rainbow import Rainbow
cp.pixels.auto_write = False
# declaring the okay animation
okay_comet = RainbowComet(cp.pixels, speed=0.05, tail_length=10, bounce=True)
peace_rainbow = Rainbow(cp.pixels, speed=0.05, period=2)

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
f_indecies = [0,2,5,7]
three_indecies = [0,4,7]
puppet_index = 0
check_color = CYAN
check_index = 0
fist_brightness = DEFAULT_BRIGHTNESS
fist_index = 0
call_index = 0
claw_index = 0
gun_index = 0 
GUN_BRIGHTNESS = 0.1
FANCY_BRIGHTNESS = 0.2 
ring_flag = True
star_r, star_b, star_y = 3,6,0
w_index = 0
hunger_g_i = 0
yask_i = 0
pointing_i = 0
rnr_i, rnr_color = 0, GRAY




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

def four():
    global f_indecies

    for i, value in enumerate(f_indecies):
        cp.pixels[value] = OFF
        new_value = (value +1) % 10
        f_indecies[i] = new_value
        cp.pixels[new_value] = INDIGO

def three():
    global three_indecies

    for i, value in enumerate(three_indecies):
        cp.pixels[value] = OFF
        new_value = (value + 1) % 10
        three_indecies[i] = new_value
        cp.pixels[new_value] = YELLOW

def puppet():
    global puppet_index
    if puppet_index == 0:
        cp.pixels.fill(MAGENTA)
    elif puppet_index == 1:
        cp.pixels[2] = OFF
    elif puppet_index == 2:
        cp.pixels[1] = OFF
        cp.pixels[3] = OFF
    elif puppet_index == 3:
        # pause, so a do nothing line
        puppet_index = puppet_index
    elif puppet_index == 4:
        cp.pixels[1] = MAGENTA
        cp.pixels[3] = MAGENTA
    puppet_index = (puppet_index + 1) % 5 

def check():
    global check_color, check_index
    cp.pixels[check_index] = check_color
    check_index = (check_index + 1) % 10
    if check_index == 0:
        check_color = CYAN if check_color == OFF else OFF

def fist():
    global fist_brightness, fist_index
    if fist_index < 6:
        for i in range(2):
            roll = randint(0,9)
            cp.pixels[roll] = RED
        cp.pixels.brightness = fist_brightness + 0.02 
    else:
        clear_fist()
    fist_index = (fist_index + 1) % 7

def call():
    global call_index
    cp.pixels.fill(MINT)       
    cp.pixels[call_index] = WHITE   
    call_index = (call_index + 1) % 10

def claw():
    global claw_index
    if claw_index ==0:
        cp.pixels[2] = CANDLE
        cp.pixels[4] = CANDLE
        cp.pixels[5] = CANDLE
        cp.pixels[7] = CANDLE
    elif claw_index == 1:
        cp.pixels[1] = CANDLE
        cp.pixels[3] = CANDLE
        cp.pixels[6] = CANDLE
        cp.pixels[8] = CANDLE
    elif claw_index == 3:
        cp.pixels[1] = OFF
        cp.pixels[3] = OFF
        cp.pixels[6] = OFF
        cp.pixels[8] = OFF
    elif claw_index == 4:
        cp.pixels[2] = OFF
        cp.pixels[4] = OFF
        cp.pixels[5] = OFF
        cp.pixels[7] = OFF
    claw_index = (claw_index + 1) % 6

def gun():
    global gun_index, GUN_BRIGHTNESS
    if gun_index == 0:
        cp.pixels.fill(LIME)
        cp.pixels.brightness = DEFAULT_BRIGHTNESS
    elif gun_index %2 == 1:
        random_index = randint(0,9)
        cp.pixels[random_index] = OFF
        cp.pixels.brightness = GUN_BRIGHTNESS
    else:
        cp.pixels.brightness = DEFAULT_BRIGHTNESS
    gun_index = (gun_index +1) % 20

def fancy():
    global FANCY_BRIGHTNESS
    cp.pixels.brightness = FANCY_BRIGHTNESS
    for i in range(10):
        hue = randint(110,255)
        cp.pixels[i] = (hue, 170, 0)  

def ring():
    global ring_flag
    if ring_flag:
        cp.pixels.fill(CREAM)
        ring_flag = False
    else:
        r = randint(0,255)
        g = randint(0,255)
        b = randint(0,255)
        cp.pixels[4] = (r,g,b)
        cp.pixels[5] = (r,g,b)

def star_trek():
    global star_r, star_b, star_y
    cp.pixels[star_r] = RED
    cp.pixels[star_b] = BLUE
    cp.pixels[star_y] = YELLOW
    star_r = (star_r + 1) % 10
    star_b = (star_b + 1) % 10
    star_y = (star_y + 1) % 10

def w():
    global w_index
    if w_index == 0:
        cp.pixels[2] = TEAL
        cp.pixels[7] = TEAL
    elif w_index == 1:
        cp.pixels[0] = TEAL
        cp.pixels[9] = TEAL  
    elif w_index == 2:
        cp.pixels[4] = TEAL
        cp.pixels[5] = TEAL 
    elif w_index == 3:
        cp.pixels[2] = OFF
        cp.pixels[7] = OFF    
    elif w_index == 4:        
        cp.pixels[0] = OFF
        cp.pixels[9] = OFF  
    elif w_index == 5:
        cp.pixels[4] = OFF
        cp.pixels[5] = OFF 
    w_index = ( w_index + 1) % 6

def hunger_games():
    global hunger_g_i
    if hunger_g_i == 0:
        cp.pixels[9] = ORANGE  
    elif hunger_g_i == 1:
        cp.pixels[1] = ORANGE 
    elif hunger_g_i == 2:
        cp.pixels[7] = ORANGE
    elif hunger_g_i == 3:
        cp.pixels[3] = ORANGE
    elif hunger_g_i == 4:
        cp.pixels[5] = ORANGE
    elif hunger_g_i == 5:
        cp.pixels[4] = ORANGE
    elif hunger_g_i == 6:
        cp.pixels[6] = ORANGE
    elif hunger_g_i == 7:
        cp.pixels[2] = ORANGE
    elif hunger_g_i == 8:
        cp.pixels[8] = ORANGE
    elif hunger_g_i == 9:
        cp.pixels[0] = ORANGE
    else:
        cp.pixels.fill(OFF)
    hunger_g_i = (hunger_g_i + 1) % 11

def you_are_so_kind():
    global yask_i
    if yask_i == 0:
        for i in [4,5,7,8,9,0,1,2]:
            cp.pixels[i] = RED
    elif yask_i == 1:
        for i in [7,2]:
            cp.pixels[i] = OFF
    elif yask_i == 2:
        for i in [8,1]:
            cp.pixels[i] = OFF
    elif yask_i == 2:
        for i in [9,0]:
            cp.pixels[i] = OFF
    elif yask_i == 3:
        for i in [9,0]:
            cp.pixels[i] = RED
    elif yask_i == 4:
        for i in [6,3]:
            cp.pixels[i] = RED  
    elif yask_i == 6:
        for i in [6,3]:
            cp.pixels[i] = OFF                     
    elif yask_i == 7:
        for i in [8,1]:
            cp.pixels[i] = RED
    elif yask_i == 8:
        for i in [7,2]:
            cp.pixels[i] = RED
    yask_i = (yask_i + 1) % 9

def pointing():
    global pointing_i
    cp.pixels[pointing_i] = OFF
    cp.pixels[(pointing_i +5) % 10] = OFF
    pointing_i = (pointing_i + 1) % 10
    cp.pixels[pointing_i] = WHITE
    cp.pixels[(pointing_i +5) % 10] = WHITE

def rock_n_roll():
    global rnr_i, rnr_color
    cp.pixels[rnr_i] = rnr_color
    cp.pixels[(rnr_i +5) % 10] = rnr_color
    rnr_i = (rnr_i + 1) % 10
    if rnr_i in  [0,5]:
        rnr_color = RED if rnr_color == GRAY else GRAY

def peace():
    peace_rainbow.animate()

def clear():
    cp.pixels.fill(OFF)

# The animation comments are perlim
SPECIAL_ANIMATIONS = {
    "Spiderman": spiderman,
    "Thumb Up": thumbs_up, # pixels do thor motion in direction
    "Thumb Down": thumbs_down,
    "Thumb Left": thumbs_left,
    "Thumb Right": thumbs_right,
    "ILY": heart, # beating heart
    "Open Palm": iron_man, # beating blue (iron man)
    "Okay": okay, # rainbow swirl
    "Four": four, # top, left, right, bottom light up
    "Three": three, # three are lighted up
    "Puppet": puppet, # open and close mouth (2 leds out on left side, the 2 again one one each side of the already off, the close mouth then repeat)
    "Check": check, # slowly fill up pixels in circle
    "Fist": fist, # og idea of hulk in red
    "Call": call, # spin a light in circle (captain america)
    "Claw": claw, # claw motion (wolverine)? top 4/5 pixel go out or like thanos animation
    "Peace": peace, # rainbow something
    "Hunger Games": hunger_games, # idk fill pixels in circle and then go over of them going out
    "Gun": gun, # flash light on and off
    "Star Trek": star_trek, # first 2 yellow, the next 2 white, repeat? slow move up
    "Rock n' Roll": rock_n_roll, # pulse?
    "Fancy": fancy, # botton right, 2 bottom left, 3 bottom right 2 top left the only botton right and repeat (or like strange sparke)
    "Ring": ring, # top 2 white, rest gold with pulse brightness
    "You are so Kind": you_are_so_kind, # red and white or just red pulse
    "Pointing": pointing, # top 3 and bottom 1 opposite side, turn off repeat in different circle, far away one first, then 2 outer, then inner
    "W": w, # 2 center and 2 bottom, then 2 bottom off and 2 top on, 2 top off and repeat
    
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

def clear_puppet():
    global puppet_index
    puppet_index = False
    cp.pixels.fill(OFF)
def clear_check():
    global check_color, check_index
    check_color = CYAN
    check_index = 0
    cp.pixels.fill(OFF)

def clear_fist():
    global fist_brightness, fist_index
    fist_brightness = DEFAULT_BRIGHTNESS
    fist_index = 0
    cp.pixels.fill(OFF)

def clear_call():
    global call_index
    call_index = 0
    cp.pixels.fill(OFF)

def clear_claw():
    global claw_index
    claw_index = 0
    cp.pixels.fill(OFF)

def clear_gun():
    global gun_index
    gun_index = 0
    cp.pixels.brightness = DEFAULT_BRIGHTNESS
    cp.pixels.fill(OFF)

def clear_fancy():
    cp.pixels.brightness = DEFAULT_BRIGHTNESS
    cp.pixels.fill(OFF)

def clear_ring():
    global ring_flag
    ring_flag = True
    cp.pixels.fill(OFF)

def clear_star_trek():
    global star_r, star_b, star_y
    star_r, star_b, star_y = 3,6,0
    cp.pixels.fill(OFF)

def clear_w():
    global w_index 
    w_index = 0 
    cp.pixels.fill(OFF)

def clear_hunger_games():
    global hunger_g_i
    hunger_g_i = 0 
    cp.pixels.fill(OFF)

def clear_you_are_so_kind():
    global yask_i
    yask_i = 0
    cp.pixels.fill(OFF)

def clear_pointing():
    global pointing_i
    pointing_i = 0
    cp.pixels.fill(OFF)

def clear_rnr():
    global rnr_i, rnr_color
    rnr_i, rnr_color = 0, GRAY
    cp.pixels.fill(OFF)

CLEAR_ANIMATIONS = {
    "Spiderman": clear_spiderman,
    "idle": clear,
    "Fist": clear_fist,
    "Claw": clear_claw,     
    "Peace": clear,
    "Hunger Games": clear_hunger_games,
    "Open Palm": clear,
    "Three": clear,
    "Gun": clear_gun,
    "Puppet": clear_puppet,
    "Call": clear_call,
    "Okay": clear,
    "Star Trek": clear_star_trek,
    "Rock n' Roll": clear_rnr,
    "Thumb Unknown": clear,
    "Thumb Up": clear_thumbs_up,
    "Thumb Down": clear_thumbs_down,
    "Thumb Left": clear_thumbs_left,
    "Thumb Right": clear_thumbs_right,
    "Fancy": clear_fancy,
    "Ring": clear_ring,
    "You are so Kind": clear_you_are_so_kind,
    "Pointing": clear_pointing,
    "W": clear_w,
    "Four": clear,
    "Check": clear_check,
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