"""
Calisthenics Coach Pro - Analytics Service
Comprehensive analytics and visualization suite with advanced metrics
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date, timedelta
from dataclasses import dataclass
import json
import qrcode
from io import BytesIO
import base64

from utils.storage import profile_storage

@dataclass
class AnalyticsData:
    """Analytics data structure"""
    weight_data: List[Dict[str, Any]]
    protein_data: List[Dict[str, Any]]
    workout_data: List[Dict[str, Any]]
    form_data: List[Dict[str, Any]]
    nutrition_data: List[Dict[str, Any]]
    
class AnalyticsService:
    """Comprehensive analytics service with advanced visualizations"""
    
    def __init__(self):
        self.colors = {
            'primary': '#00D4AA',
            'secondary': '#4ECDC4',
            'accent': '#FF6B6B',
            'warning': '#FFD700',
            'success': '#96CEB4',
            'background': '#1a1a1a'
        }
    
    def generate_weight_trend_data(self, days: int = 90) -> List[Dict[str, Any]]:
        """Generate weight trend data with goal projections"""
        user_profile = profile_storage.load_profile()
        
        if not user_profile:
            return []
        
        current_weight = getattr(user_profile, 'weight', 70.0)
        target_weight = getattr(user_profile, 'target_weight', current_weight)
        fitness_goal = getattr(user_profile, 'fitness_goal', 'general_fitness')
        
        # Generate realistic weight progression
        weight_data = []
        start_date = date.today() - timedelta(days=days)
        
        # Weight change rate based on goal
        if fitness_goal == 'muscle_gain':
            weekly_change = 0.2  # 0.2kg per week
        elif fitness_goal == 'recomposition':
            weekly_change = -0.1  # Slight decrease
        else:
            weekly_change = 0.0  # Maintenance
        
        for i in range(days + 1):
            current_date = start_date + timedelta(days=i)
            weeks_passed = i / 7
            
            # Add some realistic variation
            variation = np.random.normal(0, 0.3)
            projected_weight = current_weight + (weekly_change * weeks_passed) + variation
            
            # Ensure realistic bounds
            projected_weight = max(40, min(150, projected_weight))
            
            weight_data.append({
                'date': current_date.isoformat(),
                'weight': round(projected_weight, 1),
                'target': target_weight,
                'goal': fitness_goal,
                'trend': 'increasing' if weekly_change > 0 else 'decreasing' if weekly_change < 0 else 'stable'
            })
        
        return weight_data
    
    def generate_protein_adherence_data(self, days: int = 30) -> List[Dict[str, Any]]:
        """Generate protein adherence data for speedometer gauges"""
        user_profile = profile_storage.load_profile()
        
        if not user_profile:
            return []
        
        weight = getattr(user_profile, 'weight', 70.0)
        target_protein_per_kg = getattr(user_profile, 'target_protein_per_kg', 2.0)
        daily_protein_target = weight * target_protein_per_kg
        
        protein_data = []
        start_date = date.today() - timedelta(days=days)
        
        for i in range(days + 1):
            current_date = start_date + timedelta(days=i)
            
            # Simulate protein intake with realistic patterns
            base_adherence = 0.75  # 75% base adherence
            weekend_factor = 0.9 if current_date.weekday() < 5 else 0.6  # Lower on weekends
            random_factor = np.random.uniform(0.7, 1.2)
            
            adherence = base_adherence * weekend_factor * random_factor
            actual_protein = daily_protein_target * adherence
            
            protein_data.append({
                'date': current_date.isoformat(),
                'target_protein': daily_protein_target,
                'actual_protein': round(actual_protein, 1),
                'adherence_percentage': round(adherence * 100, 1),
                'day_of_week': current_date.strftime('%A')
            })
        
        return protein_data
    
    def generate_workout_intensity_data(self, days: int = 60) -> List[Dict[str, Any]]:
        """Generate workout intensity scatter plot data"""
        workout_data = []
        start_date = date.today() - timedelta(days=days)
        
        # Simulate workout sessions
        workout_frequency = 0.6  # 60% chance of workout per day
        
        for i in range(days + 1):
            current_date = start_date + timedelta(days=i)
            
            if np.random.random() < workout_frequency:
                # Generate workout metrics
                duration = np.random.normal(45, 15)  # Average 45 min, std 15
                duration = max(15, min(90, duration))  # Clamp between 15-90 min
                
                # Intensity based on duration (longer workouts tend to be less intense)
                base_intensity = max(1, 10 - (duration - 30) / 10)
                intensity = np.random.normal(base_intensity, 1.5)
                intensity = max(1, min(10, intensity))
                
                # Volume calculation (reps * sets approximation)
                volume = duration * intensity * np.random.uniform(0.8, 1.2)
                
                # Consistency score (how regular workouts are)
                days_since_last = i - max([j for j in range(i) if np.random.random() < workout_frequency] + [0])
                consistency = max(0, 10 - days_since_last)
                
                workout_data.append({
                    'date': current_date.isoformat(),
                    'duration_minutes': round(duration, 1),
                    'intensity': round(intensity, 1),
                    'volume': round(volume, 1),
                    'consistency': round(consistency, 1),
                    'workout_type': np.random.choice(['Push', 'Pull', 'Legs', 'Core', 'Full Body']),
                    'completed': True
                })
        
        return workout_data
    
    def generate_physique_projection_data(self, weeks: int = 12) -> Dict[str, Any]:
        """Generate 12-week physique projection visualization data"""
        user_profile = profile_storage.load_profile()
        
        if not user_profile:
            return {}
        
        current_weight = getattr(user_profile, 'weight', 70.0)
        fitness_goal = getattr(user_profile, 'fitness_goal', 'general_fitness')
        experience_level = getattr(user_profile, 'experience_level', 'beginner')
        
        # Projection parameters based on goal and experience
        projection_params = {
            'muscle_gain': {
                'beginner': {'muscle_gain_per_week': 0.15, 'fat_loss_per_week': 0.05},
                'intermediate': {'muscle_gain_per_week': 0.10, 'fat_loss_per_week': 0.03},
                'advanced': {'muscle_gain_per_week': 0.05, 'fat_loss_per_week': 0.02}
            },
            'recomposition': {
                'beginner': {'muscle_gain_per_week': 0.10, 'fat_loss_per_week': 0.15},
                'intermediate': {'muscle_gain_per_week': 0.08, 'fat_loss_per_week': 0.12},
                'advanced': {'muscle_gain_per_week': 0.05, 'fat_loss_per_week': 0.08}
            },
            'general_fitness': {
                'beginner': {'muscle_gain_per_week': 0.08, 'fat_loss_per_week': 0.08},
                'intermediate': {'muscle_gain_per_week': 0.05, 'fat_loss_per_week': 0.05},
                'advanced': {'muscle_gain_per_week': 0.03, 'fat_loss_per_week': 0.03}
            }
        }
        
        params = projection_params.get(fitness_goal, projection_params['general_fitness']).get(experience_level, projection_params['general_fitness']['beginner'])
        
        # Current body composition estimates (simplified)
        current_body_fat_pct = 15.0  # Default estimate
        current_muscle_mass = current_weight * (1 - current_body_fat_pct / 100)
        current_fat_mass = current_weight * (current_body_fat_pct / 100)
        
        projection_data = []
        
        for week in range(weeks + 1):
            # Calculate projected changes
            muscle_gain = params['muscle_gain_per_week'] * week
            fat_loss = params['fat_loss_per_week'] * week
            
            projected_muscle = current_muscle_mass + muscle_gain
            projected_fat = max(current_fat_mass - fat_loss, current_weight * 0.05)  # Minimum 5% body fat
            projected_weight = projected_muscle + projected_fat
            projected_body_fat_pct = (projected_fat / projected_weight) * 100
            
            projection_data.append({
                'week': week,
                'weight': round(projected_weight, 1),
                'muscle_mass': round(projected_muscle, 1),
                'fat_mass': round(projected_fat, 1),
                'body_fat_percentage': round(projected_body_fat_pct, 1),
                'muscle_gain': round(muscle_gain, 1),
                'fat_loss': round(fat_loss, 1)
            })
        
        return {
            'projections': projection_data,
            'goal': fitness_goal,
            'experience': experience_level,
            'parameters': params
        }
    
    def generate_qr_code_for_workout(self, workout_data: Dict[str, Any]) -> str:
        """Generate QR code for workout plan sharing"""
        try:
            # Create workout share URL/data
            share_data = {
                'type': 'workout_plan',
                'name': workout_data.get('name', 'Custom Workout'),
                'exercises': workout_data.get('exercises', []),
                'duration': workout_data.get('duration_minutes', 45),
                'difficulty': workout_data.get('difficulty', 'intermediate'),
                'app': 'Calisthenics Coach Pro',
                'created': datetime.now().isoformat()
            }
            
            # Convert to JSON string
            qr_data = json.dumps(share_data)
            
            # Generate QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # Create QR code image
            qr_image = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64 for display
            buffer = BytesIO()
            qr_image.save(buffer, format='PNG')
            qr_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            return qr_base64
            
        except Exception as e:
            st.error(f"Failed to generate QR code: {str(e)}")
            return ""
    
    def calculate_workout_consistency_score(self, workout_data: List[Dict[str, Any]]) -> float:
        """Calculate workout consistency score (0-100)"""
        if not workout_data:
            return 0.0
        
        # Sort by date
        sorted_workouts = sorted(workout_data, key=lambda x: x['date'])
        
        # Calculate consistency metrics
        total_days = (datetime.fromisoformat(sorted_workouts[-1]['date']) - 
                     datetime.fromisoformat(sorted_workouts[0]['date'])).days + 1
        
        workout_days = len(sorted_workouts)
        frequency_score = min(100, (workout_days / total_days) * 100 * 2)  # Target 50% frequency
        
        # Calculate regularity (how evenly spaced workouts are)
        if len(sorted_workouts) > 1:
            gaps = []
            for i in range(1, len(sorted_workouts)):
                prev_date = datetime.fromisoformat(sorted_workouts[i-1]['date'])
                curr_date = datetime.fromisoformat(sorted_workouts[i]['date'])
                gap = (curr_date - prev_date).days
                gaps.append(gap)
            
            # Ideal gap is 1-2 days
            regularity_score = 100 - (np.std(gaps) * 10)  # Penalize irregular gaps
            regularity_score = max(0, min(100, regularity_score))
        else:
            regularity_score = 50
        
        # Combine scores
        consistency_score = (frequency_score * 0.7) + (regularity_score * 0.3)
        return round(consistency_score, 1)
    
    def get_nutrition_insights(self, nutrition_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate nutrition insights and recommendations"""
        if not nutrition_data:
            return {}
        
        # Calculate averages
        avg_protein = np.mean([entry['actual_protein'] for entry in nutrition_data])
        avg_adherence = np.mean([entry['adherence_percentage'] for entry in nutrition_data])
        
        # Identify patterns
        weekday_adherence = np.mean([entry['adherence_percentage'] for entry in nutrition_data 
                                   if entry['day_of_week'] not in ['Saturday', 'Sunday']])
        weekend_adherence = np.mean([entry['adherence_percentage'] for entry in nutrition_data 
                                   if entry['day_of_week'] in ['Saturday', 'Sunday']])
        
        # Generate insights
        insights = {
            'average_protein': round(avg_protein, 1),
            'average_adherence': round(avg_adherence, 1),
            'weekday_adherence': round(weekday_adherence, 1),
            'weekend_adherence': round(weekend_adherence, 1),
            'consistency_rating': 'High' if avg_adherence >= 80 else 'Medium' if avg_adherence >= 60 else 'Low',
            'recommendations': []
        }
        
        # Generate recommendations
        if avg_adherence < 70:
            insights['recommendations'].append("Focus on meal planning to improve protein consistency")
        
        if weekend_adherence < weekday_adherence - 10:
            insights['recommendations'].append("Pay extra attention to weekend nutrition")
        
        if avg_protein < 100:
            insights['recommendations'].append("Consider adding protein-rich snacks between meals")
        
        return insights
    
    def generate_comprehensive_report(self) -> Dict[str, Any]:
        """Generate comprehensive analytics report"""
        # Generate all data
        weight_data = self.generate_weight_trend_data(90)
        protein_data = self.generate_protein_adherence_data(30)
        workout_data = self.generate_workout_intensity_data(60)
        physique_projection = self.generate_physique_projection_data(12)
        
        # Calculate derived metrics
        consistency_score = self.calculate_workout_consistency_score(workout_data)
        nutrition_insights = self.get_nutrition_insights(protein_data)
        
        # Compile report
        report = {
            'generated_at': datetime.now().isoformat(),
            'weight_trends': {
                'data': weight_data,
                'current_weight': weight_data[-1]['weight'] if weight_data else 0,
                'weight_change_30d': weight_data[-1]['weight'] - weight_data[-30]['weight'] if len(weight_data) >= 30 else 0,
                'trend_direction': weight_data[-1]['trend'] if weight_data else 'stable'
            },
            'protein_adherence': {
                'data': protein_data,
                'insights': nutrition_insights
            },
            'workout_analysis': {
                'data': workout_data,
                'consistency_score': consistency_score,
                'total_workouts': len(workout_data),
                'avg_duration': np.mean([w['duration_minutes'] for w in workout_data]) if workout_data else 0,
                'avg_intensity': np.mean([w['intensity'] for w in workout_data]) if workout_data else 0
            },
            'physique_projection': physique_projection,
            'summary_metrics': {
                'overall_progress_score': round((consistency_score + nutrition_insights.get('average_adherence', 0)) / 2, 1),
                'areas_for_improvement': self._identify_improvement_areas(consistency_score, nutrition_insights),
                'achievements': self._identify_achievements(consistency_score, nutrition_insights, workout_data)
            }
        }
        
        return report
    
    def _identify_improvement_areas(self, consistency_score: float, nutrition_insights: Dict[str, Any]) -> List[str]:
        """Identify areas for improvement"""
        areas = []
        
        if consistency_score < 70:
            areas.append("Workout consistency")
        
        if nutrition_insights.get('average_adherence', 0) < 70:
            areas.append("Protein intake consistency")
        
        if nutrition_insights.get('weekend_adherence', 0) < nutrition_insights.get('weekday_adherence', 0) - 15:
            areas.append("Weekend nutrition discipline")
        
        return areas
    
    def _identify_achievements(self, consistency_score: float, nutrition_insights: Dict[str, Any], workout_data: List[Dict]) -> List[str]:
        """Identify user achievements"""
        achievements = []
        
        if consistency_score >= 80:
            achievements.append("Excellent workout consistency")
        
        if nutrition_insights.get('average_adherence', 0) >= 80:
            achievements.append("Strong nutrition discipline")
        
        if len(workout_data) >= 30:
            achievements.append("Committed to regular training")
        
        return achievements

# Global service instance
analytics_service = AnalyticsService()