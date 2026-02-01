"""
Calisthenics Coach Pro - Exercise API Service
Integrates multiple exercise APIs for comprehensive workout data
"""

import streamlit as st
import requests
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import re
import random

from config.settings import config, API_ENDPOINTS
from utils.storage import cache_manager

@dataclass
class Exercise:
    """Exercise data model"""
    exercise_id: str
    name: str
    category: str  # push, pull, legs, core, cardio
    equipment: List[str]
    difficulty: str  # beginner, intermediate, advanced
    instructions: List[str]
    gif_url: Optional[str] = None
    image_url: Optional[str] = None
    target_muscles: List[str] = None
    secondary_muscles: List[str] = None
    sets: int = 3
    reps: str = "8-12"  # can be "max", "30 seconds", etc.
    rest_seconds: int = 60
    progression_from: Optional[str] = None
    progression_to: Optional[str] = None
    api_source: str = "local"
    
    def __post_init__(self):
        if self.target_muscles is None:
            self.target_muscles = []
        if self.secondary_muscles is None:
            self.secondary_muscles = []

@dataclass
class WorkoutPlan:
    """Complete workout plan data model"""
    workout_id: str
    name: str
    description: str
    duration_minutes: int
    difficulty: str
    equipment_needed: List[str]
    exercises: List[Exercise]
    warmup_exercises: List[Exercise]
    cooldown_exercises: List[Exercise]
    target_muscle_groups: List[str]
    estimated_calories: int
    created_at: str
    
    def get_total_exercises(self) -> int:
        return len(self.warmup_exercises) + len(self.exercises) + len(self.cooldown_exercises)

class ExerciseAPIService:
    """Service for fetching and managing exercise data from multiple APIs"""
    
    def __init__(self):
        self.cache_duration_hours = 24
        self.fallback_exercises = self._load_fallback_exercises()
        
        # API configurations
        self.apis = {
            'exercisedb': {
                'base_url': 'https://exercisedb.p.rapidapi.com',
                'headers': {
                    'X-RapidAPI-Key': config.get_api_key('exercisedb'),
                    'X-RapidAPI-Host': 'exercisedb.p.rapidapi.com'
                },
                'endpoints': {
                    'exercises': '/exercises',
                    'bodypart': '/exercises/bodyPart/{bodyPart}',
                    'equipment': '/exercises/equipment/{equipment}',
                    'target': '/exercises/target/{target}'
                }
            },
            'ninja_exercises': {
                'base_url': 'https://api.api-ninjas.com/v1',
                'headers': {
                    'X-Api-Key': config.get_api_key('ninja_exercises')
                },
                'endpoints': {
                    'exercises': '/exercises'
                }
            },
            'wger': {
                'base_url': 'https://wger.de/api/v2',
                'headers': {},
                'endpoints': {
                    'exercises': '/exercise/',
                    'muscles': '/muscle/',
                    'equipment': '/equipment/'
                }
            }
        }
    
    def _load_fallback_exercises(self) -> Dict[str, List[Exercise]]:
        """Load comprehensive fallback exercise database"""
        fallback_db = {
            'push': [
                Exercise(
                    exercise_id='push_001',
                    name='Standard Push-ups',
                    category='push',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Start in plank position with hands shoulder-width apart',
                        'Lower your body until chest nearly touches the floor',
                        'Push back up to starting position',
                        'Keep your body in a straight line throughout'
                    ],
                    target_muscles=['chest', 'triceps', 'shoulders'],
                    sets=3,
                    reps='8-15',
                    rest_seconds=60,
                    progression_to='push_002'
                ),
                Exercise(
                    exercise_id='push_002',
                    name='Diamond Push-ups',
                    category='push',
                    equipment=['none'],
                    difficulty='intermediate',
                    instructions=[
                        'Form diamond shape with hands under your chest',
                        'Lower body while keeping elbows close to sides',
                        'Push back up focusing on tricep engagement',
                        'Maintain straight body line'
                    ],
                    target_muscles=['triceps', 'chest', 'shoulders'],
                    sets=3,
                    reps='5-12',
                    rest_seconds=75,
                    progression_from='push_001',
                    progression_to='push_003'
                ),
                Exercise(
                    exercise_id='push_003',
                    name='Pike Push-ups',
                    category='push',
                    equipment=['none'],
                    difficulty='intermediate',
                    instructions=[
                        'Start in downward dog position',
                        'Lower head toward ground between hands',
                        'Push back up to starting position',
                        'Focus on shoulder and upper chest engagement'
                    ],
                    target_muscles=['shoulders', 'upper_chest', 'triceps'],
                    sets=3,
                    reps='6-10',
                    rest_seconds=75,
                    progression_from='push_002'
                ),
                Exercise(
                    exercise_id='push_004',
                    name='Tricep Dips',
                    category='push',
                    equipment=['chair', 'parallel_bars'],
                    difficulty='beginner',
                    instructions=[
                        'Sit on edge of chair/parallel bars',
                        'Lower body by bending elbows',
                        'Push back up to starting position',
                        'Keep legs extended for more difficulty'
                    ],
                    target_muscles=['triceps', 'shoulders', 'chest'],
                    sets=3,
                    reps='8-15',
                    rest_seconds=60
                )
            ],
            'pull': [
                Exercise(
                    exercise_id='pull_001',
                    name='Pull-ups',
                    category='pull',
                    equipment=['pull_up_bar'],
                    difficulty='intermediate',
                    instructions=[
                        'Hang from bar with overhand grip',
                        'Pull body up until chin clears bar',
                        'Lower with control to full extension',
                        'Engage lats and avoid swinging'
                    ],
                    target_muscles=['lats', 'biceps', 'rhomboids'],
                    sets=3,
                    reps='3-8',
                    rest_seconds=90,
                    progression_to='pull_002'
                ),
                Exercise(
                    exercise_id='pull_002',
                    name='Chin-ups',
                    category='pull',
                    equipment=['pull_up_bar'],
                    difficulty='intermediate',
                    instructions=[
                        'Hang from bar with underhand grip',
                        'Pull up focusing on bicep engagement',
                        'Lower with control',
                        'Squeeze shoulder blades together'
                    ],
                    target_muscles=['biceps', 'lats', 'rhomboids'],
                    sets=3,
                    reps='3-8',
                    rest_seconds=90,
                    progression_from='pull_001'
                ),
                Exercise(
                    exercise_id='pull_003',
                    name='Inverted Rows',
                    category='pull',
                    equipment=['suspension_trainer', 'bar'],
                    difficulty='beginner',
                    instructions=[
                        'Lie under bar/suspension trainer',
                        'Pull chest to bar/handles',
                        'Lower with control',
                        'Keep body straight throughout'
                    ],
                    target_muscles=['lats', 'rhomboids', 'biceps'],
                    sets=3,
                    reps='8-15',
                    rest_seconds=60,
                    progression_to='pull_001'
                ),
                Exercise(
                    exercise_id='pull_004',
                    name='Face Pulls',
                    category='pull',
                    equipment=['resistance_bands'],
                    difficulty='beginner',
                    instructions=[
                        'Attach band at face height',
                        'Pull handles to face level',
                        'Squeeze shoulder blades together',
                        'Focus on rear delt engagement'
                    ],
                    target_muscles=['rear_delts', 'rhomboids', 'traps'],
                    sets=3,
                    reps='12-20',
                    rest_seconds=45
                )
            ],
            'legs': [
                Exercise(
                    exercise_id='legs_001',
                    name='Bodyweight Squats',
                    category='legs',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Stand with feet shoulder-width apart',
                        'Lower by pushing hips back and bending knees',
                        'Go down until thighs parallel to floor',
                        'Drive through heels to return to start'
                    ],
                    target_muscles=['quads', 'glutes', 'hamstrings'],
                    sets=3,
                    reps='15-25',
                    rest_seconds=60,
                    progression_to='legs_002'
                ),
                Exercise(
                    exercise_id='legs_002',
                    name='Jump Squats',
                    category='legs',
                    equipment=['none'],
                    difficulty='intermediate',
                    instructions=[
                        'Perform regular squat',
                        'Explode up into a jump',
                        'Land softly and immediately squat again',
                        'Focus on power and control'
                    ],
                    target_muscles=['quads', 'glutes', 'calves'],
                    sets=3,
                    reps='8-15',
                    rest_seconds=75,
                    progression_from='legs_001'
                ),
                Exercise(
                    exercise_id='legs_003',
                    name='Lunges',
                    category='legs',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Step forward into lunge position',
                        'Lower until both knees at 90 degrees',
                        'Push back to starting position',
                        'Alternate legs or complete one side first'
                    ],
                    target_muscles=['quads', 'glutes', 'hamstrings'],
                    sets=3,
                    reps='10-15 each leg',
                    rest_seconds=60
                ),
                Exercise(
                    exercise_id='legs_004',
                    name='Single-Leg Calf Raises',
                    category='legs',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Stand on one foot',
                        'Rise up onto toes',
                        'Lower with control',
                        'Complete all reps before switching'
                    ],
                    target_muscles=['calves'],
                    sets=3,
                    reps='12-20 each leg',
                    rest_seconds=45
                )
            ],
            'core': [
                Exercise(
                    exercise_id='core_001',
                    name='Plank',
                    category='core',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Hold push-up position on forearms',
                        'Keep body in straight line',
                        'Engage core and glutes',
                        'Breathe normally throughout'
                    ],
                    target_muscles=['abs', 'core'],
                    sets=3,
                    reps='30-60 seconds',
                    rest_seconds=60,
                    progression_to='core_002'
                ),
                Exercise(
                    exercise_id='core_002',
                    name='Mountain Climbers',
                    category='core',
                    equipment=['none'],
                    difficulty='intermediate',
                    instructions=[
                        'Start in plank position',
                        'Alternate bringing knees to chest',
                        'Maintain plank position throughout',
                        'Keep core engaged and hips level'
                    ],
                    target_muscles=['abs', 'core', 'shoulders'],
                    sets=3,
                    reps='20-30 each leg',
                    rest_seconds=60,
                    progression_from='core_001'
                ),
                Exercise(
                    exercise_id='core_003',
                    name='Russian Twists',
                    category='core',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Sit with knees bent, lean back slightly',
                        'Rotate torso side to side',
                        'Keep feet off ground for more difficulty',
                        'Focus on oblique engagement'
                    ],
                    target_muscles=['obliques', 'abs'],
                    sets=3,
                    reps='20-30 each side',
                    rest_seconds=45
                ),
                Exercise(
                    exercise_id='core_004',
                    name='Dead Bug',
                    category='core',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Lie on back with arms up and knees bent',
                        'Lower opposite arm and leg slowly',
                        'Return to start and switch sides',
                        'Keep lower back pressed to floor'
                    ],
                    target_muscles=['abs', 'core'],
                    sets=3,
                    reps='8-12 each side',
                    rest_seconds=45
                )
            ],
            'cardio': [
                Exercise(
                    exercise_id='cardio_001',
                    name='Burpees',
                    category='cardio',
                    equipment=['none'],
                    difficulty='intermediate',
                    instructions=[
                        'Start standing, drop to squat',
                        'Jump back to plank position',
                        'Do push-up, jump feet back to squat',
                        'Jump up with arms overhead'
                    ],
                    target_muscles=['full_body'],
                    sets=3,
                    reps='5-15',
                    rest_seconds=90
                ),
                Exercise(
                    exercise_id='cardio_002',
                    name='High Knees',
                    category='cardio',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Run in place lifting knees high',
                        'Aim to bring knees to waist level',
                        'Pump arms naturally',
                        'Maintain quick tempo'
                    ],
                    target_muscles=['legs', 'core'],
                    sets=3,
                    reps='30 seconds',
                    rest_seconds=60
                ),
                Exercise(
                    exercise_id='cardio_003',
                    name='Jumping Jacks',
                    category='cardio',
                    equipment=['none'],
                    difficulty='beginner',
                    instructions=[
                        'Start with feet together, arms at sides',
                        'Jump feet apart while raising arms overhead',
                        'Jump back to starting position',
                        'Maintain steady rhythm'
                    ],
                    target_muscles=['full_body'],
                    sets=3,
                    reps='20-30',
                    rest_seconds=45
                )
            ]
        }
        
        # Add warmup exercises
        fallback_db['warmup'] = [
            Exercise(
                exercise_id='warmup_001',
                name='Arm Circles',
                category='warmup',
                equipment=['none'],
                difficulty='beginner',
                instructions=['Extend arms and make small circles', 'Gradually increase circle size', 'Reverse direction'],
                target_muscles=['shoulders'],
                sets=1,
                reps='10 each direction',
                rest_seconds=0
            ),
            Exercise(
                exercise_id='warmup_002',
                name='Leg Swings',
                category='warmup',
                equipment=['none'],
                difficulty='beginner',
                instructions=['Hold wall for support', 'Swing leg forward and back', 'Switch to side swings'],
                target_muscles=['hips', 'legs'],
                sets=1,
                reps='10 each leg',
                rest_seconds=0
            ),
            Exercise(
                exercise_id='warmup_003',
                name='Bodyweight Squats (Light)',
                category='warmup',
                equipment=['none'],
                difficulty='beginner',
                instructions=['Perform slow, controlled squats', 'Focus on mobility and activation', 'Full range of motion'],
                target_muscles=['legs', 'glutes'],
                sets=1,
                reps='10-15',
                rest_seconds=0
            )
        ]
        
        # Add cooldown exercises
        fallback_db['cooldown'] = [
            Exercise(
                exercise_id='cooldown_001',
                name='Chest Stretch',
                category='cooldown',
                equipment=['none'],
                difficulty='beginner',
                instructions=['Place hand on wall', 'Step forward to stretch chest', 'Hold and breathe deeply'],
                target_muscles=['chest'],
                sets=1,
                reps='30 seconds each arm',
                rest_seconds=0
            ),
            Exercise(
                exercise_id='cooldown_002',
                name='Quad Stretch',
                category='cooldown',
                equipment=['none'],
                difficulty='beginner',
                instructions=['Pull heel to glutes', 'Keep knees together', 'Hold and breathe'],
                target_muscles=['quads'],
                sets=1,
                reps='30 seconds each leg',
                rest_seconds=0
            ),
            Exercise(
                exercise_id='cooldown_003',
                name='Child\'s Pose',
                category='cooldown',
                equipment=['none'],
                difficulty='beginner',
                instructions=['Kneel and sit back on heels', 'Extend arms forward', 'Relax and breathe deeply'],
                target_muscles=['back', 'shoulders'],
                sets=1,
                reps='60 seconds',
                rest_seconds=0
            )
        ]
        
        return fallback_db
    
    def fetch_exercises_from_exercisedb(self, limit: int = 50) -> List[Exercise]:
        """Fetch exercises from ExerciseDB API"""
        try:
            api_config = self.apis['exercisedb']
            url = f"{api_config['base_url']}{api_config['endpoints']['exercises']}"
            
            params = {'limit': limit}
            response = requests.get(url, headers=api_config['headers'], params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                exercises = []
                
                for item in data:
                    exercise = Exercise(
                        exercise_id=f"exercisedb_{item.get('id', '')}",
                        name=item.get('name', '').title(),
                        category=self._map_body_part_to_category(item.get('bodyPart', '')),
                        equipment=[item.get('equipment', 'none')],
                        difficulty='intermediate',  # Default since API doesn't provide
                        instructions=item.get('instructions', []),
                        gif_url=item.get('gifUrl'),
                        target_muscles=[item.get('target', '')],
                        secondary_muscles=item.get('secondaryMuscles', []),
                        api_source='exercisedb'
                    )
                    exercises.append(exercise)
                
                return exercises
            
        except Exception as e:
            st.warning(f"ExerciseDB API error: {str(e)}")
        
        return []
    
    def fetch_exercises_from_ninja(self, muscle: str = None) -> List[Exercise]:
        """Fetch exercises from Ninja Exercises API"""
        try:
            api_config = self.apis['ninja_exercises']
            url = f"{api_config['base_url']}{api_config['endpoints']['exercises']}"
            
            params = {}
            if muscle:
                params['muscle'] = muscle
            
            response = requests.get(url, headers=api_config['headers'], params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                exercises = []
                
                for item in data:
                    exercise = Exercise(
                        exercise_id=f"ninja_{item.get('name', '').replace(' ', '_').lower()}",
                        name=item.get('name', '').title(),
                        category=self._map_muscle_to_category(item.get('muscle', '')),
                        equipment=[item.get('equipment', 'none')],
                        difficulty=item.get('difficulty', 'intermediate').lower(),
                        instructions=item.get('instructions', '').split('. ') if item.get('instructions') else [],
                        target_muscles=[item.get('muscle', '')],
                        api_source='ninja'
                    )
                    exercises.append(exercise)
                
                return exercises
            
        except Exception as e:
            st.warning(f"Ninja API error: {str(e)}")
        
        return []
    
    def fetch_exercises_from_wger(self, limit: int = 50) -> List[Exercise]:
        """Fetch exercises from Wger API"""
        try:
            api_config = self.apis['wger']
            url = f"{api_config['base_url']}{api_config['endpoints']['exercises']}"
            
            params = {'limit': limit, 'language': 2}  # English
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                exercises = []
                
                for item in data.get('results', []):
                    if item.get('description'):  # Only include exercises with descriptions
                        exercise = Exercise(
                            exercise_id=f"wger_{item.get('id', '')}",
                            name=item.get('name', '').title(),
                            category='general',  # Wger doesn't provide clear categories
                            equipment=['none'],  # Would need separate API call
                            difficulty='intermediate',
                            instructions=[item.get('description', '')],
                            api_source='wger'
                        )
                        exercises.append(exercise)
                
                return exercises
            
        except Exception as e:
            st.warning(f"Wger API error: {str(e)}")
        
        return []
    
    def _map_body_part_to_category(self, body_part: str) -> str:
        """Map ExerciseDB body parts to our categories"""
        mapping = {
            'chest': 'push',
            'shoulders': 'push',
            'upper arms': 'push',
            'back': 'pull',
            'lower arms': 'pull',
            'upper legs': 'legs',
            'lower legs': 'legs',
            'waist': 'core',
            'cardio': 'cardio'
        }
        return mapping.get(body_part.lower(), 'general')
    
    def _map_muscle_to_category(self, muscle: str) -> str:
        """Map muscle names to our categories"""
        muscle_lower = muscle.lower()
        if any(m in muscle_lower for m in ['chest', 'triceps', 'shoulders']):
            return 'push'
        elif any(m in muscle_lower for m in ['back', 'biceps', 'lats']):
            return 'pull'
        elif any(m in muscle_lower for m in ['quadriceps', 'hamstrings', 'glutes', 'calves']):
            return 'legs'
        elif any(m in muscle_lower for m in ['abdominals', 'core', 'obliques']):
            return 'core'
        else:
            return 'general'
    
    def get_comprehensive_exercise_database(self) -> Dict[str, List[Exercise]]:
        """Get exercises from all sources with caching"""
        cache_key = "comprehensive_exercise_db"
        cached_data = cache_manager.get_cache(cache_key)
        
        if cached_data:
            # Convert cached data back to Exercise objects
            exercise_db = {}
            for category, exercises in cached_data.items():
                exercise_db[category] = [Exercise(**ex) for ex in exercises]
            return exercise_db
        
        # Fetch from APIs
        all_exercises = []
        
        # Try ExerciseDB first
        exercisedb_exercises = self.fetch_exercises_from_exercisedb(100)
        all_exercises.extend(exercisedb_exercises)
        
        # Try Ninja API for specific muscles
        for muscle in ['chest', 'biceps', 'quadriceps', 'abdominals']:
            ninja_exercises = self.fetch_exercises_from_ninja(muscle)
            all_exercises.extend(ninja_exercises)
        
        # Try Wger API
        wger_exercises = self.fetch_exercises_from_wger(50)
        all_exercises.extend(wger_exercises)
        
        # Combine with fallback exercises
        exercise_db = self.fallback_exercises.copy()
        
        # Categorize API exercises
        for exercise in all_exercises:
            category = exercise.category
            if category not in exercise_db:
                exercise_db[category] = []
            exercise_db[category].append(exercise)
        
        # Cache the result
        cache_data = {}
        for category, exercises in exercise_db.items():
            cache_data[category] = [asdict(ex) for ex in exercises]
        
        cache_manager.set_cache(cache_key, cache_data, ttl_minutes=1440)  # 24 hours
        
        return exercise_db
    
    def filter_exercises(self, 
                        exercises: Dict[str, List[Exercise]], 
                        equipment: List[str], 
                        difficulty: str, 
                        categories: List[str] = None) -> Dict[str, List[Exercise]]:
        """Filter exercises based on user criteria"""
        filtered = {}
        
        for category, exercise_list in exercises.items():
            if categories and category not in categories:
                continue
                
            filtered_exercises = []
            for exercise in exercise_list:
                # Check equipment compatibility
                exercise_equipment = [eq.lower() for eq in exercise.equipment]
                user_equipment = [eq.lower() for eq in equipment] + ['none']
                
                if any(eq in user_equipment for eq in exercise_equipment):
                    # Check difficulty
                    if self._is_difficulty_appropriate(exercise.difficulty, difficulty):
                        filtered_exercises.append(exercise)
            
            if filtered_exercises:
                filtered[category] = filtered_exercises
        
        return filtered
    
    def _is_difficulty_appropriate(self, exercise_difficulty: str, user_level: str) -> bool:
        """Check if exercise difficulty is appropriate for user level"""
        difficulty_levels = {'beginner': 1, 'intermediate': 2, 'advanced': 3}
        
        exercise_level = difficulty_levels.get(exercise_difficulty.lower(), 2)
        user_level_num = difficulty_levels.get(user_level.lower(), 2)
        
        # Allow exercises at user level or one level above/below
        return abs(exercise_level - user_level_num) <= 1

# Global service instance
exercise_api_service = ExerciseAPIService()