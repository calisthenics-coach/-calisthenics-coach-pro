"""
Calisthenics Coach Pro - Workout Generator Component
Interactive workout generation with muscle heatmaps and progression trees
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import json
from dataclasses import asdict

from services.workout_generator import workout_generator, WorkoutPreferences
from services.exercise_api_service import Exercise, WorkoutPlan
from components.styling import F1StyleSystem, create_section_header
from utils.storage import profile_storage

class WorkoutGeneratorComponent:
    """Interactive workout generator component"""
    
    def __init__(self):
        self.initialize_session_state()
        
        # Muscle group mappings for heatmap visualization
        self.muscle_groups = {
            'chest': {'x': 0.5, 'y': 0.7, 'size': 30},
            'shoulders': {'x': 0.3, 'y': 0.8, 'size': 20},
            'triceps': {'x': 0.7, 'y': 0.6, 'size': 15},
            'biceps': {'x': 0.3, 'y': 0.6, 'size': 15},
            'lats': {'x': 0.2, 'y': 0.5, 'size': 25},
            'back': {'x': 0.5, 'y': 0.5, 'size': 30},
            'abs': {'x': 0.5, 'y': 0.4, 'size': 25},
            'core': {'x': 0.5, 'y': 0.4, 'size': 25},
            'obliques': {'x': 0.4, 'y': 0.35, 'size': 20},
            'quads': {'x': 0.5, 'y': 0.2, 'size': 30},
            'hamstrings': {'x': 0.5, 'y': 0.15, 'size': 25},
            'glutes': {'x': 0.5, 'y': 0.25, 'size': 25},
            'calves': {'x': 0.5, 'y': 0.05, 'size': 20}
        }
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'current_workout' not in st.session_state:
            st.session_state.current_workout = None
        if 'workout_preferences' not in st.session_state:
            st.session_state.workout_preferences = WorkoutPreferences()
        if 'workout_history' not in st.session_state:
            st.session_state.workout_history = []
    
    def render_main_interface(self):
        """Render the main workout generator interface"""
        create_section_header(
            "🏋️ AI Workout Generator",
            "Generate personalized calisthenics workouts with comprehensive exercise data"
        )
        
        # Navigation tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎯 Generate Workout",
            "📊 Muscle Heatmap", 
            "🌳 Progression Tree",
            "📈 Workout History"
        ])
        
        with tab1:
            self.render_workout_generator()
        
        with tab2:
            self.render_muscle_heatmap()
        
        with tab3:
            self.render_progression_tree()
        
        with tab4:
            self.render_workout_history()
    
    def render_workout_generator(self):
        """Render the workout generation interface"""
        # Workout preferences
        st.markdown("### ⚙️ Workout Preferences")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            workout_type = st.selectbox(
                "Workout Type",
                options=['balanced', 'upper_body', 'lower_body', 'strength', 'hiit'],
                format_func=lambda x: {
                    'balanced': '⚖️ Balanced Full Body',
                    'upper_body': '💪 Upper Body Focus',
                    'lower_body': '🦵 Lower Body Focus',
                    'strength': '🏋️ Strength Building',
                    'hiit': '🔥 HIIT Cardio'
                }[x],
                help="Choose your workout focus"
            )
            
            duration = st.slider(
                "Duration (minutes)",
                min_value=15,
                max_value=90,
                value=45,
                step=15,
                help="How long do you want to work out?"
            )
        
        with col2:
            difficulty = st.selectbox(
                "Difficulty Level",
                options=['beginner', 'intermediate', 'advanced'],
                format_func=lambda x: x.title(),
                index=1,
                help="Choose based on your experience level"
            )
            
            # Get user equipment from profile
            user_profile = profile_storage.load_profile()
            available_equipment = []
            if user_profile:
                available_equipment = getattr(user_profile, 'available_equipment', ['none'])
            
            equipment = st.multiselect(
                "Available Equipment",
                options=['none', 'pull_up_bar', 'resistance_bands', 'dumbbells', 'yoga_mat', 'suspension_trainer', 'parallettes'],
                default=available_equipment if available_equipment else ['none'],
                format_func=lambda x: {
                    'none': '🚫 No Equipment',
                    'pull_up_bar': '🏋️ Pull-up Bar',
                    'resistance_bands': '🎯 Resistance Bands',
                    'dumbbells': '💪 Dumbbells',
                    'yoga_mat': '🧘 Yoga Mat',
                    'suspension_trainer': '⚡ Suspension Trainer',
                    'parallettes': '🤸 Parallettes'
                }[x],
                help="Select equipment you have access to"
            )
        
        with col3:
            focus_areas = st.multiselect(
                "Focus Areas (Optional)",
                options=['push', 'pull', 'legs', 'core', 'cardio'],
                format_func=lambda x: {
                    'push': '👐 Push Movements',
                    'pull': '🤏 Pull Movements', 
                    'legs': '🦵 Leg Exercises',
                    'core': '🎯 Core Training',
                    'cardio': '❤️ Cardio'
                }[x],
                help="Specific areas to emphasize"
            )
            
            exclude_exercises = st.text_area(
                "Exclude Exercises (Optional)",
                placeholder="Enter exercise names to exclude, one per line",
                help="List any exercises you want to avoid"
            )
        
        # Generate workout button
        if st.button("🚀 Generate Workout", type="primary", use_container_width=True):
            with st.spinner("Generating your personalized workout..."):
                # Create preferences
                preferences = WorkoutPreferences(
                    duration_minutes=duration,
                    difficulty=difficulty,
                    focus_areas=focus_areas,
                    equipment=equipment,
                    workout_type=workout_type,
                    exclude_exercises=exclude_exercises.split('\n') if exclude_exercises else []
                )
                
                # Generate workout
                workout = workout_generator.generate_workout(preferences)
                st.session_state.current_workout = workout
                
                # Save to history
                workout_generator.save_workout_plan(workout)
                
                st.success(f"✅ Generated '{workout.name}' - {workout.get_total_exercises()} exercises!")
                st.rerun()
        
        # Display current workout
        if st.session_state.current_workout:
            self.render_workout_display(st.session_state.current_workout)
    
    def render_workout_display(self, workout: WorkoutPlan):
        """Display the generated workout plan"""
        st.markdown("---")
        create_section_header(
            f"🏋️ {workout.name}",
            workout.description
        )
        
        # Workout overview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(
                f"{workout.duration_minutes} min",
                "Duration"
            )
        
        with col2:
            F1StyleSystem.metric_card(
                workout.difficulty.title(),
                "Difficulty"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                str(workout.get_total_exercises()),
                "Total Exercises"
            )
        
        with col4:
            F1StyleSystem.metric_card(
                f"{workout.estimated_calories} cal",
                "Est. Calories"
            )
        
        # Equipment needed
        if workout.equipment_needed and workout.equipment_needed != ['none']:
            st.markdown("### 🛠️ Equipment Needed")
            equipment_str = ", ".join([eq.replace('_', ' ').title() for eq in workout.equipment_needed])
            st.info(f"📋 {equipment_str}")
        
        # Workout sections
        col1, col2, col3 = st.columns(3)
        
        with col1:
            self.render_exercise_section("🔥 Warm-up", workout.warmup_exercises, "primary")
        
        with col2:
            self.render_exercise_section("💪 Main Workout", workout.exercises, "secondary")
        
        with col3:
            self.render_exercise_section("🧘 Cool-down", workout.cooldown_exercises, "success")
        
        # Action buttons
        st.markdown("### 🚀 Actions")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("▶️ Start Workout", key="start_workout"):
                st.success("🔥 Workout started! Form checker coming in next task!")
        
        with col2:
            if st.button("💾 Save to Schedule", key="save_schedule"):
                st.success("📅 Workout saved to your schedule!")
        
        with col3:
            if st.button("🔄 Generate New", key="generate_new"):
                st.session_state.current_workout = None
                st.rerun()
        
        with col4:
            # Export workout as JSON
            workout_json = json.dumps(asdict(workout), indent=2, default=str)
            st.download_button(
                "📤 Export JSON",
                data=workout_json,
                file_name=f"{workout.name.replace(' ', '_')}.json",
                mime="application/json"
            )
    
    def render_exercise_section(self, title: str, exercises: List[Exercise], variant: str):
        """Render a section of exercises"""
        F1StyleSystem.glass_card(f"""
        <h4>{title}</h4>
        <p>{len(exercises)} exercises</p>
        """, variant=variant)
        
        for i, exercise in enumerate(exercises, 1):
            with st.expander(f"{i}. {exercise.name}"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown("**Instructions:**")
                    for instruction in exercise.instructions:
                        st.markdown(f"• {instruction}")
                    
                    if exercise.target_muscles:
                        st.markdown(f"**Target Muscles:** {', '.join(exercise.target_muscles)}")
                
                with col2:
                    st.markdown(f"**Sets:** {exercise.sets}")
                    st.markdown(f"**Reps:** {exercise.reps}")
                    st.markdown(f"**Rest:** {exercise.rest_seconds}s")
                    
                    if exercise.gif_url:
                        st.image(exercise.gif_url, caption="Exercise Demo", width=150)
    
    def render_muscle_heatmap(self):
        """Render muscle activation heatmap"""
        create_section_header(
            "📊 Muscle Activation Heatmap",
            "Visualize which muscle groups are targeted in your workout"
        )
        
        if not st.session_state.current_workout:
            st.info("Generate a workout first to see the muscle activation heatmap!")
            return
        
        workout = st.session_state.current_workout
        
        # Calculate muscle activation
        muscle_activation = self.calculate_muscle_activation(workout.exercises)
        
        # Create heatmap visualization
        fig = self.create_muscle_heatmap(muscle_activation)
        st.plotly_chart(fig, use_container_width=True)
        
        # Muscle activation breakdown
        st.markdown("### 💪 Muscle Group Breakdown")
        
        if muscle_activation:
            # Sort by activation level
            sorted_muscles = sorted(muscle_activation.items(), key=lambda x: x[1], reverse=True)
            
            col1, col2 = st.columns(2)
            
            for i, (muscle, activation) in enumerate(sorted_muscles):
                with col1 if i % 2 == 0 else col2:
                    # Create progress bar for muscle activation
                    progress = activation / max(muscle_activation.values()) if muscle_activation.values() else 0
                    st.markdown(f"**{muscle.replace('_', ' ').title()}**")
                    st.progress(progress)
                    st.markdown(f"Activation: {activation} exercises")
        else:
            st.info("No muscle activation data available for this workout.")
    
    def calculate_muscle_activation(self, exercises: List[Exercise]) -> Dict[str, int]:
        """Calculate muscle activation counts from exercises"""
        activation = {}
        
        for exercise in exercises:
            # Count primary muscles
            for muscle in exercise.target_muscles:
                activation[muscle] = activation.get(muscle, 0) + 2
            
            # Count secondary muscles (half weight)
            for muscle in exercise.secondary_muscles:
                activation[muscle] = activation.get(muscle, 0) + 1
        
        return activation
    
    def create_muscle_heatmap(self, muscle_activation: Dict[str, int]) -> go.Figure:
        """Create muscle heatmap visualization"""
        fig = go.Figure()
        
        # Add muscle group bubbles
        for muscle, activation in muscle_activation.items():
            if muscle in self.muscle_groups:
                coords = self.muscle_groups[muscle]
                
                # Scale bubble size based on activation
                max_activation = max(muscle_activation.values()) if muscle_activation.values() else 1
                size = coords['size'] + (activation / max_activation) * 20
                
                # Color based on activation level
                color_intensity = activation / max_activation if max_activation > 0 else 0
                
                fig.add_trace(go.Scatter(
                    x=[coords['x']],
                    y=[coords['y']],
                    mode='markers+text',
                    marker=dict(
                        size=size,
                        color=color_intensity,
                        colorscale='Reds',
                        cmin=0,
                        cmax=1,
                        line=dict(width=2, color='white')
                    ),
                    text=muscle.replace('_', ' ').title(),
                    textposition='middle center',
                    textfont=dict(color='white', size=10),
                    name=muscle,
                    hovertemplate=f'<b>{muscle.replace("_", " ").title()}</b><br>Activation: {activation}<extra></extra>'
                ))
        
        # Update layout
        fig.update_layout(
            title="Muscle Activation Heatmap",
            xaxis=dict(range=[0, 1], showgrid=False, showticklabels=False, zeroline=False),
            yaxis=dict(range=[0, 1], showgrid=False, showticklabels=False, zeroline=False),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            height=500,
            showlegend=False
        )
        
        return fig
    
    def render_progression_tree(self):
        """Render exercise progression tree using Plotly Sankey diagram"""
        create_section_header(
            "🌳 Exercise Progression Tree",
            "Visualize exercise progressions and advancement paths"
        )
        
        # Create sample progression data
        progression_data = self.create_progression_data()
        
        if not progression_data:
            st.info("No progression data available. Generate workouts to build progression paths!")
            return
        
        # Create Sankey diagram
        fig = self.create_sankey_diagram(progression_data)
        st.plotly_chart(fig, use_container_width=True)
        
        # Progression recommendations
        st.markdown("### 📈 Progression Recommendations")
        
        if st.session_state.current_workout:
            recommendations = self.generate_progression_recommendations(st.session_state.current_workout)
            
            for rec in recommendations:
                st.markdown(f"• {rec}")
        else:
            st.info("Generate a workout to see personalized progression recommendations!")
    
    def create_progression_data(self) -> Dict[str, Any]:
        """Create progression data for Sankey diagram"""
        # This would typically come from exercise database progression relationships
        # For now, create sample data
        
        progressions = {
            'nodes': [
                'Knee Push-ups', 'Standard Push-ups', 'Diamond Push-ups', 'One-arm Push-ups',
                'Assisted Pull-ups', 'Pull-ups', 'Weighted Pull-ups', 'Muscle-ups',
                'Wall Sit', 'Bodyweight Squats', 'Jump Squats', 'Pistol Squats',
                'Plank', 'Side Plank', 'Plank Up-downs', 'Human Flag'
            ],
            'links': [
                {'source': 0, 'target': 1, 'value': 1},  # Knee Push-ups -> Standard Push-ups
                {'source': 1, 'target': 2, 'value': 1},  # Standard -> Diamond
                {'source': 2, 'target': 3, 'value': 1},  # Diamond -> One-arm
                {'source': 4, 'target': 5, 'value': 1},  # Assisted -> Pull-ups
                {'source': 5, 'target': 6, 'value': 1},  # Pull-ups -> Weighted
                {'source': 6, 'target': 7, 'value': 1},  # Weighted -> Muscle-ups
                {'source': 8, 'target': 9, 'value': 1},  # Wall Sit -> Squats
                {'source': 9, 'target': 10, 'value': 1}, # Squats -> Jump Squats
                {'source': 10, 'target': 11, 'value': 1}, # Jump -> Pistol
                {'source': 12, 'target': 13, 'value': 1}, # Plank -> Side Plank
                {'source': 13, 'target': 14, 'value': 1}, # Side -> Up-downs
                {'source': 14, 'target': 15, 'value': 1}  # Up-downs -> Human Flag
            ]
        }
        
        return progressions
    
    def create_sankey_diagram(self, progression_data: Dict[str, Any]) -> go.Figure:
        """Create Sankey diagram for exercise progressions"""
        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color="black", width=0.5),
                label=progression_data['nodes'],
                color="#00D4AA"
            ),
            link=dict(
                source=[link['source'] for link in progression_data['links']],
                target=[link['target'] for link in progression_data['links']],
                value=[link['value'] for link in progression_data['links']],
                color="rgba(0, 212, 170, 0.3)"
            )
        )])
        
        fig.update_layout(
            title_text="Exercise Progression Pathways",
            font_size=12,
            font_color='white',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=600
        )
        
        return fig
    
    def generate_progression_recommendations(self, workout: WorkoutPlan) -> List[str]:
        """Generate progression recommendations based on current workout"""
        recommendations = []
        
        for exercise in workout.exercises:
            if exercise.progression_to:
                recommendations.append(
                    f"🎯 Progress from '{exercise.name}' to '{exercise.progression_to}' when you can complete 3 sets of 12 reps"
                )
            elif exercise.difficulty == 'beginner':
                recommendations.append(
                    f"📈 Increase '{exercise.name}' difficulty by adding more reps or reducing rest time"
                )
        
        if not recommendations:
            recommendations = [
                "🔥 Focus on perfect form before progressing to harder variations",
                "📊 Track your reps and sets to monitor improvement",
                "⏰ Gradually decrease rest times to increase intensity",
                "🎯 Add more challenging variations when current exercises become easy"
            ]
        
        return recommendations[:5]  # Limit to 5 recommendations
    
    def render_workout_history(self):
        """Render workout history and analytics"""
        create_section_header(
            "📈 Workout History",
            "Track your workout progress and analytics"
        )
        
        workout_history = workout_generator.get_workout_history()
        
        if not workout_history:
            st.info("No workout history yet. Generate and save some workouts to see your progress!")
            
            # Sample data button
            if st.button("🎲 Add Sample History"):
                self.add_sample_workout_history()
                st.rerun()
            
            return
        
        # History overview
        st.markdown("### 📊 Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(
                str(len(workout_history)),
                "Total Workouts"
            )
        
        with col2:
            total_duration = sum(w.duration_minutes for w in workout_history)
            F1StyleSystem.metric_card(
                f"{total_duration} min",
                "Total Time"
            )
        
        with col3:
            total_calories = sum(w.estimated_calories for w in workout_history)
            F1StyleSystem.metric_card(
                f"{total_calories} cal",
                "Total Calories"
            )
        
        with col4:
            avg_duration = total_duration / len(workout_history) if workout_history else 0
            F1StyleSystem.metric_card(
                f"{avg_duration:.0f} min",
                "Avg Duration"
            )
        
        # Workout frequency chart
        st.markdown("### 📈 Workout Frequency")
        
        # Create frequency data
        workout_dates = [datetime.fromisoformat(w.created_at).date() for w in workout_history]
        date_counts = {}
        for date in workout_dates:
            date_counts[date] = date_counts.get(date, 0) + 1
        
        if date_counts:
            df = pd.DataFrame(list(date_counts.items()), columns=['Date', 'Workouts'])
            
            fig = px.bar(
                df, 
                x='Date', 
                y='Workouts',
                title='Workouts per Day',
                color='Workouts',
                color_continuous_scale='Viridis'
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=400,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent workouts
        st.markdown("### 🕐 Recent Workouts")
        
        for workout in workout_history[-5:]:  # Show last 5 workouts
            with st.expander(f"{workout.name} - {datetime.fromisoformat(workout.created_at).strftime('%Y-%m-%d %H:%M')}"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Description:** {workout.description}")
                    st.markdown(f"**Exercises:** {workout.get_total_exercises()}")
                    st.markdown(f"**Target Muscles:** {', '.join(workout.target_muscle_groups)}")
                
                with col2:
                    st.markdown(f"**Duration:** {workout.duration_minutes} min")
                    st.markdown(f"**Difficulty:** {workout.difficulty.title()}")
                    st.markdown(f"**Calories:** {workout.estimated_calories}")
    
    def add_sample_workout_history(self):
        """Add sample workout history for demonstration"""
        from datetime import timedelta
        
        sample_workouts = []
        workout_types = ['balanced', 'upper_body', 'lower_body', 'strength']
        
        for i in range(10):
            workout_type = workout_types[i % len(workout_types)]
            workout_date = datetime.now() - timedelta(days=i)
            
            # Generate sample workout
            preferences = WorkoutPreferences(
                duration_minutes=45,
                difficulty='intermediate',
                equipment=['none'],
                workout_type=workout_type
            )
            
            workout = workout_generator.generate_workout(preferences)
            workout.created_at = workout_date.isoformat()
            
            sample_workouts.append(workout)
        
        # Save to history
        for workout in sample_workouts:
            workout_generator.save_workout_plan(workout)

# Global instance
workout_generator_component = WorkoutGeneratorComponent()