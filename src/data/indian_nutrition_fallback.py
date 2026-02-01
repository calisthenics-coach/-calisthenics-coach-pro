"""
Calisthenics Coach Pro - Indian Nutrition Fallback Database
Comprehensive offline nutrition database for Indian foods
"""

from typing import Dict
from src.services.nutrition_service import NutritionInfo

class IndianNutritionDB:
    """Comprehensive Indian food nutrition database"""
    
    @staticmethod
    def get_extended_database() -> Dict[str, NutritionInfo]:
        """Extended Indian food nutrition database with regional variations"""
        
        return {
            # Rice Varieties (per 100g cooked)
            'white rice cooked': NutritionInfo('White Rice (Cooked)', 130, 2.7, 28, 0.3, 0.4, 0.1, 1),
            'brown rice cooked': NutritionInfo('Brown Rice (Cooked)', 112, 2.6, 23, 0.9, 1.8, 0.4, 7),
            'basmati rice': NutritionInfo('Basmati Rice', 121, 3.5, 25, 0.4, 0.6, 0.1, 2),
            'jeera rice': NutritionInfo('Jeera Rice', 140, 3.2, 28, 1.2, 0.8, 0.2, 180),
            'coconut rice': NutritionInfo('Coconut Rice', 165, 3.8, 30, 4.2, 1.2, 1.8, 220),
            'lemon rice': NutritionInfo('Lemon Rice', 145, 3.1, 29, 1.8, 0.9, 0.5, 280),
            'curd rice': NutritionInfo('Curd Rice', 95, 4.2, 18, 1.5, 0.6, 2.1, 85),
            'tamarind rice': NutritionInfo('Tamarind Rice', 155, 3.4, 31, 2.1, 1.1, 2.8, 320),
            
            # Biryani Varieties
            'chicken biryani': NutritionInfo('Chicken Biryani', 220, 12, 35, 5.5, 1.5, 3.2, 450),
            'mutton biryani': NutritionInfo('Mutton Biryani', 280, 15, 32, 9.8, 1.2, 2.8, 420),
            'egg biryani': NutritionInfo('Egg Biryani', 195, 8.5, 33, 4.2, 1.3, 2.5, 380),
            'vegetable biryani': NutritionInfo('Vegetable Biryani', 180, 5.2, 36, 3.8, 2.1, 4.5, 350),
            'hyderabadi biryani': NutritionInfo('Hyderabadi Biryani', 250, 14, 34, 7.2, 1.4, 3.1, 480),
            
            # Pulao Varieties
            'vegetable pulao': NutritionInfo('Vegetable Pulao', 165, 4.8, 32, 2.8, 1.8, 3.2, 320),
            'peas pulao': NutritionInfo('Peas Pulao', 170, 5.5, 33, 2.5, 2.1, 2.8, 290),
            'paneer pulao': NutritionInfo('Paneer Pulao', 210, 9.2, 30, 6.8, 1.5, 2.5, 380),
            
            # Dal Varieties (per 100g cooked)
            'toor dal cooked': NutritionInfo('Toor Dal (Cooked)', 116, 9, 20, 0.4, 8, 1.2, 5),
            'moong dal cooked': NutritionInfo('Moong Dal (Cooked)', 104, 7.8, 19, 0.4, 7.2, 1.8, 8),
            'chana dal cooked': NutritionInfo('Chana Dal (Cooked)', 145, 8.2, 24, 2.4, 6.8, 4.2, 22),
            'masoor dal cooked': NutritionInfo('Masoor Dal (Cooked)', 116, 8.8, 20, 0.4, 4.4, 0.8, 2),
            'urad dal cooked': NutritionInfo('Urad Dal (Cooked)', 105, 7.5, 18, 0.6, 4.8, 1.2, 12),
            'arhar dal': NutritionInfo('Arhar Dal', 118, 9.2, 20, 0.5, 8.2, 1.1, 6),
            'mixed dal': NutritionInfo('Mixed Dal', 112, 8.5, 19, 0.6, 7.5, 1.5, 8),
            
            # Sambar Varieties
            'sambar': NutritionInfo('Sambar', 85, 4.5, 15, 1.2, 4.5, 3.2, 450),
            'drumstick sambar': NutritionInfo('Drumstick Sambar', 92, 5.1, 16, 1.4, 5.2, 3.8, 420),
            'okra sambar': NutritionInfo('Okra Sambar', 88, 4.8, 15, 1.3, 4.8, 3.5, 430),
            'bottle gourd sambar': NutritionInfo('Bottle Gourd Sambar', 78, 4.2, 14, 1.1, 4.2, 3.1, 410),
            
            # Rasam Varieties
            'tomato rasam': NutritionInfo('Tomato Rasam', 45, 2.1, 8.5, 0.8, 2.1, 2.8, 380),
            'pepper rasam': NutritionInfo('Pepper Rasam', 42, 1.8, 8.2, 0.9, 1.9, 2.5, 360),
            'lemon rasam': NutritionInfo('Lemon Rasam', 38, 1.5, 7.8, 0.7, 1.8, 2.2, 340),
            'garlic rasam': NutritionInfo('Garlic Rasam', 48, 2.2, 8.8, 1.1, 2.2, 2.9, 390),
            
            # Roti and Bread Varieties
            'wheat roti': NutritionInfo('Wheat Roti', 297, 12, 61, 3.7, 11, 2.7, 543),
            'jowar roti': NutritionInfo('Jowar Roti', 329, 10.4, 72, 1.9, 9.7, 1.2, 7),
            'bajra roti': NutritionInfo('Bajra Roti', 347, 11.8, 67, 5.0, 8.5, 1.4, 5),
            'makki roti': NutritionInfo('Makki Roti', 342, 8.7, 74, 3.9, 7.3, 0.6, 35),
            'missi roti': NutritionInfo('Missi Roti', 315, 13.5, 58, 6.2, 9.8, 2.1, 480),
            'rumali roti': NutritionInfo('Rumali Roti', 280, 8.5, 55, 4.2, 3.8, 1.8, 420),
            
            # Paratha Varieties
            'aloo paratha': NutritionInfo('Aloo Paratha', 330, 8.2, 48, 12, 4.2, 2.1, 520),
            'gobi paratha': NutritionInfo('Gobi Paratha', 315, 9.1, 45, 11, 4.8, 2.5, 480),
            'paneer paratha': NutritionInfo('Paneer Paratha', 385, 15.2, 42, 18, 3.5, 2.8, 580),
            'methi paratha': NutritionInfo('Methi Paratha', 295, 10.5, 44, 9.8, 5.2, 2.2, 450),
            'plain paratha': NutritionInfo('Plain Paratha', 320, 8, 45, 12, 3.5, 2.8, 460),
            
            # Naan Varieties
            'butter naan': NutritionInfo('Butter Naan', 340, 9.2, 56, 9.5, 2.8, 5.2, 720),
            'garlic naan': NutritionInfo('Garlic Naan', 325, 9.8, 55, 8.2, 3.1, 4.8, 680),
            'cheese naan': NutritionInfo('Cheese Naan', 380, 14.5, 52, 12.8, 2.5, 4.5, 820),
            'plain naan': NutritionInfo('Plain Naan', 310, 9, 56, 7, 2.7, 5.1, 681),
            
            # South Indian Breakfast
            'idli sambhar': NutritionInfo('Idli with Sambar', 72, 3.5, 14, 0.8, 2.1, 1.8, 180),
            'medu vada': NutritionInfo('Medu Vada', 185, 4.8, 22, 8.9, 2.1, 1.2, 285),
            'plain dosa': NutritionInfo('Plain Dosa', 168, 4.1, 33, 2.6, 1.4, 0.8, 6),
            'masala dosa': NutritionInfo('Masala Dosa', 195, 5.2, 36, 4.1, 2.1, 2.5, 220),
            'rava dosa': NutritionInfo('Rava Dosa', 180, 4.8, 34, 3.2, 1.8, 1.2, 180),
            'set dosa': NutritionInfo('Set Dosa', 145, 3.8, 28, 2.1, 1.2, 0.9, 120),
            'uttapam': NutritionInfo('Uttapam', 95, 3.8, 18, 1.2, 1.5, 2.1, 180),
            'pongal': NutritionInfo('Pongal', 125, 4.2, 22, 2.8, 1.2, 0.8, 220),
            
            # Vegetable Curries
            'aloo gobi': NutritionInfo('Aloo Gobi', 85, 2.8, 15, 2.2, 3.5, 2.1, 320),
            'bhindi masala': NutritionInfo('Bhindi Masala', 65, 3.2, 11, 2.1, 4.8, 3.2, 280),
            'baingan bharta': NutritionInfo('Baingan Bharta', 72, 2.5, 12, 2.8, 5.2, 4.1, 350),
            'palak paneer': NutritionInfo('Palak Paneer', 165, 12.5, 8.2, 10.8, 3.8, 2.5, 420),
            'matar paneer': NutritionInfo('Matar Paneer', 145, 9.8, 12, 8.2, 3.2, 4.5, 380),
            'dal makhani': NutritionInfo('Dal Makhani', 185, 8.5, 18, 9.8, 4.2, 2.1, 450),
            'rajma': NutritionInfo('Rajma', 135, 8.2, 22, 1.8, 6.8, 2.5, 380),
            'chole': NutritionInfo('Chole', 164, 8.9, 27, 2.6, 7.6, 4.2, 420),
            
            # Non-Vegetarian Curries
            'butter chicken': NutritionInfo('Butter Chicken', 220, 22, 6, 12, 1.2, 3.8, 480),
            'chicken tikka masala': NutritionInfo('Chicken Tikka Masala', 195, 20, 8, 9.5, 1.5, 4.2, 450),
            'chicken curry': NutritionInfo('Chicken Curry', 180, 25, 5, 7, 1.2, 2.1, 420),
            'mutton curry': NutritionInfo('Mutton Curry', 220, 28, 3, 10, 0.8, 1.5, 380),
            'fish curry': NutritionInfo('Fish Curry', 150, 22, 4, 5.5, 1.0, 1.8, 350),
            'prawn curry': NutritionInfo('Prawn Curry', 125, 18, 5, 3.8, 1.2, 2.1, 420),
            'egg curry': NutritionInfo('Egg Curry', 165, 12, 3.5, 11, 0.5, 1.2, 320),
            
            # Snacks and Street Food
            'samosa': NutritionInfo('Samosa', 308, 5.4, 32, 17, 3.2, 2.1, 422),
            'kachori': NutritionInfo('Kachori', 295, 6.8, 28, 16.5, 2.8, 1.8, 380),
            'pakora': NutritionInfo('Pakora', 285, 6.2, 28, 16, 2.8, 1.8, 380),
            'bhel puri': NutritionInfo('Bhel Puri', 120, 3.2, 22, 2.8, 2.1, 6.5, 450),
            'pani puri': NutritionInfo('Pani Puri', 36, 1.2, 7.2, 0.8, 0.8, 2.1, 180),
            'dahi puri': NutritionInfo('Dahi Puri', 85, 2.8, 14, 2.5, 1.2, 4.8, 220),
            'aloo tikki': NutritionInfo('Aloo Tikki', 165, 3.2, 28, 4.8, 2.1, 1.5, 320),
            'chole bhature': NutritionInfo('Chole Bhature', 385, 12.5, 52, 14.2, 6.8, 5.2, 680),
            
            # Sweets and Desserts
            'gulab jamun': NutritionInfo('Gulab Jamun', 387, 6.2, 52, 16, 0.8, 48, 125),
            'rasgulla': NutritionInfo('Rasgulla', 186, 4.8, 32, 4.2, 0.2, 28, 85),
            'jalebi': NutritionInfo('Jalebi', 150, 1.2, 28, 4.2, 0.1, 25, 45),
            'laddu': NutritionInfo('Laddu', 418, 8.5, 58, 16, 2.1, 52, 85),
            'barfi': NutritionInfo('Barfi', 295, 6.8, 42, 11, 0.8, 38, 125),
            'halwa': NutritionInfo('Halwa', 295, 4.8, 45, 11, 1.2, 38, 95),
            'kheer': NutritionInfo('Kheer', 97, 3.2, 16, 2.8, 0.2, 14, 42),
            'payasam': NutritionInfo('Payasam', 105, 3.5, 18, 2.5, 0.3, 15, 38),
            
            # Beverages
            'masala chai': NutritionInfo('Masala Chai', 35, 1.5, 6.2, 1.1, 0, 5.8, 12),
            'filter coffee': NutritionInfo('Filter Coffee', 32, 1.2, 5.8, 1.2, 0, 5.2, 8),
            'lassi sweet': NutritionInfo('Sweet Lassi', 85, 3.8, 12, 2.5, 0, 11, 58),
            'lassi salted': NutritionInfo('Salted Lassi', 65, 3.5, 8.2, 2.2, 0, 7.8, 125),
            'buttermilk': NutritionInfo('Buttermilk', 40, 3.1, 4.8, 0.9, 0, 4.8, 105),
            'nimbu paani': NutritionInfo('Nimbu Paani', 25, 0.2, 6.2, 0.1, 0.2, 5.8, 8),
            'sugarcane juice': NutritionInfo('Sugarcane Juice', 269, 0.4, 73, 0.1, 0.6, 73, 17),
            
            # Regional Specialties
            # Bengali
            'fish rice': NutritionInfo('Fish Rice (Bengali)', 185, 15.2, 28, 2.8, 1.2, 1.5, 280),
            'mishti doi': NutritionInfo('Mishti Doi', 95, 4.2, 14, 2.8, 0, 12, 65),
            
            # Gujarati
            'dhokla': NutritionInfo('Dhokla', 160, 4.8, 32, 1.8, 2.1, 3.2, 420),
            'thepla': NutritionInfo('Thepla', 285, 8.2, 48, 7.2, 4.8, 2.1, 380),
            'khandvi': NutritionInfo('Khandvi', 145, 6.2, 22, 3.8, 1.8, 2.5, 320),
            
            # Punjabi
            'makki di roti sarson da saag': NutritionInfo('Makki Roti Sarson Saag', 195, 8.5, 32, 4.8, 6.2, 3.1, 420),
            'rajma chawal': NutritionInfo('Rajma Chawal', 165, 7.8, 32, 2.2, 5.8, 2.8, 350),
            
            # Maharashtrian
            'vada pav': NutritionInfo('Vada Pav', 285, 6.8, 42, 9.8, 3.2, 2.1, 520),
            'misal pav': NutritionInfo('Misal Pav', 195, 8.2, 32, 4.5, 4.8, 3.8, 480),
            'puran poli': NutritionInfo('Puran Poli', 295, 6.8, 58, 5.2, 3.8, 28, 180),
            
            # Andhra/Telangana
            'gongura rice': NutritionInfo('Gongura Rice', 155, 3.8, 30, 2.8, 1.5, 1.2, 320),
            'pesarattu': NutritionInfo('Pesarattu', 125, 6.2, 22, 1.8, 3.2, 1.5, 180),
            
            # Kerala
            'appam': NutritionInfo('Appam', 95, 1.8, 22, 0.4, 0.8, 2.1, 8),
            'puttu': NutritionInfo('Puttu', 135, 2.8, 32, 0.8, 2.1, 0.5, 12),
            'fish molee': NutritionInfo('Fish Molee', 165, 18.2, 6.2, 8.5, 1.2, 2.8, 380),
            
            # Mess Hall Combinations
            'dal rice': NutritionInfo('Dal Rice Combo', 123, 5.9, 24, 0.4, 4.2, 1.1, 180),
            'sambar rice': NutritionInfo('Sambar Rice Combo', 108, 3.6, 21.5, 0.8, 2.3, 2.0, 225),
            'rajma rice': NutritionInfo('Rajma Rice Combo', 148, 6.0, 25, 1.0, 4.4, 1.8, 265),
            'chole rice': NutritionInfo('Chole Rice Combo', 147, 6.4, 24.5, 1.3, 3.9, 2.1, 275),
        }
    
    @staticmethod
    def search_food(query: str) -> Dict[str, NutritionInfo]:
        """Search for foods matching the query"""
        db = IndianNutritionDB.get_extended_database()
        query_lower = query.lower().strip()
        
        # Exact match
        if query_lower in db:
            return {query_lower: db[query_lower]}
        
        # Partial matches
        matches = {}
        for food_name, nutrition_info in db.items():
            if query_lower in food_name or food_name in query_lower:
                matches[food_name] = nutrition_info
        
        return matches
    
    @staticmethod
    def get_food_by_category(category: str) -> Dict[str, NutritionInfo]:
        """Get all foods in a specific category"""
        db = IndianNutritionDB.get_extended_database()
        
        category_keywords = {
            'rice': ['rice', 'biryani', 'pulao'],
            'dal': ['dal', 'sambar', 'rasam', 'rajma', 'chole'],
            'roti': ['roti', 'chapati', 'naan', 'paratha'],
            'curry': ['curry', 'masala', 'sabzi', 'paneer'],
            'snacks': ['samosa', 'pakora', 'vada', 'tikki', 'puri'],
            'sweets': ['jamun', 'laddu', 'halwa', 'kheer', 'barfi'],
            'beverages': ['chai', 'coffee', 'lassi', 'juice'],
            'south_indian': ['idli', 'dosa', 'vada', 'uttapam', 'appam']
        }
        
        keywords = category_keywords.get(category.lower(), [])
        matches = {}
        
        for food_name, nutrition_info in db.items():
            if any(keyword in food_name for keyword in keywords):
                matches[food_name] = nutrition_info
        
        return matches

# Global database instance
indian_nutrition_db = IndianNutritionDB()