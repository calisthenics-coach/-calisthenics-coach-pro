"""
Calisthenics Coach Pro - VIT Hostel Optimization Service
Specialized optimizations for VIT hostel lifestyle and constraints
"""

import streamlit as st
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date, time, timedelta
from dataclasses import dataclass
import random

from utils.storage import profile_storage

@dataclass
class VITConstraints:
    """VIT hostel-specific constraints"""
    mess_timings: Dict[str, str]
    class_schedule: Dict[str, List[str]]
    gym_availability: Dict[str, str]
    hostel_quiet_hours: Tuple[str, str]
    weekend_restrictions: List[str]
    common_facilities: List[str]

@dataclass
class VITOptimization:
    """VIT-specific optimization recommendation"""
    category: str
    title: str
    description: str
    priority: str  # high, medium, low
    applicable_days: List[str]
    time_constraints: Optional[Dict[str, str]]
    alternatives: List[str]

class VITOptimizationService:
    """Service for VIT hostel-specific optimizations"""
    
    def __init__(self):
        self.vit_constraints = self._initialize_vit_constraints()
        self.mess_menu_database = self._load_vit_mess_menu_data()
        self.hostel_workout_alternatives = self._load_hostel_alternatives()
        
    def _initialize_vit_constraints(self) -> VITConstraints:
        """Initialize VIT-specific constraints"""
        return VITConstraints(
            mess_timings={
                "breakfast": "07:30-09:30",
                "lunch": "12:00-14:00", 
                "dinner": "19:00-21:00"
            },
            class_schedule={
                "monday": ["08:00-17:00"],
                "tuesday": ["08:00-17:00"],
                "wednesday": ["08:00-17:00"],
                "thursday": ["08:00-17:00"],
                "friday": ["08:00-17:00"],
                "saturday": ["08:00-12:00"],  # Half day
                "sunday": []  # No classes
            },
            gym_availability={
                "weekdays": "06:00-22:00",
                "saturday": "06:00-20:00",
                "sunday": "08:00-20:00"
            },
            hostel_quiet_hours=("22:00", "06:00"),
            weekend_restrictions=[
                "Limited gym access on Sunday mornings",
                "Mess timing changes on weekends",
                "Common areas may be crowded"
            ],
            common_facilities=[
                "Hostel gym", "Common room", "Terrace", 
                "Basketball court", "Badminton court"
            ]
        )
    
    def _load_vit_mess_menu_data(self) -> Dict[str, Any]:
        """Load comprehensive VIT mess menu data"""
        return {
            "breakfast": {
                "monday": {
                    "south_indian": ["Idli", "Sambar", "Coconut Chutney", "Upma"],
                    "north_indian": ["Paratha", "Aloo Sabzi", "Curd"],
                    "beverages": ["Tea", "Coffee", "Milk"]
                },
                "tuesday": {
                    "south_indian": ["Dosa", "Sambar", "Tomato Chutney", "Pongal"],
                    "north_indian": ["Poha", "Jalebi", "Curd"],
                    "beverages": ["Tea", "Coffee", "Milk"]
                },
                "wednesday": {
                    "south_indian": ["Uttapam", "Sambar", "Mint Chutney", "Rava Upma"],
                    "north_indian": ["Aloo Paratha", "Pickle", "Curd"],
                    "beverages": ["Tea", "Coffee", "Milk"]
                },
                "thursday": {
                    "south_indian": ["Medu Vada", "Sambar", "Coconut Chutney", "Semiya Upma"],
                    "north_indian": ["Chole Bhature", "Pickle"],
                    "beverages": ["Tea", "Coffee", "Milk"]
                },
                "friday": {
                    "south_indian": ["Masala Dosa", "Sambar", "Tomato Chutney", "Kesari"],
                    "north_indian": ["Rajma", "Rice", "Roti"],
                    "beverages": ["Tea", "Coffee", "Milk"]
                },
                "saturday": {
                    "south_indian": ["Idli", "Vada", "Sambar", "Chutney"],
                    "north_indian": ["Puri", "Aloo Sabzi", "Halwa"],
                    "beverages": ["Tea", "Coffee", "Milk"]
                },
                "sunday": {
                    "south_indian": ["Dosa", "Uttapam", "Sambar", "Multiple Chutneys"],
                    "north_indian": ["Special Paratha", "Paneer Sabzi", "Lassi"],
                    "beverages": ["Tea", "Coffee", "Milk", "Fresh Juice"]
                }
            },
            "lunch": {
                "daily_staples": ["Rice", "Roti", "Dal", "Curd"],
                "monday": {
                    "vegetables": ["Aloo Gobi", "Bhindi Fry"],
                    "special": ["Chicken Curry", "Fish Fry"],
                    "extras": ["Pickle", "Papad"]
                },
                "tuesday": {
                    "vegetables": ["Palak Paneer", "Aloo Jeera"],
                    "special": ["Mutton Curry", "Egg Curry"],
                    "extras": ["Raita", "Pickle"]
                },
                "wednesday": {
                    "vegetables": ["Mixed Veg", "Cabbage Sabzi"],
                    "special": ["Chicken Biryani", "Veg Biryani"],
                    "extras": ["Boiled Egg", "Pickle"]
                },
                "thursday": {
                    "vegetables": ["Baingan Bharta", "Aloo Matar"],
                    "special": ["Fish Curry", "Paneer Butter Masala"],
                    "extras": ["Papad", "Pickle"]
                },
                "friday": {
                    "vegetables": ["Gobi Matar", "Drumstick Sambar"],
                    "special": ["Chicken Fry", "Egg Biryani"],
                    "extras": ["Curd Rice", "Pickle"]
                },
                "saturday": {
                    "vegetables": ["Special Mixed Veg", "Aloo Dum"],
                    "special": ["Mutton Biryani", "Paneer Tikka"],
                    "extras": ["Raita", "Sweet Dish"]
                },
                "sunday": {
                    "vegetables": ["Paneer Makhani", "Aloo Gobi"],
                    "special": ["Special Chicken", "Veg Pulao"],
                    "extras": ["Ice Cream", "Sweet Dish"]
                }
            },
            "dinner": {
                "daily_staples": ["Rice", "Roti", "Dal"],
                "monday": ["Rajma", "Aloo Sabzi", "Curd"],
                "tuesday": ["Chana Masala", "Gobi Sabzi", "Buttermilk"],
                "wednesday": ["Dal Makhani", "Mixed Veg", "Curd"],
                "thursday": ["Sambhar", "Poriyal", "Rasam", "Curd"],
                "friday": ["Paneer Curry", "Aloo Jeera", "Lassi"],
                "saturday": ["Special Dal", "Paneer Sabzi", "Sweet Dish"],
                "sunday": ["Chole", "Aloo Paratha", "Raita"]
            }
        }
    
    def _load_hostel_alternatives(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load hostel-friendly workout alternatives"""
        return {
            "no_gym_access": [
                {
                    "name": "Hostel Room HIIT",
                    "duration": 20,
                    "equipment": "none",
                    "exercises": ["Burpees", "Mountain Climbers", "Jump Squats", "Push-ups"],
                    "noise_level": "low",
                    "space_required": "2x2m"
                },
                {
                    "name": "Terrace Calisthenics",
                    "duration": 30,
                    "equipment": "none", 
                    "exercises": ["Pull-ups (if bar available)", "Dips", "Pistol Squats", "Handstand Practice"],
                    "noise_level": "medium",
                    "space_required": "3x3m"
                },
                {
                    "name": "Corridor Walking Lunges",
                    "duration": 15,
                    "equipment": "none",
                    "exercises": ["Walking Lunges", "Calf Raises", "Wall Push-ups", "Stretching"],
                    "noise_level": "low",
                    "space_required": "corridor"
                }
            ],
            "limited_time": [
                {
                    "name": "Express Morning Routine",
                    "duration": 10,
                    "equipment": "none",
                    "exercises": ["Jumping Jacks", "Push-ups", "Squats", "Plank"],
                    "best_time": "06:00-07:00"
                },
                {
                    "name": "Pre-Class Energizer", 
                    "duration": 5,
                    "equipment": "none",
                    "exercises": ["Arm Circles", "Leg Swings", "Light Stretching"],
                    "best_time": "07:30-07:45"
                },
                {
                    "name": "Study Break Movement",
                    "duration": 8,
                    "equipment": "none", 
                    "exercises": ["Desk Push-ups", "Chair Dips", "Neck Rolls", "Shoulder Shrugs"],
                    "best_time": "any"
                }
            ],
            "weekend_specials": [
                {
                    "name": "Sunday Morning Flow",
                    "duration": 45,
                    "equipment": "yoga_mat",
                    "exercises": ["Sun Salutations", "Warrior Poses", "Balance Poses", "Meditation"],
                    "best_time": "08:00-09:00"
                },
                {
                    "name": "Saturday Strength Circuit",
                    "duration": 60,
                    "equipment": "resistance_bands",
                    "exercises": ["Band Pull-aparts", "Banded Squats", "Resistance Push-ups", "Core Work"],
                    "best_time": "16:00-17:00"
                }
            ]
        }  
  
    def get_weekend_alternatives(self, user_profile: Any = None) -> List[VITOptimization]:
        """Get weekend workout alternatives when gym access is limited"""
        if user_profile is None:
            user_profile = profile_storage.load_profile()
        
        alternatives = []
        
        # Saturday alternatives
        alternatives.append(VITOptimization(
            category="weekend_workout",
            title="Saturday Morning Terrace Session",
            description="Take advantage of cooler morning temperatures and less crowded terrace space for an outdoor calisthenics session.",
            priority="high",
            applicable_days=["saturday"],
            time_constraints={"start": "06:30", "end": "08:00"},
            alternatives=[
                "Common room workout if terrace is occupied",
                "Hostel room HIIT if weather is bad",
                "Basketball court bodyweight exercises"
            ]
        ))
        
        # Sunday alternatives
        alternatives.append(VITOptimization(
            category="weekend_workout", 
            title="Sunday Evening Recovery Session",
            description="Light recovery workout focusing on mobility and stretching to prepare for the upcoming week.",
            priority="medium",
            applicable_days=["sunday"],
            time_constraints={"start": "17:00", "end": "18:30"},
            alternatives=[
                "Yoga flow in hostel room",
                "Walking meditation around campus",
                "Light stretching routine"
            ]
        ))
        
        return alternatives
    
    def optimize_mess_meals_for_fitness(self, day: str, fitness_goal: str = "muscle_gain") -> Dict[str, Any]:
        """Optimize mess meal selections based on fitness goals"""
        day_lower = day.lower()
        
        if day_lower not in self.mess_menu_database["lunch"]:
            return {"error": "Invalid day provided"}
        
        optimization = {
            "day": day,
            "fitness_goal": fitness_goal,
            "recommendations": {},
            "macro_strategy": {},
            "timing_tips": []
        }
        
        # Get day's menu
        breakfast_menu = self.mess_menu_database["breakfast"].get(day_lower, {})
        lunch_menu = self.mess_menu_database["lunch"].get(day_lower, {})
        dinner_menu = self.mess_menu_database["dinner"].get(day_lower, [])
        
        # Optimize based on fitness goal
        if fitness_goal == "muscle_gain":
            optimization["recommendations"] = {
                "breakfast": {
                    "priority_items": ["Eggs (if available)", "Milk", "Paratha"],
                    "avoid": ["Excessive jalebi or sweets"],
                    "additions": "Request extra curd for protein"
                },
                "lunch": {
                    "priority_items": ["Dal (double portion)", "Chicken/Paneer", "Rice"],
                    "avoid": ["Excessive fried items"],
                    "additions": "Extra dal and curd for protein"
                },
                "dinner": {
                    "priority_items": ["Dal", "Paneer dishes", "Roti"],
                    "avoid": ["Heavy rice portions late at night"],
                    "additions": "Focus on protein-rich items"
                }
            }
            
            optimization["macro_strategy"] = {
                "protein_focus": "Aim for dal + paneer/chicken in each meal",
                "carb_timing": "More carbs around workout times",
                "fat_sources": "Moderate ghee and oil from cooking"
            }
            
        elif fitness_goal == "recomposition":
            optimization["recommendations"] = {
                "breakfast": {
                    "priority_items": ["Idli/Dosa", "Sambar", "Limited sweet items"],
                    "avoid": ["Excessive oil-based items"],
                    "additions": "Extra sambar for protein"
                },
                "lunch": {
                    "priority_items": ["Vegetables", "Dal", "Moderate rice"],
                    "avoid": ["Fried items", "Excessive rice"],
                    "additions": "Load up on vegetables"
                },
                "dinner": {
                    "priority_items": ["Vegetables", "Dal", "Roti over rice"],
                    "avoid": ["Late heavy meals"],
                    "additions": "Light but protein-rich"
                }
            }
            
            optimization["macro_strategy"] = {
                "protein_focus": "Maintain protein while reducing overall calories",
                "carb_timing": "Carbs mainly around workouts",
                "fat_sources": "Minimal added fats"
            }
        
        # Add timing tips
        optimization["timing_tips"] = [
            "Eat breakfast within 1 hour of waking",
            "Pre-workout: Light meal 1-2 hours before",
            "Post-workout: Protein-rich meal within 30 minutes",
            "Dinner: Finish 3 hours before sleep"
        ]
        
        return optimization
    
    def handle_fixed_timing_constraints(self, preferred_workout_time: str, class_schedule: List[str]) -> Dict[str, Any]:
        """Handle fixed timing constraints for workouts around class schedule"""
        constraints = {
            "available_slots": [],
            "optimal_times": [],
            "backup_options": [],
            "considerations": []
        }
        
        # Parse class schedule
        busy_periods = []
        for period in class_schedule:
            if "-" in period:
                start, end = period.split("-")
                busy_periods.append((start, end))
        
        # Define potential workout slots
        all_slots = [
            ("06:00", "07:30", "Early Morning"),
            ("07:30", "08:00", "Pre-Class"),
            ("12:00", "13:00", "Lunch Break"),
            ("17:00", "19:00", "Evening"),
            ("19:00", "21:00", "Post-Dinner"),
            ("21:00", "22:00", "Night")
        ]
        
        # Check availability
        for start, end, label in all_slots:
            is_available = True
            for busy_start, busy_end in busy_periods:
                if self._times_overlap(start, end, busy_start, busy_end):
                    is_available = False
                    break
            
            if is_available:
                constraints["available_slots"].append({
                    "time": f"{start}-{end}",
                    "label": label,
                    "duration_minutes": self._calculate_duration(start, end)
                })
        
        # Determine optimal times based on preferences
        if preferred_workout_time == "morning":
            constraints["optimal_times"] = [slot for slot in constraints["available_slots"] 
                                         if "Morning" in slot["label"] or "Pre-Class" in slot["label"]]
        elif preferred_workout_time == "evening":
            constraints["optimal_times"] = [slot for slot in constraints["available_slots"]
                                         if "Evening" in slot["label"] or "Post-Dinner" in slot["label"]]
        
        # Add considerations
        constraints["considerations"] = [
            "Avoid workouts immediately after heavy meals",
            "Allow 30 minutes buffer before classes",
            "Consider mess timings for pre/post workout nutrition",
            "Weekend schedule may be different"
        ]
        
        return constraints
    
    def _times_overlap(self, start1: str, end1: str, start2: str, end2: str) -> bool:
        """Check if two time periods overlap"""
        def time_to_minutes(time_str: str) -> int:
            hours, minutes = map(int, time_str.split(":"))
            return hours * 60 + minutes
        
        start1_min = time_to_minutes(start1)
        end1_min = time_to_minutes(end1)
        start2_min = time_to_minutes(start2)
        end2_min = time_to_minutes(end2)
        
        return not (end1_min <= start2_min or end2_min <= start1_min)
    
    def _calculate_duration(self, start: str, end: str) -> int:
        """Calculate duration in minutes between two times"""
        def time_to_minutes(time_str: str) -> int:
            hours, minutes = map(int, time_str.split(":"))
            return hours * 60 + minutes
        
        return time_to_minutes(end) - time_to_minutes(start)
    
    def get_progression_recommendations(self, success_rate: float, current_level: str) -> Dict[str, Any]:
        """Implement progression logic based on 80% success rate"""
        recommendations = {
            "current_performance": success_rate,
            "progression_status": "",
            "next_steps": [],
            "timeline": "",
            "focus_areas": []
        }
        
        if success_rate >= 0.8:  # 80% success rate
            recommendations["progression_status"] = "ready_for_advancement"
            recommendations["next_steps"] = [
                "Increase exercise difficulty",
                "Add more challenging variations",
                "Increase workout duration by 5-10 minutes",
                "Add new exercise categories"
            ]
            recommendations["timeline"] = "Advance immediately"
            
        elif success_rate >= 0.6:  # 60-79% success rate
            recommendations["progression_status"] = "maintain_current_level"
            recommendations["next_steps"] = [
                "Continue current routine for 1-2 more weeks",
                "Focus on consistency over intensity",
                "Perfect form on current exercises",
                "Gradually increase reps/duration"
            ]
            recommendations["timeline"] = "Re-evaluate in 1-2 weeks"
            
        else:  # Below 60% success rate
            recommendations["progression_status"] = "need_adjustment"
            recommendations["next_steps"] = [
                "Reduce workout intensity",
                "Focus on easier exercise variations",
                "Improve consistency first",
                "Consider reducing workout frequency temporarily"
            ]
            recommendations["timeline"] = "Focus on consistency for 2-3 weeks"
            recommendations["focus_areas"] = [
                "Time management",
                "Exercise form",
                "Recovery and rest",
                "Motivation and goal setting"
            ]
        
        return recommendations
    
    def get_hostel_lifestyle_tips(self, user_profile: Any = None) -> List[Dict[str, Any]]:
        """Get VIT hostel-specific lifestyle coaching tips"""
        tips = [
            {
                "category": "Time Management",
                "title": "Optimize Your Class-Gym Schedule",
                "description": "Plan workouts during natural breaks in your class schedule. Early morning (6-7 AM) and evening (5-7 PM) are typically the best windows.",
                "priority": "high",
                "implementation": [
                    "Set workout clothes out the night before",
                    "Use class breaks for quick movement sessions",
                    "Batch similar activities together"
                ]
            },
            {
                "category": "Nutrition",
                "title": "Master the Mess Menu Strategy",
                "description": "Learn to optimize your mess meals by understanding the weekly menu pattern and making smart choices within available options.",
                "priority": "high",
                "implementation": [
                    "Always choose dal for protein",
                    "Load up on vegetables when available",
                    "Time your meals around workouts",
                    "Stay hydrated between mess timings"
                ]
            },
            {
                "category": "Space Utilization",
                "title": "Maximize Limited Space",
                "description": "Make the most of your hostel room and common areas for effective workouts without disturbing others.",
                "priority": "medium",
                "implementation": [
                    "Use terrace during off-peak hours",
                    "Invest in resistance bands for room workouts",
                    "Find workout buddies to share space",
                    "Respect quiet hours (10 PM - 6 AM)"
                ]
            },
            {
                "category": "Social Fitness",
                "title": "Build a Hostel Fitness Community",
                "description": "Leverage the social aspect of hostel life to stay motivated and accountable with your fitness goals.",
                "priority": "medium",
                "implementation": [
                    "Form workout groups with floormates",
                    "Share healthy mess meal strategies",
                    "Create friendly fitness challenges",
                    "Support each other's goals"
                ]
            },
            {
                "category": "Recovery",
                "title": "Optimize Sleep in Hostel Environment",
                "description": "Maintain good sleep hygiene despite the challenges of shared living spaces and academic stress.",
                "priority": "high",
                "implementation": [
                    "Use earplugs and eye masks",
                    "Establish a consistent sleep schedule",
                    "Avoid screens 1 hour before bed",
                    "Create a relaxing bedtime routine"
                ]
            },
            {
                "category": "Stress Management",
                "title": "Balance Academics and Fitness",
                "description": "Use fitness as a tool to manage academic stress rather than seeing it as additional pressure.",
                "priority": "medium",
                "implementation": [
                    "Use exercise as study breaks",
                    "Practice stress-relief techniques",
                    "Set realistic fitness goals during exams",
                    "Remember: consistency over perfection"
                ]
            }
        ]
        
        return tips
    
    def get_comprehensive_vit_optimization(self, user_profile: Any = None) -> Dict[str, Any]:
        """Get comprehensive VIT hostel optimization recommendations"""
        if user_profile is None:
            user_profile = profile_storage.load_profile()
        
        today = datetime.now().strftime('%A').lower()
        fitness_goal = getattr(user_profile, 'fitness_goal', 'general_fitness') if user_profile else 'general_fitness'
        
        optimization = {
            "generated_at": datetime.now().isoformat(),
            "hostel_constraints": self.vit_constraints,
            "today_mess_optimization": self.optimize_mess_meals_for_fitness(today, fitness_goal),
            "weekend_alternatives": self.get_weekend_alternatives(user_profile),
            "lifestyle_tips": self.get_hostel_lifestyle_tips(user_profile),
            "timing_optimization": self.handle_fixed_timing_constraints(
                getattr(user_profile, 'preferred_workout_time', 'evening') if user_profile else 'evening',
                self.vit_constraints.class_schedule.get(today, [])
            ),
            "progression_guidance": self.get_progression_recommendations(0.75, 'intermediate'),  # Sample data
            "vit_specific_features": {
                "mess_menu_integration": True,
                "hostel_workout_alternatives": True,
                "class_schedule_optimization": True,
                "weekend_adaptations": True,
                "social_fitness_features": True
            }
        }
        
        return optimization

# Global service instance
vit_optimization_service = VITOptimizationService()