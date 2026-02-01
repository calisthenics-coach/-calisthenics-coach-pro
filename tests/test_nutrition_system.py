"""
Calisthenics Coach Pro - Nutrition System Tests
Unit tests for nutrition calculation algorithms and API integrations
"""

import pytest
from unittest.mock import patch, Mock, MagicMock
import requests

from services.nutrition_service import NutritionService
from services.ocr_service import OCRService
from components.nutrition_analyzer import NutritionAnalyzer


class TestNutritionService:
    """Test NutritionService functionality"""
    
    def test_nutrition_service_initialization(self):
        """Test NutritionService initialization"""
        service = NutritionService()
        
        assert service is not None
        assert hasattr(service, 'api_endpoints')
        assert hasattr(service, 'fallback_data')
    
    def test_calculate_macros(self, sample_nutrition_data):
        """Test macro calculation"""
        service = NutritionService()
        
        # Test single food item
        rice_macros = service.calculate_macros("rice", 100, sample_nutrition_data)
        
        expected = {
            "calories": 130,
            "protein": 2.7,
            "carbs": 28,
            "fat": 0.3
        }
        
        assert rice_macros == expected
    
    def test_calculate_macros_with_quantity(self, sample_nutrition_data):
        """Test macro calculation with different quantities"""
        service = NutritionService()
        
        # Test with 200g rice
        rice_macros = service.calculate_macros("rice", 200, sample_nutrition_data)
        
        expected = {
            "calories": 260,  # 130 * 2
            "protein": 5.4,   # 2.7 * 2
            "carbs": 56,      # 28 * 2
            "fat": 0.6        # 0.3 * 2
        }
        
        assert rice_macros == expected
    
    def test_calculate_meal_totals(self, sample_nutrition_data):
        """Test meal total calculation"""
        service = NutritionService()
        
        meal_items = [
            {"food": "rice", "quantity": 100},
            {"food": "dal", "quantity": 50},
            {"food": "chicken", "quantity": 100}
        ]
        
        totals = service.calculate_meal_totals(meal_items, sample_nutrition_data)
        
        # Expected: rice(130) + dal(58) + chicken(165) = 353 calories
        # protein: 2.7 + 4.5 + 31 = 38.2g
        expected_calories = 130 + 58 + 165  # 353
        expected_protein = 2.7 + 4.5 + 31   # 38.2
        
        assert abs(totals["calories"] - expected_calories) < 0.1
        assert abs(totals["protein"] - expected_protein) < 0.1
    
    def test_optimize_meal_for_goal(self, sample_nutrition_data):
        """Test meal optimization for fitness goals"""
        service = NutritionService()
        
        available_foods = ["rice", "dal", "chicken"]
        target_calories = 400
        fitness_goal = "muscle_gain"
        
        optimized_meal = service.optimize_meal_for_goal(
            available_foods, target_calories, fitness_goal, sample_nutrition_data
        )
        
        assert isinstance(optimized_meal, dict)
        assert "meal_items" in optimized_meal
        assert "total_macros" in optimized_meal
        assert "optimization_score" in optimized_meal
    
    @patch('requests.get')
    def test_api_nutrition_lookup_success(self, mock_get):
        """Test successful API nutrition lookup"""
        service = NutritionService()
        
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = {
            "foods": [{
                "food_name": "rice",
                "nf_calories": 130,
                "nf_protein": 2.7,
                "nf_total_carbohydrate": 28,
                "nf_total_fat": 0.3
            }]
        }
        mock_response.status_code = 200
        mock_response.ok = True
        mock_get.return_value = mock_response
        
        result = service.lookup_nutrition_api("rice")
        
        assert result["success"] == True
        assert result["data"]["calories"] == 130
        assert result["data"]["protein"] == 2.7
    
    @patch('requests.get')
    def test_api_nutrition_lookup_failure(self, mock_get):
        """Test API nutrition lookup failure with fallback"""
        service = NutritionService()
        
        # Mock API failure
        mock_get.side_effect = requests.exceptions.RequestException("API Error")
        
        result = service.lookup_nutrition_api("rice")
        
        assert result["success"] == False
        assert "error" in result
    
    def test_validate_nutrition_data(self):
        """Test nutrition data validation"""
        service = NutritionService()
        
        # Valid nutrition data
        valid_data = {
            "calories": 130,
            "protein": 2.7,
            "carbs": 28,
            "fat": 0.3
        }
        
        assert service.validate_nutrition_data(valid_data) == True
        
        # Invalid nutrition data (negative values)
        invalid_data = {
            "calories": -10,
            "protein": 2.7,
            "carbs": 28,
            "fat": 0.3
        }
        
        assert service.validate_nutrition_data(invalid_data) == False
        
        # Missing required fields
        incomplete_data = {
            "calories": 130,
            "protein": 2.7
            # Missing carbs and fat
        }
        
        assert service.validate_nutrition_data(incomplete_data) == False


class TestOCRService:
    """Test OCRService functionality"""
    
    def test_ocr_service_initialization(self):
        """Test OCRService initialization"""
        service = OCRService()
        
        assert service is not None
        assert hasattr(service, 'reader')
    
    @patch('easyocr.Reader')
    def test_extract_text_from_image(self, mock_reader):
        """Test text extraction from image"""
        # Mock EasyOCR reader
        mock_reader_instance = Mock()
        mock_reader_instance.readtext.return_value = [
            ([(0, 0), (100, 0), (100, 50), (0, 50)], 'Rice', 0.9),
            ([(0, 60), (100, 60), (100, 110), (0, 110)], 'Dal', 0.8),
            ([(0, 120), (100, 120), (100, 170), (0, 170)], 'Chicken', 0.85)
        ]
        mock_reader.return_value = mock_reader_instance
        
        service = OCRService()
        
        # Mock image (in real test, this would be actual image data)
        mock_image = Mock()
        
        result = service.extract_text_from_image(mock_image)
        
        assert result["success"] == True
        assert len(result["extracted_items"]) == 3
        assert "Rice" in [item["text"] for item in result["extracted_items"]]
        assert "Dal" in [item["text"] for item in result["extracted_items"]]
        assert "Chicken" in [item["text"] for item in result["extracted_items"]]
    
    def test_clean_extracted_text(self):
        """Test text cleaning functionality"""
        service = OCRService()
        
        raw_text = "  Rice (Basmati)  \n  Dal - Yellow  \n  Chicken Curry  "
        
        cleaned_items = service.clean_extracted_text(raw_text)
        
        expected_items = ["Rice (Basmati)", "Dal - Yellow", "Chicken Curry"]
        
        assert cleaned_items == expected_items
    
    def test_match_food_items(self):
        """Test food item matching with database"""
        service = OCRService()
        
        extracted_items = ["Rice Basmati", "Yellow Dal", "Chicken"]
        known_foods = ["rice", "dal", "chicken", "roti", "paneer"]
        
        matched_items = service.match_food_items(extracted_items, known_foods)
        
        assert len(matched_items) == 3
        assert any(match["matched_food"] == "rice" for match in matched_items)
        assert any(match["matched_food"] == "dal" for match in matched_items)
        assert any(match["matched_food"] == "chicken" for match in matched_items)
    
    def test_calculate_confidence_score(self):
        """Test confidence score calculation"""
        service = OCRService()
        
        # High confidence match
        high_confidence = service.calculate_confidence_score("Rice", "rice")
        assert high_confidence > 0.8
        
        # Medium confidence match
        medium_confidence = service.calculate_confidence_score("Rice Basmati", "rice")
        assert 0.5 < medium_confidence < 0.8
        
        # Low confidence match
        low_confidence = service.calculate_confidence_score("Something else", "rice")
        assert low_confidence < 0.5


class TestNutritionAnalyzer:
    """Test NutritionAnalyzer component"""
    
    @patch('streamlit.session_state', {})
    def test_nutrition_analyzer_initialization(self):
        """Test NutritionAnalyzer initialization"""
        analyzer = NutritionAnalyzer()
        
        assert analyzer is not None
        assert hasattr(analyzer, 'nutrition_service')
        assert hasattr(analyzer, 'ocr_service')
    
    def test_analyze_meal_composition(self, sample_nutrition_data):
        """Test meal composition analysis"""
        analyzer = NutritionAnalyzer()
        
        meal_items = [
            {"food": "rice", "quantity": 150},
            {"food": "dal", "quantity": 100},
            {"food": "chicken", "quantity": 80}
        ]
        
        analysis = analyzer.analyze_meal_composition(meal_items, sample_nutrition_data)
        
        assert "total_macros" in analysis
        assert "macro_percentages" in analysis
        assert "meal_score" in analysis
        assert "recommendations" in analysis
        
        # Check macro percentages add up to ~100%
        percentages = analysis["macro_percentages"]
        total_percentage = percentages["protein"] + percentages["carbs"] + percentages["fat"]
        assert abs(total_percentage - 100) < 1  # Allow small rounding errors
    
    def test_generate_meal_recommendations(self):
        """Test meal recommendation generation"""
        analyzer = NutritionAnalyzer()
        
        current_macros = {
            "calories": 300,
            "protein": 15,
            "carbs": 45,
            "fat": 8
        }
        
        target_macros = {
            "calories": 400,
            "protein": 25,
            "carbs": 50,
            "fat": 12
        }
        
        recommendations = analyzer.generate_meal_recommendations(current_macros, target_macros)
        
        assert isinstance(recommendations, list)
        assert len(recommendations) > 0
        
        # Should recommend increasing protein
        protein_rec = any("protein" in rec.lower() for rec in recommendations)
        assert protein_rec == True
    
    def test_calculate_meal_score(self):
        """Test meal scoring algorithm"""
        analyzer = NutritionAnalyzer()
        
        # Balanced meal (should score high)
        balanced_macros = {
            "protein_percent": 25,
            "carbs_percent": 50,
            "fat_percent": 25
        }
        
        balanced_score = analyzer.calculate_meal_score(balanced_macros, "muscle_gain")
        assert balanced_score > 70
        
        # Unbalanced meal (should score lower)
        unbalanced_macros = {
            "protein_percent": 10,
            "carbs_percent": 80,
            "fat_percent": 10
        }
        
        unbalanced_score = analyzer.calculate_meal_score(unbalanced_macros, "muscle_gain")
        assert unbalanced_score < balanced_score
    
    def test_optimize_for_fitness_goal(self, sample_nutrition_data):
        """Test fitness goal optimization"""
        analyzer = NutritionAnalyzer()
        
        available_foods = ["rice", "dal", "chicken"]
        
        # Test muscle gain optimization
        muscle_gain_meal = analyzer.optimize_for_fitness_goal(
            available_foods, "muscle_gain", sample_nutrition_data
        )
        
        assert "meal_items" in muscle_gain_meal
        assert "optimization_score" in muscle_gain_meal
        
        # Should prioritize protein for muscle gain
        total_protein = sum(
            item["macros"]["protein"] for item in muscle_gain_meal["meal_items"]
        )
        assert total_protein > 20  # Should have decent protein content
        
        # Test recomposition optimization
        recomp_meal = analyzer.optimize_for_fitness_goal(
            available_foods, "recomposition", sample_nutrition_data
        )
        
        assert "meal_items" in recomp_meal
        # Recomposition should have balanced macros