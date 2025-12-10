"""
Hand Gesture Number Recognition
Detects hand gestures from webcam and identifies the number being shown (0-5)
"""

import cv2
import mediapipe as mp
import time


class HandGestureCounter:
    def __init__(self):
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Finger tip landmarks indices
        self.tip_ids = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
        
    def count_fingers(self, hand_landmarks, handedness):
        """
        Count the number of fingers that are up
        Returns: number of fingers up (0-5)
        """
        fingers = []
        landmarks = hand_landmarks.landmark
        
        # Determine if it's left or right hand
        is_right_hand = handedness.classification[0].label == "Right"
        
        # Thumb - check horizontal position relative to palm
        # For right hand: thumb tip should be to the left of thumb IP joint when closed
        # For left hand: thumb tip should be to the right of thumb IP joint when closed
        if is_right_hand:
            if landmarks[self.tip_ids[0]].x < landmarks[self.tip_ids[0] - 1].x:
                fingers.append(1)
            else:
                fingers.append(0)
        else:
            if landmarks[self.tip_ids[0]].x > landmarks[self.tip_ids[0] - 1].x:
                fingers.append(1)
            else:
                fingers.append(0)
        
        # Other 4 fingers - check if tip is above the PIP joint (knuckle)
        for id in range(1, 5):
            if landmarks[self.tip_ids[id]].y < landmarks[self.tip_ids[id] - 2].y:
                fingers.append(1)
            else:
                fingers.append(0)
        
        return sum(fingers)
    
    def get_gesture_text(self, count):
        """
        Get descriptive text for the gesture
        """
        gestures = {
            0: "Zero (Fist)",
            1: "One",
            2: "Two (Peace/Victory)",
            3: "Three",
            4: "Four",
            5: "Five (Open Hand)"
        }
        return gestures.get(count, str(count))
    
    def run(self):
        """
        Main loop to capture video and detect hand gestures
        """
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        # Set camera properties for better performance
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        print("\n" + "="*50)
        print("  HAND GESTURE NUMBER RECOGNITION")
        print("="*50)
        print("\nShow your hand to the camera!")
        print("The program will detect how many fingers you're showing.")
        print("\nPress 'Q' to quit")
        print("="*50 + "\n")
        
        prev_time = 0
        
        while True:
            success, frame = cap.read()
            if not success:
                print("Failed to read frame")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process the frame
            results = self.hands.process(rgb_frame)
            
            # Create overlay for better text visibility
            overlay = frame.copy()
            
            total_fingers = 0
            hands_detected = 0
            
            if results.multi_hand_landmarks:
                for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                    hands_detected += 1
                    
                    # Draw hand landmarks with custom style
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style()
                    )
                    
                    # Count fingers
                    finger_count = self.count_fingers(hand_landmarks, handedness)
                    total_fingers += finger_count
                    
                    # Get hand label
                    hand_label = handedness.classification[0].label
                    
                    # Get wrist position for label placement
                    wrist = hand_landmarks.landmark[0]
                    h, w, _ = frame.shape
                    cx, cy = int(wrist.x * w), int(wrist.y * h)
                    
                    # Draw hand info near the wrist
                    cv2.putText(
                        frame, 
                        f"{hand_label}: {finger_count}", 
                        (cx - 50, cy - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 
                        0.8, 
                        (255, 255, 255), 
                        2
                    )
            
            # Calculate FPS
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
            prev_time = curr_time
            
            # Draw main display panel
            panel_height = 140
            cv2.rectangle(overlay, (10, 10), (400, panel_height), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
            
            # Draw title
            cv2.putText(
                frame, 
                "HAND GESTURE COUNTER", 
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, 
                (0, 255, 255), 
                2
            )
            
            # Draw number detected
            if hands_detected > 0:
                cv2.putText(
                    frame, 
                    f"Number: {total_fingers}", 
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    1.2, 
                    (0, 255, 0), 
                    3
                )
                cv2.putText(
                    frame, 
                    self.get_gesture_text(total_fingers if total_fingers <= 5 else total_fingers), 
                    (20, 115),
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    0.7, 
                    (255, 255, 255), 
                    2
                )
            else:
                cv2.putText(
                    frame, 
                    "No hand detected", 
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    0.8, 
                    (0, 0, 255), 
                    2
                )
                cv2.putText(
                    frame, 
                    "Show your hand to the camera!", 
                    (20, 115),
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    0.6, 
                    (200, 200, 200), 
                    1
                )
            
            # Draw FPS
            cv2.putText(
                frame, 
                f"FPS: {int(fps)}", 
                (320, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.6, 
                (255, 255, 0), 
                2
            )
            
            # Draw instructions at bottom
            h, w, _ = frame.shape
            cv2.putText(
                frame, 
                "Press 'Q' to quit", 
                (w - 180, h - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.6, 
                (200, 200, 200), 
                1
            )
            
            # Show the frame
            cv2.imshow("Hand Gesture Number Recognition", frame)
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\nExiting...")
                break
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        self.hands.close()
        print("Camera released. Goodbye!")


def main():
    counter = HandGestureCounter()
    counter.run()


if __name__ == "__main__":
    main()
