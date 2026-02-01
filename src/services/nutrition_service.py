"""
Calisthenics Coach Pro - Nutrition Analysis Service
API integration and nutrition calculation for Indian foods
"""

import streamlit as st
import requests
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import time
from config.settings import config, API_ENDPOINTS
from src.utils.storage import cache_manager

@dataclass
class NutritionInfo:
    """Nutrition information for a food item"""
    name: str
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    fiber_per_100g: float = 0.0
    sugar_per_100g: float = 0.0
    sodium_per_100g: float = 0.0
    serving_size_g: float = 100.0
    confidence: float = 1.0
    source: str = "database"

@dataclass
class MealAnalysis:
    """Complete meal nutrition analysis"""
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    total_fiber: float
    protein_percentage: float
    carbs_percentage: float
    fat_percentage: float
    items: List[Dict]
    optimization_score: float
    recommendations: List[str]

class NutritionService:
    """Nutrition analysis and API integration service"""
    
    def __init__(self):
        self.indian_food_db = self.load_indian_food_database()
        self.api_cache_ttl = 24 * 60  # 24 hours cache for nutrition data
    
    def load_indian_food_database(self) -> Dict[str, NutritionInfo]:
        """Load comprehensive Indian food nutrition database"""
        return {
            # Rice varieties
            'white rice': NutritionInfo('White Rice', 130, 2.7, 28, 0.3, 0.4, 0.1, 1),
            'brown rice': NutritionInfo('Brown Rice', 112, 2.6, 23, 0.9, 1.8, 0.4, 7),
            'basmati rice': NutritionInfo('Basmati Rice', 121, 3.5, 25, 0.4, 0.6, 0.1, 2),
            'biryani': NutritionInfo('Biryani', 200, 8, 35, 4, 1.2, 2, 400),
            'pulao': NutritionInfo('Pulao', 180, 6, 32, 3, 1.0, 1.5, 350),
            'fried rice': NutritionInfo('Fried Rice', 163, 5.5, 25, 4.5, 1.1, 1.8, 380),
            
            # Dal varieties
            'dal': NutritionInfo('Dal (Mixed)', 116, 9, 20, 0.4, 8, 1.2, 5),
            'toor dal': NutritionInfo('Toor Dal', 343, 22, 62, 1.5, 15, 2.5, 35),
            'moong dal': NutritionInfo('Moong Dal', 347, 24, 59, 1.2, 16, 4.2, 15),
            'chana dal': NutritionInfo('Chana Dal', 364, 20, 61, 6.1, 17, 10, 56),
            'masoor dal': NutritionInfo('Masoor Dal', 352, 25, 63, 1.1, 11, 2.1, 6),
            'sambar': NutritionInfo('Sambar', 85, 4.5, 15, 1.2, 4.5, 3.2, 450),
            'rasam': NutritionInfo('Rasam', 45, 2.1, 8.5, 0.8, 2.1, 2.8, 380),
            
            # Roti and bread
            'roti': NutritionInfo('Roti (Wheat)', 297, 12, 61, 3.7, 11, 2.7, 543),
            'chapati': NutritionInfo('Chapati', 297, 12, 61, 3.7, 11, 2.7, 543),
            'naan': NutritionInfo('Naan', 310, 9, 56, 7, 2.7, 5.1, 681),
            'paratha': NutritionInfo('Paratha', 320, 8, 45, 12, 3.5, 2.8, 460),
            'puri': NutritionInfo('Puri', 408, 8.1, 58, 17, 2.4, 1.2, 423),
            
            # Vegetables and curries
            'sabzi': NutritionInfo('Mixed Vegetable Curry', 65, 3.2, 12, 1.8, 4.2, 6.5, 320),
            'aloo curry': NutritionInfo('Potato Curry', 95, 2.1, 18, 2.2, 2.8, 1.5, 380),
            'bhindi': NutritionInfo('Okra Curry', 42, 2.8, 8.2, 0.8, 4.2, 2.1, 280),
            'palak': NutritionInfo('Spinach Curry', 35, 3.8, 5.2, 0.9, 3.8, 1.2, 320),
            'gobi': NutritionInfo('Cauliflower Curry', 55, 3.2, 9.8, 1.5, 3.5, 2.8, 290),
            'baingan': NutritionInfo('Eggplant Curry', 48, 1.8, 8.5, 1.8, 4.2, 3.2, 310),
            
            # Protein sources
            'chicken curry': NutritionInfo('Chicken Curry', 180, 25, 5, 7, 1.2, 2.1, 420),
            'mutton curry': NutritionInfo('Mutton Curry', 220, 28, 3, 10, 0.8, 1.5, 380),
            'fish curry': NutritionInfo('Fish Curry', 150, 22, 4, 5.5, 1.0, 1.8, 350),
            'egg curry': NutritionInfo('Egg Curry', 165, 12, 3.5, 11, 0.5, 1.2, 320),
            'paneer': NutritionInfo('Paneer Curry', 265, 18, 3.4, 20, 0.2, 2.1, 372),
            'curd': NutritionInfo('Curd/Yogurt', 60, 3.5, 4.7, 3.3, 0, 4.7, 36),
            
            # South Indian items
            'idli': NutritionInfo('Idli', 58, 2.8, 12, 0.3, 0.6, 0.1, 4),
            'dosa': NutritionInfo('Dosa', 168, 4.1, 33, 2.6, 1.4, 0.8, 6),
            'vada': NutritionInfo('Vada', 185, 4.8, 22, 8.9, 2.1, 1.2, 285),
            'upma': NutritionInfo('Upma', 125, 3.2, 22, 2.8, 1.8, 1.5, 320),
            'uttapam': NutritionInfo('Uttapam', 95, 3.8, 18, 1.2, 1.5, 2.1, 180),
            
            # Snacks and street food
            'samosa': NutritionInfo('Samosa', 308, 5.4, 32, 17, 3.2, 2.1, 422),
            'pakora': NutritionInfo('Pakora', 285, 6.2, 28, 16, 2.8, 1.8, 380),
            'chaat': NutritionInfo('Chaat', 165, 4.8, 28, 4.2, 3.5, 8.2, 520),
            'bhel puri': NutritionInfo('Bhel Puri', 120, 3.2, 22, 2.8, 2.1, 6.5, 450),
            
            # Sweets
            'gulab jamun': NutritionInfo('Gulab Jamun', 387, 6.2, 52, 16, 0.8, 48, 125),
            'laddu': NutritionInfo('Laddu', 418, 8.5, 58, 16, 2.1, 52, 85),
            'halwa': NutritionInfo('Halwa', 295, 4.8, 45, 11, 1.2, 38, 95),
            'kheer': NutritionInfo('Kheer', 97, 3.2, 16, 2.8, 0.2, 14, 42),
            
            # Beverages
            'tea': NutritionInfo('Tea (with milk & sugar)', 30, 1.2, 5.5, 0.8, 0, 5.2, 8),
            'coffee': NutritionInfo('Coffee (with milk & sugar)', 35, 1.5, 6.2, 1.1, 0, 5.8, 12),
            'lassi': NutritionInfo('Lassi', 85, 3.8, 12, 2.5, 0, 11, 58),
            'buttermilk': NutritionInfo('Buttermilk', 40, 3.1, 4.8, 0.9, 0, 4.8, 105),
        }
    
    def search_nutrition_api(self, food_name: str) -> Optional[NutritionInfo]:
        """Search nutrition APIs for food information"""
        # Check cache first
        cache_key = f"nutrition_{food_name.lower().replace(' ', '_')}"
        cached_result = cache_manager.get_cache(cache_key)
        if cached_result:
            return NutritionInfo(**cached_result)
        
        # Try Ninja Nutrition API
        ninja_result = self.search_ninja_nutrition(food_name)
        if ninja_result:
            # Cache the result
            cache_manager.set_cache(cache_key, asdict(ninja_result), self.api_cache_ttl)
            return ninja_result
        
        # Try USDA API as fallback
        usda_result = self.search_usda_nutrition(food_name)
        if usda_result:
            cache_manager.set_cache(cache_key, asdict(usda_result), self.api_cache_ttl)
            return usda_result
        
        return None
    
    def search_ninja_nutrition(self, food_name: str) -> Optional[NutritionInfo]:
        """Search Ninja Nutrition API"""
        try:
            api_key = config.get_api_key('ninja_nutrition')
            if not api_key:
                return None
            
            url = f"{API_ENDPOINTS['ninja_nutrition']['base_url']}/nutrition"
            headers = API_ENDPOINTS['ninja_nutrition']['headers']
            
            params = {'query': food_name}
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    item = data[0]  # Take first result
                    
                    return NutritionInfo(
                        name=item.get('name', food_name),
                        calories_per_100g=item.get('calories', 0) * 100 / item.get('serving_size_g', 100),
                        protein_per_100g=item.get('protein_g', 0) * 100 / item.get('serving_size_g', 100),
                        carbs_per_100g=item.get('carbohydrates_total_g', 0) * 100 / item.get('serving_size_g', 100),
                        fat_per_100g=item.get('fat_total_g', 0) * 100 / item.get('serving_size_g', 100),
                        fiber_per_100g=item.get('fiber_g', 0) * 100 / item.get('serving_size_g', 100),
                        sugar_per_100g=item.get('sugar_g', 0) * 100 / item.get('serving_size_g', 100),
                        sodium_per_100g=item.get('sodium_mg', 0) * 100 / item.get('serving_size_g', 100),
                        serving_size_g=item.get('serving_size_g', 100),
                        confidence=0.8,
                        source="ninja_api"
                    )
            
        except Exception as e:
            st.warning(f"Ninja API error: {str(e)}")
        
        return None
    
    def search_usda_nutrition(self, food_name: str) -> Optional[NutritionInfo]:
        """Search USDA FoodData API"""
        try:
            api_key = config.get_api_key('usda')
            if not api_key:
                return None
            
            # Search for food
            search_url = f"{API_ENDPOINTS['usda']['base_url']}/foods/search"
            search_params = {
                'query': food_name,
                'api_key': api_key,
                'dataType': ['Foundation', 'SR Legacy'],
                'pageSize': 1
            }
            
            response = requests.get(search_url, params=search_params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('foods') and len(data['foods']) > 0:
                    food_item = data['foods'][0]
                    fdc_id = food_item['fdcId']
                    
                    # Get detailed nutrition info
                    detail_url = f"{API_ENDPOINTS['usda']['base_url']}/food/{fdc_id}"
                    detail_params = {'api_key': api_key}
                    
                    detail_response = requests.get(detail_url, params=detail_params, timeout=10)
                    
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        nutrients = {n['nutrient']['name']: n['amount'] 
                                   for n in detail_data.get('foodNutrients', [])}
                        
                        return NutritionInfo(
                            name=detail_data.get('description', food_name),
                            calories_per_100g=nutrients.get('Energy', 0),
                            protein_per_100g=nutrients.get('Protein', 0),
                            carbs_per_100g=nutrients.get('Carbohydrate, by difference', 0),
                            fat_per_100g=nutrients.get('Total lipid (fat)', 0),
                            fiber_per_100g=nutrients.get('Fiber, total dietary', 0),
                            sugar_per_100g=nutrients.get('Sugars, total including NLEA', 0),
                            sodium_per_100g=nutrients.get('Sodium, Na', 0),
                            confidence=0.9,
                            source="usda_api"
                        )
            
        except Exception as e:
            st.warning(f"USDA API error: {str(e)}")
        
        return None
    
    def get_nutrition_info(self, food_name: str) -> Optional[NutritionInfo]:
        """Get nutrition information for a food item"""
        # Clean and normalize food name
        clean_name = food_name.lower().strip()
        
        # First check local Indian food database
        for key, nutrition_info in self.indian_food_db.items():
            if key in clean_name or clean_name in key:
                return nutrition_info
        
        # If not found locally, try APIs
        api_result = self.search_nutrition_api(food_name)
        if api_result:
            return api_result
        
        # Return estimated nutrition for unknown items
        return self.estimate_nutrition(food_name)
    
    def estimate_nutrition(self, food_name: str) -> NutritionInfo:
        """Provide estimated nutrition for unknown foods"""
        # Basic estimates based on food type
        clean_name = food_name.lower()
        
        if any(word in clean_name for word in ['rice', 'biryani', 'pulao']):
            return NutritionInfo(food_name, 150, 3, 30, 1, 1, 1, 200, confidence=0.3, source="estimated")
        elif any(word in clean_name for word in ['dal', 'lentil']):
            return NutritionInfo(food_name, 120, 8, 20, 0.5, 6, 1, 300, confidence=0.3, source="estimated")
        elif any(word in clean_name for word in ['roti', 'chapati', 'bread']):
            return NutritionInfo(food_name, 250, 8, 50, 2, 8, 2, 400, confidence=0.3, source="estimated")
        elif any(word in clean_name for word in ['chicken', 'mutton', 'fish']):
            return NutritionInfo(food_name, 200, 25, 3, 8, 1, 1, 400, confidence=0.3, source="estimated")
        elif any(word in clean_name for word in ['curry', 'sabzi']):
            return NutritionInfo(food_name, 80, 3, 12, 2, 4, 5, 350, confidence=0.3, source="estimated")
        else:
            return NutritionInfo(food_name, 100, 3, 15, 2, 2, 3, 300, confidence=0.2, source="estimated")
    
    def analyze_meal(self, food_items: List[Tuple[str, float]]) -> MealAnalysis:
        """Analyze complete meal nutrition"""
        total_calories = 0
        total_protein = 0
        total_carbs = 0
        total_fat = 0
        total_fiber = 0
        
        analyzed_items = []
        
        for food_name, serving_size_g in food_items:
            nutrition = self.get_nutrition_info(food_name)
            if nutrition:
                # Calculate nutrition for serving size
                multiplier = serving_size_g / 100
                
                item_calories = nutrition.calories_per_100g * multiplier
                item_protein = nutrition.protein_per_100g * multiplier
                item_carbs = nutrition.carbs_per_100g * multiplier
                item_fat = nutrition.fat_per_100g * multiplier
                item_fiber = nutrition.fiber_per_100g * multiplier
                
                total_calories += item_calories
                total_protein += item_protein
                total_carbs += item_carbs
                total_fat += item_fat
                total_fiber += item_fiber
                
                analyzed_items.append({
                    'name': food_name,
                    'serving_size_g': serving_size_g,
                    'calories': item_calories,
                    'protein': item_protein,
                    'carbs': item_carbs,
                    'fat': item_fat,
                    'fiber': item_fiber,
                    'confidence': nutrition.confidence,
                    'source': nutrition.source
                })
        
        # Calculate macronutrient percentages
        total_macro_calories = (total_protein * 4) + (total_carbs * 4) + (total_fat * 9)
        
        if total_macro_calories > 0:
            protein_percentage = (total_protein * 4) / total_macro_calories * 100
            carbs_percentage = (total_carbs * 4) / total_macro_calories * 100
            fat_percentage = (total_fat * 9) / total_macro_calories * 100
        else:
            protein_percentage = carbs_percentage = fat_percentage = 0
        
        # Calculate optimization score and recommendations
        optimization_score, recommendations = self.calculate_optimization_score(
            total_calories, total_protein, total_carbs, total_fat, 
            protein_percentage, carbs_percentage, fat_percentage
        )
        
        return MealAnalysis(
            total_calories=total_calories,
            total_protein=total_protein,
            total_carbs=total_carbs,
            total_fat=total_fat,
            total_fiber=total_fiber,
            protein_percentage=protein_percentage,
            carbs_percentage=carbs_percentage,
            fat_percentage=fat_percentage,
            items=analyzed_items,
            optimization_score=optimization_score,
            recommendations=recommendations
        )
    
    def calculate_optimization_score(self, calories: float, protein: float, carbs: float, 
                                   fat: float, protein_pct: float, carbs_pct: float, 
                                   fat_pct: float) -> Tuple[float, List[str]]:
        """Calculate meal optimization score and provide recommendations"""
        score = 100
        recommendations = []
        
        # Ideal ranges for VIT students (active lifestyle)
        ideal_protein_pct = (25, 35)  # 25-35% protein
        ideal_carbs_pct = (40, 55)    # 40-55% carbs
        ideal_fat_pct = (20, 30)      # 20-30% fat
        
        # Check protein percentage
        if protein_pct < ideal_protein_pct[0]:
            score -= 20
            recommendations.append(f"Increase protein intake. Current: {protein_pct:.1f}%, Target: {ideal_protein_pct[0]}-{ideal_protein_pct[1]}%")
        elif protein_pct > ideal_protein_pct[1]:
            score -= 10
            recommendations.append(f"Protein intake is high. Current: {protein_pct:.1f}%, Target: {ideal_protein_pct[0]}-{ideal_protein_pct[1]}%")
        
        # Check carbs percentage
        if carbs_pct < ideal_carbs_pct[0]:
            score -= 15
            recommendations.append(f"Add more complex carbs. Current: {carbs_pct:.1f}%, Target: {ideal_carbs_pct[0]}-{ideal_carbs_pct[1]}%")
        elif carbs_pct > ideal_carbs_pct[1]:
            score -= 15
            recommendations.append(f"Reduce carb intake. Current: {carbs_pct:.1f}%, Target: {ideal_carbs_pct[0]}-{ideal_carbs_pct[1]}%")
        
        # Check fat percentage
        if fat_pct < ideal_fat_pct[0]:
            score -= 10
            recommendations.append(f"Include healthy fats. Current: {fat_pct:.1f}%, Target: {ideal_fat_pct[0]}-{ideal_fat_pct[1]}%")
        elif fat_pct > ideal_fat_pct[1]:
            score -= 15
            recommendations.append(f"Reduce fat intake. Current: {fat_pct:.1f}%, Target: {ideal_fat_pct[0]}-{ideal_fat_pct[1]}%")
        
        # VIT mess specific recommendations
        if protein < 20:
            recommendations.append("Add dal, chicken, or eggs to increase protein")
        
        if len(recommendations) == 0:
            recommendations.append("Great macro balance! This meal supports your fitness goals.")
        
        return max(0, score), recommendations
    
    def suggest_meal_swaps(self, current_items: List[str]) -> List[Dict[str, str]]:
        """Suggest healthier alternatives for current meal items"""
        swaps = []
        
        swap_suggestions = {
            'white rice': 'brown rice or quinoa for more fiber and nutrients',
            'fried rice': 'steamed rice with vegetables for lower calories',
            'naan': 'roti or chapati for less fat and calories',
            'paratha': 'plain roti for reduced fat content',
            'chicken curry': 'grilled chicken for less oil and calories',
            'mutton curry': 'chicken or fish for leaner protein',
            'samosa': 'baked snacks or fruits for healthier options',
            'gulab jamun': 'fresh fruits for natural sweetness',
            'lassi': 'buttermilk for lower calories and probiotics'
        }
        
        for item in current_items:
            item_lower = item.lower()
            for food, suggestion in swap_suggestions.items():
                if food in item_lower:
                    swaps.append({
                        'current': item,
                        'suggestion': suggestion,
                        'reason': 'Better macro profile for fitness goals'
                    })
                    break
        
        return swaps

# Global nutrition service instance
nutrition_service = NutritionService()