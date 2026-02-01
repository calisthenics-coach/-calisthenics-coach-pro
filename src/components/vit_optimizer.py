"""
Calisthenics Coach Pro - VIT Optimizer Component
VIT hostel-specific optimizations and lifestyle coaching
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, date, timedelta
import random

from services.vit_optimization_service import vit_optimization_service, VITOptimization
from components.styling import F1StyleSystem, create_section_header
from utils.storage import profile_storage

class VITOptimizerComponent:
    """VIT hostel-specific optimization component"""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'selected_day' not in st.session_state:
            st.session_state.selected_day = datetime.now().strftime('%A')
        if 'vit_optimization_data' not in st.session_state:
            st.session_state.vit_optimization_data = None
    
    def render_main_interface(self):
        """Render the main VIT optimizer interface"""
        create_section_header(
            "🏫 VIT Hostel Optimizer",
            "Specialized optimizations for VIT hostel lifestyle and constraints"
        )
        
        # Navigation tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🍽️ Mess Optimization",
            "🏋️ Weekend Alternatives",
            "⏰ Timing Constraints", 
            "📈 Progression Logic",
            "💡 Lifestyle Tips"
        ])
        
        with tab1:
            self.render_mess_optimization()
        
        with tab2:
            self.render_weekend_alternatives()
        
        with tab3:
            self.render_timing_constraints()
        
        with tab4:
            self.render_progression_logic()
        
        with tab5:
            self.render_lifestyle_tips()
    
    def render_mess_optimization(self):
        """Render mess meal optimization interface"""
        create_section_header(
            "🍽️ VIT Mess Menu Optimization",
            "Optimize your mess meal choices for your fitness goals"
        )
        
        # Day and goal selection
        col1, col2 = st.columns(2)
        
        with col1:
            selected_day = st.selectbox(
                "Select Day",
                options=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
                index=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'].index(st.session_state.selected_day)
            )
            st.session_state.selected_day = selected_day
        
        with col2:
            user_profile = profile_storage.load_profile()
            fitness_goal = getattr(user_profile, 'fitness_goal', 'general_fitness') if user_profile else 'general_fitness'
            
            goal_override = st.selectbox(
                "Fitness Goal",
                options=['muscle_gain', 'recomposition', 'general_fitness'],
                format_func=lambda x: x.replace('_', ' ').title(),
                index=['muscle_gain', 'recomposition', 'general_fitness'].index(fitness_goal)
            )
        
        # Generate optimization
        if st.button("🎯 Generate Mess Optimization", type="primary"):
            with st.spinner("Analyzing mess menu for optimal choices..."):
                optimization = vit_optimization_service.optimize_mess_meals_for_fitness(
                    selected_day.lower(), goal_override
                )
                st.session_state.vit_optimization_data = optimization
                st.success(f"✅ Optimization generated for {selected_day}!")
                st.rerun()
        
        # Display optimization results
        if st.session_state.vit_optimization_data:
            self.render_mess_optimization_results(st.session_state.vit_optimization_data)
    
    def render_mess_optimization_results(self, optimization: Dict[str, Any]):
        """Render mess optimization results"""
        st.markdown("---")
        st.markdown(f"### 📋 Optimization for {optimization['day']} - {optimization['fitness_goal'].replace('_', ' ').title()}")
        
        recommendations = optimization['recommendations']
        
        # Meal-by-meal recommendations
        for meal_type, meal_rec in recommendations.items():
            with st.expander(f"🍽️ {meal_type.title()} Recommendations"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**✅ Priority Items:**")
                    for item in meal_rec['priority_items']:
                        st.markdown(f"• {item}")
                    
                    st.markdown("**➕ Additions:**")
                    st.info(meal_rec['additions'])
                
                with col2:
                    st.markdown("**❌ Items to Limit:**")
                    for item in meal_rec['avoid']:
                        st.markdown(f"• {item}")
        
        # Macro strategy
        st.markdown("### 🎯 Macro Strategy")
        macro_strategy = optimization['macro_strategy']
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            F1StyleSystem.glass_card(f"""
            <h4>🥩 Protein Focus</h4>
            <p>{macro_strategy['protein_focus']}</p>
            """, variant="primary")
        
        with col2:
            F1StyleSystem.glass_card(f"""
            <h4>🍚 Carb Timing</h4>
            <p>{macro_strategy['carb_timing']}</p>
            """, variant="secondary")
        
        with col3:
            F1StyleSystem.glass_card(f"""
            <h4>🥑 Fat Sources</h4>
            <p>{macro_strategy['fat_sources']}</p>
            """, variant="success")
        
        # Timing tips
        st.markdown("### ⏰ Meal Timing Tips")
        for tip in optimization['timing_tips']:
            st.markdown(f"• {tip}")
    
    def render_weekend_alternatives(self):
        """Render weekend workout alternatives"""
        create_section_header(
            "🏋️ Weekend Workout Alternatives",
            "Stay active when gym access is limited or unavailable"
        )
        
        alternatives = vit_optimization_service.get_weekend_alternatives()
        
        if not alternatives:
            st.info("No weekend alternatives available.")
            return
        
        # Weekend overview
        st.markdown("### 📅 Weekend Fitness Strategy")
        
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card("""
            <h4>🌅 Saturday Strategy</h4>
            <ul>
                <li>Early morning terrace workouts</li>
                <li>Take advantage of cooler temperatures</li>
                <li>Less crowded facilities</li>
                <li>Longer workout sessions possible</li>
            </ul>
            """, variant="primary")
        
        with col2:
            F1StyleSystem.glass_card("""
            <h4>🌙 Sunday Strategy</h4>
            <ul>
                <li>Recovery and mobility focus</li>
                <li>Prepare for upcoming week</li>
                <li>Light activity to maintain momentum</li>
                <li>Social fitness activities</li>
            </ul>
            """, variant="secondary")
        
        # Alternative workout options
        st.markdown("### 🎯 Alternative Workout Options")
        
        for alternative in alternatives:
            with st.expander(f"📋 {alternative.title} ({alternative.priority.upper()} Priority)"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Description:** {alternative.description}")
                    st.markdown(f"**Applicable Days:** {', '.join(alternative.applicable_days)}")
                    
                    if alternative.time_constraints:
                        start_time = alternative.time_constraints.get('start', 'Flexible')
                        end_time = alternative.time_constraints.get('end', 'Flexible')
                        st.markdown(f"**Best Time:** {start_time} - {end_time}")
                
                with col2:
                    st.markdown("**Alternatives:**")
                    for alt in alternative.alternatives:
                        st.markdown(f"• {alt}")
        
        # Hostel facility utilization
        st.markdown("### 🏢 Hostel Facility Utilization")
        
        facilities = vit_optimization_service.vit_constraints.common_facilities
        
        facility_tips = {
            "Hostel gym": "Peak hours: 6-8 PM. Try early morning for less crowds.",
            "Common room": "Good for yoga/stretching. Avoid during TV prime time.",
            "Terrace": "Best for outdoor workouts. Check weather conditions.",
            "Basketball court": "Great for cardio. Usually free in early morning.",
            "Badminton court": "Excellent cross-training. Book in advance if needed."
        }
        
        for facility in facilities:
            if facility in facility_tips:
                st.markdown(f"**{facility}:** {facility_tips[facility]}")
    
    def render_timing_constraints(self):
        """Render timing constraint optimization"""
        create_section_header(
            "⏰ Timing Constraint Optimization",
            "Work around your class schedule and mess timings"
        )
        
        # Get user profile for schedule
        user_profile = profile_storage.load_profile()
        
        if not user_profile:
            st.warning("Complete your profile setup to get personalized timing optimization.")
            return
        
        # Day selection for constraint analysis
        selected_day = st.selectbox(
            "Analyze Day",
            options=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            help="Select day to analyze timing constraints"
        )
        
        # Get class schedule for the day
        day_key = selected_day.lower()
        class_schedule = vit_optimization_service.vit_constraints.class_schedule.get(day_key, [])
        preferred_time = getattr(user_profile, 'preferred_workout_time', 'evening')
        
        # Analyze constraints
        constraints = vit_optimization_service.handle_fixed_timing_constraints(preferred_time, class_schedule)
        
        # Display available slots
        st.markdown(f"### 📅 Available Workout Slots for {selected_day}")
        
        if constraints['available_slots']:
            for slot in constraints['available_slots']:
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.markdown(f"**{slot['label']}**")
                    st.markdown(f"Time: {slot['time']}")
                
                with col2:
                    st.markdown(f"**Duration**")
                    st.markdown(f"{slot['duration_minutes']} min")
                
                with col3:
                    if slot in constraints.get('optimal_times', []):
                        st.success("🎯 Optimal")
                    else:
                        st.info("✅ Available")
        else:
            st.warning("No available workout slots found for this day!")
        
        # Timing considerations
        st.markdown("### 💡 Timing Considerations")
        for consideration in constraints['considerations']:
            st.markdown(f"• {consideration}")
        
        # Mess timing integration
        st.markdown("### 🍽️ Mess Timing Integration")
        
        mess_timings = vit_optimization_service.vit_constraints.mess_timings
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            F1StyleSystem.glass_card(f"""
            <h4>🌅 Breakfast</h4>
            <p><strong>Time:</strong> {mess_timings['breakfast']}</p>
            <p><strong>Pre-workout:</strong> Light meal 1-2 hours before</p>
            <p><strong>Post-workout:</strong> Full breakfast within 30 min</p>
            """, variant="primary")
        
        with col2:
            F1StyleSystem.glass_card(f"""
            <h4>🌞 Lunch</h4>
            <p><strong>Time:</strong> {mess_timings['lunch']}</p>
            <p><strong>Strategy:</strong> Main meal of the day</p>
            <p><strong>Workout:</strong> Wait 2+ hours after heavy lunch</p>
            """, variant="secondary")
        
        with col3:
            F1StyleSystem.glass_card(f"""
            <h4>🌙 Dinner</h4>
            <p><strong>Time:</strong> {mess_timings['dinner']}</p>
            <p><strong>Post-workout:</strong> Protein-focused meal</p>
            <p><strong>Sleep:</strong> Finish 3+ hours before bed</p>
            """, variant="success")
    
    def render_progression_logic(self):
        """Render progression logic based on success rates"""
        create_section_header(
            "📈 Progression Logic System",
            "Advance your training based on 80% success rate triggers"
        )
        
        # Simulate current performance data
        st.markdown("### 📊 Current Performance Analysis")
        
        # Sample success rates for different exercises
        exercise_performance = {
            'Push-ups': random.uniform(0.6, 0.95),
            'Squats': random.uniform(0.7, 0.9),
            'Plank': random.uniform(0.5, 0.85),
            'Pull-ups': random.uniform(0.4, 0.8),
            'Lunges': random.uniform(0.65, 0.9)
        }
        
        # Display performance metrics
        for exercise, success_rate in exercise_performance.items():
            col1, col2, col3 = st.columns([2, 1, 2])
            
            with col1:
                st.markdown(f"**{exercise}**")
                st.progress(success_rate)
            
            with col2:
                st.markdown(f"**{success_rate:.0%}**")
                
                if success_rate >= 0.8:
                    st.success("🚀 Ready!")
                elif success_rate >= 0.6:
                    st.info("📈 Building")
                else:
                    st.warning("🎯 Focus")
            
            with col3:
                progression = vit_optimization_service.get_progression_recommendations(success_rate, 'intermediate')
                st.markdown(f"*{progression['progression_status'].replace('_', ' ').title()}*")
        
        # Overall progression recommendations
        st.markdown("### 🎯 Progression Recommendations")
        
        overall_success_rate = sum(exercise_performance.values()) / len(exercise_performance)
        overall_progression = vit_optimization_service.get_progression_recommendations(overall_success_rate, 'intermediate')
        
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card(f"""
            <h4>📊 Overall Performance</h4>
            <p><strong>Success Rate:</strong> {overall_success_rate:.0%}</p>
            <p><strong>Status:</strong> {overall_progression['progression_status'].replace('_', ' ').title()}</p>
            <p><strong>Timeline:</strong> {overall_progression['timeline']}</p>
            """, variant="primary")
        
        with col2:
            st.markdown("**🎯 Next Steps:**")
            for step in overall_progression['next_steps']:
                st.markdown(f"• {step}")
            
            if overall_progression.get('focus_areas'):
                st.markdown("**🔍 Focus Areas:**")
                for area in overall_progression['focus_areas']:
                    st.markdown(f"• {area}")
        
        # Progression timeline visualization
        st.markdown("### 📈 Progression Timeline")
        
        # Create sample progression data
        weeks = list(range(1, 13))  # 12 weeks
        progression_scores = []
        current_score = overall_success_rate
        
        for week in weeks:
            # Simulate gradual improvement
            improvement = random.uniform(0.01, 0.03)  # 1-3% improvement per week
            current_score = min(0.95, current_score + improvement)
            progression_scores.append(current_score)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=weeks,
            y=progression_scores,
            mode='lines+markers',
            name='Projected Success Rate',
            line=dict(color='#00D4AA', width=3),
            marker=dict(size=6)
        ))
        
        # Add 80% threshold line
        fig.add_hline(y=0.8, line_dash="dash", line_color="#FFD700", 
                     annotation_text="Progression Threshold (80%)")
        
        fig.update_layout(
            title="Projected Performance Improvement",
            xaxis_title="Week",
            yaxis_title="Success Rate",
            template='plotly_dark',
            height=400,
            font=dict(color='white'),
            yaxis=dict(tickformat='.0%')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_lifestyle_tips(self):
        """Render VIT hostel lifestyle coaching tips"""
        create_section_header(
            "💡 VIT Hostel Lifestyle Tips",
            "Specialized coaching for hostel life optimization"
        )
        
        tips = vit_optimization_service.get_hostel_lifestyle_tips()
        
        # Tips by category
        categories = list(set(tip['category'] for tip in tips))
        
        for category in categories:
            st.markdown(f"### 📚 {category}")
            
            category_tips = [tip for tip in tips if tip['category'] == category]
            
            for tip in category_tips:
                priority_color = {
                    'high': 'error',
                    'medium': 'warning', 
                    'low': 'info'
                }.get(tip['priority'], 'info')
                
                with st.expander(f"💡 {tip['title']} ({tip['priority'].upper()} Priority)"):
                    st.markdown(f"**Description:** {tip['description']}")
                    
                    st.markdown("**Implementation Steps:**")
                    for step in tip['implementation']:
                        st.markdown(f"• {step}")
        
        # Quick tips summary
        st.markdown("### ⚡ Quick Tips Summary")
        
        quick_tips = [
            "🕕 Early morning workouts (6-7 AM) avoid crowds and heat",
            "🍽️ Always choose dal for protein in every meal",
            "🏃 Use stairs instead of elevators for extra cardio",
            "💧 Carry a water bottle - mess timings can be limiting",
            "👥 Find workout buddies for motivation and accountability",
            "📱 Use study breaks for quick movement sessions",
            "🧘 Practice stress management during exam periods",
            "😴 Prioritize sleep - it's crucial for recovery and performance"
        ]
        
        for tip in quick_tips:
            st.markdown(tip)

# Global instance
vit_optimizer_component = VITOptimizerComponent()