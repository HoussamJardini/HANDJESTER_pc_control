import pickle
import cv2
import mediapipe as mp
import numpy as np
import time
import pyautogui  # To control system volume
import winsound

import pygame
import screen_brightness_control as sbc

from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import os
import subprocess
def openchrome():
    # Replace with the path to the app's executable
    app_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    subprocess.run([app_path])
def opensubmlim():
    # Replace with the path to the app's executable
    app_path = r"C:\Program Files\Sublime Text\sublime_text.exe"
    subprocess.run([app_path])
def openvs():
    #C:\Users\houssam\AppData\Local\Programs\Microsoft VS Code
    app_path = r"C:\Users\houssam\AppData\Local\Programs\Microsoft VS Code\Code.exe"
    subprocess.run([app_path])
def put_pc_to_sleep():
    # This will put the PC to sleep
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
def unmute_volume():
    # Get the default audio device
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, 0, None)
    volume = interface.QueryInterface(IAudioEndpointVolume)
    
    # Unmute the audio
    volume.SetMute(False, None)
    
    # Set the volume to 50% (you can adjust this value)
    volume.SetMasterVolumeLevelScalar(1., None)

def set_volume(volume_level):
    # Ensure the volume level is between 0 and 1
    if volume_level < 0 or volume_level > 1:
        raise ValueError("Volume level must be between 0 and 1.")
    
    # Get the default audio device
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, 0, None)
    volume = interface.QueryInterface(IAudioEndpointVolume)
    
    # Set the volume
    volume.SetMasterVolumeLevelScalar(volume_level, None)




def set_brightness(value):
    # Ensure the value is between 0 and 100
    value = max(0, min(value, 100))

    # Set the brightness
    sbc.set_brightness(value)
    print(f"Brightness set to {value}%")

# Initialize pygame mixer
pygame.mixer.init()

# Load the sound
sound = pygame.mixer.Sound('notification-pluck-on-slower-269285.mp3')


# Set volume to 100%

# Play the sound
def play():
    unmute_volume()
    sound.play()







# Load the pre-trained model
model_dict = pickle.load(open('./model.p', 'rb'))
model = model_dict['model']

# Initialize the webcam capture
cap = cv2.VideoCapture(0)

# Initialize MediaPipe Hands module
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

# Label mapping
labels_dict = {0: 'A', 1: 'C', 2: 'B', 3:'commit',4:'D'}

# Variables to track detected letters and their timestamps
detected_letters = []
last_detection_time = {}
time_window = 0.5  # Time window for each letter in seconds
sequence = []
valid_sequences = ['ABAA', 'AABA']
last_detection = None


while True:
    data_aux = []
    x_ = []
    y_ = []

    ret, frame = cap.read()

    H, W, _ = frame.shape
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw hand landmarks on the frame
            mp_drawing.draw_landmarks(
                frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,
                mp_drawing_styles.get_default_hand_landmarks_style(),
                mp_drawing_styles.get_default_hand_connections_style()
            )

        # Extract landmarks and prepare data
        for hand_landmarks in results.multi_hand_landmarks:
            for i in range(len(hand_landmarks.landmark)):
                x = hand_landmarks.landmark[i].x
                y = hand_landmarks.landmark[i].y
                x_.append(x)
                y_.append(y)

            # Normalize coordinates and append to the data
            for i in range(len(hand_landmarks.landmark)):
                x = hand_landmarks.landmark[i].x
                y = hand_landmarks.landmark[i].y
                data_aux.append(x - min(x_))
                data_aux.append(y - min(y_))

        # Prediction
        try:
            prediction = model.predict([np.asarray(data_aux)])
            predicted_character = labels_dict[int(prediction[0])]

            # Current time to compare with last detection time
            current_time = time.time()

            # If the predicted letter is new or within the time window
            if predicted_character not in last_detection_time or (current_time - last_detection_time[predicted_character]) > time_window:
                # Update the time of last detection for the predicted letter
                last_detection_time[predicted_character] = current_time
                if len(detected_letters)!=4:
                # Store the detected letter in the sequence
                    detected_letters.append(predicted_character)

                    

                # Draw rectangle and text on frame
                x1 = int(min(x_) * W) - 10
                y1 = int(min(y_) * H) - 10
                x2 = int(max(x_) * W) - 10
                y2 = int(max(y_) * H) - 10
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
                cv2.putText(frame, predicted_character, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3, cv2.LINE_AA)

                # Check if sequence "ABAA" is detected
                if predicted_character == 'commit':
                    print('commit')
                    if ''.join(detected_letters[-4:]) == 'AABA':
                        play()
                        set_brightness(100)
                        
                    elif''.join(detected_letters[-4:]) == 'ABAA':
                        play()
                        set_brightness(0)
                    elif''.join(detected_letters[-4:]) == 'ABAC':
                        play()
                        put_pc_to_sleep()
                    elif''.join(detected_letters[-4:]) == 'BBAB':
                        play()
                        openchrome()
                    elif''.join(detected_letters[-4:]) == 'BABB':
                        play()
                        opensubmlim()
                    elif''.join(detected_letters[-4:]) == 'BBBA':
                        play()
                        openvs()
                    detected_letters = []
                
            # Display detected sequence (optional)
            cv2.putText(frame, f"Sequence: {''.join(detected_letters[-4:])}", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 0), 3, cv2.LINE_AA)
            print(''.join(detected_letters[-4:]))
            #cv2.putText(frame, f"Valid Sequences: {sequence}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 0), 3, cv2.LINE_AA)
        except:pass
    else:
        detected_letters = []

    # Show the frame with detections
    #cv2.imshow('frame', frame)

    # Break the loop if 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release the webcam and close the OpenCV window
cap.release()
cv2.destroyAllWindows()
