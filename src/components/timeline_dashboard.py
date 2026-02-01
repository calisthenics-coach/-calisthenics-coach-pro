"""
Calisthenics Coach Pro - Interactive Timeline Dashboard
24-hour schedule visualization with meal and workout blocks
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime, date, time, timedelta
from typing import Dict, List, Any, Optional, Tuple
import json

from components.styling import F1StyleSystem, create_section_header
from services.nutrition_service import nutrition_service, MealEntry
from utils.storage import profile_storage

class TimelineDashboard:
    """Interactive 24-hour timeline dashboard component"""
    
    def __init__(self):
        self.initialize_session_state()
        self.colors = {
            'optimized': '#00D4AA',      # Green - F1 theme
            'needs_adjustment': '#FFD700', # Yellow/Gold
            'deficit': '#FF6B6B',        # Red
            'workout': '#00A8FF',        # Blue
            'meal': '#FF9F43',           # Orange
            'background': '#1a1a1a',     # Dark background
            'text': '#ffffff'            # White text
        }
    
    def initialize_session_state(self):
        """Initialize session state for timeline data"""
        if 'timeline_date' not in st.session_state:
            st.session_state.timeline_date = date.today()
        if 'timeline_meals' not in st.session_state:
            st.session_state.timeline_meals = []
        if 'timeline_workouts' not in st.session_state:
            st.session_state.timeline_workouts = []
        if 'selected_timeline_block' not in st.session_state:
            st.session_state.selected_timeline_block = None
    
    def render_main_interface(self):
        """Render the main timeline dashboard interface"""
        create_section_header(
            "📅 Daily Timeline Dashboard",
            "Interactive 24-hour schedule with optimized meal and workout timing"
        )
        
        # Date selector and controls
        self.render_timeline_controls()
        
        # Main timeline visualization
        self.render_timeline_chart()
        
        # Detailed view for selected blocks
        if st.session_state.selected_timeline_block:
            self.render_block_details()
        
        # Quick actions and recommendations
        self.render_timeline_recommendations()
    
    def render_timeline_controls(self):
        """Render timeline date selector and controls"""
        col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
        
        with col1:
            selected_date = st.date_input(
                "Select Date",
                value=st.session_state.timeline_date,
                help="Choose date to view timeline"
            )
            
            if selected_date != st.session_state.timeline_date:
                st.session_state.timeline_date = selected_date
                self.load_timeline_data(selected_date)
                st.rerun()
        
        with col2:
            if st.button("📅 Today", help="Jump to today"):
                st.session_state.timeline_date = date.today()
                self.load_timeline_data(date.today())
                st.rerun()
        
        with col3:
            if st.button("⬅️ Previous", help="Previous day"):
                prev_date = st.session_state.timeline_date - timedelta(days=1)
                st.session_state.timeline_date = prev_date
                self.load_timeline_data(prev_date)
                st.rerun()
        
        with col4:
            if st.button("➡️ Next", help="Next day"):
                next_date = st.session_state.timeline_date + timedelta(days=1)
                st.session_state.timeline_date = next_date
                self.load_timeline_data(next_date)
                st.rerun()
        
        with col5:
            if st.button("🎲 Sample Data", help="Add sample data for testing"):
                from utils.sample_data import sample_data_generator
                meals_added, workouts_added = sample_data_generator.populate_sample_data_for_user(st.session_state.timeline_date, 7)
                self.load_timeline_data(st.session_state.timeline_date)
                st.success(f"Added {meals_added} sample meals!")
                st.rerun()
    
    def load_timeline_data(self, selected_date: date):
        """Load meal and workout data for selected date"""
        date_str = selected_date.isoformat()
        
        # Load meals from session state (from nutrition analyzer)
        all_meals = st.session_state.get('meal_entries', [])
        daily_meals = [
            meal for meal in all_meals 
            if meal.timestamp.startswith(date_str)
        ]
        st.session_state.timeline_meals = daily_meals
        
        # Load workouts (placeholder for now - will be implemented in task 6)
        st.session_state.timeline_workouts = self.get_sample_workouts(selected_date)
    
    def get_sample_workouts(self, selected_date: date) -> List[Dict[str, Any]]:
        """Get sample workout data (placeholder until workout generator is implemented)"""
        user_profile = profile_storage.load_profile()
        if not user_profile:
            return []
        
        # Get gym schedule from profile
        gym_schedule = getattr(user_profile, 'gym_schedule', {})
        weekday = selected_date.strftime('%A').lower()
        
        sample_workouts = []
        
        if weekday in gym_schedule:
            gym_time = gym_schedule[weekday]
            if gym_time and gym_time != "Rest Day":
                # Parse time (assuming format like "18:00-19:00")
                if '-' in gym_time:
                    start_time, end_time = gym_time.split('-')
                    sample_workouts.append({
                        'workout_id': f"workout_{selected_date}_{start_time}",
                        'name': 'Upper Body Push',
                        'start_time': start_time.strip(),
                        'end_time': end_time.strip(),
                        'exercises': ['Push-ups', 'Pike Push-ups', 'Tricep Dips'],
                        'duration_minutes': 45,
                        'muscle_groups': ['Chest', 'Shoulders', 'Triceps'],
                        'difficulty': 'Intermediate',
                        'status': 'planned',
                        'optimization_score': 85
                    })
        
        return sample_workouts
    
    def render_timeline_chart(self):
        """Render the main 24-hour timeline chart using Plotly"""
        # Create timeline data
        timeline_data = self.prepare_timeline_data()
        
        if not timeline_data['meals'] and not timeline_data['workouts']:
            st.info("No meals or workouts scheduled for this day. Add some activities to see your timeline!")
            return
        
        # Create Plotly figure
        fig = self.create_timeline_figure(timeline_data)
        
        # Display the chart
        st.plotly_chart(fig, use_container_width=True, key="timeline_chart")
        
        # Handle click events (simulated with selectbox for now)
        self.handle_timeline_interactions(timeline_data)
    
    def prepare_timeline_data(self) -> Dict[str, List[Dict]]:
        """Prepare data for timeline visualization"""
        meals_data = []
        workouts_data = []
        
        # Process meals
        for meal in st.session_state.timeline_meals:
            meal_time = datetime.fromisoformat(meal.timestamp).time()
            meal_hour = meal_time.hour + meal_time.minute / 60.0
            
            # Calculate optimization score
            optimization_score = meal.meal_score
            color = self.get_optimization_color(optimization_score)
            
            meals_data.append({
                'id': f"meal_{meal.meal_type}_{meal_time}",
                'type': 'meal',
                'name': f"{meal.meal_type.title()} ({len(meal.items)} items)",
                'start_hour': meal_hour - 0.5,  # 1-hour block
                'end_hour': meal_hour + 0.5,
                'y_position': 1,  # Meals on row 1
                'color': color,
                'score': optimization_score,
                'details': meal
            })
        
        # Process workouts
        for workout in st.session_state.timeline_workouts:
            start_time = datetime.strptime(workout['start_time'], '%H:%M').time()
            end_time = datetime.strptime(workout['end_time'], '%H:%M').time()
            
            start_hour = start_time.hour + start_time.minute / 60.0
            end_hour = end_time.hour + end_time.minute / 60.0
            
            color = self.get_optimization_color(workout['optimization_score'])
            
            workouts_data.append({
                'id': workout['workout_id'],
                'type': 'workout',
                'name': workout['name'],
                'start_hour': start_hour,
                'end_hour': end_hour,
                'y_position': 2,  # Workouts on row 2
                'color': color,
                'score': workout['optimization_score'],
                'details': workout
            })
        
        return {'meals': meals_data, 'workouts': workouts_data}
    
    def create_timeline_figure(self, timeline_data: Dict[str, List[Dict]]) -> go.Figure:
        """Create the Plotly timeline figure"""
        fig = go.Figure()
        
        # Add meal blocks
        for meal in timeline_data['meals']:
            fig.add_trace(go.Scatter(
                x=[meal['start_hour'], meal['end_hour'], meal['end_hour'], meal['start_hour'], meal['start_hour']],
                y=[meal['y_position']-0.3, meal['y_position']-0.3, meal['y_position']+0.3, meal['y_position']+0.3, meal['y_position']-0.3],
                fill='toself',
                fillcolor=meal['color'],
                line=dict(color=meal['color'], width=2),
                name=meal['name'],
                text=f"{meal['name']}<br>Score: {meal['score']:.0f}/100",
                hovertemplate='<b>%{text}</b><br>Time: %{x:.1f}h<extra></extra>',
                showlegend=False,
                customdata=[meal['id']]
            ))
            
            # Add meal text
            fig.add_annotation(
                x=(meal['start_hour'] + meal['end_hour']) / 2,
                y=meal['y_position'],
                text=meal['name'].split('(')[0],  # Just the meal type
                showarrow=False,
                font=dict(color='white', size=10),
                bgcolor='rgba(0,0,0,0.5)',
                bordercolor='white',
                borderwidth=1
            )
        
        # Add workout blocks
        for workout in timeline_data['workouts']:
            fig.add_trace(go.Scatter(
                x=[workout['start_hour'], workout['end_hour'], workout['end_hour'], workout['start_hour'], workout['start_hour']],
                y=[workout['y_position']-0.3, workout['y_position']-0.3, workout['y_position']+0.3, workout['y_position']+0.3, workout['y_position']-0.3],
                fill='toself',
                fillcolor=workout['color'],
                line=dict(color=workout['color'], width=2),
                name=workout['name'],
                text=f"{workout['name']}<br>Score: {workout['score']:.0f}/100",
                hovertemplate='<b>%{text}</b><br>Time: %{x:.1f}h<extra></extra>',
                showlegend=False,
                customdata=[workout['id']]
            ))
            
            # Add workout text
            fig.add_annotation(
                x=(workout['start_hour'] + workout['end_hour']) / 2,
                y=workout['y_position'],
                text=workout['name'],
                showarrow=False,
                font=dict(color='white', size=10),
                bgcolor='rgba(0,0,0,0.5)',
                bordercolor='white',
                borderwidth=1
            )
        
        # Add hour markers
        for hour in range(0, 25, 2):  # Every 2 hours
            fig.add_vline(
                x=hour, 
                line_dash="dot", 
                line_color="rgba(255,255,255,0.3)",
                annotation_text=f"{hour:02d}:00",
                annotation_position="top"
            )
        
        # Update layout
        fig.update_layout(
            title=dict(
                text=f"Daily Timeline - {st.session_state.timeline_date.strftime('%A, %B %d, %Y')}",
                font=dict(size=20, color='white'),
                x=0.5
            ),
            xaxis=dict(
                title="Time of Day (24-hour)",
                range=[0, 24],
                tickmode='linear',
                tick0=0,
                dtick=2,
                tickformat='%02d:00',
                gridcolor='rgba(255,255,255,0.1)',
                color='white'
            ),
            yaxis=dict(
                title="",
                range=[0.5, 2.5],
                tickmode='array',
                tickvals=[1, 2],
                ticktext=['🍽️ Meals', '🏋️ Workouts'],
                gridcolor='rgba(255,255,255,0.1)',
                color='white'
            ),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            height=400,
            margin=dict(l=80, r=20, t=60, b=40),
            hovermode='closest'
        )
        
        return fig
    
    def get_optimization_color(self, score: float) -> str:
        """Get color based on optimization score"""
        if score >= 80:
            return self.colors['optimized']
        elif score >= 60:
            return self.colors['needs_adjustment']
        else:
            return self.colors['deficit']
    
    def handle_timeline_interactions(self, timeline_data: Dict[str, List[Dict]]):
        """Handle timeline block selection"""
        # Create options for selection
        all_blocks = timeline_data['meals'] + timeline_data['workouts']
        
        if all_blocks:
            block_options = {
                f"{block['name']} ({block['type'].title()})": block['id'] 
                for block in all_blocks
            }
            block_options["None"] = None
            
            selected_block_name = st.selectbox(
                "Select timeline block for details:",
                options=list(block_options.keys()),
                index=0 if not st.session_state.selected_timeline_block else 
                      list(block_options.values()).index(st.session_state.selected_timeline_block) 
                      if st.session_state.selected_timeline_block in block_options.values() else 0,
                help="Click on a meal or workout block to see detailed information"
            )
            
            st.session_state.selected_timeline_block = block_options[selected_block_name]
    
    def render_block_details(self):
        """Render detailed view for selected timeline block"""
        if not st.session_state.selected_timeline_block:
            return
        
        # Find the selected block
        selected_block = None
        all_meals = st.session_state.timeline_meals
        all_workouts = st.session_state.timeline_workouts
        
        # Check meals
        for meal in all_meals:
            meal_time = datetime.fromisoformat(meal.timestamp).time()
            block_id = f"meal_{meal.meal_type}_{meal_time}"
            if block_id == st.session_state.selected_timeline_block:
                selected_block = {'type': 'meal', 'data': meal}
                break
        
        # Check workouts
        if not selected_block:
            for workout in all_workouts:
                if workout['workout_id'] == st.session_state.selected_timeline_block:
                    selected_block = {'type': 'workout', 'data': workout}
                    break
        
        if not selected_block:
            return
        
        st.markdown("---")
        
        if selected_block['type'] == 'meal':
            self.render_meal_details(selected_block['data'])
        else:
            self.render_workout_details(selected_block['data'])
    
    def render_meal_details(self, meal: MealEntry):
        """Render detailed meal information"""
        create_section_header(
            f"🍽️ {meal.meal_type.title()} Details",
            f"Nutrition breakdown and optimization suggestions"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Meal items
            st.markdown("### 📋 Meal Items")
            for item in meal.items:
                st.markdown(f"• **{item['name']}** ({item['quantity_g']}g)")
            
            # Meal score
            st.markdown("### 📊 Meal Score")
            score_color = "green" if meal.meal_score >= 80 else "orange" if meal.meal_score >= 60 else "red"
            st.markdown(f"**Score: {meal.meal_score:.0f}/100** :{score_color}[●]")
            
            # Progress bar
            st.progress(meal.meal_score / 100)
        
        with col2:
            # Nutrition pie chart
            st.markdown("### 🥧 Nutrition Breakdown")
            
            nutrition = meal.total_nutrition
            
            # Create pie chart
            labels = ['Protein', 'Carbs', 'Fat']
            values = [
                nutrition.get('protein', 0) * 4,  # Convert to calories
                nutrition.get('carbs', 0) * 4,
                nutrition.get('fat', 0) * 9
            ]
            
            if sum(values) > 0:
                fig = px.pie(
                    values=values,
                    names=labels,
                    title="Macronutrient Distribution",
                    color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#45B7D1']
                )
                fig.update_layout(
                    template='plotly_dark',
                    height=300,
                    font=dict(color='white')
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Nutrition values
            st.markdown("### 📈 Nutrition Values")
            st.markdown(f"**Calories:** {nutrition.get('calories', 0):.0f}")
            st.markdown(f"**Protein:** {nutrition.get('protein', 0):.1f}g")
            st.markdown(f"**Carbs:** {nutrition.get('carbs', 0):.1f}g")
            st.markdown(f"**Fat:** {nutrition.get('fat', 0):.1f}g")
            st.markdown(f"**Fiber:** {nutrition.get('fiber', 0):.1f}g")
        
        # Optimization suggestions
        st.markdown("### 💡 Optimization Suggestions")
        suggestions = self.generate_meal_suggestions(meal)
        for suggestion in suggestions:
            st.markdown(f"• {suggestion}")
    
    def render_workout_details(self, workout: Dict[str, Any]):
        """Render detailed workout information"""
        create_section_header(
            f"🏋️ {workout['name']} Details",
            f"Workout breakdown and performance insights"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Workout info
            st.markdown("### 📋 Workout Info")
            st.markdown(f"**Duration:** {workout['duration_minutes']} minutes")
            st.markdown(f"**Difficulty:** {workout['difficulty']}")
            st.markdown(f"**Status:** {workout['status'].title()}")
            
            # Exercises
            st.markdown("### 🎯 Exercises")
            for exercise in workout['exercises']:
                st.markdown(f"• {exercise}")
            
            # Muscle groups
            st.markdown("### 💪 Target Muscles")
            for muscle in workout['muscle_groups']:
                st.markdown(f"• {muscle}")
        
        with col2:
            # Optimization score
            st.markdown("### 📊 Optimization Score")
            score = workout['optimization_score']
            score_color = "green" if score >= 80 else "orange" if score >= 60 else "red"
            st.markdown(f"**Score: {score:.0f}/100** :{score_color}[●]")
            st.progress(score / 100)
            
            # Timing analysis
            st.markdown("### ⏰ Timing Analysis")
            start_time = workout['start_time']
            end_time = workout['end_time']
            st.markdown(f"**Start:** {start_time}")
            st.markdown(f"**End:** {end_time}")
            
            # Quick actions
            st.markdown("### 🚀 Quick Actions")
            if st.button("🔥 Start Workout", key=f"start_{workout['workout_id']}"):
                st.success("Workout feature coming in next task!")
            
            if st.button("📝 Log Workout", key=f"log_{workout['workout_id']}"):
                st.success("Workout logging coming in next task!")
    
    def generate_meal_suggestions(self, meal: MealEntry) -> List[str]:
        """Generate optimization suggestions for a meal"""
        suggestions = []
        nutrition = meal.total_nutrition
        
        # Protein suggestions
        protein = nutrition.get('protein', 0)
        if protein < 15:
            suggestions.append("🥚 Add more protein - consider eggs, dal, or paneer")
        elif protein > 40:
            suggestions.append("⚖️ High protein content - great for muscle building!")
        
        # Fiber suggestions
        fiber = nutrition.get('fiber', 0)
        if fiber < 5:
            suggestions.append("🥗 Add more vegetables or whole grains for fiber")
        
        # Calorie suggestions
        calories = nutrition.get('calories', 0)
        if calories < 200:
            suggestions.append("🍽️ Consider adding more food for adequate energy")
        elif calories > 800:
            suggestions.append("⚠️ High calorie meal - balance with lighter meals")
        
        # Meal timing suggestions
        meal_time = datetime.fromisoformat(meal.timestamp).time()
        if meal.meal_type == 'breakfast' and meal_time.hour > 9:
            suggestions.append("🌅 Earlier breakfast helps with metabolism")
        elif meal.meal_type == 'dinner' and meal_time.hour > 21:
            suggestions.append("🌙 Earlier dinner improves sleep quality")
        
        if not suggestions:
            suggestions.append("✅ Well-balanced meal! Keep up the good work!")
        
        return suggestions
    
    def render_timeline_recommendations(self):
        """Render timeline optimization recommendations"""
        st.markdown("---")
        create_section_header(
            "💡 Timeline Optimization",
            "Personalized recommendations for better meal and workout timing"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card("""
            <h4>🍽️ Meal Timing Tips</h4>
            <ul>
                <li>🌅 Eat breakfast within 2 hours of waking</li>
                <li>🏋️ Pre-workout: Light meal 1-2 hours before</li>
                <li>💪 Post-workout: Protein within 30 minutes</li>
                <li>🌙 Dinner 3+ hours before bedtime</li>
            </ul>
            """, variant="primary")
        
        with col2:
            F1StyleSystem.glass_card("""
            <h4>🏋️ Workout Timing Tips</h4>
            <ul>
                <li>⏰ Consistent timing builds habits</li>
                <li>🌅 Morning workouts boost metabolism</li>
                <li>🍽️ Avoid intense exercise right after meals</li>
                <li>😴 Evening workouts should end 2+ hours before bed</li>
            </ul>
            """, variant="secondary")
        
        # Daily summary metrics
        st.markdown("### 📊 Daily Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        # Calculate daily totals
        total_meals = len(st.session_state.timeline_meals)
        total_workouts = len(st.session_state.timeline_workouts)
        
        avg_meal_score = 0
        if st.session_state.timeline_meals:
            avg_meal_score = sum(meal.meal_score for meal in st.session_state.timeline_meals) / len(st.session_state.timeline_meals)
        
        avg_workout_score = 0
        if st.session_state.timeline_workouts:
            avg_workout_score = sum(workout['optimization_score'] for workout in st.session_state.timeline_workouts) / len(st.session_state.timeline_workouts)
        
        with col1:
            F1StyleSystem.metric_card(str(total_meals), "Meals Logged")
        
        with col2:
            F1StyleSystem.metric_card(str(total_workouts), "Workouts Planned")
        
        with col3:
            F1StyleSystem.metric_card(f"{avg_meal_score:.0f}/100", "Avg Meal Score")
        
        with col4:
            F1StyleSystem.metric_card(f"{avg_workout_score:.0f}/100", "Avg Workout Score")

# Create global instance
timeline_dashboard = TimelineDashboard()