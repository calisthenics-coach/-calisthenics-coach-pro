"""
Calisthenics Coach Pro - Integration Tests
Integration tests for complete user workflows
"""

import pytest
from unittest.mock import patch, Mock, MagicMock
import streamlit as st

from components.profile_wizard import ProfileWizard
from components.nutrition_analyzer import NutritionAnalyzer
from components.workout_generator import WorkoutGeneratorComponent
from components.form_checker import FormCheckerComponent
from utils.storage import ProfileStorage


class TestOnboardingWorkflow:
    """Test complete onboarding flow from start to dashboard"""
    
    @patch('streamlit.session_state', {})
    @patch('streamlit.rerun')
    def test_complete_onboarding_flow(self, mock_rerun, sample_user_profile):
        """Test complete user onboarding workflow"""
        # Initialize components
        wizard = ProfileWizard()
        storage = ProfileStorage()
        
        # Step 1: Start onboarding
        assert wizard.current_step == 0
        assert wizard.is_setup_complete() == False
        
        # Step 2: Fill basic information
        basic_info = {
            "name": "Test User",
            "age": 20,
            "height": "5'11\"",
            "weight": 85.0,
            "fitness_goal": "muscle_gain",
            "experience_level": "beginner"
        }
        
        wizard.update_profile_data(basic_info)
        wizard.next_step()
        
        assert wizard.current_step == 1
        assert wizard.profile_data["name"] == "Test User"
        
        # Step 3: Set schedule
        schedule_info = {
            "gym_schedule": {"monday": "18:00-19:00", "wednesday": "17:00-18:00"},
            "mess_times": {"breakfast": "08:00", "lunch": "12:00", "dinner": "19:00"}
        }
        
        wizard.update_profile_data(schedule_info)
        wizard.next_step()
        
        assert wizard.current_step == 2
        
        # Step 4: Select equipment
        equipment_info = {
            "equipment": ["pull_up_bar", "resistance_bands"]
        }
        
        wizard.update_profile_data(equipment_info)
        wizard.next_step()
        
        assert wizard.current_step == 3
        
        # Step 5: Dietary preferences
        dietary_info = {
            "dietary_preferences": {"vegetarian": True, "allergies": []}
        }
        
        wizard.update_profile_data(dietary_info)
        wizard.next_step()
        
        # Step 6: Complete setup
        assert wizard.current_step == 4
        
        # Save profile
        profile = wizard.create_user_profile()
        result = storage.save_profile(profile)
        
        assert result == True
        assert wizard.is_setup_complete() == True
        
        # Verify profile data
        saved_profile = storage.load_profile()
        assert saved_profile is not None
        assert saved_profile.name == "Test User"
        assert saved_profile.fitness_goal == "muscle_gain"
    
    @patch('streamlit.session_state', {})
    def test_onboarding_validation_errors(self):
        """Test onboarding with validation errors"""
        wizard = ProfileWizard()
        
        # Try to proceed without filling required fields
        incomplete_data = {
            "name": "",  # Empty name should fail validation
            "age": 20
        }
        
        wizard.update_profile_data(incomplete_data)
        
        # Should not be able to proceed to next step
        validation_result = wizard.validate_current_step()
        assert validation_result == False
        
        # Current step should remain the same
        current_step_before = wizard.current_step
        wizard.next_step()
        assert wizard.current_step == current_step_before
    
    @patch('streamlit.session_state', {})
    def test_onboarding_navigation(self):
        """Test onboarding navigation (back/forward)"""
        wizard = ProfileWizard()
        
        # Start at step 0
        assert wizard.current_step == 0
        
        # Fill valid data and move forward
        valid_data = {
            "name": "Test User",
            "age": 20,
            "height": "5'10\"",
            "weight": 70.0,
            "fitness_goal": "muscle_gain",
            "experience_level": "beginner"
        }
        
        wizard.update_profile_data(valid_data)
        wizard.next_step()
        
        assert wizard.current_step == 1
        
        # Go back
        wizard.previous_step()
        assert wizard.current_step == 0
        
        # Data should be preserved
        assert wizard.profile_data["name"] == "Test User"


class TestNutritionWorkflow:
    """Test OCR to nutrition optimization pipeline"""
    
    @patch('streamlit.session_state', {})
    def test_complete_nutrition_workflow(self, sample_nutrition_data):
        """Test complete nutrition analysis workflow"""
        analyzer = NutritionAnalyzer()
        
        # Step 1: Mock OCR text extraction
        mock_ocr_result = {
            "success": True,
            "extracted_items": [
                {"text": "Rice", "confidence": 0.9},
                {"text": "Dal", "confidence": 0.8},
                {"text": "Chicken Curry", "confidence": 0.85}
            ]
        }
        
        # Step 2: Process OCR results
        with patch.object(analyzer.ocr_service, 'extract_text_from_image', return_value=mock_ocr_result):
            mock_image = Mock()
            ocr_result = analyzer.process_menu_image(mock_image)
        
        assert ocr_result["success"] == True
        assert len(ocr_result["extracted_items"]) == 3
        
        # Step 3: Match food items with nutrition database
        matched_items = analyzer.match_food_items(
            ocr_result["extracted_items"], 
            sample_nutrition_data
        )
        
        assert len(matched_items) > 0
        
        # Step 4: Create meal composition
        meal_items = [
            {"food": "rice", "quantity": 150},
            {"food": "dal", "quantity": 100},
            {"food": "chicken", "quantity": 100}
        ]
        
        # Step 5: Analyze meal
        analysis = analyzer.analyze_meal_composition(meal_items, sample_nutrition_data)
        
        assert "total_macros" in analysis
        assert "macro_percentages" in analysis
        assert "meal_score" in analysis
        
        # Step 6: Generate recommendations
        recommendations = analyzer.generate_meal_recommendations(
            analysis["total_macros"],
            {"calories": 500, "protein": 30, "carbs": 60, "fat": 15}
        )
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Step 7: Optimize for fitness goal
        optimized_meal = analyzer.optimize_for_fitness_goal(
            ["rice", "dal", "chicken"], 
            "muscle_gain", 
            sample_nutrition_data
        )
        
        assert "meal_items" in optimized_meal
        assert "optimization_score" in optimized_meal
    
    @patch('streamlit.session_state', {})
    def test_nutrition_workflow_with_errors(self):
        """Test nutrition workflow with various error conditions"""
        analyzer = NutritionAnalyzer()
        
        # Test OCR failure
        mock_ocr_error = {
            "success": False,
            "error": "Failed to process image"
        }
        
        with patch.object(analyzer.ocr_service, 'extract_text_from_image', return_value=mock_ocr_error):
            mock_image = Mock()
            ocr_result = analyzer.process_menu_image(mock_image)
        
        assert ocr_result["success"] == False
        assert "error" in ocr_result
        
        # Test with empty meal items
        empty_analysis = analyzer.analyze_meal_composition([], {})
        
        assert empty_analysis["total_macros"]["calories"] == 0
        assert empty_analysis["meal_score"] == 0
    
    @patch('streamlit.session_state', {})
    def test_nutrition_api_integration(self, sample_nutrition_data):
        """Test nutrition API integration in workflow"""
        analyzer = NutritionAnalyzer()
        
        # Mock successful API response
        mock_api_response = {
            "success": True,
            "data": {
                "calories": 130,
                "protein": 2.7,
                "carbs": 28,
                "fat": 0.3
            }
        }
        
        with patch.object(analyzer.nutrition_service, 'lookup_nutrition_api', return_value=mock_api_response):
            result = analyzer.get_nutrition_data("rice")
        
        assert result["success"] == True
        assert result["data"]["calories"] == 130
        
        # Mock API failure with fallback
        mock_api_failure = {
            "success": False,
            "error": "API unavailable"
        }
        
        with patch.object(analyzer.nutrition_service, 'lookup_nutrition_api', return_value=mock_api_failure):
            with patch.object(analyzer.nutrition_service, 'get_fallback_nutrition', return_value=sample_nutrition_data["rice"]):
                result = analyzer.get_nutrition_data("rice")
        
        # Should fall back to local data
        assert result is not None


class TestWorkoutToFormCheckingWorkflow:
    """Test workout generation to form checking workflow"""
    
    @patch('streamlit.session_state', {})
    def test_complete_workout_form_workflow(self, sample_exercise_data, sample_user_profile):
        """Test complete workout generation to form checking workflow"""
        workout_component = WorkoutGeneratorComponent()
        form_checker = FormCheckerComponent()
        
        # Step 1: Generate workout based on user profile
        workout_params = {
            "duration": 30,
            "equipment": sample_user_profile.equipment,
            "difficulty": sample_user_profile.experience_level,
            "focus": "full_body"
        }
        
        with patch.object(workout_component.workout_service, 'generate_workout') as mock_generate:
            mock_generate.return_value = {
                "exercises": sample_exercise_data,
                "total_duration": 30,
                "difficulty": "beginner"
            }
            
            workout = workout_component.generate_workout(workout_params)
        
        assert "exercises" in workout
        assert len(workout["exercises"]) > 0
        
        # Step 2: Select exercise for form checking
        selected_exercise = workout["exercises"][0]  # Push-ups
        
        # Step 3: Initialize form checker for selected exercise
        form_checker.set_current_exercise(selected_exercise)
        
        assert form_checker.current_exercise == selected_exercise
        
        # Step 4: Mock pose detection
        mock_pose_landmarks = {
            "landmarks": [
                {"x": 0.5, "y": 0.3, "z": 0.1},  # Nose
                {"x": 0.4, "y": 0.5, "z": 0.2},  # Left shoulder
                {"x": 0.6, "y": 0.5, "z": 0.2},  # Right shoulder
                # ... more landmarks
            ]
        }
        
        with patch.object(form_checker.pose_service, 'detect_pose', return_value=mock_pose_landmarks):
            mock_frame = Mock()
            pose_result = form_checker.analyze_frame(mock_frame)
        
        assert pose_result is not None
        assert "landmarks" in pose_result
        
        # Step 5: Calculate form score
        form_score = form_checker.calculate_form_score(
            selected_exercise["name"], 
            mock_pose_landmarks
        )
        
        assert isinstance(form_score, (int, float))
        assert 0 <= form_score <= 100
        
        # Step 6: Generate feedback
        feedback = form_checker.generate_feedback(
            selected_exercise["name"], 
            form_score, 
            mock_pose_landmarks
        )
        
        assert isinstance(feedback, dict)
        assert "score" in feedback
        assert "message" in feedback
        assert "suggestions" in feedback
        
        # Step 7: Track repetitions
        if form_score >= 70:  # Good form threshold
            form_checker.increment_good_reps()
        
        assert form_checker.good_reps >= 0
        
        # Step 8: Complete exercise session
        session_summary = form_checker.complete_exercise_session()
        
        assert "total_reps" in session_summary
        assert "good_reps" in session_summary
        assert "average_form_score" in session_summary
    
    @patch('streamlit.session_state', {})
    def test_workout_progression_workflow(self, sample_exercise_data):
        """Test workout progression based on form checking results"""
        workout_component = WorkoutGeneratorComponent()
        form_checker = FormCheckerComponent()
        
        # Step 1: Complete multiple workout sessions with good form
        exercise = sample_exercise_data[0]  # Push-ups
        
        # Simulate 5 sessions with good form (>80% success rate)
        session_results = []
        for i in range(5):
            session_result = {
                "exercise_id": exercise["id"],
                "total_reps": 10,
                "good_reps": 9,  # 90% success rate
                "average_form_score": 85,
                "date": f"2024-01-{i+1:02d}"
            }
            session_results.append(session_result)
        
        # Step 2: Calculate success rate
        success_rate = form_checker.calculate_success_rate(session_results)
        
        assert success_rate >= 0.8  # Should be above 80%
        
        # Step 3: Generate progression recommendation
        progression_rec = workout_component.get_progression_recommendation(
            exercise, success_rate
        )
        
        assert "ready_for_progression" in progression_rec
        assert progression_rec["ready_for_progression"] == True
        
        # Step 4: Generate next level workout
        advanced_workout_params = {
            "duration": 35,  # Slightly longer
            "equipment": ["none"],
            "difficulty": "intermediate",  # Increased difficulty
            "focus": "upper_body"
        }
        
        with patch.object(workout_component.workout_service, 'generate_workout') as mock_generate:
            mock_generate.return_value = {
                "exercises": [
                    {**exercise, "sets": 4, "reps": 12}  # Increased volume
                ],
                "total_duration": 35,
                "difficulty": "intermediate"
            }
            
            advanced_workout = workout_component.generate_workout(advanced_workout_params)
        
        assert advanced_workout["difficulty"] == "intermediate"
        assert advanced_workout["exercises"][0]["sets"] > exercise["sets"]
    
    @patch('streamlit.session_state', {})
    def test_form_checking_error_handling(self):
        """Test form checking workflow with error conditions"""
        form_checker = FormCheckerComponent()
        
        # Test camera access failure
        with patch.object(form_checker, 'initialize_camera', return_value=False):
            camera_result = form_checker.start_form_checking()
        
        assert camera_result == False
        
        # Test pose detection failure
        mock_frame = Mock()
        
        with patch.object(form_checker.pose_service, 'detect_pose', return_value=None):
            pose_result = form_checker.analyze_frame(mock_frame)
        
        assert pose_result is None
        
        # Test with invalid exercise
        invalid_exercise = {"name": "Unknown Exercise"}
        form_checker.set_current_exercise(invalid_exercise)
        
        form_score = form_checker.calculate_form_score("Unknown Exercise", {})
        
        # Should return default score or handle gracefully
        assert isinstance(form_score, (int, float))


class TestEndToEndUserJourney:
    """Test complete end-to-end user journey"""
    
    @patch('streamlit.session_state', {})
    def test_complete_user_journey(self, sample_user_profile, sample_nutrition_data, sample_exercise_data):
        """Test complete user journey from onboarding to workout completion"""
        # Initialize all components
        wizard = ProfileWizard()
        storage = ProfileStorage()
        nutrition_analyzer = NutritionAnalyzer()
        workout_component = WorkoutGeneratorComponent()
        form_checker = FormCheckerComponent()
        
        # Phase 1: User Onboarding
        wizard.update_profile_data({
            "name": "Integration Test User",
            "age": 22,
            "height": "5'9\"",
            "weight": 75.0,
            "fitness_goal": "muscle_gain",
            "experience_level": "beginner",
            "gym_schedule": {"monday": "18:00-19:00"},
            "mess_times": {"breakfast": "08:00", "lunch": "12:00", "dinner": "19:00"},
            "equipment": ["pull_up_bar"],
            "dietary_preferences": {"vegetarian": False, "allergies": []}
        })
        
        profile = wizard.create_user_profile()
        storage.save_profile(profile)
        
        assert storage.profile_exists() == True
        
        # Phase 2: Nutrition Analysis
        mock_ocr_result = {
            "success": True,
            "extracted_items": [
                {"text": "Rice", "confidence": 0.9},
                {"text": "Dal", "confidence": 0.8}
            ]
        }
        
        with patch.object(nutrition_analyzer.ocr_service, 'extract_text_from_image', return_value=mock_ocr_result):
            mock_image = Mock()
            nutrition_result = nutrition_analyzer.process_menu_image(mock_image)
        
        assert nutrition_result["success"] == True
        
        # Phase 3: Workout Generation
        workout_params = {
            "duration": 30,
            "equipment": profile.equipment,
            "difficulty": profile.experience_level,
            "focus": "full_body"
        }
        
        with patch.object(workout_component.workout_service, 'generate_workout') as mock_generate:
            mock_generate.return_value = {
                "exercises": sample_exercise_data,
                "total_duration": 30,
                "difficulty": "beginner"
            }
            
            workout = workout_component.generate_workout(workout_params)
        
        assert len(workout["exercises"]) > 0
        
        # Phase 4: Form Checking
        selected_exercise = workout["exercises"][0]
        form_checker.set_current_exercise(selected_exercise)
        
        mock_pose_landmarks = {
            "landmarks": [{"x": 0.5, "y": 0.3, "z": 0.1}]
        }
        
        with patch.object(form_checker.pose_service, 'detect_pose', return_value=mock_pose_landmarks):
            mock_frame = Mock()
            form_result = form_checker.analyze_frame(mock_frame)
        
        assert form_result is not None
        
        # Phase 5: Progress Tracking
        session_summary = form_checker.complete_exercise_session()
        
        assert "total_reps" in session_summary
        assert "good_reps" in session_summary
        
        # Phase 6: Data Persistence
        # In a real implementation, this would save to database
        user_data = {
            "profile": profile.to_dict(),
            "last_workout": workout,
            "last_session": session_summary,
            "nutrition_analysis": nutrition_result
        }
        
        assert user_data["profile"]["name"] == "Integration Test User"
        assert len(user_data["last_workout"]["exercises"]) > 0
        assert user_data["last_session"]["total_reps"] >= 0
    
    @patch('streamlit.session_state', {})
    def test_user_journey_with_failures(self):
        """Test user journey with various failure scenarios"""
        # Test profile creation failure
        wizard = ProfileWizard()
        storage = ProfileStorage()
        
        # Invalid profile data
        wizard.update_profile_data({
            "name": "",  # Invalid empty name
            "age": 15,   # Invalid age
        })
        
        with pytest.raises(Exception):
            profile = wizard.create_user_profile()
        
        # Test storage failure
        with patch.object(storage, 'save_profile', return_value=False):
            valid_profile = Mock()
            result = storage.save_profile(valid_profile)
        
        assert result == False
        
        # Test workout generation failure
        workout_component = WorkoutGeneratorComponent()
        
        with patch.object(workout_component.workout_service, 'generate_workout', side_effect=Exception("API Error")):
            with pytest.raises(Exception):
                workout_component.generate_workout({})
        
        # Test form checking failure
        form_checker = FormCheckerComponent()
        
        with patch.object(form_checker.pose_service, 'detect_pose', side_effect=Exception("Camera Error")):
            with pytest.raises(Exception):
                form_checker.analyze_frame(Mock())