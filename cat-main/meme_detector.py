import cv2
import mediapipe as mp
import numpy as np
import os
import argparse

class MemeDetector:
    def __init__(self, camera_id=0):
        # Initialize MediaPipe face detection and face mesh
        self.mp_face_detection = mp.solutions.face_detection
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize face detection and face mesh
        self.face_detection = self.mp_face_detection.FaceDetection(min_detection_confidence=0.5)
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        # Initialize hand detection
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Get the directory of this script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Load meme images with absolute paths
        self.blank_img = cv2.imread(os.path.join(script_dir, 'blank.jpg'))
        self.mouth_img = cv2.imread(os.path.join(script_dir, 'mouth.jpg'))
        self.pointing_img = cv2.imread(os.path.join(script_dir, 'actually-cat.jpg'))
        self.happy_cat_img = cv2.imread(os.path.join(script_dir, 'happy-cat.jpg'))
        
        # Check if images loaded successfully
        if self.blank_img is None:
            print("Warning: blank.jpg not found or couldn't be loaded")
        if self.mouth_img is None:
            print("Warning: mouth.jpg not found or couldn't be loaded")
        if self.pointing_img is None:
            print("Warning: actually-cat.jpg not found or couldn't be loaded")
        if self.happy_cat_img is None:
            print("Warning: happy-cat.jpg not found or couldn't be loaded")
        
        # Camera device id (0 = default / built-in). Set to USB camera index if needed.
        self.camera_id = int(camera_id)
        
        # State tracking for smoother transitions
        self.mouth_open_history = []
        self.pointing_history = []
        self.tongue_out_history = []
        self.hands_up_history = []
        self.history_size = 5  # Number of frames to consider for smoothing
        # Camera device id (0 = default / built-in). Set to USB camera index if needed.
        self.camera_id = int(camera_id)
    
    def calculate_mouth_openness(self, landmarks):
        """Simple mouth openness detection"""
        # Just use the center points of upper and lower lips
        upper_lip = landmarks[13]  # Upper lip center
        lower_lip = landmarks[18]    # Lower lip center
        
        # Simple vertical distance between lips
        distance = abs(upper_lip[1] - lower_lip[1])
        return distance
    
    def detect_tongue_out(self, landmarks):
        """Detect if tongue is sticking out"""
        # Tongue tip is landmark 14
        # Lower lip is landmark 18
        tongue_tip = landmarks[14]  # Tongue tip
        lower_lip = landmarks[18]  # Lower lip center
        upper_lip = landmarks[13]  # Upper lip center
        
        # Tongue is out if it's below the lower lip
        tongue_below_lip = tongue_tip[1] > lower_lip[1]
        
        # Also check distance - tongue should be noticeably below
        tongue_distance = abs(tongue_tip[1] - lower_lip[1])
        tongue_distance_significant = tongue_distance > 5  # At least 5 pixels below
        
        return tongue_below_lip and tongue_distance_significant
    
    def detect_mouth_state(self, frame):
        """Detect if mouth is open or closed, with tongue detection"""
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.face_mesh.process(rgb_frame)
        
        # Default to closed mouth (show blank.jpg)
        mouth_is_open = False
        tongue_out = False
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Convert landmarks to pixel coordinates
                h, w, _ = frame.shape
                landmarks = []
                for landmark in face_landmarks.landmark:
                    x = int(landmark.x * w)
                    y = int(landmark.y * h)
                    landmarks.append([x, y])
                
                # Calculate mouth openness
                mouth_opening = self.calculate_mouth_openness(landmarks)
                
                # Detect tongue
                tongue_out = self.detect_tongue_out(landmarks)
                
                # Lower sensitivity threshold when tongue is out
                # If tongue is detected, we decrease sensitivity (higher threshold needed)
                if tongue_out:
                    mouth_open_threshold = 25.0  # Lower threshold for better sensitivity
                else:
                    mouth_open_threshold = 30.0  # Standard threshold
                
                mouth_is_open = mouth_opening > mouth_open_threshold
                
                # Add to history for smoothing
                self.mouth_open_history.append(mouth_is_open)
                self.tongue_out_history.append(tongue_out)
                if len(self.mouth_open_history) > self.history_size:
                    self.mouth_open_history.pop(0)
                if len(self.tongue_out_history) > self.history_size:
                    self.tongue_out_history.pop(0)
                
                # Use majority vote from history for stability
                mouth_is_open = sum(self.mouth_open_history) > len(self.mouth_open_history) / 2
                tongue_out = sum(self.tongue_out_history) > len(self.tongue_out_history) / 2
                
                break
        
        return mouth_is_open, tongue_out
    
    def detect_pointing_gesture(self, frame):
        """Detect finger pointing up gesture - improved sensitivity"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        pointing_detected = False
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                lm = hand_landmarks.landmark
                
                # Key landmarks
                idx_tip = lm[8]
                idx_pip = lm[6]
                idx_mcp = lm[5]
                mid_tip = lm[12]
                mid_mcp = lm[9]
                ring_tip = lm[16]
                ring_mcp = lm[13]
                pinky_tip = lm[20]
                pinky_mcp = lm[17]
                
                # Helper: euclidean distance
                def dist(a, b):
                    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
                
                # Finger extension lengths
                idx_len = dist(idx_tip, idx_mcp)
                mid_len = dist(mid_tip, mid_mcp)
                ring_len = dist(ring_tip, ring_mcp)
                pinky_len = dist(pinky_tip, pinky_mcp)
                
                # Check 1: Index tip should be above PIP (vertical extension)
                index_vertical = idx_tip.y < idx_pip.y
                
                # Check 2: Index should be more extended than other fingers
                other_max = max(mid_len, ring_len, pinky_len)
                # Increased tolerance: index only needs to be 3% longer
                extension_ok = idx_len > max(0.01, other_max * 1.03)
                
                # Check 3: Index tip should be highest (with small margin)
                # Reduced margin from 0.02 to 0.015 for easier detection
                margin = 0.015
                index_highest = (
                    idx_tip.y < mid_tip.y - margin and
                    idx_tip.y < ring_tip.y - margin and
                    idx_tip.y < pinky_tip.y - margin
                )
                
                # Check 4: Other fingers should be down (with reduced margin)
                other_fingers_down = (
                    mid_tip.y > idx_tip.y + margin and
                    ring_tip.y > idx_tip.y + margin and
                    pinky_tip.y > idx_tip.y + margin
                )
                
                # Accept if: (vertical AND highest) OR (extended AND highest AND others down)
                if (index_vertical and index_highest) or (extension_ok and index_highest and other_fingers_down):
                    pointing_detected = True
                    break
        
        # Add to history for smoothing - REDUCED from 5 to 3 for faster response
        self.pointing_history.append(pointing_detected)
        if len(self.pointing_history) > 3:
            self.pointing_history.pop(0)
        
        # Use majority vote from history (2 out of 3 frames)
        pointing_detected = sum(self.pointing_history) > len(self.pointing_history) / 2
        self.pointing_history.append(pointing_detected)
        if len(self.pointing_history) > self.history_size:
            self.pointing_history.pop(0)
        
        # Use majority vote from history for stability
        pointing_detected = sum(self.pointing_history) > len(self.pointing_history) / 2
        
        return pointing_detected
    
    def detect_both_hands_up(self, frame):
        """Detect both hands raised up gesture yeyyy"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        hands_up_detected = False
        
        if results.multi_hand_landmarks and len(results.multi_hand_landmarks) == 2:
            # We have both hands detected
            hands_data = []
            
            for hand_landmarks in results.multi_hand_landmarks:
                landmarks = hand_landmarks.landmark
                
                # Get wrist position (base of hand)
                wrist = landmarks[0]
                
                # Get middle finger tip (top of hand)
                middle_finger_tip = landmarks[12]
                
                # Check if hand is raised up (wrist below middle finger tip significantly)
                hand_raised = middle_finger_tip.y < wrist.y - 0.1  # Finger should be above wrist
                
                # Hand should be relatively high in frame (above 0.4 of frame height)
                hand_high = middle_finger_tip.y < 0.4
                
                hands_data.append(hand_raised and hand_high)
            
            # Both hands should be up
            hands_up_detected = len(hands_data) == 2 and all(hands_data)
        
        # Add to history for smoothing
        self.hands_up_history.append(hands_up_detected)
        if len(self.hands_up_history) > self.history_size:
            self.hands_up_history.pop(0)
        
        # Use majority vote from history for stability
        hands_up_detected = sum(self.hands_up_history) > len(self.hands_up_history) / 2
        
        return hands_up_detected
    
    def get_meme_image(self, mouth_is_open, tongue_out=False, pointing_up=False, hands_up=False):
        """Return the appropriate meme image based on gestures"""
        # Priority: both hands up > pointing gesture > tongue out > mouth open > mouth closed
        if hands_up:
            return self.happy_cat_img
        elif pointing_up:
            return self.pointing_img
        elif tongue_out and mouth_is_open:
            return self.mouth_img  # Use mouth.jpg for tongue out
        elif mouth_is_open:
            return self.mouth_img
        else:
            return self.blank_img
    
    def run(self):
        """Main application loop"""
        # Initialize camera (use configured camera id)
        cap = cv2.VideoCapture(self.camera_id)
        
        # Check if camera opened successfully
        if not cap.isOpened():
            print(f"ERROR: Could not open camera with ID {self.camera_id}")
            print("Make sure your camera is connected and use the correct camera ID")
            return
        
        # Create meme display window
        cv2.namedWindow('Meme Display', cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.resizeWindow('Meme Display', 400, 400)
        cv2.moveWindow('Meme Display', 500, 100)
        
        # Create camera display window
        cv2.namedWindow('Camera Feed', cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
        cv2.moveWindow('Camera Feed', 50, 100)
        
        print(f"Starting meme detector with camera ID {self.camera_id}...")
        print("Press 'q' to quit")
        
        frame_count = 0
        while True:
            # Read frame from camera
            ret, frame = cap.read()
            if not ret:
                print("ERROR: Failed to read from camera. Is it still connected?")
                break
            
            frame_count += 1
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Detect gestures
            mouth_is_open, tongue_out = self.detect_mouth_state(frame)
            pointing_up = self.detect_pointing_gesture(frame)
            hands_up = self.detect_both_hands_up(frame)
            
            # Get appropriate meme image
            meme_img = self.get_meme_image(mouth_is_open, tongue_out, pointing_up, hands_up)
            
            # Display camera feed
            cv2.imshow('Camera Feed', frame)
            
            # Display meme image
            if meme_img is not None:
                # Resize meme image to fit display window
                meme_resized = cv2.resize(meme_img, (400, 400))
                cv2.imshow('Meme Display', meme_resized)
            
            # Add status text to camera feed
            if hands_up:
                status_text = "Gesture: BOTH HANDS UP"
                meme_text = "Showing: HAPPY CAT meme"
                color = (255, 192, 203)  # Light pink
            elif pointing_up:
                status_text = "Gesture: POINTING UP"
                meme_text = "Showing: CAT meme"
                color = (0, 165, 255)  # Orange
            elif tongue_out and mouth_is_open:
                status_text = "Mouth: OPEN + TONGUE OUT"
                meme_text = "Showing: MOUTH meme (Tongue detected!)"
                color = (255, 0, 255)  # Magenta
            elif mouth_is_open:
                status_text = "Mouth: OPEN"
                meme_text = "Showing: MOUTH meme"
                color = (0, 255, 0)  # Green
            else:
                status_text = "Mouth: CLOSED"
                meme_text = "Showing: BLANK meme"
                color = (0, 0, 255)  # Red
            
            cv2.putText(frame, status_text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            cv2.putText(frame, meme_text, (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Check for quit (wait 1ms for key press)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("Quitting...")
                break
            
            # Every 30 frames, print status
            if frame_count % 30 == 0:
                print(f"Frame {frame_count}: Pointing={pointing_up}, Hands_up={hands_up}, Mouth_open={mouth_is_open}")
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()

def main(camera_id=0):
    """Main function to run the meme detector"""
    detector = MemeDetector(camera_id=camera_id)
    detector.run()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Meme detector")
    parser.add_argument('--camera-id', type=int, default=1, help='Camera device index (0=built-in, 1=USB, etc.)')
    args = parser.parse_args()
    main(camera_id=args.camera_id)
