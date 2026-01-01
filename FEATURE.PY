import cv2
import mediapipe as mp
import pyautogui
import math

# Initialize MediaPipe Hand Tracking
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Initialize the webcam
cap = cv2.VideoCapture(0)

# Screen dimensions
screen_width, screen_height = pyautogui.size()

# Smoothing factor (adjust between 0 and 1, where 0 is no smoothing and 1 is very smooth)
smoothing_factor = 0.5

# Initialize previous mouse position
prev_x, prev_y = pyautogui.position()

# Adjustable sensitivity thresholds
max_distance = 500
max_speed = 300

# Minimum distance to trigger a click (Pinch distance)
click_threshold = 0.02  # Distance between index and thumb to consider it as a click gesture

def calculate_dynamic_speed(distance):
    normalized_distance = min(distance, max_distance)
    speed = (normalized_distance / max_distance) * max_speed
    return speed

def lerp(start, end, t):
    return start + (end - start) * t

def detect_pinch(index_tip, thumb_tip):
    """
    Detect pinch gesture (thumb + index tip close enough)
    Returns True if pinch is detected (distance below the threshold)
    """
    # Calculate the distance between the index and thumb tips
    distance = math.sqrt((index_tip.x - thumb_tip.x) ** 2 + (index_tip.y - thumb_tip.y) ** 2)
    if distance < click_threshold:
        return True
    return False

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Flip the frame for later reflection
    frame = cv2.flip(frame, 1)

    # Convert frame to RGB for MediaPipe processing
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process the frame to get hand landmarks
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for landmarks in results.multi_hand_landmarks:
            # Draw the hand landmarks on the frame
            mp_drawing.draw_landmarks(frame, landmarks, mp_hands.HAND_CONNECTIONS)

            # Get the wrist (landmark 0), index finger tip (landmark 8), and thumb tip (landmark 4)
            wrist = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_MCP]
            index_tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            thumb_tip = landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]

            # Convert the landmarks to pixel coordinates
            wrist_x, wrist_y = int(wrist.x * screen_width), int(wrist.y * screen_height)
            index_x, index_y = int(index_tip.x * screen_width), int(index_tip.y * screen_height)
            thumb_x, thumb_y = int(thumb_tip.x * screen_width), int(thumb_tip.y * screen_height)

            # Calculate the distance between wrist and index tip
            distance = math.sqrt((index_x - wrist_x) ** 2 + (index_y - wrist_y) ** 2)

            # Calculate direction vector from wrist to index tip
            dx = index_x - wrist_x
            dy = index_y - wrist_y

            # Normalize the direction vector
            magnitude = math.sqrt(dx**2 + dy**2)
            if magnitude != 0:
                dx /= magnitude
                dy /= magnitude

            # Calculate dynamic movement speed based on the distance
            movement_speed = calculate_dynamic_speed(distance)

            # Calculate the new target mouse position
            target_x = pyautogui.position()[0] + dx * movement_speed
            target_y = pyautogui.position()[1] + dy * movement_speed

            # Apply smoothing with LERP
            smoothed_x = lerp(prev_x, target_x, smoothing_factor)
            smoothed_y = lerp(prev_y, target_y, smoothing_factor)

            # Ensure the new position is within safe bounds, avoiding the corners
            margin = 10
            smoothed_x = max(margin, min(smoothed_x, screen_width - margin))
            smoothed_y = max(margin, min(smoothed_y, screen_height - margin))

            # Move the mouse to the smoothed position
            pyautogui.moveTo(smoothed_x, smoothed_y)

            # Check if the pinch gesture is detected
            if detect_pinch(index_tip, thumb_tip):
                # Trigger a click if pinch is detected
                pyautogui.click()

            # Update the previous mouse position
            prev_x, prev_y = smoothed_x, smoothed_y

    # Display the frame with hand landmarks
    cv2.imshow("Hand Gesture Mouse Control", frame)

    # Exit the loop when 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
