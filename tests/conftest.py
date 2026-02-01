"""
Calisthenics Coach Pro - Test Configuration
Pytest configuration and fixtures for testing
"""

import pytest
import sys
from pathlib import Path
import tempfile
import shutil
from unittest.mock import Mock, patch

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent / "src"))

@pytest.fixture
def mock_streamlit():
    """Mock Streamlit for testing"""
    with patch('streamlit.session_state', {}):
        with patch('streamlit.secrets', {}):
            yield

@pytest.fixture
def temp_storage_dir():
    """Create temporary directory for storage testing"""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)

@pytest.fixture
def sample_user_profile():
    """Sample user profile for testing"""
    from components.profile_wizard import UserProfile
    return UserProfile(
        name="Test User",
        age=20,
        height="5'11\"",
        weight=85.0,
        fitness_goal="muscle_gain",
        experience_level="beginner",
        gym_schedule={"monday": "18:00-19:00"},
        mess_times={"breakfast": "08:00", "lunch": "12:00", "dinner": "19:00"},
        equipment=["pull_up_bar", "resistance_bands"],
        dietary_preferences={"vegetarian": True, "allergies": []},
        created_at="2024-01-01T00:00:00",
        last_updated="2024-01-01T00:00:00"
    )

@pytest.fixture
def sample_nutrition_data():
    """Sample nutrition data for testing"""
    return {
        "rice": {"calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3},
        "dal": {"calories": 116, "protein": 9, "carbs": 20, "fat": 0.4},
        "chicken": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6}
    }

@pytest.fixture
def sample_exercise_data():
    """Sample exercise data for testing"""
    return [
        {
            "id": "test-1",
            "name": "Push-ups",
            "category": "push",
            "equipment": "none",
            "difficulty": "beginner",
            "instructions": ["Start in plank", "Lower chest", "Push up"],
            "sets": 3,
            "reps": 10,
            "target_muscles": ["chest", "shoulders", "triceps"]
        },
        {
            "id": "test-2",
            "name": "Squats",
            "category": "legs",
            "equipment": "none",
            "difficulty": "beginner",
            "instructions": ["Stand with feet apart", "Lower into squat", "Return to standing"],
            "sets": 3,
            "reps": 15,
            "target_muscles": ["quadriceps", "glutes"]
        }
    ]

@pytest.fixture
def mock_api_response():
    """Mock API response for testing"""
    def _mock_response(data, status_code=200):
        mock_resp = Mock()
        mock_resp.json.return_value = data
        mock_resp.status_code = status_code
        mock_resp.ok = status_code < 400
        return mock_resp
    return _mock_response