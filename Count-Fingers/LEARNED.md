# Count-Fingers --> Learned
First project using **hand_landmarker.task**, paired with the CPX. It is also the first project to split MediaPipe and main PC logic in different files, rather than it being inline. The goal: count extended fingers correctly regardless of hand orientation — palm facing toward or away from the camera, or the hand not sitting parallel to the camera's image plane, and left vs right hand.

The approach relies on landmark geometry relative to other points on the hand — angles and vector directions — rather than absolute (x, y) position, which is what makes it robust to the hand moving around the frame.

## Results

<div>
Video Placeholder
</div>

<div style="display: flex; flex-wrap: wrap; gap: 10px;">
    <div>
        <img src="media/zero.png" width="250">
        <p>Zero</p>
    </div>
    <div>
        <img src="media/one.png" width="250">
        <p>One</p>
    </div>
    <div>
        <img src="media/two.png" width="250">
        <p>Two</p>
    </div> 
    <div>
        <img src="media/three.png" width="250">
        <p>Three</p>
    </div>
    <div>
        <img src="media/four.png" width="250">
        <p>Four</p>
    </div>
    <div>
        <img src="media/five.png" width="250">
        <p>Five</p>
    </div>
    <div>
        <img src="media/six.png" width="250">
        <p>Six</p>
    </div>
    <div>
        <img src="media/seven.png" width="250">
        <p>Seven</p>
    </div>
    <div>
        <img src="media/eight_2.png" width="250">
        <p>Eight - no thumbs</p>
    </div>
    <div>
        <img src="media/nine.png" width="250">
        <p>Nine</p>
    </div>
    <div>
        <img src="media/ten.png" width="250">
        <p>Ten</p>
    </div>
    <div>
        <img src="media/five_2.png" width="250">
        <p>Five - all fingers extended one hand</p>
    </div>
    <div>
        <img src="media/flipped_ten.png" width="250">
        <p>Ten - hands flipped</p>
    </div>
    <div>
        <img src="media/ten_1.png" width="250">
        <p>Ten</p>
    </div>
    <div>
        <img src="media/thumbs_down.png" width="250">
        <p>Two - Thumbs down</p>
    </div>
    <div>
        <img src="media/thumbs_out.png" width="250">
        <p>Two - Thumbs outward</p>
    </div>
    <div>
        <img src="media/two_2.png" width="250">
        <p>Two - Thumbs inward</p>
    </div>
    <div>
        <img src="media/two_3.png" width="250">
        <p>Two - Thumbs uo</p>
    </div>
</div>

## Extension detection
 
### Index, Middle, Ring, Pinky
 
A finger counts as extended when **both** conditions hold:
 
1. **Straightness** — the angle at PIP–DIP–TIP is greater than `EXTENDED_FINGER_THRESHOLD = 170°`. A straight finger's PIP-DIP-TIP angle approaches 180°; a curled finger's is smaller.
2. **Direction** — `dot(MCP→TIP, MCP→WRIST) < 0`. The tip must point *away* from the wrist. Without this check, a finger that's straight but folded flat across the palm (rather than sticking up) would still pass the angle test and get misclassified as extended.

### Thumb
 
The thumb uses a different test: the sign of `cross(TIP→MCP_thumb, MCP_thumb→MCP_index)`. This checks which side of the Thumb-MCP–Index-MCP line the thumb tip falls on — crossing to the other side flips the sign. Because cross-product sign depends on point order and flips under mirroring, this has to account for handedness (left/right) and whether the camera feed is flipped.

### Coordinate space
 
Uses `(x, y)` image-space `hand_landmarks`, not `hand_world_landmarks`. World landmarks give 3D coordinates in meters, centered on the hand's geometric center — in theory a more physically meaningful space for angle/geometry math, since it's supposed to be scale- and distance-invariant.
 
In practice, world landmark values weren't consistent in my own testing, and this isn't just me — [MediaPipe issue #5571](https://github.com/google-ai-edge/mediapipe/issues/5571) reports the same thing: 2D landmarks track cleanly, but the corresponding world landmarks come out "weird," with the z dimension being the noisiest part. `(x, y)` image landmarks were the more stable choice by comparison, so that's what the extension math above uses.

## Improvements

- If the CPX_PORT is None or the connection of serial port not avaiable it will ask the user to input a integer for the com port number. This is also used as a remainder for the user to plug in the CPX and for the program to not automatically crash if the CPX is not already plugged in. 
> When plug in the CPX and run the main.py on the PC it is assumed the CPX is programmed correctly

## Limitations
 
- **Thumb tucked-but-not-crossed:** the test only checks whether the thumb has crossed the Thumb-MCP–Index-MCP line. A thumb resting against the palm next to the index finger, without crossing that line, still reads as extended.
- **Fist orientation asymmetry:** thumb-over-fingers reads correctly as not extended. Thumb-under-fingers is harder for the model to track — the occlusion adds noise to the landmark data, which propagates into the extension math and can produce unexpected results.
- **Off-angle accuracy:** as the wrist-to-fingertip vector approaches perpendicular to the camera, landmark detection accuracy drops, which degrades the input to the extension math regardless of how the geometry is computed.