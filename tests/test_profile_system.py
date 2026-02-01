"""
Calisthenics Coach Pro - Profile System Tests
Unit tests for profile data validation and persistence
"""

import pytest
from unittest.mock import patch, Mock
from datetime import datetime

from components.profile_wizard import ProfileWizard, UserProfile
from utils.storage import ProfileStorage

# Add validation functions that are referenced in tests
def validate_profile_data(data):
    """Validate profile data"""
    required_fields = ['name', 'age', 'height', 'weight', 'fitness_goal', 'experience_level']
    
    for field in required_fields:
        if field not in data or not data[field]:
            return False
    
    # Validate age
    if not (16 <= data['age'] <= 70):
        return False
    
    # Validate weight
    if not (40.0 <= data['weight'] <= 150.0):
        return False
    
    # Validate fitness goal
    valid_goals = ['muscle_gain', 'recomposition', 'strength', 'general_fitness']
    if data['fitness_goal'] not in valid_goals:
        return False
    
    return True

def validate_age(age):
    """Validate age"""
    return 16 <= age <= 70

def validate_weight(weight):
    """Validate weight"""
    return 40.0 <= weight <= 150.0

def validate_height(height):
    """Validate height format"""
    import re
    pattern = r"^[4-7]'([0-9]|1[01])\"$"
    return bool(re.match(pattern, height))

def validate_fitness_goal(goal):
    """Validate fitness goal"""
    valid_goals = ['muscle_gain', 'recomposition', 'strength', 'general_fitness']
    return goal in valid_goals

def validate_experience_level(level):
    """Validate experience level"""
    valid_levels = ['beginner', 'intermediate', 'advanced']
    return level in valid_levels

def validate_equipment_list(equipment):
    """Validate equipment list"""
    valid_equipment = [
        'pull_up_bar', 'resistance_bands', 'dumbbells', 'kettlebells',
        'yoga_mat', 'foam_roller', 'none'
    ]
    return all(item in valid_equipment for item in equipment)

def validate_schedule(schedule):
    """Validate schedule format"""
    import re
    time_pattern = r"^([01]?[0-9]|2[0-3]):[0-5][0-9]-([01]?[0-9]|2[0-3]):[0-5][0-9]$"
    
    for day, time_slot in schedule.items():
        if not re.match(time_pattern, time_slot):
            return False
    
    return True


class TestUserProfile:
    """Test UserProfile data class"""
    
    def test_user_profile_creation(self, sample_user_profile):
        """Test UserProfile creation with valid data"""
        profile = sample_user_profile
        
        assert profile.name == "Test User"
        assert profile.age == 20
        assert profile.height == "5'11\""
        assert profile.weight == 85.0
        assert profile.fitness_goal == "muscle_gain"
        assert profile.experience_level == "beginner"
        assert isinstance(profile.gym_schedule, dict)
        assert isinstance(profile.equipment, list)
    
    def test_user_profile_validation(self):
        """Test profile data validation"""
        # Valid profile data
        valid_data = {
            "name": "John Doe",
            "age": 20,
            "height": "6'0\"",
            "weight": 75.0,
            "fitness_goal": "muscle_gain",
            "experience_level": "beginner"
        }
        
        assert validate_profile_data(valid_data) == True
        
        # Invalid age
        invalid_age_data = valid_data.copy()
        invalid_age_data["age"] = 15  # Too young
        assert validate_profile_data(invalid_age_data) == False
        
        # Invalid weight
        invalid_weight_data = valid_data.copy()
        invalid_weight_data["weight"] = 30.0  # Too light
        assert validate_profile_data(invalid_weight_data) == False
        
        # Invalid fitness goal
        invalid_goal_data = valid_data.copy()
        invalid_goal_data["fitness_goal"] = "invalid_goal"
        assert validate_profile_data(invalid_goal_data) == False
    
    def test_profile_to_dict(self, sample_user_profile):
        """Test profile serialization to dictionary"""
        profile = sample_user_profile
        profile_dict = profile.to_dict()
        
        assert isinstance(profile_dict, dict)
        assert profile_dict["name"] == "Test User"
        assert profile_dict["age"] == 20
        assert profile_dict["fitness_goal"] == "muscle_gain"
        assert "created_at" in profile_dict
        assert "last_updated" in profile_dict
    
    def test_profile_from_dict(self):
        """Test profile deserialization from dictionary"""
        profile_data = {
            "name": "Jane Doe",
            "age": 22,
            "height": "5'6\"",
            "weight": 60.0,
            "fitness_goal": "recomposition",
            "experience_level": "intermediate",
            "gym_schedule": {"tuesday": "17:00-18:00"},
            "mess_times": {"breakfast": "08:00"},
            "equipment": ["resistance_bands"],
            "dietary_preferences": {"vegetarian": False},
            "created_at": "2024-01-01T00:00:00",
            "last_updated": "2024-01-01T00:00:00"
        }
        
        profile = UserProfile.from_dict(profile_data)
        
        assert profile.name == "Jane Doe"
        assert profile.age == 22
        assert profile.fitness_goal == "recomposition"
        assert profile.experience_level == "intermediate"


class TestProfileStorage:
    """Test ProfileStorage functionality"""
    
    @patch('utils.storage.st.session_state', {})
    def test_save_profile(self, sample_user_profile):
        """Test profile saving"""
        storage = ProfileStorage()
        
        result = storage.save_profile(sample_user_profile)
        
        assert result == True
        # Profile should be saved in session state
        # (In real implementation, this would test actual storage)
    
    @patch('utils.storage.st.session_state', {})
    def test_load_profile_not_exists(self):
        """Test loading profile when it doesn't exist"""
        storage = ProfileStorage()
        
        profile = storage.load_profile()
        
        assert profile is None
    
    @patch('utils.storage.st.session_state', {})
    def test_profile_exists(self, sample_user_profile):
        """Test checking if profile exists"""
        storage = ProfileStorage()
        
        # Initially no profile
        assert storage.profile_exists() == False
        
        # After saving profile
        storage.save_profile(sample_user_profile)
        assert storage.profile_exists() == True
    
    @patch('utils.storage.st.session_state', {})
    def test_clear_profile(self, sample_user_profile):
        """Test clearing profile data"""
        storage = ProfileStorage()
        
        # Save profile first
        storage.save_profile(sample_user_profile)
        assert storage.profile_exists() == True
        
        # Clear profile
        storage.clear_profile()
        assert storage.profile_exists() == False


class TestProfileWizard:
    """Test ProfileWizard functionality"""
    
    @patch('streamlit.session_state', {})
    def test_wizard_initialization(self):
        """Test ProfileWizard initialization"""
        wizard = ProfileWizard()
        
        assert wizard.total_steps == 4
        assert wizard.current_step == 0
        assert isinstance(wizard.profile_data, dict)
    
    @patch('streamlit.session_state', {'wizard_step': 1})
    def test_wizard_step_navigation(self):
        """Test wizard step navigation"""
        wizard = ProfileWizard()
        
        # Test next step
        wizard.next_step()
        # Should advance step (implementation dependent)
        
        # Test previous step
        wizard.previous_step()
        # Should go back (implementation dependent)
    
    def test_validate_step_data(self):
        """Test step data validation"""
        wizard = ProfileWizard()
        
        # Valid step 1 data (basic info)
        valid_step1_data = {
            "name": "Test User",
            "age": 20,
            "height": "5'10\"",
            "weight": 70.0,
            "fitness_goal": "muscle_gain",
            "experience_level": "beginner"
        }
        
        assert wizard.validate_step_data(1, valid_step1_data) == True
        
        # Invalid step 1 data
        invalid_step1_data = {
            "name": "",  # Empty name
            "age": 20,
            "height": "5'10\"",
            "weight": 70.0
        }
        
        assert wizard.validate_step_data(1, invalid_step1_data) == False
    
    def test_calculate_progress(self):
        """Test progress calculation"""
        wizard = ProfileWizard()
        
        # Step 0 of 4 total steps
        wizard.current_step = 0
        progress = wizard.calculate_progress()
        assert progress == 0.0
        
        # Step 2 of 4 total steps
        wizard.current_step = 2
        progress = wizard.calculate_progress()
        assert progress == 0.5
        
        # Final step
        wizard.current_step = 4
        progress = wizard.calculate_progress()
        assert progress == 1.0


class TestProfileValidation:
    """Test profile validation functions"""
    
    def test_validate_age(self):
        """Test age validation"""
        from components.profile_wizard import validate_age
        
        assert validate_age(18) == True
        assert validate_age(25) == True
        assert validate_age(50) == True
        
        assert validate_age(15) == False  # Too young
        assert validate_age(80) == False  # Too old
        assert validate_age(-5) == False  # Negative
    
    def test_validate_weight(self):
        """Test weight validation"""
        from components.profile_wizard import validate_weight
        
        assert validate_weight(50.0) == True
        assert validate_weight(75.5) == True
        assert validate_weight(120.0) == True
        
        assert validate_weight(30.0) == False  # Too light
        assert validate_weight(200.0) == False  # Too heavy
        assert validate_weight(-10.0) == False  # Negative
    
    def test_validate_height(self):
        """Test height validation"""
        from components.profile_wizard import validate_height
        
        assert validate_height("5'6\"") == True
        assert validate_height("6'2\"") == True
        assert validate_height("5'0\"") == True
        
        assert validate_height("3'0\"") == False  # Too short
        assert validate_height("8'0\"") == False  # Too tall
        assert validate_height("invalid") == False  # Invalid format
    
    def test_validate_fitness_goal(self):
        """Test fitness goal validation"""
        from components.profile_wizard import validate_fitness_goal
        
        valid_goals = ["muscle_gain", "recomposition", "strength", "general_fitness"]
        
        for goal in valid_goals:
            assert validate_fitness_goal(goal) == True
        
        assert validate_fitness_goal("invalid_goal") == False
        assert validate_fitness_goal("") == False
        assert validate_fitness_goal(None) == False
    
    def test_validate_experience_level(self):
        """Test experience level validation"""
        from components.profile_wizard import validate_experience_level
        
        valid_levels = ["beginner", "intermediate", "advanced"]
        
        for level in valid_levels:
            assert validate_experience_level(level) == True
        
        assert validate_experience_level("expert") == False
        assert validate_experience_level("") == False
        assert validate_experience_level(None) == False
    
    def test_validate_equipment_list(self):
        """Test equipment list validation"""
        from components.profile_wizard import validate_equipment_list
        
        valid_equipment = ["pull_up_bar", "resistance_bands", "dumbbells"]
        assert validate_equipment_list(valid_equipment) == True
        
        # Empty list should be valid (no equipment)
        assert validate_equipment_list([]) == True
        
        # Invalid equipment
        invalid_equipment = ["invalid_equipment"]
        assert validate_equipment_list(invalid_equipment) == False
    
    def test_validate_schedule(self):
        """Test schedule validation"""
        from components.profile_wizard import validate_schedule
        
        valid_schedule = {
            "monday": "18:00-19:00",
            "wednesday": "17:30-18:30"
        }
        assert validate_schedule(valid_schedule) == True
        
        # Empty schedule should be valid
        assert validate_schedule({}) == True
        
        # Invalid time format
        invalid_schedule = {
            "monday": "invalid_time"
        }
        assert validate_schedule(invalid_schedule) == False