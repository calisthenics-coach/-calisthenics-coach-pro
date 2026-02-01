"""
Calisthenics Coach Pro - Pose Detection Service
MediaPipe-based real-time pose analysis for form checking
"""

import streamlit as st
import cv2
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import math
from dataclasses import dataclass
from datetime import datetime
import json

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    st.warning("MediaPipe not installed. Form checking will use simulation mode.")

@dataclass
class PoseLandmark:
    """Pose landmark data"""
    x: float
    y: float
    z: float
    visibility: float

@dataclass
class FormAnalysis:
    """Form analysis result"""
    exercise_name: str
    form_score: float  # 0-100
    feedback_messages: List[str]
    key_angles: Dict[str, float]
    rep_count: int
    good_reps: int
    timestamp: str
    
    def get_form_grade(self) -> str:
        """Get letter grade for form score"""
        if self.form_score >= 90:
            return "A+"
        elif self.form_score >= 80:
            return "A"
        elif self.form_score >= 70:
            return "B"
        elif self.form_score >= 60:
            return "C"
        else:
            return "D"

class PoseDetectionService:
    """MediaPipe-based pose detection and form analysis service"""
    
    def __init__(self):
        self.mp_pose = None
        self.pose = None
        self.mp_drawing = None
        self.mp_drawing_styles = None
        
        if MEDIAPIPE_AVAILABLE:
            self.initialize_mediapipe()
        
        # Exercise-specific form checkers
        self.form_checkers = {
            'push_ups': self.analyze_push_up_form,
            'squats': self.analyze_squat_form,
            'plank': self.analyze_plank_form,
            'pull_ups': self.analyze_pull_up_form,
            'lunges': self.analyze_lunge_form
        }
        
        # Form scoring thresholds
        self.angle_thresholds = {
            'push_ups': {
                'elbow_min': 70,    # Minimum elbow bend
                'elbow_max': 160,   # Maximum elbow extension
                'back_straight': 15  # Max deviation from straight line
            },
            'squats': {
                'knee_min': 70,     # Minimum knee bend
                'knee_max': 160,    # Maximum knee extension
                'back_angle': 30    # Forward lean tolerance
            },
            'plank': {
                'back_straight': 10, # Max back deviation
                'hip_level': 15     # Hip alignment tolerance
            }
        }
        
        # Rep counting state
        self.rep_state = {
            'exercise': None,
            'count': 0,
            'good_reps': 0,
            'in_rep': False,
            'last_position': 'up'
        }
    
    def initialize_mediapipe(self):
        """Initialize MediaPipe pose detection"""
        try:
            self.mp_pose = mp.solutions.pose
            self.mp_drawing = mp.solutions.drawing_utils
            self.mp_drawing_styles = mp.solutions.drawing_styles
            
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                enable_segmentation=False,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            return True
            
        except Exception as e:
            st.error(f"Failed to initialize MediaPipe: {str(e)}")
            return False
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[Any]]:
        """Process video frame and extract pose landmarks"""
        if not MEDIAPIPE_AVAILABLE or self.pose is None:
            return frame, None
        
        try:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process the frame
            results = self.pose.process(rgb_frame)
            
            # Draw pose landmarks
            if results.pose_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
                )
            
            return frame, results
            
        except Exception as e:
            st.error(f"Frame processing error: {str(e)}")
            return frame, None
    
    def extract_landmarks(self, results: Any) -> Optional[Dict[str, PoseLandmark]]:
        """Extract pose landmarks from MediaPipe results"""
        if not results or not results.pose_landmarks:
            return None
        
        landmarks = {}
        
        # Key landmarks for form analysis
        landmark_names = {
            'nose': 0,
            'left_shoulder': 11,
            'right_shoulder': 12,
            'left_elbow': 13,
            'right_elbow': 14,
            'left_wrist': 15,
            'right_wrist': 16,
            'left_hip': 23,
            'right_hip': 24,
            'left_knee': 25,
            'right_knee': 26,
            'left_ankle': 27,
            'right_ankle': 28
        }
        
        for name, idx in landmark_names.items():
            if idx < len(results.pose_landmarks.landmark):
                lm = results.pose_landmarks.landmark[idx]
                landmarks[name] = PoseLandmark(
                    x=lm.x,
                    y=lm.y,
                    z=lm.z,
                    visibility=lm.visibility
                )
        
        return landmarks
    
    def calculate_angle(self, point1: PoseLandmark, point2: PoseLandmark, point3: PoseLandmark) -> float:
        """Calculate angle between three points"""
        try:
            # Convert to numpy arrays
            a = np.array([point1.x, point1.y])
            b = np.array([point2.x, point2.y])
            c = np.array([point3.x, point3.y])
            
            # Calculate vectors
            ba = a - b
            bc = c - b
            
            # Calculate angle
            cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
            angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
            
            return np.degrees(angle)
            
        except Exception:
            return 0.0
    
    def calculate_distance(self, point1: PoseLandmark, point2: PoseLandmark) -> float:
        """Calculate distance between two points"""
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def analyze_form(self, landmarks: Dict[str, PoseLandmark], exercise_name: str) -> FormAnalysis:
        """Analyze form for specific exercise"""
        if exercise_name.lower().replace(' ', '_') in self.form_checkers:
            checker = self.form_checkers[exercise_name.lower().replace(' ', '_')]
            return checker(landmarks)
        else:
            return self.analyze_general_form(landmarks, exercise_name)
    
    def analyze_push_up_form(self, landmarks: Dict[str, PoseLandmark]) -> FormAnalysis:
        """Analyze push-up form"""
        feedback = []
        form_score = 100.0
        key_angles = {}
        
        try:
            # Calculate key angles
            left_elbow_angle = self.calculate_angle(
                landmarks['left_shoulder'],
                landmarks['left_elbow'],
                landmarks['left_wrist']
            )
            
            right_elbow_angle = self.calculate_angle(
                landmarks['right_shoulder'],
                landmarks['right_elbow'],
                landmarks['right_wrist']
            )
            
            # Body alignment (shoulder-hip-ankle)
            body_angle = self.calculate_angle(
                landmarks['left_shoulder'],
                landmarks['left_hip'],
                landmarks['left_ankle']
            )
            
            key_angles = {
                'left_elbow': left_elbow_angle,
                'right_elbow': right_elbow_angle,
                'body_alignment': body_angle
            }
            
            # Check elbow angles
            avg_elbow_angle = (left_elbow_angle + right_elbow_angle) / 2
            
            if avg_elbow_angle < 70:
                feedback.append("💪 Great depth! Keep going down.")
            elif avg_elbow_angle > 160:
                feedback.append("📐 Bend your elbows more for better range of motion.")
                form_score -= 15
            
            # Check body alignment
            if abs(body_angle - 180) > 15:
                feedback.append("📏 Keep your body in a straight line.")
                form_score -= 20
            
            # Check elbow flare
            if abs(left_elbow_angle - right_elbow_angle) > 20:
                feedback.append("⚖️ Keep both arms moving symmetrically.")
                form_score -= 10
            
            # Rep counting for push-ups
            self.update_rep_count('push_ups', avg_elbow_angle < 90)
            
            if not feedback:
                feedback.append("✅ Perfect form! Keep it up!")
            
        except Exception as e:
            feedback.append(f"⚠️ Analysis error: {str(e)}")
            form_score = 50.0
        
        return FormAnalysis(
            exercise_name="Push-ups",
            form_score=max(0, form_score),
            feedback_messages=feedback,
            key_angles=key_angles,
            rep_count=self.rep_state['count'],
            good_reps=self.rep_state['good_reps'],
            timestamp=datetime.now().isoformat()
        )
    
    def analyze_squat_form(self, landmarks: Dict[str, PoseLandmark]) -> FormAnalysis:
        """Analyze squat form"""
        feedback = []
        form_score = 100.0
        key_angles = {}
        
        try:
            # Calculate key angles
            left_knee_angle = self.calculate_angle(
                landmarks['left_hip'],
                landmarks['left_knee'],
                landmarks['left_ankle']
            )
            
            right_knee_angle = self.calculate_angle(
                landmarks['right_hip'],
                landmarks['right_knee'],
                landmarks['right_ankle']
            )
            
            # Hip angle (torso lean)
            hip_angle = self.calculate_angle(
                landmarks['left_shoulder'],
                landmarks['left_hip'],
                landmarks['left_knee']
            )
            
            key_angles = {
                'left_knee': left_knee_angle,
                'right_knee': right_knee_angle,
                'hip_angle': hip_angle
            }
            
            # Check squat depth
            avg_knee_angle = (left_knee_angle + right_knee_angle) / 2
            
            if avg_knee_angle < 90:
                feedback.append("🎯 Excellent depth! Perfect squat.")
            elif avg_knee_angle < 110:
                feedback.append("👍 Good depth, try to go a bit lower.")
                form_score -= 5
            else:
                feedback.append("⬇️ Go deeper for better muscle activation.")
                form_score -= 15
            
            # Check knee alignment
            if abs(left_knee_angle - right_knee_angle) > 15:
                feedback.append("⚖️ Keep both knees aligned.")
                form_score -= 10
            
            # Check forward lean
            if hip_angle < 60:
                feedback.append("📐 Keep your chest up, less forward lean.")
                form_score -= 15
            
            # Rep counting for squats
            self.update_rep_count('squats', avg_knee_angle < 100)
            
            if not feedback:
                feedback.append("✅ Perfect squat form!")
            
        except Exception as e:
            feedback.append(f"⚠️ Analysis error: {str(e)}")
            form_score = 50.0
        
        return FormAnalysis(
            exercise_name="Squats",
            form_score=max(0, form_score),
            feedback_messages=feedback,
            key_angles=key_angles,
            rep_count=self.rep_state['count'],
            good_reps=self.rep_state['good_reps'],
            timestamp=datetime.now().isoformat()
        )
    
    def analyze_plank_form(self, landmarks: Dict[str, PoseLandmark]) -> FormAnalysis:
        """Analyze plank form"""
        feedback = []
        form_score = 100.0
        key_angles = {}
        
        try:
            # Body alignment (head-shoulder-hip-ankle)
            body_angle = self.calculate_angle(
                landmarks['nose'],
                landmarks['left_hip'],
                landmarks['left_ankle']
            )
            
            # Hip height relative to shoulders
            hip_shoulder_diff = abs(landmarks['left_hip'].y - landmarks['left_shoulder'].y)
            
            key_angles = {
                'body_alignment': body_angle,
                'hip_height': hip_shoulder_diff
            }
            
            # Check body alignment
            if abs(body_angle - 180) > 10:
                feedback.append("📏 Keep your body in a straight line.")
                form_score -= 20
            
            # Check hip position
            if hip_shoulder_diff > 0.1:  # Normalized coordinates
                if landmarks['left_hip'].y > landmarks['left_shoulder'].y:
                    feedback.append("⬇️ Lower your hips.")
                else:
                    feedback.append("⬆️ Raise your hips slightly.")
                form_score -= 15
            
            # Check if holding position
            if form_score > 80:
                feedback.append("💪 Great plank! Hold this position.")
            
            if not feedback:
                feedback.append("✅ Perfect plank form!")
            
        except Exception as e:
            feedback.append(f"⚠️ Analysis error: {str(e)}")
            form_score = 50.0
        
        return FormAnalysis(
            exercise_name="Plank",
            form_score=max(0, form_score),
            feedback_messages=feedback,
            key_angles=key_angles,
            rep_count=0,  # Plank is time-based
            good_reps=0,
            timestamp=datetime.now().isoformat()
        )
    
    def analyze_pull_up_form(self, landmarks: Dict[str, PoseLandmark]) -> FormAnalysis:
        """Analyze pull-up form"""
        feedback = []
        form_score = 100.0
        key_angles = {}
        
        try:
            # Arm angles
            left_arm_angle = self.calculate_angle(
                landmarks['left_shoulder'],
                landmarks['left_elbow'],
                landmarks['left_wrist']
            )
            
            right_arm_angle = self.calculate_angle(
                landmarks['right_shoulder'],
                landmarks['right_elbow'],
                landmarks['right_wrist']
            )
            
            # Body position (check for swinging)
            body_lean = abs(landmarks['left_shoulder'].x - landmarks['left_hip'].x)
            
            key_angles = {
                'left_arm': left_arm_angle,
                'right_arm': right_arm_angle,
                'body_lean': body_lean
            }
            
            # Check pull-up depth
            avg_arm_angle = (left_arm_angle + right_arm_angle) / 2
            
            if avg_arm_angle < 90:
                feedback.append("🎯 Great pull! Chin over the bar.")
            elif avg_arm_angle < 120:
                feedback.append("📈 Good pull, try to go higher.")
                form_score -= 10
            else:
                feedback.append("⬆️ Pull higher for full range of motion.")
                form_score -= 20
            
            # Check for swinging
            if body_lean > 0.1:
                feedback.append("🎯 Control the swing, keep body stable.")
                form_score -= 15
            
            # Rep counting for pull-ups
            self.update_rep_count('pull_ups', avg_arm_angle < 100)
            
            if not feedback:
                feedback.append("✅ Perfect pull-up form!")
            
        except Exception as e:
            feedback.append(f"⚠️ Analysis error: {str(e)}")
            form_score = 50.0
        
        return FormAnalysis(
            exercise_name="Pull-ups",
            form_score=max(0, form_score),
            feedback_messages=feedback,
            key_angles=key_angles,
            rep_count=self.rep_state['count'],
            good_reps=self.rep_state['good_reps'],
            timestamp=datetime.now().isoformat()
        )
    
    def analyze_lunge_form(self, landmarks: Dict[str, PoseLandmark]) -> FormAnalysis:
        """Analyze lunge form"""
        feedback = []
        form_score = 100.0
        key_angles = {}
        
        try:
            # Front leg knee angle
            front_knee_angle = self.calculate_angle(
                landmarks['left_hip'],
                landmarks['left_knee'],
                landmarks['left_ankle']
            )
            
            # Back leg knee angle
            back_knee_angle = self.calculate_angle(
                landmarks['right_hip'],
                landmarks['right_knee'],
                landmarks['right_ankle']
            )
            
            # Torso angle
            torso_angle = self.calculate_angle(
                landmarks['left_shoulder'],
                landmarks['left_hip'],
                landmarks['left_knee']
            )
            
            key_angles = {
                'front_knee': front_knee_angle,
                'back_knee': back_knee_angle,
                'torso': torso_angle
            }
            
            # Check lunge depth
            if front_knee_angle < 90:
                feedback.append("🎯 Perfect lunge depth!")
            elif front_knee_angle < 110:
                feedback.append("👍 Good depth, can go slightly lower.")
                form_score -= 5
            else:
                feedback.append("⬇️ Go deeper for better muscle activation.")
                form_score -= 15
            
            # Check back knee
            if back_knee_angle > 160:
                feedback.append("⬇️ Lower your back knee more.")
                form_score -= 10
            
            # Check torso position
            if torso_angle < 70:
                feedback.append("📐 Keep your torso more upright.")
                form_score -= 10
            
            # Rep counting for lunges
            self.update_rep_count('lunges', front_knee_angle < 100)
            
            if not feedback:
                feedback.append("✅ Perfect lunge form!")
            
        except Exception as e:
            feedback.append(f"⚠️ Analysis error: {str(e)}")
            form_score = 50.0
        
        return FormAnalysis(
            exercise_name="Lunges",
            form_score=max(0, form_score),
            feedback_messages=feedback,
            key_angles=key_angles,
            rep_count=self.rep_state['count'],
            good_reps=self.rep_state['good_reps'],
            timestamp=datetime.now().isoformat()
        )
    
    def analyze_general_form(self, landmarks: Dict[str, PoseLandmark], exercise_name: str) -> FormAnalysis:
        """General form analysis for unsupported exercises"""
        feedback = ["📊 General posture analysis"]
        form_score = 75.0  # Default score
        
        # Basic posture checks
        try:
            # Check if person is visible
            if landmarks['left_shoulder'].visibility > 0.5 and landmarks['right_shoulder'].visibility > 0.5:
                feedback.append("✅ Good visibility for analysis")
            else:
                feedback.append("📹 Improve camera angle for better analysis")
                form_score -= 10
            
            # Check symmetry
            shoulder_diff = abs(landmarks['left_shoulder'].y - landmarks['right_shoulder'].y)
            if shoulder_diff > 0.05:
                feedback.append("⚖️ Keep shoulders level")
                form_score -= 5
            
        except Exception:
            feedback = ["⚠️ Unable to analyze this exercise"]
            form_score = 50.0
        
        return FormAnalysis(
            exercise_name=exercise_name,
            form_score=form_score,
            feedback_messages=feedback,
            key_angles={},
            rep_count=0,
            good_reps=0,
            timestamp=datetime.now().isoformat()
        )
    
    def update_rep_count(self, exercise: str, in_bottom_position: bool):
        """Update repetition count based on exercise position"""
        if self.rep_state['exercise'] != exercise:
            self.rep_state = {
                'exercise': exercise,
                'count': 0,
                'good_reps': 0,
                'in_rep': False,
                'last_position': 'up'
            }
        
        current_position = 'down' if in_bottom_position else 'up'
        
        # Count rep when transitioning from down to up
        if (self.rep_state['last_position'] == 'down' and 
            current_position == 'up' and 
            not self.rep_state['in_rep']):
            
            self.rep_state['count'] += 1
            self.rep_state['in_rep'] = True
            
            # Count as good rep if form was good during the movement
            # This is simplified - in practice, you'd track form throughout the rep
            self.rep_state['good_reps'] += 1
        
        elif current_position == 'down':
            self.rep_state['in_rep'] = False
        
        self.rep_state['last_position'] = current_position
    
    def reset_rep_count(self):
        """Reset repetition counter"""
        self.rep_state = {
            'exercise': None,
            'count': 0,
            'good_reps': 0,
            'in_rep': False,
            'last_position': 'up'
        }
    
    def get_form_history(self) -> List[FormAnalysis]:
        """Get form analysis history"""
        return st.session_state.get('form_history', [])
    
    def save_form_analysis(self, analysis: FormAnalysis):
        """Save form analysis to history"""
        if 'form_history' not in st.session_state:
            st.session_state.form_history = []
        
        st.session_state.form_history.append(analysis)
        
        # Keep only last 100 analyses
        if len(st.session_state.form_history) > 100:
            st.session_state.form_history = st.session_state.form_history[-100:]
    
    def generate_form_report(self, analyses: List[FormAnalysis]) -> Dict[str, Any]:
        """Generate comprehensive form report"""
        if not analyses:
            return {}
        
        # Calculate averages
        avg_score = sum(a.form_score for a in analyses) / len(analyses)
        total_reps = sum(a.rep_count for a in analyses)
        total_good_reps = sum(a.good_reps for a in analyses)
        
        # Most common feedback
        all_feedback = []
        for analysis in analyses:
            all_feedback.extend(analysis.feedback_messages)
        
        feedback_counts = {}
        for feedback in all_feedback:
            feedback_counts[feedback] = feedback_counts.get(feedback, 0) + 1
        
        common_feedback = sorted(feedback_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'session_count': len(analyses),
            'average_form_score': avg_score,
            'form_grade': analyses[-1].get_form_grade() if analyses else 'N/A',
            'total_reps': total_reps,
            'good_reps': total_good_reps,
            'accuracy_percentage': (total_good_reps / total_reps * 100) if total_reps > 0 else 0,
            'common_feedback': [feedback for feedback, count in common_feedback],
            'improvement_trend': self._calculate_improvement_trend(analyses),
            'exercises_analyzed': list(set(a.exercise_name for a in analyses))
        }
    
    def _calculate_improvement_trend(self, analyses: List[FormAnalysis]) -> str:
        """Calculate if form is improving over time"""
        if len(analyses) < 3:
            return "Insufficient data"
        
        # Compare first third vs last third
        first_third = analyses[:len(analyses)//3]
        last_third = analyses[-len(analyses)//3:]
        
        first_avg = sum(a.form_score for a in first_third) / len(first_third)
        last_avg = sum(a.form_score for a in last_third) / len(last_third)
        
        improvement = last_avg - first_avg
        
        if improvement > 5:
            return "Improving"
        elif improvement < -5:
            return "Declining"
        else:
            return "Stable"

# Global service instance
pose_detection_service = PoseDetectionService()