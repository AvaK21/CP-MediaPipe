# Gesture Project
Gestures: Open palm vs. Star Trek salute? Same fingers extended… so how does a program differentiate between them? 


<table>
<th>
<td>Gestures</td>
</th>
<tr>
<td><img src="Gestures\media\peace.png" width="350"/><br>Peace</td>
<td><img src="Gestures\media\ILY.png" width="350"/><br>I Love You</td>
<td><img src="Gestures\media\star_trek.png" width="350"/><br>Star Trek </td>
</tr>
<tr>
<td><img src="Gestures\media\open_palm.png" width="350"/><br>Open Palm</td>
<td><img src="Gestures\media\call.png" width="350"/><br>Call</td>
<td><img src="Gestures\media\puppet.png" width="350"/><br>Puppet </td>
</tr>
<tr>
<td><img src="Gestures\media\2_dif\up_down.png" width="350"/><br>Thumb Up, Thumb Down</td>
<td><img src="Gestures\media\2_dif\three_left.png" width="350"/><br>Three, Thumb Left</td>
<td><img src="Gestures\media\2_dif\ily_check.png" width="350"/><br>I Love You, Check </td>
</tr>
<tr>
<td><img src="Gestures\media\2_same\okay.png" width="350"/><br>Okay (x2)</td>
<td><img src="Gestures\media\2_same\rnr.png" width="350"/><br>Rock 'n Roll (x2)</td>
<td><img src="Gestures\media\2_dif\ily_check.png" width="350"/><br>Fist (x2) </td>
</tr>
</table>

List of the main gestures
1. Fist
2. Claw
3. Peace 
4. Hunger Games
5. Open Palm
6. Three
7. Gun
8. Puppet
9. Call
10. Okay
11. Star Trek
12. Spiderman
13. Rock 'n Roll
14. Thumb Up
15. Thumb Left
16. Thumb Right
17. Thumb Down
18. Fancy
19. Ring
20. You are so Kind
21. Pointing
22. W
23. Four
24. Check
25. ILY

> Most of the gestures have images in the Gestures/media folder


## WHY
Google’s MediaPipe Gesture Recognizer comes with 7 gestures. I wanted a program to detect more, so I made one that detects 20+ using MediaPipe’s Hand Landmark model, which tracks 21 points per hand.

## Comments
My first version stored each finger as 1 (extended) or 0 (not extended) and looked up the pattern in a dictionary. However, curled and closed fingers got the same value, which limited how many gestures I could represent.
So I added more finger states:
Index, middle, ring, pinky: extended, curled, or closed
Thumb: extended, near, or closed

Some gestures still have the same finger position patterns, such as:
🖖 Open palm and Star Trek
👍 Thumbs up, down, left, and right
Those go through an additional function to tell them apart.

The final gesture is debounced and sent over serial to an Adafruit Circuit Playground Bluefruit:
🖐 One hand: LEDs light up in that gesture's color
🙌 Two different gestures: LEDs split to show both colors
✨ Two matching gestures: that gesture's animation plays 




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

## Dataflow

**PC**

1. Capture: read a camera frame and mirror it.
2. Detect: send it to MediaPipe asynchronously. A callback stores the latest result.

3. Finger states:
- **Index, Middle, Ring, Pinky:**
    - Closed: the tip is near the palm center, or closer to the wrist than to its own knuckle.
    - Extended: the tip reaches far enough from the knuckle, and both joints are at least 165°.
    - Curled: else.

- **Thumb:**
    - Extended: Tip is on outside of the hand, and not near the index knuckle.
    - Near: Tip **is** near the index knuckle, **OR** Tip is on the outside and the middle joint is near the index knuckle.
    - Closed: Tip has crossed over to the palm side and **isn't** near the index knuckle.

4. Lookup: try the exact pattern (NCCCC), then a simplified one (tffff).
5. Lookalikes: if the match is a function, it decides using angles, distances, or direction.
6. Slots: sort hands left to right by wrist position.
7. Debounce: each slot must hold for 5 loops in a row.
8. Send: write left_right\n, only when the state changes.

**CPB**

9. Parse: buffer the bytes, then split on the newline and _.
10. Display: one hand fills the LEDs, and different gestures split them. Matching gestures show solid color, then animate on a non-blocking timer.