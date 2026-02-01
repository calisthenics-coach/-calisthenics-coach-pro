"""
Calisthenics Coach Pro - AI-Powered Workout Generator
Generates personalized workout routines using comprehensive exercise data
"""

import streamlit as st
import random
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date
from dataclasses import dataclass, asdict
import json

from services.exercise_api_service import exercise_api_service, Exercise, WorkoutPlan
from utils.storage import profile_storage, cache_manager

@dataclass
class WorkoutPreferences:
    """User workout preferences"""
    duration_minutes: int = 45
    difficulty: str = "intermediate"
    focus_areas: List[str] = None  # ['push', 'pull', 'legs', 'core']
    equipment: List[str] = None
    workout_type: str = "balanced"  # balanced, strength, endurance, hiit
    exclude_exercises: List[str] = None
    
    def __post_init__(self):
        if self.focus_areas is None:
            self.focus_areas = []
        if self.equipment is None:
            self.equipment = ['none']
        if self.exclude_exercises is None:
            self.exclude_exercises = []

class WorkoutGenerator:
    """AI-powered workout generator with comprehensive exercise integration"""
    
    def __init__(self):
        self.workout_templates = {
            'balanced': {
                'warmup_duration': 5,
                'main_duration': 35,
                'cooldown_duration': 5,
                'category_distribution': {
                    'push': 0.25,
                    'pull': 0.25,
                    'legs': 0.25,
                    'core': 0.25
                }
            },
            'upper_body': {
                'warmup_duration': 5,
                'main_duration': 35,
                'cooldown_duration': 5,
                'category_distribution': {
                    'push': 0.4,
                    'pull': 0.4,
                    'core': 0.2
                }
            },
            'lower_body': {
                'warmup_duration': 5,
                'main_duration': 35,
                'cooldown_duration': 5,
                'category_distribution': {
                    'legs': 0.7,
                    'core': 0.3
                }
            },
            'strength': {
                'warmup_duration': 8,
                'main_duration': 32,
                'cooldown_duration': 5,
                'category_distribution': {
                    'push': 0.3,
                    'pull': 0.3,
                    'legs': 0.4
                }
            },
            'hiit': {
                'warmup_duration': 3,
                'main_duration': 37,
                'cooldown_duration': 5,
                'category_distribution': {
                    'cardio': 0.4,
                    'push': 0.2,
                    'pull': 0.2,
                    'legs': 0.2
                }
            }
        }
        
        # Exercise timing estimates (minutes per exercise)
        self.exercise_timing = {
            'warmup': 1.0,
            'push': 2.5,
            'pull': 3.0,
            'legs': 2.5,
            'core': 2.0,
            'cardio': 1.5,
            'cooldown': 1.5
        }
    
    def generate_workout(self, preferences: WorkoutPreferences) -> WorkoutPlan:
        """Generate a complete workout plan based on preferences"""
        # Get comprehensive exercise database
        exercise_db = exercise_api_service.get_comprehensive_exercise_database()
        
        # Filter exercises based on user preferences
        filtered_exercises = exercise_api_service.filter_exercises(
            exercise_db,
            preferences.equipment,
            preferences.difficulty,
            preferences.focus_areas if preferences.focus_areas else None
        )
        
        # Select workout template
        template = self.workout_templates.get(preferences.workout_type, self.workout_templates['balanced'])
        
        # Generate workout components
        warmup_exercises = self._select_warmup_exercises(exercise_db, preferences)
        main_exercises = self._select_main_exercises(filtered_exercises, template, preferences)
        cooldown_exercises = self._select_cooldown_exercises(exercise_db, preferences)
        
        # Calculate workout metrics
        target_muscles = self._calculate_target_muscles(main_exercises)
        estimated_calories = self._estimate_calories(preferences.duration_minutes, preferences.difficulty)
        equipment_needed = self._get_required_equipment(warmup_exercises + main_exercises + cooldown_exercises)
        
        # Create workout plan
        workout_plan = WorkoutPlan(
            workout_id=f"workout_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            name=self._generate_workout_name(preferences.workout_type, target_muscles),
            description=self._generate_workout_description(preferences, target_muscles),
            duration_minutes=preferences.duration_minutes,
            difficulty=preferences.difficulty,
            equipment_needed=equipment_needed,
            exercises=main_exercises,
            warmup_exercises=warmup_exercises,
            cooldown_exercises=cooldown_exercises,
            target_muscle_groups=target_muscles,
            estimated_calories=estimated_calories,
            created_at=datetime.now().isoformat()
        )
        
        return workout_plan
    
    def _select_warmup_exercises(self, exercise_db: Dict[str, List[Exercise]], preferences: WorkoutPreferences) -> List[Exercise]:
        """Select appropriate warmup exercises"""
        warmup_exercises = exercise_db.get('warmup', [])
        
        if not warmup_exercises:
            # Create basic warmup if none available
            return [
                Exercise(
                    exercise_id='warmup_basic',
                    name='Dynamic Warm-up',
                    category='warmup',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=['Perform light movements to warm up muscles', 'Include arm circles, leg swings, and light cardio'],
                    sets=1,
                    reps='5 minutes',
                    rest_seconds=0
                )
            ]
        
        # Select 2-3 warmup exercises
        selected = random.sample(warmup_exercises, min(3, len(warmup_exercises)))
        return selected
    
    def _select_main_exercises(self, filtered_exercises: Dict[str, List[Exercise]], template: Dict, preferences: WorkoutPreferences) -> List[Exercise]:
        """Select main workout exercises based on template and preferences"""
        main_exercises = []
        target_exercise_count = self._calculate_target_exercise_count(preferences.duration_minutes, template)
        
        # Calculate exercises per category based on template distribution
        category_counts = {}
        for category, percentage in template['category_distribution'].items():
            if category in filtered_exercises:
                count = max(1, int(target_exercise_count * percentage))
                category_counts[category] = count
        
        # Select exercises from each category
        for category, count in category_counts.items():
            available_exercises = filtered_exercises.get(category, [])
            if available_exercises:
                # Remove excluded exercises
                available_exercises = [ex for ex in available_exercises if ex.exercise_id not in preferences.exclude_exercises]
                
                # Select exercises with some randomization but prefer variety
                selected = self._smart_exercise_selection(available_exercises, count)
                main_exercises.extend(selected)
        
        # Adjust sets and reps based on workout type and difficulty
        for exercise in main_exercises:
            self._adjust_exercise_parameters(exercise, preferences)
        
        return main_exercises
    
    def _select_cooldown_exercises(self, exercise_db: Dict[str, List[Exercise]], preferences: WorkoutPreferences) -> List[Exercise]:
        """Select appropriate cooldown exercises"""
        cooldown_exercises = exercise_db.get('cooldown', [])
        
        if not cooldown_exercises:
            # Create basic cooldown if none available
            return [
                Exercise(
                    exercise_id='cooldown_basic',
                    name='Static Stretching',
                    category='cooldown',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=['Hold static stretches for major muscle groups', 'Focus on muscles worked during the session'],
                    sets=1,
                    reps='5 minutes',
                    rest_seconds=0
                )
            ]
        
        # Select 2-4 cooldown exercises
        selected = random.sample(cooldown_exercises, min(4, len(cooldown_exercises)))
        return selected
    
    def _calculate_target_exercise_count(self, duration_minutes: int, template: Dict) -> int:
        """Calculate target number of main exercises based on duration"""
        main_duration = template['main_duration']
        avg_exercise_time = 2.5  # Average minutes per exercise including rest
        
        # Adjust for actual duration
        actual_main_duration = duration_minutes * (main_duration / 45)  # 45 is template total
        target_count = max(4, int(actual_main_duration / avg_exercise_time))
        
        return min(target_count, 8)  # Cap at 8 exercises
    
    def _smart_exercise_selection(self, exercises: List[Exercise], count: int) -> List[Exercise]:
        """Intelligently select exercises with variety and progression consideration"""
        if len(exercises) <= count:
            return exercises
        
        selected = []
        remaining = exercises.copy()
        
        # Prioritize exercises with different movement patterns
        movement_patterns = {}
        for exercise in exercises:
            pattern = self._get_movement_pattern(exercise)
            if pattern not in movement_patterns:
                movement_patterns[pattern] = []
            movement_patterns[pattern].append(exercise)
        
        # Select one from each pattern first
        for pattern, pattern_exercises in movement_patterns.items():
            if len(selected) < count:
                selected.append(random.choice(pattern_exercises))
                remaining = [ex for ex in remaining if ex not in selected]
        
        # Fill remaining slots randomly
        while len(selected) < count and remaining:
            selected.append(random.choice(remaining))
            remaining.remove(selected[-1])
        
        return selected
    
    def _get_movement_pattern(self, exercise: Exercise) -> str:
        """Determine movement pattern for exercise variety"""
        name_lower = exercise.name.lower()
        
        if 'push' in name_lower or 'press' in name_lower:
            return 'push_pattern'
        elif 'pull' in name_lower or 'row' in name_lower:
            return 'pull_pattern'
        elif 'squat' in name_lower:
            return 'squat_pattern'
        elif 'lunge' in name_lower:
            return 'lunge_pattern'
        elif 'plank' in name_lower:
            return 'plank_pattern'
        elif 'twist' in name_lower or 'rotation' in name_lower:
            return 'rotation_pattern'
        else:
            return 'general_pattern'
    
    def _adjust_exercise_parameters(self, exercise: Exercise, preferences: WorkoutPreferences):
        """Adjust sets, reps, and rest based on workout type and difficulty"""
        workout_type = preferences.workout_type
        difficulty = preferences.difficulty
        
        # Base adjustments by workout type
        if workout_type == 'strength':
            exercise.sets = max(3, exercise.sets)
            if 'reps' in exercise.reps.lower():
                exercise.reps = "5-8"  # Lower reps for strength
            exercise.rest_seconds = max(90, exercise.rest_seconds)
            
        elif workout_type == 'hiit':
            exercise.sets = min(3, exercise.sets)
            if 'seconds' not in exercise.reps.lower():
                exercise.reps = "30 seconds"
            exercise.rest_seconds = min(45, exercise.rest_seconds)
            
        elif workout_type == 'endurance':
            if 'reps' in exercise.reps.lower():
                exercise.reps = "15-25"  # Higher reps for endurance
            exercise.rest_seconds = min(60, exercise.rest_seconds)
        
        # Difficulty adjustments
        if difficulty == 'beginner':
            exercise.sets = max(2, exercise.sets - 1)
            exercise.rest_seconds = max(60, exercise.rest_seconds)
        elif difficulty == 'advanced':
            exercise.sets = min(5, exercise.sets + 1)
            exercise.rest_seconds = max(45, exercise.rest_seconds - 15)
    
    def _calculate_target_muscles(self, exercises: List[Exercise]) -> List[str]:
        """Calculate primary target muscle groups for the workout"""
        muscle_count = {}
        
        for exercise in exercises:
            for muscle in exercise.target_muscles:
                muscle_count[muscle] = muscle_count.get(muscle, 0) + 1
        
        # Return muscles that appear in multiple exercises
        target_muscles = [muscle for muscle, count in muscle_count.items() if count >= 1]
        return target_muscles[:5]  # Limit to top 5
    
    def _estimate_calories(self, duration_minutes: int, difficulty: str) -> int:
        """Estimate calories burned based on duration and difficulty"""
        base_calories_per_minute = {
            'beginner': 6,
            'intermediate': 8,
            'advanced': 10
        }
        
        rate = base_calories_per_minute.get(difficulty, 8)
        return int(duration_minutes * rate)
    
    def _get_required_equipment(self, exercises: List[Exercise]) -> List[str]:
        """Get list of all equipment needed for the workout"""
        equipment_set = set()
        
        for exercise in exercises:
            equipment_set.update(exercise.equipment)
        
        # Remove 'none' if other equipment is present
        equipment_list = list(equipment_set)
        if len(equipment_list) > 1 and 'none' in equipment_list:
            equipment_list.remove('none')
        
        return equipment_list
    
    def _generate_workout_name(self, workout_type: str, target_muscles: List[str]) -> str:
        """Generate an engaging workout name"""
        type_names = {
            'balanced': 'Full Body Blast',
            'upper_body': 'Upper Power',
            'lower_body': 'Lower Domination',
            'strength': 'Strength Builder',
            'hiit': 'HIIT Crusher'
        }
        
        base_name = type_names.get(workout_type, 'Custom Workout')
        
        if target_muscles:
            primary_muscle = target_muscles[0].replace('_', ' ').title()
            return f"{primary_muscle} {base_name}"
        
        return base_name
    
    def _generate_workout_description(self, preferences: WorkoutPreferences, target_muscles: List[str]) -> str:
        """Generate workout description"""
        muscle_str = ", ".join(target_muscles[:3]) if target_muscles else "multiple muscle groups"
        
        descriptions = {
            'balanced': f"A well-rounded {preferences.duration_minutes}-minute workout targeting {muscle_str}. Perfect for overall fitness development.",
            'upper_body': f"Focused upper body session working {muscle_str}. Build strength and definition in your upper body.",
            'lower_body': f"Intense lower body workout targeting {muscle_str}. Develop power and stability in your legs and glutes.",
            'strength': f"Strength-focused session for {muscle_str}. Progressive overload for maximum muscle development.",
            'hiit': f"High-intensity interval training targeting {muscle_str}. Burn calories and improve cardiovascular fitness."
        }
        
        return descriptions.get(preferences.workout_type, f"Custom {preferences.duration_minutes}-minute workout targeting {muscle_str}.")
    
    def generate_workout_for_user(self, user_profile: Any = None, workout_type: str = "balanced") -> WorkoutPlan:
        """Generate workout based on user profile"""
        if user_profile is None:
            user_profile = profile_storage.load_profile()
        
        if not user_profile:
            # Default preferences for users without profile
            preferences = WorkoutPreferences(
                duration_minutes=45,
                difficulty="intermediate",
                equipment=['none'],
                workout_type=workout_type
            )
        else:
            # Extract preferences from user profile
            preferences = WorkoutPreferences(
                duration_minutes=getattr(user_profile, 'workout_duration', 45),
                difficulty=getattr(user_profile, 'experience_level', 'intermediate'),
                equipment=getattr(user_profile, 'available_equipment', ['none']),
                workout_type=workout_type
            )
        
        return self.generate_workout(preferences)
    
    def get_workout_suggestions(self, user_profile: Any = None) -> List[Dict[str, Any]]:
        """Get workout suggestions based on user profile and schedule"""
        suggestions = []
        
        workout_types = ['balanced', 'upper_body', 'lower_body', 'strength', 'hiit']
        
        for workout_type in workout_types:
            # Generate a sample workout for preview
            workout = self.generate_workout_for_user(user_profile, workout_type)
            
            suggestion = {
                'type': workout_type,
                'name': workout.name,
                'description': workout.description,
                'duration': workout.duration_minutes,
                'difficulty': workout.difficulty,
                'equipment': workout.equipment_needed,
                'target_muscles': workout.target_muscle_groups,
                'exercise_count': workout.get_total_exercises(),
                'estimated_calories': workout.estimated_calories
            }
            suggestions.append(suggestion)
        
        return suggestions
    
    def save_workout_plan(self, workout_plan: WorkoutPlan) -> bool:
        """Save workout plan to user's workout history"""
        try:
            # Get existing workout history
            workout_history = st.session_state.get('workout_history', [])
            
            # Add new workout
            workout_dict = asdict(workout_plan)
            workout_history.append(workout_dict)
            
            # Keep only last 50 workouts
            if len(workout_history) > 50:
                workout_history = workout_history[-50:]
            
            # Save to session state
            st.session_state.workout_history = workout_history
            
            return True
            
        except Exception as e:
            st.error(f"Failed to save workout: {str(e)}")
            return False
    
    def get_workout_history(self) -> List[WorkoutPlan]:
        """Get user's workout history"""
        workout_history = st.session_state.get('workout_history', [])
        
        # Convert back to WorkoutPlan objects
        workout_plans = []
        for workout_dict in workout_history:
            # Convert exercise dicts back to Exercise objects
            exercises = [Exercise(**ex) for ex in workout_dict.get('exercises', [])]
            warmup_exercises = [Exercise(**ex) for ex in workout_dict.get('warmup_exercises', [])]
            cooldown_exercises = [Exercise(**ex) for ex in workout_dict.get('cooldown_exercises', [])]
            
            workout_dict['exercises'] = exercises
            workout_dict['warmup_exercises'] = warmup_exercises
            workout_dict['cooldown_exercises'] = cooldown_exercises
            
            workout_plans.append(WorkoutPlan(**workout_dict))
        
        return workout_plans

# Global service instance
workout_generator = WorkoutGenerator()