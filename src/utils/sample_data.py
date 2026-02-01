"""
Calisthenics Coach Pro - Sample Data Generator
Generates sample data for testing timeline dashboard and other features
"""

from datetime import datetime, date, timedelta
from typing import List, Dict, Any
import random

from services.nutrition_service import MealEntry, NutritionInfo

class SampleDataGenerator:
    """Generate sample data for testing purposes"""
    
    def __init__(self):
        self.sample_foods = {
            'breakfast': [
                {'name': 'Idli', 'quantity': 150},
                {'name': 'Sambar', 'quantity': 100},
                {'name': 'Upma', 'quantity': 120},
                {'name': 'Dosa', 'quantity': 100},
                {'name': 'Curd', 'quantity': 50}
            ],
            'lunch': [
                {'name': 'Rice', 'quantity': 200},
                {'name': 'Dal', 'quantity': 150},
                {'name': 'Aloo Sabzi', 'quantity': 100},
                {'name': 'Roti', 'quantity': 100},
                {'name': 'Curd', 'quantity': 50}
            ],
            'dinner': [
                {'name': 'Roti', 'quantity': 150},
                {'name': 'Dal', 'quantity': 100},
                {'name': 'Gobi Sabzi', 'quantity': 100},
                {'name': 'Rice', 'quantity': 150}
            ]
        }
        
        self.sample_workouts = [
            {
                'name': 'Upper Body Push',
                'exercises': ['Push-ups', 'Pike Push-ups', 'Tricep Dips', 'Plank'],
                'muscle_groups': ['Chest', 'Shoulders', 'Triceps'],
                'difficulty': 'Intermediate'
            },
            {
                'name': 'Upper Body Pull',
                'exercises': ['Pull-ups', 'Chin-ups', 'Inverted Rows', 'Face Pulls'],
                'muscle_groups': ['Back', 'Biceps'],
                'difficulty': 'Intermediate'
            },
            {
                'name': 'Lower Body Power',
                'exercises': ['Squats', 'Lunges', 'Jump Squats', 'Calf Raises'],
                'muscle_groups': ['Quads', 'Glutes', 'Calves'],
                'difficulty': 'Beginner'
            },
            {
                'name': 'Core Strength',
                'exercises': ['Plank', 'Mountain Climbers', 'Russian Twists', 'Dead Bug'],
                'muscle_groups': ['Abs', 'Obliques'],
                'difficulty': 'Intermediate'
            },
            {
                'name': 'Full Body HIIT',
                'exercises': ['Burpees', 'Jump Squats', 'Push-ups', 'High Knees'],
                'muscle_groups': ['Full Body'],
                'difficulty': 'Advanced'
            }
        ]
    
    def generate_sample_meals(self, target_date: date, num_days: int = 7) -> List[MealEntry]:
        """Generate sample meal entries for testing"""
        from services.nutrition_service import nutrition_service
        
        sample_meals = []
        
        for day_offset in range(num_days):
            current_date = target_date - timedelta(days=day_offset)
            
            # Generate meals for each meal type
            for meal_type in ['breakfast', 'lunch', 'dinner']:
                # Random meal time within typical ranges
                if meal_type == 'breakfast':
                    hour = random.randint(7, 9)
                    minute = random.choice([0, 15, 30, 45])
                elif meal_type == 'lunch':
                    hour = random.randint(12, 14)
                    minute = random.choice([0, 15, 30, 45])
                else:  # dinner
                    hour = random.randint(19, 21)
                    minute = random.choice([0, 15, 30, 45])
                
                meal_datetime = datetime.combine(current_date, datetime.min.time().replace(hour=hour, minute=minute))
                
                # Select random foods for this meal type
                available_foods = self.sample_foods[meal_type]
                num_items = random.randint(2, 4)
                selected_foods = random.sample(available_foods, min(num_items, len(available_foods)))
                
                # Create meal items with nutrition info
                meal_items = []
                for food in selected_foods:
                    nutrition_info = nutrition_service.get_nutrition_info(food['name'])
                    meal_items.append({
                        'name': food['name'],
                        'quantity_g': food['quantity'],
                        'nutrition': nutrition_info
                    })
                
                # Create meal entry
                meal_entry = MealEntry(
                    meal_type=meal_type,
                    items=meal_items,
                    timestamp=meal_datetime.isoformat(),
                    notes=f"Sample {meal_type} for {current_date.strftime('%Y-%m-%d')}"
                )
                
                sample_meals.append(meal_entry)
        
        return sample_meals
    
    def generate_sample_workouts(self, target_date: date, gym_schedule: Dict[str, str], num_days: int = 7) -> List[Dict[str, Any]]:
        """Generate sample workout entries based on gym schedule"""
        sample_workouts = []
        
        for day_offset in range(num_days):
            current_date = target_date - timedelta(days=day_offset)
            weekday = current_date.strftime('%A').lower()
            
            if weekday in gym_schedule and gym_schedule[weekday] != "Rest Day":
                gym_time = gym_schedule[weekday]
                
                if '-' in gym_time:
                    start_time, end_time = gym_time.split('-')
                    
                    # Select random workout
                    workout_template = random.choice(self.sample_workouts)
                    
                    # Calculate optimization score (random for sample data)
                    optimization_score = random.randint(70, 95)
                    
                    workout = {
                        'workout_id': f"workout_{current_date.isoformat()}_{start_time.strip()}",
                        'name': workout_template['name'],
                        'start_time': start_time.strip(),
                        'end_time': end_time.strip(),
                        'exercises': workout_template['exercises'],
                        'duration_minutes': 45,
                        'muscle_groups': workout_template['muscle_groups'],
                        'difficulty': workout_template['difficulty'],
                        'status': random.choice(['completed', 'planned', 'in_progress']),
                        'optimization_score': optimization_score,
                        'date': current_date.isoformat()
                    }
                    
                    sample_workouts.append(workout)
        
        return sample_workouts
    
    def populate_sample_data_for_user(self, target_date: date = None, num_days: int = 7):
        """Populate sample data in session state for testing"""
        import streamlit as st
        from utils.storage import profile_storage
        
        if target_date is None:
            target_date = date.today()
        
        # Get user profile for gym schedule
        user_profile = profile_storage.load_profile()
        if not user_profile:
            # Create default gym schedule if no profile
            gym_schedule = {
                'monday': '18:00-19:00',
                'tuesday': 'Rest Day',
                'wednesday': '18:00-19:00',
                'thursday': 'Rest Day',
                'friday': '18:00-19:00',
                'saturday': '10:00-11:00',
                'sunday': 'Rest Day'
            }
        else:
            gym_schedule = getattr(user_profile, 'gym_schedule', {})
        
        # Generate sample meals
        sample_meals = self.generate_sample_meals(target_date, num_days)
        
        # Generate sample workouts
        sample_workouts = self.generate_sample_workouts(target_date, gym_schedule, num_days)
        
        # Add to session state
        if 'meal_entries' not in st.session_state:
            st.session_state.meal_entries = []
        
        # Add sample meals (avoid duplicates)
        existing_meal_timestamps = {meal.timestamp for meal in st.session_state.meal_entries}
        new_meals = [meal for meal in sample_meals if meal.timestamp not in existing_meal_timestamps]
        st.session_state.meal_entries.extend(new_meals)
        
        # Update daily nutrition totals
        self.update_daily_nutrition_from_meals(st.session_state.meal_entries)
        
        return len(new_meals), len(sample_workouts)
    
    def update_daily_nutrition_from_meals(self, meals: List[MealEntry]):
        """Update daily nutrition totals from meal entries"""
        import streamlit as st
        from datetime import date
        
        if 'daily_nutrition' not in st.session_state:
            st.session_state.daily_nutrition = {}
        
        # Group meals by date
        meals_by_date = {}
        for meal in meals:
            meal_date = meal.timestamp.split('T')[0]  # Get date part
            if meal_date not in meals_by_date:
                meals_by_date[meal_date] = []
            meals_by_date[meal_date].append(meal)
        
        # Calculate daily totals
        for date_str, daily_meals in meals_by_date.items():
            daily_totals = {
                'calories': 0, 'protein': 0, 'carbs': 0, 'fat': 0, 'fiber': 0
            }
            
            for meal in daily_meals:
                for key in daily_totals:
                    daily_totals[key] += meal.total_nutrition.get(key, 0)
            
            st.session_state.daily_nutrition[date_str] = daily_totals
    
    def clear_sample_data(self):
        """Clear all sample data from session state"""
        import streamlit as st
        
        # Clear meal entries
        if 'meal_entries' in st.session_state:
            st.session_state.meal_entries = []
        
        # Clear daily nutrition
        if 'daily_nutrition' in st.session_state:
            st.session_state.daily_nutrition = {}
        
        # Clear timeline data
        if 'timeline_meals' in st.session_state:
            st.session_state.timeline_meals = []
        
        if 'timeline_workouts' in st.session_state:
            st.session_state.timeline_workouts = []

# Global instance
sample_data_generator = SampleDataGenerator()