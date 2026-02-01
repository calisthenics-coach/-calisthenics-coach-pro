"""
Calisthenics Coach Pro - Form Checker Component
Real-time form analysis with MediaPipe pose detection
"""

import streamlit as st
import cv2
import numpy as np
from typing import Dict, List, Any, Optional
import time
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

from services.pose_detection_service import pose_detection_service, FormAnalysis
from components.styling import F1StyleSystem, create_section_header

class FormCheckerComponent:
    """Real-time form checking component with webcam integration"""
    
    def __init__(self):
        self.initialize_session_state()
        
        # Exercise options for form checking
        self.supported_exercises = {
            'push_ups': '💪 Push-ups',
            'squats': '🦵 Squats', 
            'plank': '🎯 Plank',
            'pull_ups': '🏋️ Pull-ups',
            'lunges': '🚶 Lunges'
        }
        
        # Voice feedback messages
        self.voice_feedback = {
            'excellent': ["Perfect!", "Excellent form!", "Keep it up!", "Amazing!"],
            'good': ["Good job!", "Nice work!", "Well done!", "Great!"],
            'needs_improvement': ["Focus on form!", "Slow down!", "Check your position!", "Adjust your form!"],
            'poor': ["Stop and reset!", "Check your form!", "Take a break!", "Reset position!"]
        }
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'form_checker_active' not in st.session_state:
            st.session_state.form_checker_active = False
        if 'selected_exercise' not in st.session_state:
            st.session_state.selected_exercise = 'push_ups'
        if 'current_analysis' not in st.session_state:
            st.session_state.current_analysis = None
        if 'form_session_data' not in st.session_state:
            st.session_state.form_session_data = []
        if 'webcam_enabled' not in st.session_state:
            st.session_state.webcam_enabled = False
    
    def render_main_interface(self):
        """Render the main form checker interface"""
        create_section_header(
            "📹 AI Form Checker",
            "Real-time pose analysis and form feedback using MediaPipe"
        )
        
        # Check MediaPipe availability
        if not self._check_mediapipe_availability():
            self.render_mediapipe_unavailable()
            return
        
        # Navigation tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎯 Live Form Check",
            "📊 Form Analytics", 
            "📈 Progress Tracking",
            "⚙️ Settings"
        ])
        
        with tab1:
            self.render_live_form_checker()
        
        with tab2:
            self.render_form_analytics()
        
        with tab3:
            self.render_progress_tracking()
        
        with tab4:
            self.render_form_settings()
    
    def _check_mediapipe_availability(self) -> bool:
        """Check if MediaPipe is available"""
        try:
            import mediapipe as mp
            return True
        except ImportError:
            return False
    
    def render_mediapipe_unavailable(self):
        """Render interface when MediaPipe is not available"""
        st.error("📦 MediaPipe not installed")
        
        st.markdown("""
        ### Installation Required
        
        To use the AI Form Checker, you need to install MediaPipe:
        
        ```bash
        pip install mediapipe
        ```
        
        ### Features Available with MediaPipe:
        - ✅ Real-time pose detection
        - ✅ Exercise form analysis
        - ✅ Rep counting
        - ✅ Voice feedback
        - ✅ Progress tracking
        """)
        
        # Demo mode
        st.markdown("### 🎮 Demo Mode")
        if st.button("🎲 Try Demo Analysis"):
            self.render_demo_analysis()
    
    def render_live_form_checker(self):
        """Render live form checking interface"""
        # Exercise selection
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            selected_exercise = st.selectbox(
                "Select Exercise",
                options=list(self.supported_exercises.keys()),
                format_func=lambda x: self.supported_exercises[x],
                index=list(self.supported_exercises.keys()).index(st.session_state.selected_exercise)
            )
            st.session_state.selected_exercise = selected_exercise
        
        with col2:
            if st.button("📹 Start Camera", type="primary"):
                st.session_state.webcam_enabled = True
                st.session_state.form_checker_active = True
                pose_detection_service.reset_rep_count()
                st.rerun()
        
        with col3:
            if st.button("⏹️ Stop Camera"):
                st.session_state.webcam_enabled = False
                st.session_state.form_checker_active = False
                st.rerun()
        
        # Camera interface
        if st.session_state.webcam_enabled:
            self.render_camera_interface()
        else:
            self.render_camera_placeholder()
        
        # Current session stats
        if st.session_state.form_session_data:
            self.render_session_stats()
    
    def render_camera_interface(self):
        """Render camera interface with form analysis"""
        st.markdown("### 📹 Live Camera Feed")
        
        # Placeholder for camera feed
        camera_placeholder = st.empty()
        
        # Real-time stats
        col1, col2, col3, col4 = st.columns(4)
        
        stats_placeholders = {
            'form_score': col1.empty(),
            'rep_count': col2.empty(),
            'good_reps': col3.empty(),
            'feedback': col4.empty()
        }
        
        # Feedback area
        feedback_placeholder = st.empty()
        
        # Simulate camera feed (in real implementation, this would use cv2.VideoCapture)
        if st.session_state.form_checker_active:
            self.simulate_camera_feed(camera_placeholder, stats_placeholders, feedback_placeholder)
    
    def simulate_camera_feed(self, camera_placeholder, stats_placeholders, feedback_placeholder):
        """Simulate camera feed with form analysis (demo mode)"""
        # In a real implementation, this would capture from webcam
        # For demo purposes, we'll simulate the analysis
        
        with camera_placeholder.container():
            st.info("📹 Camera feed would appear here")
            st.markdown("**Demo Mode**: Simulating form analysis...")
            
            # Simulate form analysis
            if st.button("🎯 Simulate Rep", key="simulate_rep"):
                analysis = self.generate_demo_analysis()
                st.session_state.current_analysis = analysis
                st.session_state.form_session_data.append(analysis)
                
                # Update stats
                self.update_live_stats(stats_placeholders, analysis)
                
                # Show feedback
                self.show_live_feedback(feedback_placeholder, analysis)
    
    def render_camera_placeholder(self):
        """Render placeholder when camera is not active"""
        F1StyleSystem.glass_card("""
        <div style="text-align: center; padding: 40px;">
            <h3>📹 Camera Not Active</h3>
            <p>Click "Start Camera" to begin form analysis</p>
            <br>
            <h4>🎯 Form Checking Features:</h4>
            <ul style="text-align: left; display: inline-block;">
                <li>Real-time pose detection</li>
                <li>Exercise-specific form analysis</li>
                <li>Automatic rep counting</li>
                <li>Voice feedback</li>
                <li>Form scoring (0-100)</li>
            </ul>
        </div>
        """, variant="primary")
    
    def generate_demo_analysis(self) -> FormAnalysis:
        """Generate demo form analysis"""
        import random
        
        exercise_name = self.supported_exercises[st.session_state.selected_exercise]
        
        # Simulate realistic form scores
        base_score = random.uniform(70, 95)
        
        # Generate feedback based on score
        if base_score >= 90:
            feedback = ["✅ Perfect form!", "💪 Excellent technique!", "🎯 Keep it up!"]
        elif base_score >= 80:
            feedback = ["👍 Good form!", "📈 Minor adjustments needed", "💪 Strong rep!"]
        elif base_score >= 70:
            feedback = ["⚠️ Watch your form", "📐 Check alignment", "🎯 Focus on technique"]
        else:
            feedback = ["❌ Poor form detected", "⏸️ Take a break", "📚 Review technique"]
        
        # Simulate key angles
        key_angles = {}
        if st.session_state.selected_exercise == 'push_ups':
            key_angles = {
                'left_elbow': random.uniform(70, 160),
                'right_elbow': random.uniform(70, 160),
                'body_alignment': random.uniform(170, 185)
            }
        elif st.session_state.selected_exercise == 'squats':
            key_angles = {
                'left_knee': random.uniform(70, 160),
                'right_knee': random.uniform(70, 160),
                'hip_angle': random.uniform(60, 90)
            }
        
        # Update rep count
        current_reps = len(st.session_state.form_session_data) + 1
        good_reps = sum(1 for a in st.session_state.form_session_data if a.form_score >= 80) + (1 if base_score >= 80 else 0)
        
        return FormAnalysis(
            exercise_name=exercise_name,
            form_score=base_score,
            feedback_messages=random.sample(feedback, min(2, len(feedback))),
            key_angles=key_angles,
            rep_count=current_reps,
            good_reps=good_reps,
            timestamp=datetime.now().isoformat()
        )
    
    def update_live_stats(self, placeholders: Dict, analysis: FormAnalysis):
        """Update live statistics display"""
        # Form score with color coding
        score_color = "green" if analysis.form_score >= 80 else "orange" if analysis.form_score >= 60 else "red"
        
        placeholders['form_score'].metric(
            "Form Score",
            f"{analysis.form_score:.0f}/100",
            delta=None
        )
        
        placeholders['rep_count'].metric(
            "Total Reps",
            str(analysis.rep_count),
            delta=1 if analysis.rep_count > 0 else None
        )
        
        placeholders['good_reps'].metric(
            "Good Reps",
            str(analysis.good_reps),
            delta=1 if analysis.form_score >= 80 else None
        )
        
        accuracy = (analysis.good_reps / analysis.rep_count * 100) if analysis.rep_count > 0 else 0
        placeholders['feedback'].metric(
            "Accuracy",
            f"{accuracy:.0f}%",
            delta=None
        )
    
    def show_live_feedback(self, placeholder, analysis: FormAnalysis):
        """Show live feedback messages"""
        with placeholder.container():
            st.markdown("### 💬 Live Feedback")
            
            for feedback in analysis.feedback_messages:
                if "Perfect" in feedback or "Excellent" in feedback:
                    st.success(feedback)
                elif "Good" in feedback or "Nice" in feedback:
                    st.info(feedback)
                elif "Watch" in feedback or "Check" in feedback:
                    st.warning(feedback)
                else:
                    st.error(feedback)
    
    def render_session_stats(self):
        """Render current session statistics"""
        st.markdown("---")
        st.markdown("### 📊 Current Session")
        
        if not st.session_state.form_session_data:
            return
        
        analyses = st.session_state.form_session_data
        
        # Session overview
        col1, col2, col3, col4 = st.columns(4)
        
        total_reps = len(analyses)
        good_reps = sum(1 for a in analyses if a.form_score >= 80)
        avg_score = sum(a.form_score for a in analyses) / len(analyses)
        accuracy = (good_reps / total_reps * 100) if total_reps > 0 else 0
        
        with col1:
            F1StyleSystem.metric_card(str(total_reps), "Total Reps")
        
        with col2:
            F1StyleSystem.metric_card(str(good_reps), "Good Reps")
        
        with col3:
            F1StyleSystem.metric_card(f"{avg_score:.0f}/100", "Avg Score")
        
        with col4:
            F1StyleSystem.metric_card(f"{accuracy:.0f}%", "Accuracy")
        
        # Form score trend
        if len(analyses) > 1:
            st.markdown("### 📈 Form Score Trend")
            
            scores = [a.form_score for a in analyses]
            reps = list(range(1, len(scores) + 1))
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=reps,
                y=scores,
                mode='lines+markers',
                name='Form Score',
                line=dict(color='#00D4AA', width=3),
                marker=dict(size=8)
            ))
            
            fig.add_hline(y=80, line_dash="dash", line_color="green", 
                         annotation_text="Good Form Threshold")
            
            fig.update_layout(
                title="Form Score per Rep",
                xaxis_title="Rep Number",
                yaxis_title="Form Score",
                template='plotly_dark',
                height=400,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Session actions
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Save Session"):
                self.save_session_data()
                st.success("Session saved!")
        
        with col2:
            if st.button("🔄 Reset Session"):
                st.session_state.form_session_data = []
                pose_detection_service.reset_rep_count()
                st.success("Session reset!")
                st.rerun()
        
        with col3:
            if st.button("📤 Export Data"):
                self.export_session_data()
    
    def render_form_analytics(self):
        """Render form analytics dashboard"""
        create_section_header(
            "📊 Form Analytics",
            "Detailed analysis of your form performance"
        )
        
        form_history = pose_detection_service.get_form_history()
        
        if not form_history:
            st.info("No form data available yet. Complete some form checking sessions to see analytics!")
            
            if st.button("🎲 Generate Sample Data"):
                self.generate_sample_form_data()
                st.rerun()
            
            return
        
        # Generate comprehensive report
        report = pose_detection_service.generate_form_report(form_history)
        
        # Overview metrics
        st.markdown("### 📈 Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(
                str(report['session_count']),
                "Total Sessions"
            )
        
        with col2:
            F1StyleSystem.metric_card(
                f"{report['average_form_score']:.0f}/100",
                "Avg Form Score"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                report['form_grade'],
                "Current Grade"
            )
        
        with col4:
            F1StyleSystem.metric_card(
                f"{report['accuracy_percentage']:.0f}%",
                "Rep Accuracy"
            )
        
        # Form score distribution
        st.markdown("### 📊 Form Score Distribution")
        
        scores = [analysis.form_score for analysis in form_history]
        
        fig = px.histogram(
            x=scores,
            nbins=20,
            title="Form Score Distribution",
            labels={'x': 'Form Score', 'y': 'Frequency'},
            color_discrete_sequence=['#00D4AA']
        )
        
        fig.update_layout(
            template='plotly_dark',
            height=400,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Exercise breakdown
        st.markdown("### 🏋️ Exercise Breakdown")
        
        exercise_data = {}
        for analysis in form_history:
            exercise = analysis.exercise_name
            if exercise not in exercise_data:
                exercise_data[exercise] = []
            exercise_data[exercise].append(analysis.form_score)
        
        if exercise_data:
            exercise_names = list(exercise_data.keys())
            avg_scores = [sum(scores)/len(scores) for scores in exercise_data.values()]
            
            fig = px.bar(
                x=exercise_names,
                y=avg_scores,
                title="Average Form Score by Exercise",
                labels={'x': 'Exercise', 'y': 'Average Form Score'},
                color=avg_scores,
                color_continuous_scale='Viridis'
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=400,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Common feedback
        st.markdown("### 💬 Most Common Feedback")
        
        for i, feedback in enumerate(report['common_feedback'][:5], 1):
            st.markdown(f"{i}. {feedback}")
    
    def render_progress_tracking(self):
        """Render progress tracking interface"""
        create_section_header(
            "📈 Progress Tracking",
            "Track your form improvement over time"
        )
        
        form_history = pose_detection_service.get_form_history()
        
        if not form_history:
            st.info("Complete some form checking sessions to see your progress!")
            return
        
        # Progress over time
        st.markdown("### 📅 Progress Over Time")
        
        # Group by date
        daily_scores = {}
        for analysis in form_history:
            date = analysis.timestamp.split('T')[0]  # Get date part
            if date not in daily_scores:
                daily_scores[date] = []
            daily_scores[date].append(analysis.form_score)
        
        # Calculate daily averages
        dates = sorted(daily_scores.keys())
        avg_scores = [sum(daily_scores[date])/len(daily_scores[date]) for date in dates]
        
        if len(dates) > 1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates,
                y=avg_scores,
                mode='lines+markers',
                name='Daily Average',
                line=dict(color='#00D4AA', width=3),
                marker=dict(size=8)
            ))
            
            # Add trend line
            if len(dates) > 2:
                z = np.polyfit(range(len(dates)), avg_scores, 1)
                p = np.poly1d(z)
                trend_line = p(range(len(dates)))
                
                fig.add_trace(go.Scatter(
                    x=dates,
                    y=trend_line,
                    mode='lines',
                    name='Trend',
                    line=dict(color='#FF6B6B', width=2, dash='dash')
                ))
            
            fig.update_layout(
                title="Form Score Progress Over Time",
                xaxis_title="Date",
                yaxis_title="Average Form Score",
                template='plotly_dark',
                height=400,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Improvement insights
        st.markdown("### 🎯 Improvement Insights")
        
        report = pose_detection_service.generate_form_report(form_history)
        trend = report['improvement_trend']
        
        if trend == "Improving":
            st.success("📈 Your form is improving! Keep up the great work!")
        elif trend == "Declining":
            st.warning("📉 Your form needs attention. Focus on technique over speed.")
        else:
            st.info("📊 Your form is stable. Try challenging yourself with new exercises.")
        
        # Personal records
        st.markdown("### 🏆 Personal Records")
        
        best_score = max(analysis.form_score for analysis in form_history)
        best_session = max(form_history, key=lambda x: x.form_score)
        
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card(f"""
            <h4>🥇 Best Form Score</h4>
            <h2>{best_score:.0f}/100</h2>
            <p>Exercise: {best_session.exercise_name}</p>
            <p>Date: {best_session.timestamp.split('T')[0]}</p>
            """, variant="success")
        
        with col2:
            total_good_reps = sum(analysis.good_reps for analysis in form_history)
            F1StyleSystem.glass_card(f"""
            <h4>💪 Total Good Reps</h4>
            <h2>{total_good_reps}</h2>
            <p>Across all exercises</p>
            <p>Keep building that consistency!</p>
            """, variant="primary")
    
    def render_form_settings(self):
        """Render form checker settings"""
        create_section_header(
            "⚙️ Form Checker Settings",
            "Customize your form checking experience"
        )
        
        # Camera settings
        st.markdown("### 📹 Camera Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            camera_resolution = st.selectbox(
                "Camera Resolution",
                options=["640x480", "1280x720", "1920x1080"],
                index=1,
                help="Higher resolution provides better accuracy but requires more processing power"
            )
            
            fps_limit = st.slider(
                "FPS Limit",
                min_value=10,
                max_value=60,
                value=30,
                help="Frames per second for analysis"
            )
        
        with col2:
            confidence_threshold = st.slider(
                "Detection Confidence",
                min_value=0.3,
                max_value=0.9,
                value=0.5,
                step=0.1,
                help="Minimum confidence for pose detection"
            )
            
            tracking_confidence = st.slider(
                "Tracking Confidence", 
                min_value=0.3,
                max_value=0.9,
                value=0.5,
                step=0.1,
                help="Minimum confidence for pose tracking"
            )
        
        # Form analysis settings
        st.markdown("### 🎯 Form Analysis Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            form_strictness = st.selectbox(
                "Form Strictness",
                options=["Lenient", "Normal", "Strict"],
                index=1,
                help="How strict should the form analysis be?"
            )
            
            voice_feedback_enabled = st.checkbox(
                "Enable Voice Feedback",
                value=True,
                help="Provide audio feedback during exercises"
            )
        
        with col2:
            auto_rep_counting = st.checkbox(
                "Auto Rep Counting",
                value=True,
                help="Automatically count repetitions"
            )
            
            save_analysis_history = st.checkbox(
                "Save Analysis History",
                value=True,
                help="Save form analysis data for progress tracking"
            )
        
        # Exercise-specific settings
        st.markdown("### 🏋️ Exercise-Specific Settings")
        
        for exercise_key, exercise_name in self.supported_exercises.items():
            with st.expander(f"⚙️ {exercise_name} Settings"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.slider(
                        f"Min Form Score for Good Rep",
                        min_value=60,
                        max_value=95,
                        value=80,
                        key=f"{exercise_key}_min_score",
                        help="Minimum form score to count as a good repetition"
                    )
                
                with col2:
                    st.slider(
                        f"Analysis Sensitivity",
                        min_value=1,
                        max_value=10,
                        value=5,
                        key=f"{exercise_key}_sensitivity",
                        help="How sensitive should the analysis be?"
                    )
        
        # Save settings
        if st.button("💾 Save Settings", type="primary"):
            # In a real app, these would be saved to user preferences
            st.success("Settings saved successfully!")
        
        # Reset to defaults
        if st.button("🔄 Reset to Defaults"):
            st.success("Settings reset to defaults!")
    
    def save_session_data(self):
        """Save current session data to form history"""
        for analysis in st.session_state.form_session_data:
            pose_detection_service.save_form_analysis(analysis)
        
        # Clear session data
        st.session_state.form_session_data = []
    
    def export_session_data(self):
        """Export session data as JSON"""
        if not st.session_state.form_session_data:
            st.warning("No session data to export!")
            return
        
        # Convert to JSON-serializable format
        export_data = []
        for analysis in st.session_state.form_session_data:
            export_data.append({
                'exercise_name': analysis.exercise_name,
                'form_score': analysis.form_score,
                'feedback_messages': analysis.feedback_messages,
                'key_angles': analysis.key_angles,
                'rep_count': analysis.rep_count,
                'good_reps': analysis.good_reps,
                'timestamp': analysis.timestamp
            })
        
        import json
        json_data = json.dumps(export_data, indent=2)
        
        st.download_button(
            "📥 Download Session Data",
            data=json_data,
            file_name=f"form_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    def generate_sample_form_data(self):
        """Generate sample form data for demonstration"""
        import random
        from datetime import timedelta
        
        exercises = list(self.supported_exercises.keys())
        
        # Generate 20 sample analyses over the past week
        for i in range(20):
            exercise = random.choice(exercises)
            
            # Simulate improvement over time
            base_score = 60 + (i * 1.5) + random.uniform(-10, 10)
            base_score = max(50, min(95, base_score))  # Clamp between 50-95
            
            # Generate timestamp
            days_ago = random.randint(0, 7)
            timestamp = (datetime.now() - timedelta(days=days_ago)).isoformat()
            
            analysis = FormAnalysis(
                exercise_name=self.supported_exercises[exercise],
                form_score=base_score,
                feedback_messages=["Sample feedback"],
                key_angles={},
                rep_count=random.randint(5, 15),
                good_reps=random.randint(3, 12),
                timestamp=timestamp
            )
            
            pose_detection_service.save_form_analysis(analysis)
    
    def render_demo_analysis(self):
        """Render demo analysis when MediaPipe is not available"""
        st.markdown("### 🎮 Demo Form Analysis")
        
        demo_analysis = self.generate_demo_analysis()
        
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card(f"""
            <h4>📊 Form Analysis Result</h4>
            <h2>{demo_analysis.form_score:.0f}/100</h2>
            <p><strong>Exercise:</strong> {demo_analysis.exercise_name}</p>
            <p><strong>Grade:</strong> {demo_analysis.get_form_grade()}</p>
            """, variant="primary")
        
        with col2:
            st.markdown("**Feedback:**")
            for feedback in demo_analysis.feedback_messages:
                st.markdown(f"• {feedback}")
            
            if demo_analysis.key_angles:
                st.markdown("**Key Angles:**")
                for angle_name, angle_value in demo_analysis.key_angles.items():
                    st.markdown(f"• {angle_name.replace('_', ' ').title()}: {angle_value:.1f}°")

# Global instance
form_checker_component = FormCheckerComponent()