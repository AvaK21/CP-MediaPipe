"""Counts Extended Fingers with OpenCV and MediaPipe Hand Tracking.
Max of 2 hands on MediaPipe Hand Tracking. 
Sends value to CPX via USB CDC serial data channel after passing the debugger and if the value has changed.

"""


import os
import cv2
import time
import serial
from gestures import HandAnalyzer

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_PATH,"..","..","Models", "hand_landmarker.task")
CPX_PORT = "COM3"  # Change this to your CPX data channel port, or None to auto-detect.
MAX_FAILED_READS = 30  # consecutive failed camera reads before exiting
BAUD = 115200  # ignored by USB CDC, required by pyserial
DEBOUNCE_FRAMES = 5  # consecutive frames required before accepting a gesture
# options as strings: "debouncer", "msg", OR NONE
DEBUG = "msg"  # Set to an option to enable debug prints and visualizations
WINDOW_NAME = "Gestures"  # Name of the OpenCV window
class Debouncer:
    """Accepts a number only after it is held after N consecutive frames."""

    def __init__(self, frames_required:int = 5):
        self.frames_required = frames_required
        self._candidate = None
        self._count = 0
        self.current = None

    def update(self, gesture: int) -> bool:
        """Feed extended results. Returns True if current has changed"""
        if gesture == self._candidate:
            self._count +=1
        else:
            self._candidate = gesture
            self._count = 1
        if self._count >= self.frames_required and self._candidate != self.current:
            self.current = self._candidate
            return True
        return False
    def reset(self):
        """Reset the debouncer state."""
        self._candidate = None
        self._count = 0
        self.current = None
    




def ask_data_cpx_port() -> int:
    """Ask user for the COM port number for the CPX data channel."""
    print("Please have CPX connected, programmed, and data channel enabled in boot.py before... \nBefore inputing the COM port number.")
    while True:
        try:
            com_port = int(input("Enter the COM port number for the data channel of the CPX (e.g., 3 for COM3)\n"))
            return com_port
        except ValueError:
            print("Invalid input. Please enter a valid COM port number (e.g., 3 for COM3).\n")


def assign_slots(hand_gestures) -> list:
    """Assigns the hand gestures to slots based on their x-coordinate positions."""
    slots = [None, None]  # Initialize slots for 2 hands
    if hand_gestures is not None:
        # Sort hands by x-coordinate (wrist_x)
        sorted_hands = sorted(hand_gestures, key=lambda x: x[1])  # Sort by wrist_x
        for i, (hand_label, wrist_x, gesture) in enumerate(sorted_hands):
            slots[i] = gesture  # Assign gesture to the corresponding slot
    return slots




def main() -> None:
    global CPX_PORT
    try:
        ser = serial.Serial(port=CPX_PORT, baudrate=BAUD, timeout=0.1) if CPX_PORT else None
    except serial.SerialException as e:
        print(f"Error opening serial port {CPX_PORT}: {e}")
        ser = None
        while CPX_PORT is None or ser is None:
            try:
                com_num = ask_data_cpx_port()
                CPX_PORT = f"COM{com_num}"
                ser = serial.Serial(port=CPX_PORT, baudrate=BAUD, timeout=0.1)
            except serial.SerialException as e:
                print(f"Error opening serial port (Twice) {CPX_PORT}: {e}")
                ser = None
            except Exception as e:
                print(f"Unexpected error: {e}")
                ser = None


# if ser is None, get input from user to enter port number

    debouncer1 = Debouncer(DEBOUNCE_FRAMES)

    debouncer2 = Debouncer(DEBOUNCE_FRAMES)

    debounce_list = [debouncer1, debouncer2]
    debounce_results = [None, None]
    msg_flag = False
    wrist_values = [None, None]
    switched = False
    last_switched = switched
    cap = cv2.VideoCapture(0)
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return
    print("Press q on the cv2 window to exit")
    last_ts = 0
    p_time = time.time()


    gesture = 0
    last_sent = None

    analyzer = HandAnalyzer(MODEL_PATH)
    failed_reads = 0

    while cap.isOpened():
        ok, frame = cap.read()
        # Checks that the camera is successful. If the read fails, example: the camera is disconnected or not functioning, increment the failed_reads counter and after 30 fails or q key press, exit the loop.
        if not ok:
            failed_reads += 1
            if failed_reads >= MAX_FAILED_READS:
                print("ERROR: Failed to read from camera for too many consecutive frames.")
                break
            if cv2.waitKey(10) & 0xFF == ord('q'): # wait 10ms for a key press, keep lowest 8 bits of the number, check if it is 'q' to exit
                break
            continue
        else: failed_reads = 0
        frame = cv2.flip(frame, 1)

        # If the timestamp is not greater than the previous timestamp, increment it by 1 to ensure that the timestamps are monotonically increasing.
        # Otherwise the program will almost always crash immediately:
        ts = int(time.time() * 1000)
        if ts <= last_ts:
            ts = last_ts + 1
        last_ts = ts

        analyzer.process_frame(frame, ts)
        
        # Test the code below 

        hand_gestures  = analyzer.analyze_results(frame)
        slot_gestures = assign_slots(hand_gestures)

        for debouncer, gesture in zip(debounce_list, slot_gestures):
            debouncer.update(gesture) #None is fed too, to reduce stale states

        state = [debouncer.current for debouncer in debounce_list]

        if state != last_sent and ser is not None:
            msg = f"{state[0]}_{state[1]}\n".encode()
            if DEBUG == "msg":
                print(f"Sending message to CPX: {msg.decode()}")
            try:
                ser.write(msg)
                last_sent = state       # only update last_sent if the write was successful
            except serial.SerialException as e:
                print(f"Error writing to serial port: {e}")

        c_time = time.time()
        fps = 1 / (c_time - p_time ) if p_time != 0 else 0
        p_time = c_time
        cv2.putText(frame, f"FPS: {int(fps)}", (400, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 100, 0), 1, cv2.LINE_AA)
        cv2.imshow(WINDOW_NAME, frame)

        
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break
    del debouncer1
    del debouncer2
    analyzer.close()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()