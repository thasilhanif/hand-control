import cv2
import mediapipe as mp
import numpy as np
import math
from pynput.keyboard import Controller

# Initialize pynput keyboard controller
keyboard = Controller()

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
mp_draw = mp.solutions.drawing_utils

# Flag variables to track keys pressed by this script
is_turning_left = False
is_turning_right = False

# Start webcam capture
cap = None
try:
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam. Check camera permissions and device index.")

    print("Virtual Steering Wheel Activated! Open the racing game in your browser.")

    while cap.isOpened():
        success, frame = cap.read()
        if not success or frame is None or frame.size == 0:
            print("Error: Could not read webcam frame.")
            break

        # Flip the frame horizontally for a mirror view effect
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape

        # Convert image colors to RGB for MediaPipe processing
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False
        results = hands.process(rgb_frame)
        rgb_frame.flags.writeable = True

        hand_centers = []
        if results.multi_hand_landmarks:
            for landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                label = handedness.classification[0].label
                cx = int(landmarks.landmark[0].x * w)
                cy = int(landmarks.landmark[0].y * h)
                hand_centers.append((cx, cy, label))
                mp_draw.draw_landmarks(frame, landmarks, mp_hands.HAND_CONNECTIONS)

        steering_state = "HANDS NOT DETECTED"
        angle_deg = None

        if len(hand_centers) >= 2:
            left_hand = next((p for p in hand_centers if p[2] == "Left"), None)
            right_hand = next((p for p in hand_centers if p[2] == "Right"), None)

            if left_hand and right_hand:
                x1, y1, _ = left_hand
                x2, y2, _ = right_hand
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                angle_rad = math.atan2(y2 - y1, x2 - x1)
                angle_deg = int(math.degrees(angle_rad))
                steering_state = f"ANGLE: {angle_deg} deg"

        elif len(hand_centers) == 1:
            cx, cy, label = hand_centers[0]
            offset_x = cx - (w / 2)
            angle_deg = int((offset_x / (w / 2)) * 45)
            steering_state = f"ONE HAND: {label}"

        if angle_deg is not None:
            cv2.putText(frame, f"Angle: {angle_deg} deg", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

            if angle_deg > 15:
                cv2.putText(frame, "STATUS: RIGHT ->", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                if not is_turning_right:
                    if is_turning_left:
                        keyboard.release('a')
                        is_turning_left = False
                    is_turning_right = True
                    keyboard.press('d')

            elif angle_deg < -15:
                cv2.putText(frame, "STATUS: <- LEFT", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                if not is_turning_left:
                    if is_turning_right:
                        keyboard.release('d')
                        is_turning_right = False
                    is_turning_left = True
                    keyboard.press('a')

            else:
                cv2.putText(frame, "STATUS: STRAIGHT", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                if is_turning_left:
                    keyboard.release('a')
                    is_turning_left = False
                if is_turning_right:
                    keyboard.release('d')
                    is_turning_right = False
        else:
            cv2.putText(frame, steering_state, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            if is_turning_left:
                keyboard.release('a')
                is_turning_left = False
            if is_turning_right:
                keyboard.release('d')
                is_turning_right = False

        # Display video overlay stream
        cv2.imshow("Virtual Steering Wheel Feed", frame)

        # Break loop safely when pressing 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    # Release only keys this script has pressed, including after an error.
    try:
        if is_turning_left:
            keyboard.release('a')
        if is_turning_right:
            keyboard.release('d')
    finally:
        if cap is not None:
            cap.release()
        hands.close()
        cv2.destroyAllWindows()
