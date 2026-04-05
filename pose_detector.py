import mediapipe as mp
import numpy as np
import cv2
from collections import deque

class PoseDetector:
    def __init__(self, max_history=30):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            min_detection_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.landmark_history = deque(maxlen=max_history)
        self.fall_threshold = 0.3
        self.erratic_threshold = 0.15
    
    def detect(self, frame):
        """Detect pose landmarks in frame"""
        h, w, c = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        
        if not results.pose_landmarks:
            return None, 0.0
        
        landmarks = []
        for landmark in results.pose_landmarks.landmark:
            landmarks.append({
                "x": landmark.x,
                "y": landmark.y,
                "z": landmark.z,
                "visibility": landmark.visibility
            })
        
        self.landmark_history.append(landmarks)
        
        confidence = np.mean([lm['visibility'] for lm in landmarks])
        
        return landmarks, confidence
    
    def analyze_movement(self, current_landmarks):
        """Analyze movement patterns"""
        if len(self.landmark_history) < 2 or not current_landmarks:
            return {
                "fall_detected": False,
                "erratic_motion": False,
                "face_covering": False,
                "movement_speed": 0.0
            }
        
        prev_landmarks = self.landmark_history[-2]
        
        # Calculate movement deltas
        deltas = []
        for curr, prev in zip(current_landmarks, prev_landmarks):
            delta = np.sqrt(
                (curr['x'] - prev['x'])**2 + 
                (curr['y'] - prev['y'])**2
            )
            deltas.append(delta)
        
        movement_speed = np.mean(deltas)
        
        # Detect fall (person moving down rapidly, low confidence)
        fall_detected = self._detect_fall(current_landmarks, movement_speed)
        
        # Detect erratic motion (high variance in movement)
        erratic_motion = movement_speed > self.erratic_threshold
        
        # Detect face covering (hands near face)
        face_covering = self._detect_face_covering(current_landmarks)
        
        return {
            "fall_detected": fall_detected,
            "erratic_motion": erratic_motion,
            "face_covering": face_covering,
            "movement_speed": float(movement_speed)
        }
    
    def _detect_fall(self, landmarks, movement_speed):
        """Detect sudden fall"""
        if movement_speed < self.fall_threshold:
            return False
        
        # Check if body position is horizontal (lying down)
        nose = landmarks[0]  # Nose
        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]
        
        shoulder_dist = abs(left_shoulder['y'] - right_shoulder['y'])
        
        # If shoulders are relatively level and low, likely fallen
        return shoulder_dist < 0.1 and nose['y'] > 0.5
    
    def _detect_face_covering(self, landmarks):
        """Detect if hands are covering face"""
        nose = landmarks[0]
        left_hand = landmarks[15]  # Left wrist
        right_hand = landmarks[16]  # Right wrist
        
        left_distance = abs(left_hand['x'] - nose['x']) + abs(left_hand['y'] - nose['y'])
        right_distance = abs(right_hand['x'] - nose['x']) + abs(right_hand['y'] - nose['y'])
        
        # If either hand is close to face
        return min(left_distance, right_distance) < 0.15
    
    def draw_landmarks(self, frame, landmarks):
        """Draw pose landmarks on frame"""
        if not landmarks:
            return frame
        
        h, w, c = frame.shape
        
        # Convert landmarks to pixel coordinates
        points = []
        for lm in landmarks:
            x = int(lm['x'] * w)
            y = int(lm['y'] * h)
            points.append((x, y))
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
        
        # Draw skeleton connections
        connections = [
            (11, 12), (12, 14), (14, 16), (11, 13), (13, 15),
            (11, 23), (12, 24), (23, 24), (23, 25), (24, 26)
        ]
        
        for start, end in connections:
            if start < len(points) and end < len(points):
                cv2.line(frame, points[start], points[end], (0, 255, 0), 2)
        
        return frame