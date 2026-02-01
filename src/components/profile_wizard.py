"""
Calisthenics Coach Pro - Profile Setup Wizard
Multi-step onboarding wizard with progress indicators and data persistence
"""

import streamlit as st
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

class FitnessGoal(Enum):
    MUSCLE_GAIN = "muscle_gain"
    STRENGTH = "strength"
    ENDURANCE = "endurance"
    RECOMPOSITION = "recomposition"
    GENERAL_FITNESS = "general_fitness"

class ExperienceLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Equipment(Enum):
    PULL_UP_BAR = "pull_up_bar"
    RESISTANCE_BANDS = "resistance_bands"
    DUMBBELLS = "dumbbells"
    YOGA_MAT = "yoga_mat"
    SUSPENSION_TRAINER = "suspension_trainer"
    PARALLETTES = "parallettes"
    NONE = "none"

@dataclass
class UserProfile:
    """User profile data structure"""
    # Personal Details
    name: str = ""
    age: int = 18
    height: int = 170  # cm
    weight: float = 70.0  # kg
    gender: str = "male"
    
    # Fitness Details
    fitness_goal: str = FitnessGoal.GENERAL_FITNESS.value
    experience_level: str = ExperienceLevel.BEGINNER.value
    current_activity_level: str = "sedentary"
    
    # Schedule
    preferred_workout_time: str = "morning"
    available_days: List[str] = None
    workout_duration: int = 45  # minutes
    gym_schedule: Dict[str, str] = None  # {"monday": "18:00-19:00", "tuesday": "Rest Day", ...}
    mess_times: Dict[str, str] = None    # {"breakfast": "08:00", "lunch": "12:30", "dinner": "19:30"}
    
    # VIT Hostel Specific
    hostel_block: str = ""
    mess_preferences: List[str] = None
    
    # Equipment
    available_equipment: List[str] = None
    
    # Dietary
    dietary_restrictions: List[str] = None
    allergies: List[str] = None
    target_protein_per_kg: float = 2.0
    
    # Goals
    target_weight: Optional[float] = None
    target_date: Optional[str] = None
    
    # Metadata
    created_at: str = ""
    updated_at: str = ""
    setup_completed: bool = False
    
    def __post_init__(self):
        if self.available_days is None:
            self.available_days = []
        if self.gym_schedule is None:
            self.gym_schedule = {}
        if self.mess_times is None:
            self.mess_times = {
                "breakfast": "08:00",
                "lunch": "12:30", 
                "dinner": "19:30"
            }
        if self.mess_preferences is None:
            self.mess_preferences = []
        if self.available_equipment is None:
            self.available_equipment = []
        if self.dietary_restrictions is None:
            self.dietary_restrictions = []
        if self.allergies is None:
            self.allergies = []
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()

class ProfileWizard:
    """Multi-step profile setup wizard"""
    
    def __init__(self):
        self.steps = [
            "Personal Details",
            "Fitness Goals",
            "Schedule & Availability", 
            "Equipment & Space",
            "Dietary Preferences",
            "Final Setup"
        ]
        self.total_steps = len(self.steps)
        
        # Initialize session state
        if 'wizard_step' not in st.session_state:
            st.session_state.wizard_step = 0
        if 'profile_data' not in st.session_state:
            st.session_state.profile_data = UserProfile()
    
    def get_progress(self) -> float:
        """Get wizard completion progress"""
        return (st.session_state.wizard_step + 1) / self.total_steps
    
    def next_step(self):
        """Move to next step"""
        if st.session_state.wizard_step < self.total_steps - 1:
            st.session_state.wizard_step += 1
    
    def prev_step(self):
        """Move to previous step"""
        if st.session_state.wizard_step > 0:
            st.session_state.wizard_step -= 1
    
    def save_profile(self):
        """Save profile to localStorage (simulated with session state)"""
        profile_dict = asdict(st.session_state.profile_data)
        profile_dict['setup_completed'] = True
        profile_dict['updated_at'] = datetime.now().isoformat()
        
        # In a real app, this would save to localStorage via JavaScript
        st.session_state.user_profile = profile_dict
        st.session_state.profile_setup_complete = True
        
        # Save to browser localStorage via JavaScript
        profile_json = json.dumps(profile_dict)
        st.markdown(f"""
        <script>
        localStorage.setItem('calisthenics_coach_profile', '{profile_json}');
        console.log('Profile saved to localStorage');
        </script>
        """, unsafe_allow_html=True)
    
    def load_profile(self) -> Optional[UserProfile]:
        """Load profile from localStorage (simulated)"""
        if 'user_profile' in st.session_state:
            profile_dict = st.session_state.user_profile
            return UserProfile(**profile_dict)
        return None
    
    def render_progress_bar(self):
        """Render wizard progress bar"""
        progress = self.get_progress()
        current_step = st.session_state.wizard_step + 1
        
        st.markdown(f"""
        <div class="wizard-progress">
            <div class="progress-header">
                <span class="step-indicator">Step {current_step} of {self.total_steps}</span>
                <span class="step-title">{self.steps[st.session_state.wizard_step]}</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {progress * 100}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def render_step_1_personal_details(self):
        """Step 1: Personal Details"""
        st.markdown("### 👤 Personal Information")
        st.markdown("Let's start with some basic information about you.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input(
                "Full Name",
                value=st.session_state.profile_data.name,
                placeholder="Enter your full name"
            )
            
            age = st.number_input(
                "Age",
                min_value=16,
                max_value=30,
                value=st.session_state.profile_data.age,
                help="VIT students are typically 18-25 years old"
            )
            
            gender = st.selectbox(
                "Gender",
                options=["male", "female", "other"],
                index=["male", "female", "other"].index(st.session_state.profile_data.gender)
            )
        
        with col2:
            height = st.number_input(
                "Height (cm)",
                min_value=140,
                max_value=220,
                value=st.session_state.profile_data.height,
                help="Your height in centimeters"
            )
            
            weight = st.number_input(
                "Current Weight (kg)",
                min_value=40.0,
                max_value=150.0,
                value=st.session_state.profile_data.weight,
                step=0.5,
                help="Your current weight in kilograms"
            )
            
            hostel_block = st.text_input(
                "Hostel Block (Optional)",
                value=st.session_state.profile_data.hostel_block,
                placeholder="e.g., A Block, B Block"
            )
        
        # Update profile data
        st.session_state.profile_data.name = name
        st.session_state.profile_data.age = age
        st.session_state.profile_data.gender = gender
        st.session_state.profile_data.height = height
        st.session_state.profile_data.weight = weight
        st.session_state.profile_data.hostel_block = hostel_block
        
        # Validation
        can_proceed = name.strip() != "" and age >= 16
        return can_proceed
    
    def render_step_2_fitness_goals(self):
        """Step 2: Fitness Goals"""
        st.markdown("### 🎯 Fitness Goals & Experience")
        st.markdown("Tell us about your fitness goals and current experience level.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fitness_goal = st.selectbox(
                "Primary Fitness Goal",
                options=[goal.value for goal in FitnessGoal],
                format_func=lambda x: x.replace('_', ' ').title(),
                index=[goal.value for goal in FitnessGoal].index(st.session_state.profile_data.fitness_goal)
            )
            
            experience_level = st.selectbox(
                "Experience Level",
                options=[level.value for level in ExperienceLevel],
                format_func=lambda x: x.title(),
                index=[level.value for level in ExperienceLevel].index(st.session_state.profile_data.experience_level)
            )
            
            activity_level = st.selectbox(
                "Current Activity Level",
                options=["sedentary", "lightly_active", "moderately_active", "very_active"],
                format_func=lambda x: x.replace('_', ' ').title(),
                index=["sedentary", "lightly_active", "moderately_active", "very_active"].index(st.session_state.profile_data.current_activity_level)
            )
        
        with col2:
            target_weight = st.number_input(
                "Target Weight (kg) - Optional",
                min_value=40.0,
                max_value=150.0,
                value=st.session_state.profile_data.target_weight or st.session_state.profile_data.weight,
                step=0.5,
                help="Leave same as current weight if maintaining"
            )
            
            target_protein = st.number_input(
                "Target Protein per kg body weight",
                min_value=1.0,
                max_value=3.0,
                value=st.session_state.profile_data.target_protein_per_kg,
                step=0.1,
                help="Recommended: 1.6-2.2g for muscle gain, 2.0-2.5g for cutting"
            )
            
            target_date = st.date_input(
                "Target Achievement Date (Optional)",
                help="When do you want to achieve your goal?"
            )
        
        # Update profile data
        st.session_state.profile_data.fitness_goal = fitness_goal
        st.session_state.profile_data.experience_level = experience_level
        st.session_state.profile_data.current_activity_level = activity_level
        st.session_state.profile_data.target_weight = target_weight if target_weight != st.session_state.profile_data.weight else None
        st.session_state.profile_data.target_protein_per_kg = target_protein
        st.session_state.profile_data.target_date = target_date.isoformat() if target_date else None
        
        return True
    
    def render_step_3_schedule(self):
        """Step 3: Schedule & Availability"""
        st.markdown("### 📅 Schedule & Availability")
        st.markdown("Set up your detailed workout schedule and mess timings for optimal planning.")
        
        # Mess Times Section
        st.markdown("#### 🍽️ Mess Timings")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            breakfast_time = st.time_input(
                "Breakfast Time",
                value=datetime.strptime(st.session_state.profile_data.mess_times.get("breakfast", "08:00"), "%H:%M").time(),
                help="When do you usually have breakfast?"
            )
        
        with col2:
            lunch_time = st.time_input(
                "Lunch Time", 
                value=datetime.strptime(st.session_state.profile_data.mess_times.get("lunch", "12:30"), "%H:%M").time(),
                help="When do you usually have lunch?"
            )
        
        with col3:
            dinner_time = st.time_input(
                "Dinner Time",
                value=datetime.strptime(st.session_state.profile_data.mess_times.get("dinner", "19:30"), "%H:%M").time(),
                help="When do you usually have dinner?"
            )
        
        # Update mess times
        st.session_state.profile_data.mess_times = {
            "breakfast": breakfast_time.strftime("%H:%M"),
            "lunch": lunch_time.strftime("%H:%M"),
            "dinner": dinner_time.strftime("%H:%M")
        }
        
        st.markdown("#### 🏋️ Gym Schedule")
        st.markdown("Set your workout times for each day of the week:")
        
        # Initialize gym schedule if empty
        if not st.session_state.profile_data.gym_schedule:
            st.session_state.profile_data.gym_schedule = {
                day.lower(): "Rest Day" for day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            }
        
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        # Create two columns for the schedule
        col1, col2 = st.columns(2)
        
        for i, day in enumerate(days):
            day_key = day.lower()
            current_schedule = st.session_state.profile_data.gym_schedule.get(day_key, "Rest Day")
            
            with col1 if i < 4 else col2:
                schedule_type = st.selectbox(
                    f"{day}",
                    options=["Rest Day", "Custom Time"],
                    index=0 if current_schedule == "Rest Day" else 1,
                    key=f"schedule_type_{day}"
                )
                
                if schedule_type == "Custom Time":
                    # Parse existing time if available
                    if current_schedule != "Rest Day" and "-" in current_schedule:
                        try:
                            start_str, end_str = current_schedule.split("-")
                            start_time = datetime.strptime(start_str.strip(), "%H:%M").time()
                            end_time = datetime.strptime(end_str.strip(), "%H:%M").time()
                        except:
                            start_time = datetime.strptime("18:00", "%H:%M").time()
                            end_time = datetime.strptime("19:00", "%H:%M").time()
                    else:
                        start_time = datetime.strptime("18:00", "%H:%M").time()
                        end_time = datetime.strptime("19:00", "%H:%M").time()
                    
                    col_start, col_end = st.columns(2)
                    with col_start:
                        start = st.time_input(
                            "Start",
                            value=start_time,
                            key=f"start_{day}"
                        )
                    with col_end:
                        end = st.time_input(
                            "End",
                            value=end_time,
                            key=f"end_{day}"
                        )
                    
                    st.session_state.profile_data.gym_schedule[day_key] = f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}"
                else:
                    st.session_state.profile_data.gym_schedule[day_key] = "Rest Day"
        
        # Workout preferences
        st.markdown("#### ⚙️ Workout Preferences")
        col1, col2 = st.columns(2)
        
        with col1:
            workout_duration = st.slider(
                "Preferred Workout Duration (minutes)",
                min_value=15,
                max_value=90,
                value=st.session_state.profile_data.workout_duration,
                step=15,
                help="How long do you want your workouts to be?"
            )
        
        with col2:
            preferred_time = st.selectbox(
                "Preferred Workout Time",
                options=["early_morning", "morning", "afternoon", "evening", "night"],
                format_func=lambda x: {
                    "early_morning": "Early Morning (5:30-7:00 AM)",
                    "morning": "Morning (7:00-9:00 AM)", 
                    "afternoon": "Afternoon (2:00-5:00 PM)",
                    "evening": "Evening (5:00-8:00 PM)",
                    "night": "Night (8:00-10:00 PM)"
                }[x],
                index=["early_morning", "morning", "afternoon", "evening", "night"].index(st.session_state.profile_data.preferred_workout_time) if st.session_state.profile_data.preferred_workout_time in ["early_morning", "morning", "afternoon", "evening", "night"] else 3
            )
        
        # Update profile data
        st.session_state.profile_data.workout_duration = workout_duration
        st.session_state.profile_data.preferred_workout_time = preferred_time
        
        # Count workout days
        workout_days = sum(1 for schedule in st.session_state.profile_data.gym_schedule.values() if schedule != "Rest Day")
        
        # VIT-specific schedule info
        st.info(f"""
        **VIT Schedule Considerations:**
        - Classes: Usually 8:00 AM - 5:00 PM
        - Mess Timings: Breakfast (7:30-9:30), Lunch (12:00-2:00), Dinner (7:00-9:00)
        - Library: Open till 10:00 PM
        - Hostel Quiet Hours: 10:00 PM - 6:00 AM
        
        **Your Schedule:** {workout_days} workout days per week
        """)
        
        can_proceed = workout_days >= 2
        if not can_proceed:
            st.warning("Please schedule at least 2 workout days per week for consistency.")
        
        return can_proceed
    
    def render_step_4_equipment(self):
        """Step 4: Equipment & Space"""
        st.markdown("### 🏋️ Equipment & Space")
        st.markdown("What equipment do you have access to? Don't worry if you have none - bodyweight exercises are very effective!")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Available Equipment**")
            available_equipment = []
            
            equipment_options = [
                ("pull_up_bar", "Pull-up Bar", "🏋️"),
                ("resistance_bands", "Resistance Bands", "🎯"),
                ("dumbbells", "Dumbbells", "💪"),
                ("yoga_mat", "Yoga Mat", "🧘"),
                ("suspension_trainer", "Suspension Trainer (TRX)", "⚡"),
                ("parallettes", "Parallettes", "🤸"),
                ("none", "No Equipment (Bodyweight Only)", "🚫")
            ]
            
            for value, label, icon in equipment_options:
                if st.checkbox(f"{icon} {label}", value=value in st.session_state.profile_data.available_equipment):
                    available_equipment.append(value)
        
        with col2:
            st.markdown("**Workout Space**")
            
            space_size = st.selectbox(
                "Available Space",
                options=["small", "medium", "large"],
                format_func=lambda x: {
                    "small": "Small (Hostel Room - 2x2m)",
                    "medium": "Medium (Common Area - 3x3m)", 
                    "large": "Large (Gym/Outdoor - 5x5m+)"
                }[x],
                help="How much space do you have for workouts?"
            )
            
            noise_concern = st.checkbox(
                "Noise Restrictions",
                value=True,
                help="Check if you need quiet workouts (hostel considerations)"
            )
            
            outdoor_access = st.checkbox(
                "Outdoor Access",
                help="Do you have access to outdoor spaces for workouts?"
            )
        
        # Equipment recommendations
        if "none" in available_equipment:
            st.success("""
            **Great choice!** Bodyweight calisthenics can be incredibly effective. 
            You can build serious strength with just your body weight.
            """)
        elif "pull_up_bar" in available_equipment:
            st.success("""
            **Excellent!** A pull-up bar opens up many upper body exercises. 
            You'll have access to a complete calisthenics routine.
            """)
        
        # Update profile data
        st.session_state.profile_data.available_equipment = available_equipment
        
        return True
    
    def render_step_5_dietary(self):
        """Step 5: Dietary Preferences"""
        st.markdown("### 🍽️ Dietary Preferences")
        st.markdown("Tell us about your dietary preferences and restrictions. This helps optimize your nutrition from VIT mess meals.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Dietary Restrictions**")
            dietary_restrictions = []
            
            restrictions = [
                ("vegetarian", "Vegetarian"),
                ("vegan", "Vegan"),
                ("jain", "Jain"),
                ("no_beef", "No Beef"),
                ("no_pork", "No Pork"),
                ("halal", "Halal Only"),
                ("low_carb", "Low Carb"),
                ("high_protein", "High Protein Focus")
            ]
            
            for value, label in restrictions:
                if st.checkbox(label, value=value in st.session_state.profile_data.dietary_restrictions):
                    dietary_restrictions.append(value)
            
            st.markdown("**Mess Preferences**")
            mess_preferences = []
            
            preferences = [
                ("north_indian", "North Indian"),
                ("south_indian", "South Indian"),
                ("chinese", "Chinese"),
                ("continental", "Continental"),
                ("snacks", "Snacks/Chat")
            ]
            
            for value, label in preferences:
                if st.checkbox(f"Prefer {label}", value=value in st.session_state.profile_data.mess_preferences):
                    mess_preferences.append(value)
        
        with col2:
            st.markdown("**Allergies & Intolerances**")
            
            allergy_text = st.text_area(
                "Food Allergies",
                value=", ".join(st.session_state.profile_data.allergies),
                placeholder="e.g., nuts, dairy, gluten",
                help="List any food allergies or intolerances"
            )
            
            allergies = [a.strip() for a in allergy_text.split(",") if a.strip()]
            
            st.markdown("**Nutrition Goals**")
            
            st.info("""
            **VIT Mess Optimization Tips:**
            - Focus on dal and chicken for protein
            - Choose brown rice when available
            - Load up on vegetables and salads
            - Supplement with eggs and milk
            - Consider protein powder if needed
            """)
        
        # Update profile data
        st.session_state.profile_data.dietary_restrictions = dietary_restrictions
        st.session_state.profile_data.mess_preferences = mess_preferences
        st.session_state.profile_data.allergies = allergies
        
        return True
    
    def render_step_6_final(self):
        """Step 6: Final Setup & Review"""
        st.markdown("### ✅ Setup Complete!")
        st.markdown("Review your profile and complete the setup.")
        
        # Profile summary
        profile = st.session_state.profile_data
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Personal Details**")
            st.write(f"• Name: {profile.name}")
            st.write(f"• Age: {profile.age} years")
            st.write(f"• Height: {profile.height} cm")
            st.write(f"• Weight: {profile.weight} kg")
            st.write(f"• Hostel: {profile.hostel_block or 'Not specified'}")
            
            st.markdown("**Fitness Goals**")
            st.write(f"• Goal: {profile.fitness_goal.replace('_', ' ').title()}")
            st.write(f"• Experience: {profile.experience_level.title()}")
            st.write(f"• Target Protein: {profile.target_protein_per_kg}g/kg")
        
        with col2:
            st.markdown("**Schedule**")
            st.write(f"• Workout Time: {profile.preferred_workout_time.replace('_', ' ').title()}")
            st.write(f"• Duration: {profile.workout_duration} minutes")
            st.write(f"• Available Days: {', '.join(profile.available_days)}")
            
            st.markdown("**Equipment & Diet**")
            equipment_display = [eq.replace('_', ' ').title() for eq in profile.available_equipment]
            st.write(f"• Equipment: {', '.join(equipment_display) if equipment_display else 'None'}")
            
            if profile.dietary_restrictions:
                diet_display = [dr.replace('_', ' ').title() for dr in profile.dietary_restrictions]
                st.write(f"• Diet: {', '.join(diet_display)}")
        
        # Terms and conditions
        st.markdown("---")
        
        terms_accepted = st.checkbox(
            "I agree to the terms and conditions and privacy policy",
            help="Required to complete setup"
        )
        
        notifications_enabled = st.checkbox(
            "Enable workout and meal reminders",
            value=True,
            help="Get notifications for workouts and optimal meal times"
        )
        
        if terms_accepted:
            if st.button("🚀 Complete Setup", type="primary"):
                self.save_profile()
                st.success("Profile setup completed successfully!")
                st.balloons()
                return True
        else:
            st.warning("Please accept the terms and conditions to complete setup.")
        
        return False
    
    def render_navigation(self, can_proceed: bool = True):
        """Render navigation buttons"""
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.session_state.wizard_step > 0:
                if st.button("← Previous", key="prev_btn"):
                    self.prev_step()
                    st.rerun()
        
        with col3:
            if st.session_state.wizard_step < self.total_steps - 1:
                if can_proceed:
                    if st.button("Next →", key="next_btn", type="primary"):
                        self.next_step()
                        st.rerun()
                else:
                    st.button("Next →", key="next_btn_disabled", disabled=True)
    
    def render(self):
        """Render the complete wizard"""
        self.render_progress_bar()
        
        st.markdown("---")
        
        # Render current step
        current_step = st.session_state.wizard_step
        can_proceed = True
        
        if current_step == 0:
            can_proceed = self.render_step_1_personal_details()
        elif current_step == 1:
            can_proceed = self.render_step_2_fitness_goals()
        elif current_step == 2:
            can_proceed = self.render_step_3_schedule()
        elif current_step == 3:
            can_proceed = self.render_step_4_equipment()
        elif current_step == 4:
            can_proceed = self.render_step_5_dietary()
        elif current_step == 5:
            setup_complete = self.render_step_6_final()
            if setup_complete:
                return True  # Setup completed
        
        st.markdown("---")
        self.render_navigation(can_proceed)
        
        return False  # Setup not completed yet

def check_profile_setup() -> bool:
    """Check if profile setup is completed"""
    return st.session_state.get('profile_setup_complete', False)

def get_user_profile() -> Optional[UserProfile]:
    """Get the current user profile"""
    if 'user_profile' in st.session_state:
        return UserProfile(**st.session_state.user_profile)
    return None