"""
Hand Analyzer Module
=========================
By: Ava K. 
Date: 12/18/26

NOTES
"""
import os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmark, HandLandmarksConnections
from typing import Callable
from enum import IntEnum

# --- MediaPipe aliases ---

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
HandLandmarkerResults = mp.tasks.vision.HandLandmarkerResult
VisionRunningMode = mp.tasks.vision.RunningMode

# --- Constants ---
#Debug visualizations optional via a debug flag.
# options as strings: Star Trek, metal_spider, okay, puppet, pattern, gun, peace
DEBUG = None  # Set to an option to enable debug prints and visualizations

# Triplets (a,b,c), b is vertex, used to calculate angles used to determine if fingers are extended
JOINT_LIST = [ 
    [HandLandmark.THUMB_MCP,            HandLandmark.THUMB_IP,          HandLandmark.THUMB_TIP],
    [HandLandmark.INDEX_FINGER_MCP,     HandLandmark.INDEX_FINGER_PIP,  HandLandmark.INDEX_FINGER_DIP],
    [HandLandmark.INDEX_FINGER_PIP,     HandLandmark.INDEX_FINGER_DIP,  HandLandmark.INDEX_FINGER_TIP], 
    [HandLandmark.MIDDLE_FINGER_MCP,    HandLandmark.MIDDLE_FINGER_PIP,  HandLandmark.MIDDLE_FINGER_DIP],
    [HandLandmark.MIDDLE_FINGER_PIP,    HandLandmark.MIDDLE_FINGER_DIP, HandLandmark.MIDDLE_FINGER_TIP],
    [HandLandmark.RING_FINGER_MCP,      HandLandmark.RING_FINGER_PIP,  HandLandmark.RING_FINGER_DIP],
    [HandLandmark.RING_FINGER_PIP,      HandLandmark.RING_FINGER_DIP,   HandLandmark.RING_FINGER_TIP], 
    [HandLandmark.PINKY_MCP,            HandLandmark.PINKY_PIP,         HandLandmark.PINKY_DIP], 
    [HandLandmark.PINKY_PIP,            HandLandmark.PINKY_DIP,         HandLandmark.PINKY_TIP], 
    ]
FINGER_CHAIN = (   # (finger, MCP, PIP, DIP, TIP) (for a loop to go thro index, middle, ring, and pinky - FingerPos)
    ("index", HandLandmark.INDEX_FINGER_MCP,  HandLandmark.INDEX_FINGER_PIP,  HandLandmark.INDEX_FINGER_DIP,  HandLandmark.INDEX_FINGER_TIP),
    ("middle", HandLandmark.MIDDLE_FINGER_MCP, HandLandmark.MIDDLE_FINGER_PIP, HandLandmark.MIDDLE_FINGER_DIP, HandLandmark.MIDDLE_FINGER_TIP),
    ("ring", HandLandmark.RING_FINGER_MCP,   HandLandmark.RING_FINGER_PIP,   HandLandmark.RING_FINGER_DIP,   HandLandmark.RING_FINGER_TIP),
    ("pinky",HandLandmark.PINKY_MCP,         HandLandmark.PINKY_PIP,         HandLandmark.PINKY_DIP,         HandLandmark.PINKY_TIP),
)
PALM_POINTS = (HandLandmark.WRIST, HandLandmark.INDEX_FINGER_MCP, HandLandmark.MIDDLE_FINGER_MCP,
               HandLandmark.RING_FINGER_MCP, HandLandmark.PINKY_MCP)

FINGER_TIPS = (HandLandmark.INDEX_FINGER_TIP, HandLandmark.MIDDLE_FINGER_TIP,
               HandLandmark.RING_FINGER_TIP, HandLandmark.PINKY_TIP)

# Estimates — from testing, may need to be tuned 
CLOSED_TIP_PALM_MAX  = 0.35   # tip-to-palm-center / palm_size
EXTENDED_REACH_MIN   = 0.50   # tip-to-MCP / palm_size 
PINKY_EXTENDED_REACH_MIN = 0.40   # pinky tip-to-MCP / palm_size 
EXTENDED_JOINT_MIN   = 165.0  # interior angle at PIP and DIP
THUMB_NEAR_MAX = 0.30   # thumb tip-to-index-mcp/ palm_size
PINCH_THRESHOLD = 0.2
PUPPET_MIN_THRESHOLD = 3
PUPPET_TOUCH_MAX = 0.7
PUPPET_CLAW_MAX = 0.35
GUN_THREE_ANGLE_THRESHOLD = 35
PEACE_GAME_ANGLE_THRESHOLD = 25


STAR_TREK_THRESHOLD = 35  # Minimum PIP-MCP-PIP angle (degrees) for the possibility that a hand is making the "Star Trek" gesture between middle and ring.
STAR_TREK_PI_THRESHOLD = 45  # maximum PIP-MCP-PIP angle (degrees) for the possibility that a hand is making the "Star Trek" gesture for pinky and index.
#------------- Gestures ------------
    # Assumption: 
    #     list[FingerPos] (thumb, index, middle, ring, pinky) representing the state of each finger 
    #     Index, Middle, Ring, Pinky finger use CLOSED, CURLED, EXTENDED
    #     Thumb uses CLOSED, EXTENDED, NEAR (the palm)
    #     1 hand is evaluated at a time. If multiple hands are detected, this function should be called for each hand separately.

# index, middle, ring, pinky
class FingerPos(IntEnum):
    # Index, Middle, Ring, Pinky finger use CLOSED, CURLED, EXTENDED
    # Thumb uses CLOSED, EXTENDED, NEAR (the palm)
    CLOSED   = 0
    EXTENDED = 1
    CURLED   = 2
    NEAR     = 3

LETTER = {
    FingerPos.CLOSED: 'C',
    FingerPos.EXTENDED: 'E',
    FingerPos.CURLED: 'U',
    FingerPos.NEAR: 'N',
}

#What each letter means
SYMBOLS: dict[str, frozenset[FingerPos]] = {
    'C': frozenset({FingerPos.CLOSED}),
    'E': frozenset({FingerPos.EXTENDED}),
    'U': frozenset({FingerPos.CURLED}),
    'N': frozenset({FingerPos.NEAR}),
    'f': frozenset({FingerPos.CLOSED, FingerPos.CURLED}),
    't': frozenset({FingerPos.CLOSED, FingerPos.NEAR}),
}

def to_letters(finger_positions: list[FingerPos]) -> str:
    """Convert a list of FingerPos to a string pattern."""
    return ''.join(LETTER[pos] for pos in finger_positions)

def to_symbols(letters: str) -> str:
    """Convert a string of letters to a string of symbols."""
    thumb = "t" if letters[0] in "CN" else "E"
    fingers = "".join("f" if l in "CU" else "E" for l in letters[1:] )
    return thumb + fingers

def tips_touching_thumb(hand_landmark, claw: bool = False) -> int:
    """Count the number of fingertips that are touching the thumb tip."""
    Threshold = PUPPET_CLAW_MAX if claw else PUPPET_TOUCH_MAX
       
    palm_size = distance_lm(hand_landmark[HandLandmark.WRIST], hand_landmark[HandLandmark.MIDDLE_FINGER_MCP])
    if palm_size < 1e-6:
        return 0
    thumb_tip = hand_landmark[HandLandmark.THUMB_TIP]
    ratios = [distance_lm(thumb_tip, hand_landmark[tip]) / palm_size for tip in FINGER_TIPS]
    
    touching = sum(r < Threshold for r in ratios)

    if DEBUG == "puppet":
        print(f"Claw: {claw}, Touching: {touching}, Ratios: {ratios}")

    return touching


def thumb_l(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    """
    Recognize a thumb gesture based on orientation and handedness.
    
    Exception: 3+ fingertips touching the thumb tip = Puppet.
    """

    if tips_touching_thumb(hand_landmark, claw = False) >= PUPPET_MIN_THRESHOLD:
        return "Puppet"


    wrist = lm_to_vec(hand_landmark[HandLandmark.WRIST])
    thumb_tip = lm_to_vec(hand_landmark[HandLandmark.THUMB_TIP])

    
    # np.linalg.norm(a-b) is distance, to compare other distances to it relatively

    thumb_vec = thumb_tip - wrist
    length = np.linalg.norm(thumb_vec)
    if length <1e-6:
        return "Thumb Unknown"  # Avoid division by zero if the thumb tip is at the wrist
    dx, dy = thumb_vec / length  # Normalize the vector to unit length dx^2 + dy^2 = 1

    # Dot with axis unit vectors to determine direction
    up_score = -dy  # (dx, dy) · (0, -1) = -dy  (up is neg y direction bc, lower y is at top)
    left_score = -dx  #(dx, dy) · (-1,0) = -dx  (left is neg x direction bc, lower x is at left)

    if abs(up_score) > abs(left_score):
        return "Thumb Up" if up_score > 0 else "Thumb Down"
    else:
        return "Thumb Left" if left_score > 0 else "Thumb Right"

def metal_spider(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    """
    Recognize whether the hand is making a "Metal" or "Spiderman" gesture. 
    Expected to be called only when the extended fingers are (tEffE) (index and pinky extended and others are closed or curled or near)

    if the palm is facing and the fingers are pointed up = Rock n' Roll
    else Spiderman ... palm away or fingers are pointed down
    Args:
        hand_landmark: List of MediaPipe hand landmarks for a single hand.
        hand_label: String label for the hand ("Left" or "Right").
        finger_position: List of enum for each finger
        palm_facing: Boolean indicating the direction the palm is facing (True if facing camera, False if facing away from camera).
    """
    
    wrist =  lm_to_vec(hand_landmark[HandLandmark.WRIST])
    index_tip = lm_to_vec(hand_landmark[HandLandmark.INDEX_FINGER_TIP])
    index_vec = index_tip - wrist
    length = np.linalg.norm(index_vec)
    if length <1e-6:
        return "Thumb Unknown"  # Avoid division by zero
    dx, dy = index_vec / length

    #Dot product of direction up
    up_score = -dy  # (dx, dy) · (0, -1) = -dy  (up is neg y direction bc, lower y is at top)
    if DEBUG == "metal_spider":
        print(f"up_score: {up_score}, palm_facing: {palm_facing}")
    if up_score > 0 and palm_facing:
        return "Rock n' Roll"
    else:
        return "Spiderman"




def open_palm_l(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    """
    Recognize an open palm gesture based on the extended fingers.
    Assumption: 
         list[FingerPos] (thumb, index, middle, ring, pinky) representing the state of each finger 
         Index, Middle, Ring, Pinky finger use CLOSED, CURLED, EXTENDED
         Thumb uses CLOSED, EXTENDED, NEAR (the palm)
         1 hand is evaluated at a time. If multiple hands are detected, this function should be called for each hand separately.
   
    Args:
        hand_landmark: List of MediaPipe hand landmarks for a single hand.
        hand_label: String label for the hand ("Left" or "Right").
    
    Returns:
        A string representing the recognized gesture.
    """
    thumb_position = finger_position[0]
    middle_angle = angle_between(hand_landmark[HandLandmark.MIDDLE_FINGER_PIP], hand_landmark[HandLandmark.MIDDLE_FINGER_MCP], hand_landmark[HandLandmark.RING_FINGER_PIP])
    pinky_angle = angle_between(hand_landmark[HandLandmark.RING_FINGER_PIP], hand_landmark[HandLandmark.RING_FINGER_MCP], hand_landmark[HandLandmark.PINKY_PIP])
    index_angle = angle_between(hand_landmark[HandLandmark.INDEX_FINGER_PIP], hand_landmark[HandLandmark.INDEX_FINGER_MCP], hand_landmark[HandLandmark.MIDDLE_FINGER_PIP])

    if DEBUG == "Star Trek":
        print(f"STAR_TREK_THRESHOLD: {STAR_TREK_THRESHOLD}, STAR_TREK_PI_THRESHOLD: {STAR_TREK_PI_THRESHOLD}")
        print(f"middle_angle: {middle_angle}, pinky_angle: {pinky_angle}, index_angle: {index_angle}")

    if middle_angle > STAR_TREK_THRESHOLD and thumb_position == FingerPos.EXTENDED and pinky_angle < STAR_TREK_PI_THRESHOLD and index_angle < STAR_TREK_PI_THRESHOLD: # The angle is present and thumb is extended
        
        return "Star Trek"
    else:
        return "Open Palm"

def okay_three(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    """
    Recognize an "Okay" or "Three" gesture based on if the index and thumb tips are close in distance.

    
    Args:
        hand_landmark: List of MediaPipe hand landmarks for a single hand.
        hand_label: String label for the hand ("Left" or "Right").
        finger_position: List of enums of the fingers
        palm_facing: boolean of palm facing the camera
    
    Returns:
        A string representing the recognized gesture.
    """
    # Check if the index and thumb tips are close in distance
    palm_size = distance_lm(hand_landmark[HandLandmark.WRIST], hand_landmark[HandLandmark.MIDDLE_FINGER_MCP])
    distance = distance_lm(hand_landmark[HandLandmark.INDEX_FINGER_TIP], hand_landmark[HandLandmark.THUMB_TIP]) / max(palm_size, 1e-6)
    if DEBUG == "okay":
        print(f"distance: {distance}")
    if distance < PINCH_THRESHOLD:  # Adjust threshold as needed
        return "Okay"
    else:
        return "Three"
def okay_call(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    """
    Recognize a "Call" gesture based on the position of the fingers.

    Args:
        hand_landmark: List of MediaPipe hand landmarks for a single hand.
        hand_label: String label for the hand ("Left" or "Right").
        finger_position: List of enums of the fingers
        palm_facing: boolean of palm facing the camera

    Returns:
        A string representing the recognized gesture.
    """
    # Check if the index and thumb tips are close in distance
    palm_size = distance_lm(hand_landmark[HandLandmark.WRIST], hand_landmark[HandLandmark.MIDDLE_FINGER_MCP])
    distance = distance_lm(hand_landmark[HandLandmark.INDEX_FINGER_TIP], hand_landmark[HandLandmark.THUMB_TIP]) / max(palm_size, 1e-6)

    if distance < PINCH_THRESHOLD:  # Adjust threshold as needed
        if DEBUG == "okay":
            print(f"Okay distance: {distance}")
        return "Okay"
    else:
        if DEBUG == "okay":
            print(f"Call distance: {distance}")
        return "Call"

def claw_puppet(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    return "Puppet" if tips_touching_thumb(hand_landmark, claw = True) >= PUPPET_MIN_THRESHOLD else "Claw"

def gun_three(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    index_angle = angle_between(hand_landmark[HandLandmark.INDEX_FINGER_PIP], hand_landmark[HandLandmark.INDEX_FINGER_MCP], hand_landmark[HandLandmark.MIDDLE_FINGER_PIP])
    
    if DEBUG == "gun":
        print(f"Gun/Three angle: {index_angle}")

    if index_angle < GUN_THREE_ANGLE_THRESHOLD:
        return "Gun"
    else:
        return "Three"

def peace_game(hand_landmark, hand_label, finger_position, palm_facing) -> str:
    """ Checks if making the peace sign or hunger games symbol."""
    index_angle = angle_between(hand_landmark[HandLandmark.INDEX_FINGER_PIP], hand_landmark[HandLandmark.INDEX_FINGER_MCP], hand_landmark[HandLandmark.MIDDLE_FINGER_PIP])
    
    if DEBUG == "peace":
        print(f"peace/game angle: {index_angle}")

    if index_angle > PEACE_GAME_ANGLE_THRESHOLD:
        return "Peace"
    else:
        return "Hunger Games"

# Thumb, index, middle, ring, pinky
GESTURES_TEST: dict[str, str | Callable] = {
    ("CCCCC"): "Fist",
    ("NCCCC"): "Fist",
    ("tffff"): claw_puppet,
    ("Effff"): thumb_l,
    ("EEEEE"): open_palm_l, # or stark trek
    ("tEffE"): metal_spider, # Based on palm facing
    ("tfffE"): "Fancy",
    ("tffEf"): "Ring",
    ("tfEff"): "You are so Kind",
    ("tfEEE"): okay_three,  # pinch decides Okay vs Three
    ("EfEEE"): okay_three,
    ("EffEE"): okay_three,  # relaxed middle finger, exact letters
    ("NCCEE"): okay_three,
    ("EfEff"): okay_three,
    ("EfEfE"): okay_three,
    ("EfEEf"): okay_three, 
    ("NUUEE"): okay_three,
    ("EfffE"): okay_call,   # covers every middle/ring curled-or-closed variant
    ("tEfff"): "Pointing",
    ("tEEff"): peace_game,
    ("tEEEf"): "W",
    ("tEEEE"): "Four",
    ("EEEfE"): "Four",
    ("EEEEf"): "Four",
    ("EEfEE"): "Four",
    ("ECEEE"): "Four",
    ("EEfff"): "Check",
    ("EEffE"): "ILY",
    ("EEEff"): gun_three, # or Three
}

def recognize_gesture(finger_position: list[FingerPos], hand_landmark, hand_label, palm_facing) -> str:
    """
    Recognize a gesture based on the extended fingers.
    Assumption: 
         list[FingerPos] (thumb, index, middle, ring, pinky) representing the state of each finger 
         Index, Middle, Ring, Pinky finger use CLOSED, CURLED, EXTENDED
         Thumb uses CLOSED, EXTENDED, NEAR (the palm)
         1 hand is evaluated at a time. If multiple hands are detected, this function should be called for each hand separately.


    
    Returns:
        A string representing the recognized gesture.
    """
    letters = to_letters(finger_position)
    symbols = to_symbols(letters)
    if DEBUG == "pattern":
        print(f"Letters: {letters}, Symbols: {symbols}")

    dict_result = GESTURES_TEST.get(letters, "unknown33")
    if dict_result == "unknown33":
        dict_result = GESTURES_TEST.get(symbols, "unknown33") 
    if callable(dict_result):
        return dict_result(hand_landmark, hand_label, finger_position, palm_facing)  # Call the function (assuming it's a callable)
    else:
        return dict_result




# --- Pure math utilities ---

def lm_to_vec(lm) -> np.ndarray:
    """Convert a MediaPipe landmark to a 2D numpy vector."""
    return np.array([lm.x, lm.y])



def flip_hand_name(name:str) -> str:
    """ Flip Left <-> Right to accommodate for mirrored camera image. """
    return "Right" if name == "Left" else "Left"

    


def angle_between(a, b, c) -> float:
    """
    Angle at vertex b formed by points a-b-c (degrees).
 
    Uses: θ = arccos((ba · bc) / (|ba| |bc|))
    Clips cosine to [-1, 1] before arccos to guard against floating-point drift.
    """
    # Convert the points to numpy arrays (vectors)
    a = lm_to_vec(a)
    b = lm_to_vec(b)
    c = lm_to_vec(c)

    # Remove the effect of the middle point b by translating the points so that b is at the origin
    ba = a - b
    bc = c - b

    cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    # Radians, clips because arcos expects input in [-1, 1] (because cos only outputs [-1,1])
    angle = np.arccos(np.clip(cosine, -1.0, 1.0))
    return np.degrees(angle)



def dot_product_lm(a,b,c) -> float:
    """
    a: handlamrtk. enum
    b: handlamrtk. enum
    c: handlamrtk. enum

    Returns: Dot product of vector b->a and vector b->c. 
    
    Positive dot product: vectors point in the same general direction (angle < 90 degrees).
    Negative dot product: vectors point in opposite directions (angle > 90 degrees).


    Ex: Wrist to DIP of a finger, and DIP to TIP of the same finger. 
    If the dot product is negative, it indicate the finger is extended away from the wrist.
    """
    a = lm_to_vec(a)
    b = lm_to_vec(b)
    c = lm_to_vec(c)

    # make b the origin of the vectors by subtracting b from a and c
    ba = a - b
    bc = c -b

    return np.dot(ba, bc) 

def distance_lm(a, b) -> float:
    """
    a: handlamrtk. enum
    b: handlamrtk. enum

    Returns: Euclidean distance between two landmarks.
    """
    a = lm_to_vec(a)
    b = lm_to_vec(b)
    return np.linalg.norm(a - b)

# --- Main HandAnalyzer class ---

class HandAnalyzer:
    """
    Full hand analysis pipeline,
    Owns the MediaPipe HandLandmarker model and exposes methods

    Call process_frame() each loop iteration, then analyze_results() to get gestures and draw on the frame.
    
    Args:
        model_path: Path to the hand_landmarker.task model file.
        num_hands: Maximum number of hands to detect (default 2).
    
    """

    def __init__(self, model_path: str, num_hands : int = 2):

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")

        self.model_path = model_path
        self.num_hands = num_hands
        self._latest_result = None
  

        # Create a hand landmarker with the specified options
        self.options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self.model_path),
            running_mode=VisionRunningMode.LIVE_STREAM,
            result_callback=self._on_result,
            num_hands=self.num_hands,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._landmarker = HandLandmarker.create_from_options(self.options)

    def process_frame(self, frame: np.ndarray, timestamp_ms)-> None:
        """
        Process a single frame: BGR cv2 image, convert to RGB, and send to the hand landmarker for asynchronous detection.

        Args:
            frame: BGR image from cv2.VideoCapture.
            timestamp_ms: Timestamp in milliseconds for the frame (must be monotonically increasing).
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        self._landmarker.detect_async(mp_image, timestamp_ms=timestamp_ms)

    def analyze_results(self,frame) -> list[tuple] | None:
        """
        Analyze the latest results and draw overlays on the frame.

        Args:
            frame: BGR image from cv2.VideoCapture to draw landmarks, angles, and draw gestures.
        
        Returns:
            list of (hand_label, finger_positions, gesture), one per hand or None
        """
        # Get latests results and set to a local variable so that it doesn't change during the processing
        results = self._latest_result
        if results is not None and results.hand_landmarks:
            zipped = zip(
                results.hand_landmarks, 
                results.handedness, 
            )
            hand_gestures =[]
            for hand_landmark, handed in zipped:
                handed = handed[0]  # Get the handedness for the current hand (out of the category list)
                hand_label = flip_hand_name(handed.display_name)  # Flip the handedness name if needed
                hand_score = handed.score
                #self._draw_landmarks(frame, hand_landmark, hand_label, hand_score)
                #self._draw_angles(frame, hand_landmark, JOINT_LIST)
                wrist_x = self._x_wrist(hand_landmark)
                finger_positions = self._digit_position(hand_landmark, hand_label)
                self._draw_finger_positions(frame, hand_landmark, finger_positions, hand_label)
                palm_facing = self._is_palm_facing(hand_landmark, hand_label)
                gesture = recognize_gesture(finger_positions, hand_landmark, hand_label, palm_facing)
                hand_gestures.append((hand_label, wrist_x, gesture))
            self._draw_gestures(frame,hand_gestures)
            return hand_gestures
        else: 
            return None
    

    def close(self) -> None:
        """Release resources associated with the hand landmarker. Call on exit."""
        self._landmarker.close()

    # --- Callback Methods ---

    def _on_result(self, result, output_image: mp.Image, timestamp_ms: int) -> None:
        """Runs on a seperate thread when the hand landmarker has a result."""
        self._latest_result = result 

    # --- Extended Logic ---
    #Normalized math based on lengths relative to the hand size and reference to center of hand (better than distance x,y which can drift from camera angle and distance)
    def _digit_position(self, hand_landmark, hand_label) -> list[FingerPos]:
        """
        Determine the position of each finger for a single hand.  

        Args:
            hand_landmark: List of MediaPipe hand landmarks for a single hand.
            hand_label: String label for the hand ("Left" or "Right").

        Returns:
            list of FingerPos enums [thumb, index, middle, ring, pinky].
        """
        positions = []
        palm_size = distance_lm(hand_landmark[HandLandmark.WRIST], hand_landmark[HandLandmark.MIDDLE_FINGER_MCP])
        palm_center = 0
        for point in PALM_POINTS:
            palm_center += lm_to_vec(hand_landmark[point])
        palm_center /= len(PALM_POINTS)

        if palm_size < 1e-6:
            return [FingerPos.CLOSED] * 5
        # Determine thumb position
        thumb_position = self._thumb_position(hand_landmark, hand_label, palm_size)
        positions.append(thumb_position)


        for (finger, mcp, pip, dip, tip) in FINGER_CHAIN:
            mcp, pip, dip, tip = hand_landmark[mcp], hand_landmark[pip], hand_landmark[dip], hand_landmark[tip]
            #normalize distances by palm size
            tip_palm = np.linalg.norm(lm_to_vec(tip) - palm_center) / palm_size
            reach    = np.linalg.norm(lm_to_vec(tip) - lm_to_vec(mcp)) / palm_size
            tip_wrist = np.linalg.norm(lm_to_vec(tip) - lm_to_vec(hand_landmark[HandLandmark.WRIST])) / palm_size
            tip_mcp = np.linalg.norm(lm_to_vec(tip) - lm_to_vec(mcp)) / palm_size
            # angles at the joints
            pip_angle = angle_between(mcp, pip, dip)
            dip_angle = angle_between(pip, dip, tip)

            if (tip_palm <= CLOSED_TIP_PALM_MAX) or tip_wrist < tip_mcp:  # If the tip is very close to the palm center or closer to the wrist than the MCP, consider it closed
                positions.append(FingerPos.CLOSED)
            elif reach >= (PINKY_EXTENDED_REACH_MIN if finger == "pinky" else EXTENDED_REACH_MIN) and pip_angle >= EXTENDED_JOINT_MIN and dip_angle >= EXTENDED_JOINT_MIN:
                positions.append(FingerPos.EXTENDED)
            else:
                positions.append(FingerPos.CURLED)

        return positions
    


    def _thumb_position(self,hand_landmark, hand_label, palm_size) -> FingerPos:
        """
        
        Determine if the thumb is Closed, Near, or Extended based on the cross product of vectors from  thumb MCP -> index MCP and  thumb MCP -> thumb tip. 
        The sign of the cross product indicates  if the thumb has crossed the thumb MCP -> index MCP line, and therefore if the thumb is extended or not, 
        taking into account handedness and palm orientation. The normalized distances of the thumb tip and thumb IP to the index MCP are also used to determine if the thumb is near the side of the palm.
        """
        index_mcp = lm_to_vec(hand_landmark[HandLandmark.INDEX_FINGER_MCP]) 
        thumb_mcp = lm_to_vec(hand_landmark[HandLandmark.THUMB_MCP])
        thumb_ip = lm_to_vec(hand_landmark[HandLandmark.THUMB_IP])
        thumb_tip = lm_to_vec(hand_landmark[HandLandmark.THUMB_TIP]) 

        cross = np.cross( index_mcp - thumb_mcp, thumb_tip - thumb_mcp)


        palm_facing = self._is_palm_facing(hand_landmark, hand_label)

        if abs(cross) < 1e-6:  # Threshold to account for floating-point precision
            return FingerPos.NEAR  # Thumb is not extended if the cross product is zero (collinear)

        
        if hand_label == "Right":
            expected_sign = cross < 0
        else:
            expected_sign = cross > 0

        # Flip logic if palm is facing away
        if not palm_facing:
            expected_sign = not expected_sign
        result = bool(expected_sign)
        
        tip_to_index_ratio = np.linalg.norm(thumb_tip - index_mcp) / palm_size
        ip_to_index_ratio = np.linalg.norm(thumb_ip - index_mcp) / palm_size
        if tip_to_index_ratio < THUMB_NEAR_MAX or (result and ip_to_index_ratio < THUMB_NEAR_MAX): # the ip ratio is for the case where the thumb is curled and the tip is near the index mcp but the ip is not, so we check both
            return FingerPos.NEAR
        if result:
            return FingerPos.EXTENDED
        else:
            return FingerPos.CLOSED


    def _is_palm_facing(self, hand_landmark, hand_label) -> bool:
        """
        Infer palm direction from landmark winding order.
        Returns True if palm is facing camera.
        """
        mid    = lm_to_vec(hand_landmark[HandLandmark.MIDDLE_FINGER_MCP])
        wrist  = lm_to_vec(hand_landmark[HandLandmark.WRIST])
        pinky  = lm_to_vec(hand_landmark[HandLandmark.PINKY_MCP])
        cross = np.cross(mid - wrist, pinky - wrist)

        if abs(cross) < 1e-6:  # Threshold to account for floating-point precision
            return False  # Palm is not facing camera if the cross product is zero

        if hand_label == "Right":
            return cross > 0
        else:
            return cross < 0

    def _x_wrist(self, hand_landmark) -> float:
        """Return the x-coordinate of the wrist landmark."""
        return lm_to_vec(hand_landmark[HandLandmark.WRIST])[0]

    # --- Drawing Methods ---

    #assume is 1 hand
    def _draw_landmarks(self, frame, hand_landmark, hand_label, hand_score):
        """
        Draws the hand landmarks and connections on the frame.
        
        Args:
            frame: BGR image from cv2.VideoCapture to draw landmarks and connections.
            hand_landmark: List of MediaPipe hand landmarks for a single hand.
            hand_label: String label for the hand ("Left" or "Right").
            hand_score: Confidence score for the hand detection.
        """
        h, w = frame.shape[:2]
        #List comprehension - in this case result list of tuples of (x,y) coordinates of the landmarks in pixel coordinates.
        pts = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmark]
        for connection in HandLandmarksConnections.HAND_CONNECTIONS:
            a, b = connection.start, connection.end
            cv2.line(frame, pts[a], pts[b], (100,100,100), 2) # Colors in BGR

        for pt in pts:
            cv2.circle(frame, pt, 6, (200,0,200), cv2.FILLED)
            cv2.circle(frame, pt, 6, (255, 255, 255), 1)


    
        text = f"{hand_label} ({hand_score:.2f})"

        coord = (pts[HandLandmark.WRIST][0], pts[HandLandmark.WRIST][1] + 20)  # Position the text below the wrist landmark
        cv2.putText(frame, text,coord, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)

    # cos θ = (a·b) / (|a| |b|) ---this case--> θ = arccos((ba @ bc) / (||ba|| * ||bc||)) 

    def _draw_finger_positions(self, frame, hand_landmark, finger_positions, hand_label):
        """
        Draws the finger positions (e.g., extended, curled) on the frame.
        
        Args:
            frame: BGR image from cv2.VideoCapture to draw landmarks and connections.
            hand_landmark: List of MediaPipe hand landmarks for a single hand.
            finger_positions: List of FingerPos enums indicating the position of each finger.
            hand_label: String label for the hand ("Left" or "Right").
        """
        if hand_label == "Left":
            value = 25
        else:
            value = 200
        for i, pos in enumerate(finger_positions):
            pt = (value *2, 350 +25*i)  
            cv2.putText(frame, pos.name, pt, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 0, 200), 2, cv2.LINE_AA)

    def _draw_angles(self, frame, hand_landmark, joint_list):
        """
        Draws the angle value at the middle joint of each triplet.
        Uses image coords (2D) for the math and draw position.
        hand_world_landmark and (3D) tested and dropped -- confirmed unreliable in bug #5571
        """
        h, w = frame.shape[:2]
        for joint in joint_list:
            a, b, c = joint
            angle = angle_between(
                hand_landmark[a], 
                hand_landmark[b], 
                hand_landmark[c]
            )

            # Draw position of the middle joint in image coordinates
            pt = (int(hand_landmark[b].x * w), int(hand_landmark[b].y * h))
            cv2.putText(frame, f"{angle:.0f}", pt, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 200), 2, cv2.LINE_AA)

    def _draw_gestures(self,frame, hand_gestures):
        for  i, (hand_label, wrist_x, gesture) in enumerate(hand_gestures):
            text = f"{hand_label}: {gesture}"
            cv2.putText(frame, text, (10, 50 + i*50), cv2.FONT_HERSHEY_SIMPLEX,0.75,(255,0,100),1,cv2.LINE_AA)