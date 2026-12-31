# TODO
if have 1 hand - it control all 10 LEDS
if have 2 hands - have half LEDS controlled by 1 hand and half by the other
optional: if both hands are doing same action: animation, 2 thumbs up light moving up and down

Have the left side of the cpx controls by the hand that is more on the left side of the screen (x of wrist value) and not handness as it could be 2 lefts or 2 rights


``` Tera Term terminal connected the COM4 the debug line of the cpx, this looks good, ready to start making states for the cpx
Auto-reload is on. Simply save files over USB to run them or enter REPL to disable.
code.py output:
RAM free: 123696 bytes
Left: b'None' Right: b'None'
Left: b'Open Palm' Right: b'None'
Left: b'Four Fingers' Right: b'None'
Left: b'ILY' Right: b'None'
Left: b"Rock n' Roll" Right: b'None'
Left: b"Rock n' Roll" Right: b'Open Palm'
Left: b'None' Right: b'None'
```

Sinerios:
1 hand - all the lights on that 1 color
2 hands doing different gestures - half lights do one color and other do different color
2 hands doing the same gestures - cpx leds do all 1 color for 2 secs than a possible animation with that color (randomly or set per gesture)
no hands - idle

CPX is green at the start, goes idle when the message has left is "None" (aka there is no hands)


elif left is right and left in ACTIONS:
- only works if the strings of left and right is length of 10 or less for the cpx. So have to do ==
- is checks if the object is the same, == checks that the values are the same


12/23/26
//import addition
from adafruit_led_animation.animation.rainbowcomet import RainbowComet
//declaring addition
cp.pixels.auto_write = False
// declaring the okay animation
okay_comet = RainbowComet(cp.pixels, speed=0.05, tail_length=10, bounce=True)

def okay():
    okay_comet.animate()

In the loop of animations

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

Had to add the adafruit_led_animation library to the cpx. 
For the loading of the import animation  to work I had to manually set the cp.pixels.auto_write = False.
The default value is true to that cp.pixels.fill(GREEN) would automatically update the cpx leds.
With that value false, to update the leds you must run cp.pixels.show() after the cp.pixels.fill() for the leds to be updated

12/28
I have created several animations and fixed some issues. the animations and wrote most of the code. Claude helped with troubleshooting 

# Bugs and Fixes: `code.py` (CircuitPython board side)
 
## Crashes
 
| Problem | Cause | Fix |
|---|---|---|
| `ValueError: NEOPIXEL in use` at startup | Importing `cp` already claims the NeoPixel pin; `neopixel.NeoPixel(board.NEOPIXEL, ...)` claimed it again | Removed `board`, `neopixel`, and the second pixel object; everything uses `cp.pixels` |
| `KeyError` on an unknown one-hand gesture | `ACTIONS[left]` was used without checking the key | `if right == "None" and left in ACTIONS:` |
| `KeyError` on a two-hand gesture with no animation, such as `Thumb Unknown` | The gesture has a color but no entry in `SPECIAL_ANIMATIONS` | `animation = SPECIAL_ANIMATIONS.get(left)`, then run it only if it exists |
 
## Display
 
| Problem | Cause | Fix |
|---|---|---|
| One-hand and mixed gestures stopped showing | Creating a `RainbowComet` sets `auto_write = False` on `cp.pixels`, so changes stay in RAM | Set `cp.pixels.auto_write = False` once at the top; call `cp.pixels.show()` after gesture handling |
| Red USB error blink did not show | No `show()` after the `fill` calls | Added `cp.pixels.show()` after each `fill` in the error loop |
 
## Animations
 
| Gesture | Problem | Cause | Fix |
|---|---|---|---|
| Okay | Animation never played | A new `RainbowComet` was created on every call and never drawn | Create `okay_comet` once at the top; call `okay_comet.animate()` in `okay()` |
| Okay, Peace | Risk of skipped frames | `speed=0.2` matched `INTERVAL = 0.20` | `speed=0.05` |
| Fist | Brightness never ramped up | `fist_brightness + 0.02` was never saved | `fist_brightness += 0.06` |
| Fist | Later cycles were one step short | The index increased right after `clear_fist()` reset it | Moved `fist_index += 1` inside the `if` block |
| Fist | Brightness carried over to the next gesture | `clear_fist()` reset the variable but not the LEDs | `cp.pixels.brightness = DEFAULT_BRIGHTNESS` in `clear_fist()` |
| You are so Kind | One step could never run | `yask_i == 2` appeared twice | Removed the duplicate branch and kept the existing timing |
| Open Palm | Pulse did not restart from the beginning | `CLEAR_ANIMATIONS` used `clear`, which does not reset its state | Mapped `"Open Palm"` to `clear_iron_man` |
 
## Cleanup
 
| Change | Reason |
|---|---|
| Replaced `is` with `==` for `"None"` and `0` | `is` checks identity, not equality |
| `clear_puppet()` resets `puppet_index` to `0` instead of `False` | It is a step counter, not a flag |
| Deleted the `thumbs_up` and `thumbs_down` tuples | The functions with the same names overwrote them |
 
## Rules to remember
 
| Rule | Why |
|---|---|
| Use `cp.pixels` everywhere | A pin can have only one owner |
| Call `cp.pixels.show()` after drawing | Nothing appears without it when `auto_write = False` |
| Create animation library objects once, then call `.animate()` repeatedly | Recreating them resets their position and timing |
| Keep animation `speed` shorter than `INTERVAL` | Equal values can skip frames |
| Restore `cp.pixels.brightness` in the clear function | Otherwise it carries over to the next gesture |


### When I added the files for the pc in this repository and tested it the font of the openCV was off. I checked the versions of numpy, openCV, and mediapipe of the two repos and the configurations where different. 
```
  python -c "import sys, cv2, numpy, mediapipe; print(sys.executable); print('cv2', cv2.__version__); print('numpy', numpy.__version__); print('mediapipe', mediapipe.__version__)"
```
Then I changed those librarys to the version of the mediapipe repo that I used to tune my project
```
python -m pip install "mediapipe==1.0.1" "opencv-contrib-python>=5,<6" "numpy==2.4.6"  
python -m pip install "opencv-contrib-python==5.0.0.*"    
```
Can Check with ...
```
python -c "import sys, cv2, numpy, mediapipe; print(sys.executable); print('cv2', cv2.__version__); print('numpy', numpy.__version__); print('mediapipe', mediapipe.__version__)"
```


Then when I ran the project again, the font looked how I expected on the screen from openCV!

The last I will do is comment out the function calls for drawing debug functions like the drawing the angles and skeleton.

## Last Note: 
This project took me about 4 months. It was long, difficult at times, and a project idea I had for a long time. The most difficult partswere  the data follow of detecting gesture and changing the data follow from just extended y/n to extended, closed, curled for index, middle, ring, pinky fingers and extended, near, closed for thumb!
