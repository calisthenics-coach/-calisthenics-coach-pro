"""
Calisthenics Coach Pro - Configuration Settings
Manages API keys, app settings, and environment variables
"""

import streamlit as st
import os
from typing import Dict, Any, Optional
from pathlib import Path

class AppConfig:
    """Application configuration management"""
    
    def __init__(self):
        self.load_config()
    
    def load_config(self):
        """Load configuration from various sources"""
        # Load from Streamlit secrets (production)
        self.api_keys = self._load_api_keys()
        self.app_settings = self._load_app_settings()
        self.feature_flags = self._load_feature_flags()
    
    def _load_api_keys(self) -> Dict[str, str]:
        """Load API keys from st.secrets or environment variables"""
        api_keys = {}
        
        # Exercise APIs
        api_keys['exercisedb_key'] = self._get_secret('EXERCISEDB_API_KEY', '')
        api_keys['ninja_exercises_key'] = self._get_secret('NINJA_EXERCISES_API_KEY', '')
        api_keys['wger_token'] = self._get_secret('WGER_API_TOKEN', '')
        
        # Nutrition APIs
        api_keys['ninja_nutrition_key'] = self._get_secret('NINJA_NUTRITION_API_KEY', '')
        api_keys['usda_key'] = self._get_secret('USDA_API_KEY', '')
        api_keys['indian_nutrition_key'] = self._get_secret('INDIAN_NUTRITION_API_KEY', '')
        
        # Optional APIs
        api_keys['openai_key'] = self._get_secret('OPENAI_API_KEY', '')
        api_keys['google_cloud_key'] = self._get_secret('GOOGLE_CLOUD_API_KEY', '')
        
        return api_keys
    
    def _load_app_settings(self) -> Dict[str, Any]:
        """Load application settings"""
        return {
            'app_name': 'Calisthenics Coach Pro',
            'version': '1.0.0',
            'debug_mode': self._get_secret('DEBUG_MODE', 'false').lower() == 'true',
            'cache_ttl': int(self._get_secret('CACHE_TTL', '3600')),  # 1 hour
            'max_workout_duration': 60,  # minutes
            'default_rest_time': 60,  # seconds
            'form_score_threshold': 70,  # minimum score for good form
            'streak_reset_hours': 36,  # hours before streak resets
            'leaderboard_size': 50,  # top N users
            'offline_sync_interval': 300,  # 5 minutes
        }
    
    def _load_feature_flags(self) -> Dict[str, bool]:
        """Load feature flags for gradual rollout"""
        return {
            'enable_form_checker': self._get_secret('ENABLE_FORM_CHECKER', 'true').lower() == 'true',
            'enable_ocr': self._get_secret('ENABLE_OCR', 'true').lower() == 'true',
            'enable_leaderboard': self._get_secret('ENABLE_LEADERBOARD', 'true').lower() == 'true',
            'enable_notifications': self._get_secret('ENABLE_NOTIFICATIONS', 'true').lower() == 'true',
            'enable_social_sharing': self._get_secret('ENABLE_SOCIAL_SHARING', 'true').lower() == 'true',
            'enable_analytics': self._get_secret('ENABLE_ANALYTICS', 'false').lower() == 'true',
            'enable_beta_features': self._get_secret('ENABLE_BETA_FEATURES', 'false').lower() == 'true',
        }
    
    def _get_secret(self, key: str, default: str = '') -> str:
        """Get secret from st.secrets or environment variables"""
        try:
            # Try Streamlit secrets first (production)
            if hasattr(st, 'secrets') and key in st.secrets:
                return st.secrets[key]
        except:
            pass
        
        # Fallback to environment variables
        return os.getenv(key, default)
    
    def get_api_key(self, service: str) -> Optional[str]:
        """Get API key for a specific service"""
        return self.api_keys.get(f'{service}_key') or self.api_keys.get(f'{service}_token')
    
    def is_feature_enabled(self, feature: str) -> bool:
        """Check if a feature is enabled"""
        return self.feature_flags.get(feature, False)
    
    def get_setting(self, setting: str, default: Any = None) -> Any:
        """Get application setting"""
        return self.app_settings.get(setting, default)

# Global configuration instance
config = AppConfig()

# API Endpoints Configuration
API_ENDPOINTS = {
    'exercisedb': {
        'base_url': 'https://exercisedb.p.rapidapi.com',
        'endpoints': {
            'exercises': '/exercises',
            'bodyparts': '/exercises/bodyPartList',
            'equipment': '/exercises/equipmentList',
            'targets': '/exercises/targetList'
        },
        'headers': {
            'X-RapidAPI-Key': config.get_api_key('exercisedb'),
            'X-RapidAPI-Host': 'exercisedb.p.rapidapi.com'
        }
    },
    'ninja_exercises': {
        'base_url': 'https://api.api-ninjas.com/v1',
        'endpoints': {
            'exercises': '/exercises'
        },
        'headers': {
            'X-Api-Key': config.get_api_key('ninja_exercises')
        }
    },
    'ninja_nutrition': {
        'base_url': 'https://api.api-ninjas.com/v1',
        'endpoints': {
            'nutrition': '/nutrition'
        },
        'headers': {
            'X-Api-Key': config.get_api_key('ninja_nutrition')
        }
    },
    'usda': {
        'base_url': 'https://api.nal.usda.gov/fdc/v1',
        'endpoints': {
            'search': '/foods/search',
            'food': '/food'
        },
        'api_key': config.get_api_key('usda')
    },
    'wger': {
        'base_url': 'https://wger.de/api/v2',
        'endpoints': {
            'exercises': '/exercise',
            'equipment': '/equipment',
            'muscles': '/muscle'
        },
        'headers': {
            'Authorization': f'Token {config.get_api_key("wger")}'
        }
    }
}

# VIT Hostel Specific Configuration
VIT_CONFIG = {
    'mess_timings': {
        'breakfast': {'start': '07:30', 'end': '09:30'},
        'lunch': {'start': '12:00', 'end': '14:00'},
        'dinner': {'start': '19:00', 'end': '21:00'}
    },
    'gym_timings': {
        'morning': {'start': '06:00', 'end': '09:00'},
        'evening': {'start': '16:00', 'end': '21:00'}
    },
    'hostel_constraints': {
        'no_cooking': True,
        'limited_equipment': True,
        'shared_spaces': True,
        'noise_restrictions': {'start': '22:00', 'end': '06:00'}
    },
    'common_foods': [
        'rice', 'dal', 'roti', 'sabzi', 'sambar', 'rasam', 'curd',
        'chicken curry', 'egg curry', 'fish fry', 'biryani',
        'idli', 'dosa', 'upma', 'poha', 'paratha'
    ]
}

# Calisthenics Exercise Categories
EXERCISE_CATEGORIES = {
    'push': ['push_ups', 'dips', 'handstand_push_ups', 'pike_push_ups'],
    'pull': ['pull_ups', 'chin_ups', 'rows', 'muscle_ups'],
    'legs': ['squats', 'lunges', 'pistol_squats', 'calf_raises'],
    'core': ['planks', 'hollow_holds', 'l_sits', 'hanging_leg_raises'],
    'cardio': ['burpees', 'mountain_climbers', 'jumping_jacks', 'high_knees']
}

# Progression Paths
PROGRESSION_PATHS = {
    'push_ups': ['knee_push_ups', 'incline_push_ups', 'regular_push_ups', 'diamond_push_ups', 'one_arm_push_ups'],
    'pull_ups': ['dead_hangs', 'negative_pull_ups', 'assisted_pull_ups', 'regular_pull_ups', 'weighted_pull_ups'],
    'squats': ['chair_squats', 'regular_squats', 'jump_squats', 'pistol_squats', 'weighted_pistol_squats'],
    'planks': ['knee_planks', 'regular_planks', 'single_arm_planks', 'planche_leans', 'full_planche']
}

# Macro Targets (per kg body weight)
MACRO_TARGETS = {
    'muscle_gain': {'protein': 2.2, 'carbs': 4.0, 'fat': 1.0},
    'recomposition': {'protein': 2.5, 'carbs': 3.0, 'fat': 0.8},
    'strength': {'protein': 2.0, 'carbs': 3.5, 'fat': 1.2}
}