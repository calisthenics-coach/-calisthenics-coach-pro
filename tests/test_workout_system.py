"""
Calisthenics Coach Pro - Workout System Tests
Unit tests for workout generation logic and exercise filtering
"""

import pytest
from unittest.mock import patch, Mock
import requests

from services.workout_generator import WorkoutGeneratorService
from services.exercise_api_service import ExerciseAPIService
from components.workout_generator import WorkoutGeneratorComponent

# Add validation functions that are referenced in tests
def validate_exercise_data(exercise):
    """Validate exercise data structure"""
    required_fields = ['id', 'name', 'category', 'equipment', 'difficulty', 'instructions', 'sets', 'reps', 'target_muscles']
    
    for field in required_fields:
        if field not in exercise:
            return False
    
    # Validate sets and reps
    if exercise['sets'] <= 0:
        return False
    
    if isinstance(exercise['reps'], int) and exercise['reps'] <= 0:
        return False
    
    return True

def validate_workout_structure(workout):
    """Validate workout structure"""
    required_fields = ['exercises', 'total_duration', 'difficulty']
    
    for field in required_fields:
        if field not in workout:
            return False
    
    # Validate exercises list
    if not workout['exercises'] or len(workout['exercises']) == 0:
        return False
    
    return True


class TestExerciseAPIService:
    """Test ExerciseAPIService functionality"""
    
    def test_api_service_initialization(self):
        """Test ExerciseAPIService initialization"""
        service = ExerciseAPIService()
        
        assert service is not None
        assert hasattr(service, 'api_endpoints')
        assert hasattr(service, 'fallback_exercises')
    
    @patch('requests.get')
    def test_fetch_exercises_success(self, mock_get, sample_exercise_data):
        """Test successful exercise API fetch"""
        service = ExerciseAPIService()
        
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = sample_exercise_data
        mock_response.status_code = 200
        mock_response.ok = True
        mock_get.return_value = mock_response
        
        result = service.fetch_exercises_from_api("exercisedb")
        
        assert result["success"] == True
        assert len(result["exercises"]) == 2
        assert result["exercises"][0]["name"] == "Push-ups"
    
    @patch('requests.get')
    def test_fetch_exercises_failure(self, mock_get):
        """Test exercise API fetch failure with fallback"""
        service = ExerciseAPIService()
        
        # Mock API failure
        mock_get.side_effect = requests.exceptions.RequestException("API Error")
        
        result = service.fetch_exercises_from_api("exercisedb")
        
        assert result["success"] == False
        assert "error" in result
    
    def test_filter_exercises_by_equipment(self, sample_exercise_data):
        """Test exercise filtering by equipment"""
        service = ExerciseAPIService()
        
        # Filter for bodyweight exercises
        filtered = service.filter_exercises_by_equipment(sample_exercise_data, ["none"])
        
        assert len(filtered) == 2  # Both exercises use no equipment
        assert all(ex["equipment"] == "none" for ex in filtered)
        
        # Filter for equipment not available
        filtered_empty = service.filter_exercises_by_equipment(sample_exercise_data, ["dumbbells"])
        
        assert len(filtered_empty) == 0
    
    def test_filter_exercises_by_difficulty(self, sample_exercise_data):
        """Test exercise filtering by difficulty"""
        service = ExerciseAPIService()
        
        # Filter for beginner exercises
        filtered = service.filter_exercises_by_difficulty(sample_exercise_data, "beginner")
        
        assert len(filtered) == 2  # Both exercises are beginner level
        assert all(ex["difficulty"] == "beginner" for ex in filtered)
        
        # Filter for advanced exercises
        filtered_advanced = service.filter_exercises_by_difficulty(sample_exercise_data, "advanced")
        
        assert len(filtered_advanced) == 0
    
    def test_filter_exercises_by_muscle_group(self, sample_exercise_data):
        """Test exercise filtering by muscle group"""
        service = ExerciseAPIService()
        
        # Filter for chest exercises
        filtered = service.filter_exercises_by_muscle_group(sample_exercise_data, ["chest"])
        
        assert len(filtered) == 1  # Only push-ups target chest
        assert "chest" in filtered[0]["target_muscles"]
        
        # Filter for legs exercises
        filtered_legs = service.filter_exercises_by_muscle_group(sample_exercise_data, ["quadriceps"])
        
        assert len(filtered_legs) == 1  # Only squats target quadriceps
        assert "quadriceps" in filtered_legs[0]["target_muscles"]
    
    def test_get_exercise_by_id(self, sample_exercise_data):
        """Test getting exercise by ID"""
        service = ExerciseAPIService()
        
        exercise = service.get_exercise_by_id(sample_exercise_data, "test-1")
        
        assert exercise is not None
        assert exercise["name"] == "Push-ups"
        assert exercise["id"] == "test-1"
        
        # Test non-existent ID
        non_existent = service.get_exercise_by_id(sample_exercise_data, "non-existent")
        
        assert non_existent is None


class TestWorkoutGeneratorService:
    """Test WorkoutGeneratorService functionality"""
    
    def test_workout_service_initialization(self):
        """Test WorkoutGeneratorService initialization"""
        service = WorkoutGeneratorService()
        
        assert service is not None
        assert hasattr(service, 'exercise_api_service')
        assert hasattr(service, 'workout_templates')
    
    def test_generate_workout_basic(self, sample_exercise_data):
        """Test basic workout generation"""
        service = WorkoutGeneratorService()
        
        workout_params = {
            "duration": 30,
            "equipment": ["none"],
            "difficulty": "beginner",
            "focus": "full_body",
            "experience_level": "beginner"
        }
        
        with patch.object(service.exercise_api_service, 'get_available_exercises', return_value=sample_exercise_data):
            workout = service.generate_workout(workout_params)
        
        assert "exercises" in workout
        assert "total_duration" in workout
        assert "difficulty" in workout
        assert len(workout["exercises"]) > 0
        assert workout["total_duration"] <= 30
    
    def test_generate_workout_with_muscle_focus(self, sample_exercise_data):
        """Test workout generation with specific muscle focus"""
        service = WorkoutGeneratorService()
        
        workout_params = {
            "duration": 45,
            "equipment": ["none"],
            "difficulty": "beginner",
            "focus": "upper_body",
            "target_muscles": ["chest", "shoulders", "triceps"]
        }
        
        with patch.object(service.exercise_api_service, 'get_available_exercises', return_value=sample_exercise_data):
            workout = service.generate_workout(workout_params)
        
        assert "exercises" in workout
        
        # Should prioritize upper body exercises
        upper_body_exercises = [
            ex for ex in workout["exercises"] 
            if any(muscle in ["chest", "shoulders", "triceps"] for muscle in ex.get("target_muscles", []))
        ]
        
        assert len(upper_body_exercises) > 0
    
    def test_calculate_workout_duration(self, sample_exercise_data):
        """Test workout duration calculation"""
        service = WorkoutGeneratorService()
        
        # Create a sample workout
        workout_exercises = [
            {**sample_exercise_data[0], "sets": 3, "reps": 10, "rest_seconds": 60},
            {**sample_exercise_data[1], "sets": 3, "reps": 15, "rest_seconds": 60}
        ]
        
        total_duration = service.calculate_workout_duration(workout_exercises)
        
        # Should include exercise time + rest time
        assert total_duration > 0
        assert isinstance(total_duration, (int, float))
    
    def test_balance_muscle_groups(self, sample_exercise_data):
        """Test muscle group balancing in workouts"""
        service = WorkoutGeneratorService()
        
        # Test with unbalanced exercises (all push)
        push_exercises = [sample_exercise_data[0]]  # Push-ups only
        
        balanced_workout = service.balance_muscle_groups(push_exercises, sample_exercise_data)
        
        # Should add exercises from other muscle groups
        assert len(balanced_workout) > 1
        
        # Should include different muscle groups
        all_muscles = []
        for exercise in balanced_workout:
            all_muscles.extend(exercise.get("target_muscles", []))
        
        unique_muscles = set(all_muscles)
        assert len(unique_muscles) > 1  # Should have variety
    
    def test_adjust_for_experience_level(self, sample_exercise_data):
        """Test workout adjustment for experience level"""
        service = WorkoutGeneratorService()
        
        base_workout = sample_exercise_data.copy()
        
        # Test beginner adjustment
        beginner_workout = service.adjust_for_experience_level(base_workout, "beginner")
        
        for exercise in beginner_workout:
            assert exercise["sets"] <= 3
            assert exercise["difficulty"] in ["beginner", "intermediate"]
        
        # Test advanced adjustment
        advanced_workout = service.adjust_for_experience_level(base_workout, "advanced")
        
        # Advanced workouts should have more volume or difficulty
        assert len(advanced_workout) >= len(beginner_workout)
    
    def test_create_progression_plan(self, sample_exercise_data):
        """Test progression plan creation"""
        service = WorkoutGeneratorService()
        
        base_exercise = sample_exercise_data[0]  # Push-ups
        
        progression_plan = service.create_progression_plan(base_exercise, weeks=4)
        
        assert "weeks" in progression_plan
        assert len(progression_plan["weeks"]) == 4
        
        # Each week should have progression
        for i, week in enumerate(progression_plan["weeks"]):
            assert "week" in week
            assert "target_reps" in week or "target_sets" in week
            
            # Later weeks should have higher targets
            if i > 0:
                prev_week = progression_plan["weeks"][i-1]
                # Some form of progression should occur
                assert week != prev_week


class TestWorkoutGeneratorComponent:
    """Test WorkoutGeneratorComponent functionality"""
    
    @patch('streamlit.session_state', {})
    def test_component_initialization(self):
        """Test WorkoutGeneratorComponent initialization"""
        component = WorkoutGeneratorComponent()
        
        assert component is not None
        assert hasattr(component, 'workout_service')
    
    def test_validate_workout_parameters(self):
        """Test workout parameter validation"""
        component = WorkoutGeneratorComponent()
        
        # Valid parameters
        valid_params = {
            "duration": 30,
            "equipment": ["none"],
            "difficulty": "beginner",
            "focus": "full_body"
        }
        
        assert component.validate_workout_parameters(valid_params) == True
        
        # Invalid duration
        invalid_params = valid_params.copy()
        invalid_params["duration"] = 0
        
        assert component.validate_workout_parameters(invalid_params) == False
        
        # Invalid difficulty
        invalid_params = valid_params.copy()
        invalid_params["difficulty"] = "invalid"
        
        assert component.validate_workout_parameters(invalid_params) == False
    
    def test_format_workout_display(self, sample_exercise_data):
        """Test workout display formatting"""
        component = WorkoutGeneratorComponent()
        
        workout = {
            "exercises": sample_exercise_data,
            "total_duration": 30,
            "difficulty": "beginner"
        }
        
        formatted = component.format_workout_display(workout)
        
        assert "exercises" in formatted
        assert "summary" in formatted
        assert "instructions" in formatted
    
    def test_calculate_workout_intensity(self, sample_exercise_data):
        """Test workout intensity calculation"""
        component = WorkoutGeneratorComponent()
        
        workout = {
            "exercises": sample_exercise_data,
            "total_duration": 30
        }
        
        intensity = component.calculate_workout_intensity(workout)
        
        assert isinstance(intensity, (int, float))
        assert 0 <= intensity <= 100  # Should be a percentage
    
    def test_generate_workout_summary(self, sample_exercise_data):
        """Test workout summary generation"""
        component = WorkoutGeneratorComponent()
        
        workout = {
            "exercises": sample_exercise_data,
            "total_duration": 30,
            "difficulty": "beginner"
        }
        
        summary = component.generate_workout_summary(workout)
        
        assert "total_exercises" in summary
        assert "estimated_duration" in summary
        assert "muscle_groups" in summary
        assert "difficulty_level" in summary
        
        assert summary["total_exercises"] == 2
        assert summary["estimated_duration"] == 30
        assert summary["difficulty_level"] == "beginner"


class TestWorkoutValidation:
    """Test workout validation functions"""
    
    def test_validate_exercise_data(self):
        """Test exercise data validation"""
        from services.workout_generator import validate_exercise_data
        
        # Valid exercise
        valid_exercise = {
            "id": "test-1",
            "name": "Push-ups",
            "category": "push",
            "equipment": "none",
            "difficulty": "beginner",
            "instructions": ["Step 1", "Step 2"],
            "sets": 3,
            "reps": 10,
            "target_muscles": ["chest"]
        }
        
        assert validate_exercise_data(valid_exercise) == True
        
        # Missing required fields
        invalid_exercise = {
            "name": "Push-ups",
            # Missing other required fields
        }
        
        assert validate_exercise_data(invalid_exercise) == False
        
        # Invalid sets/reps
        invalid_sets_exercise = valid_exercise.copy()
        invalid_sets_exercise["sets"] = 0
        
        assert validate_exercise_data(invalid_sets_exercise) == False
    
    def test_validate_workout_structure(self, sample_exercise_data):
        """Test workout structure validation"""
        from services.workout_generator import validate_workout_structure
        
        # Valid workout
        valid_workout = {
            "exercises": sample_exercise_data,
            "total_duration": 30,
            "difficulty": "beginner"
        }
        
        assert validate_workout_structure(valid_workout) == True
        
        # Missing exercises
        invalid_workout = {
            "total_duration": 30,
            "difficulty": "beginner"
        }
        
        assert validate_workout_structure(invalid_workout) == False
        
        # Empty exercises list
        empty_workout = {
            "exercises": [],
            "total_duration": 30,
            "difficulty": "beginner"
        }
        
        assert validate_workout_structure(empty_workout) == False