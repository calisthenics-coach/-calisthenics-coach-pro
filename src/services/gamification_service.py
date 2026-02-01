"""
Calisthenics Coach Pro - Gamification Service
Comprehensive gamification engine with achievements, streaks, and social features
"""

import streamlit as st
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, date, timedelta
from enum import Enum
import json
import random

from utils.storage import profile_storage

class BadgeType(Enum):
    STREAK = "streak"
    WORKOUT = "workout"
    NUTRITION = "nutrition"
    FORM = "form"
    MILESTONE = "milestone"
    SPECIAL = "special"

class BadgeRarity(Enum):
    COMMON = "common"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"

@dataclass
class Badge:
    """Achievement badge data model"""
    badge_id: str
    name: str
    description: str
    icon: str
    badge_type: BadgeType
    rarity: BadgeRarity
    requirement: Dict[str, Any]
    points: int
    unlocked: bool = False
    unlocked_date: Optional[str] = None
    progress: float = 0.0  # 0.0 to 1.0

@dataclass
class UserStats:
    """User statistics for gamification"""
    # Streak tracking
    current_login_streak: int = 0
    longest_login_streak: int = 0
    current_workout_streak: int = 0
    longest_workout_streak: int = 0
    current_nutrition_streak: int = 0
    longest_nutrition_streak: int = 0
    
    # Workout stats
    total_workouts: int = 0
    total_workout_minutes: int = 0
    total_reps: int = 0
    total_good_reps: int = 0
    favorite_exercise: str = ""
    
    # Nutrition stats
    total_meals_logged: int = 0
    total_calories_tracked: int = 0
    total_protein_grams: int = 0
    nutrition_goals_hit: int = 0
    
    # Form stats
    total_form_sessions: int = 0
    average_form_score: float = 0.0
    best_form_score: float = 0.0
    form_improvements: int = 0
    
    # Social stats
    workouts_shared: int = 0
    badges_earned: int = 0
    total_points: int = 0
    level: int = 1
    
    # Dates
    first_login: Optional[str] = None
    last_login: Optional[str] = None
    last_workout: Optional[str] = None
    last_nutrition_log: Optional[str] = None

@dataclass
class LeaderboardEntry:
    """Leaderboard entry data"""
    user_id: str
    username: str  # Anonymous like "VIT_Warrior_123"
    total_points: int
    level: int
    badges_count: int
    current_streak: int
    rank: int

class GamificationService:
    """Comprehensive gamification service"""
    
    def __init__(self):
        self.badges_database = self._initialize_badges_database()
        self.level_thresholds = self._initialize_level_system()
        self.achievement_sounds = {
            'badge_unlock': '🎉',
            'level_up': '🎊',
            'streak_milestone': '🔥',
            'personal_record': '🏆'
        }
    
    def _initialize_badges_database(self) -> Dict[str, Badge]:
        """Initialize comprehensive badge system"""
        badges = {}
        
        # Streak Badges
        streak_badges = [
            Badge("login_streak_3", "Early Bird", "Login 3 days in a row", "🌅", 
                  BadgeType.STREAK, BadgeRarity.COMMON, {"login_streak": 3}, 50),
            Badge("login_streak_7", "Week Warrior", "Login 7 days in a row", "📅", 
                  BadgeType.STREAK, BadgeRarity.COMMON, {"login_streak": 7}, 100),
            Badge("login_streak_30", "Monthly Master", "Login 30 days in a row", "🗓️", 
                  BadgeType.STREAK, BadgeRarity.RARE, {"login_streak": 30}, 500),
            Badge("login_streak_100", "Century Streak", "Login 100 days in a row", "💯", 
                  BadgeType.STREAK, BadgeRarity.LEGENDARY, {"login_streak": 100}, 2000),
            
            Badge("workout_streak_5", "Consistency King", "Workout 5 days in a row", "👑", 
                  BadgeType.STREAK, BadgeRarity.COMMON, {"workout_streak": 5}, 75),
            Badge("workout_streak_14", "Two Week Wonder", "Workout 14 days in a row", "🔥", 
                  BadgeType.STREAK, BadgeRarity.RARE, {"workout_streak": 14}, 300),
            Badge("workout_streak_30", "Iron Will", "Workout 30 days in a row", "🛡️", 
                  BadgeType.STREAK, BadgeRarity.EPIC, {"workout_streak": 30}, 1000),
        ]
        
        # Workout Badges
        workout_badges = [
            Badge("first_workout", "Getting Started", "Complete your first workout", "🚀", 
                  BadgeType.WORKOUT, BadgeRarity.COMMON, {"workouts": 1}, 25),
            Badge("workout_10", "Dedicated", "Complete 10 workouts", "💪", 
                  BadgeType.WORKOUT, BadgeRarity.COMMON, {"workouts": 10}, 100),
            Badge("workout_50", "Committed", "Complete 50 workouts", "🏋️", 
                  BadgeType.WORKOUT, BadgeRarity.RARE, {"workouts": 50}, 500),
            Badge("workout_100", "Centurion", "Complete 100 workouts", "🏛️", 
                  BadgeType.WORKOUT, BadgeRarity.EPIC, {"workouts": 100}, 1000),
            Badge("workout_365", "Year Round", "Complete 365 workouts", "🌍", 
                  BadgeType.WORKOUT, BadgeRarity.LEGENDARY, {"workouts": 365}, 5000),
            
            Badge("push_up_master", "Push-up Pro", "Complete 1000 push-ups", "👐", 
                  BadgeType.WORKOUT, BadgeRarity.RARE, {"push_ups": 1000}, 400),
            Badge("pull_up_hero", "Pull-up Hero", "Complete 500 pull-ups", "🤏", 
                  BadgeType.WORKOUT, BadgeRarity.EPIC, {"pull_ups": 500}, 800),
            Badge("squat_champion", "Squat Champion", "Complete 2000 squats", "🦵", 
                  BadgeType.WORKOUT, BadgeRarity.RARE, {"squats": 2000}, 600),
            
            Badge("early_bird", "5AM Club", "Complete 10 workouts before 6 AM", "🌅", 
                  BadgeType.WORKOUT, BadgeRarity.RARE, {"early_workouts": 10}, 300),
            Badge("night_owl", "Night Warrior", "Complete 10 workouts after 9 PM", "🌙", 
                  BadgeType.WORKOUT, BadgeRarity.RARE, {"late_workouts": 10}, 300),
        ]
        
        # Nutrition Badges
        nutrition_badges = [
            Badge("first_meal", "Nutrition Newbie", "Log your first meal", "🍽️", 
                  BadgeType.NUTRITION, BadgeRarity.COMMON, {"meals": 1}, 25),
            Badge("protein_goal", "Protein Power", "Hit protein goal 7 days in a row", "🥚", 
                  BadgeType.NUTRITION, BadgeRarity.COMMON, {"protein_streak": 7}, 150),
            Badge("balanced_week", "Balanced Eater", "Hit all macro goals for a week", "⚖️", 
                  BadgeType.NUTRITION, BadgeRarity.RARE, {"balanced_days": 7}, 400),
            Badge("meal_prep", "Prep Master", "Log 21 meals in a week", "📋", 
                  BadgeType.NUTRITION, BadgeRarity.RARE, {"weekly_meals": 21}, 300),
            Badge("hydration_hero", "Hydration Hero", "Track water for 30 days", "💧", 
                  BadgeType.NUTRITION, BadgeRarity.EPIC, {"hydration_days": 30}, 500),
        ]
        
        # Form Badges
        form_badges = [
            Badge("perfect_form", "Form Perfectionist", "Achieve 95+ form score", "✨", 
                  BadgeType.FORM, BadgeRarity.RARE, {"form_score": 95}, 200),
            Badge("form_consistency", "Consistent Form", "Maintain 80+ form for 10 sessions", "📐", 
                  BadgeType.FORM, BadgeRarity.RARE, {"consistent_form": 10}, 350),
            Badge("form_improvement", "Form Improver", "Improve form score by 20 points", "📈", 
                  BadgeType.FORM, BadgeRarity.COMMON, {"form_improvement": 20}, 100),
            Badge("rep_accuracy", "Rep Master", "Achieve 90% rep accuracy", "🎯", 
                  BadgeType.FORM, BadgeRarity.EPIC, {"rep_accuracy": 90}, 600),
        ]
        
        # Milestone Badges
        milestone_badges = [
            Badge("first_week", "First Week", "Use the app for 7 days", "📅", 
                  BadgeType.MILESTONE, BadgeRarity.COMMON, {"days_active": 7}, 100),
            Badge("first_month", "Monthly Milestone", "Use the app for 30 days", "🗓️", 
                  BadgeType.MILESTONE, BadgeRarity.RARE, {"days_active": 30}, 300),
            Badge("level_5", "Rising Star", "Reach level 5", "⭐", 
                  BadgeType.MILESTONE, BadgeRarity.COMMON, {"level": 5}, 200),
            Badge("level_10", "Fitness Enthusiast", "Reach level 10", "🌟", 
                  BadgeType.MILESTONE, BadgeRarity.RARE, {"level": 10}, 500),
            Badge("level_25", "Calisthenics Master", "Reach level 25", "👑", 
                  BadgeType.MILESTONE, BadgeRarity.LEGENDARY, {"level": 25}, 2500),
        ]
        
        # Special Badges
        special_badges = [
            Badge("vit_pride", "VIT Pride", "Complete profile with VIT hostel info", "🏫", 
                  BadgeType.SPECIAL, BadgeRarity.COMMON, {"vit_profile": True}, 50),
            Badge("social_sharer", "Social Butterfly", "Share 5 workout achievements", "📱", 
                  BadgeType.SPECIAL, BadgeRarity.COMMON, {"shares": 5}, 100),
            Badge("feedback_hero", "Feedback Hero", "Provide app feedback", "💬", 
                  BadgeType.SPECIAL, BadgeRarity.RARE, {"feedback": True}, 200),
            Badge("beta_tester", "Beta Tester", "Use app during beta period", "🧪", 
                  BadgeType.SPECIAL, BadgeRarity.EPIC, {"beta": True}, 500),
            Badge("new_year", "New Year, New Me", "Start fitness journey in January", "🎊", 
                  BadgeType.SPECIAL, BadgeRarity.RARE, {"new_year": True}, 300),
        ]
        
        # Combine all badges
        all_badges = (streak_badges + workout_badges + nutrition_badges + 
                     form_badges + milestone_badges + special_badges)
        
        for badge in all_badges:
            badges[badge.badge_id] = badge
        
        return badges
    
    def _initialize_level_system(self) -> Dict[int, int]:
        """Initialize level system with point thresholds"""
        levels = {}
        base_points = 100
        
        for level in range(1, 101):  # Levels 1-100
            if level == 1:
                levels[level] = 0
            else:
                # Exponential growth with some variation
                multiplier = 1.15 ** (level - 1)
                levels[level] = int(base_points * multiplier)
        
        return levels
    
    def get_user_stats(self) -> UserStats:
        """Get current user statistics"""
        stats_data = st.session_state.get('user_stats', {})
        
        if not stats_data:
            # Initialize new user stats
            stats = UserStats()
            stats.first_login = datetime.now().isoformat()
            stats.last_login = datetime.now().isoformat()
            self.save_user_stats(stats)
            return stats
        
        return UserStats(**stats_data)
    
    def save_user_stats(self, stats: UserStats):
        """Save user statistics"""
        st.session_state.user_stats = asdict(stats)
    
    def update_login_streak(self):
        """Update login streak based on current date"""
        stats = self.get_user_stats()
        today = date.today()
        
        if stats.last_login:
            last_login_date = datetime.fromisoformat(stats.last_login).date()
            days_diff = (today - last_login_date).days
            
            if days_diff == 1:
                # Consecutive day
                stats.current_login_streak += 1
                stats.longest_login_streak = max(stats.longest_login_streak, stats.current_login_streak)
            elif days_diff > 1:
                # Streak broken
                stats.current_login_streak = 1
        else:
            stats.current_login_streak = 1
        
        stats.last_login = datetime.now().isoformat()
        self.save_user_stats(stats)
        
        # Check for streak achievements
        self.check_achievements(stats)
    
    def log_workout_completion(self, workout_data: Dict[str, Any]):
        """Log workout completion and update stats"""
        stats = self.get_user_stats()
        today = date.today()
        
        # Update workout stats
        stats.total_workouts += 1
        stats.total_workout_minutes += workout_data.get('duration_minutes', 0)
        stats.total_reps += workout_data.get('total_reps', 0)
        stats.total_good_reps += workout_data.get('good_reps', 0)
        
        # Update workout streak
        if stats.last_workout:
            last_workout_date = datetime.fromisoformat(stats.last_workout).date()
            days_diff = (today - last_workout_date).days
            
            if days_diff <= 1:
                if days_diff == 1:
                    stats.current_workout_streak += 1
                stats.longest_workout_streak = max(stats.longest_workout_streak, stats.current_workout_streak)
            else:
                stats.current_workout_streak = 1
        else:
            stats.current_workout_streak = 1
        
        stats.last_workout = datetime.now().isoformat()
        
        # Update level and points
        points_earned = self.calculate_workout_points(workout_data)
        stats.total_points += points_earned
        stats.level = self.calculate_level(stats.total_points)
        
        self.save_user_stats(stats)
        self.check_achievements(stats)
        
        return points_earned
    
    def log_nutrition_entry(self, nutrition_data: Dict[str, Any]):
        """Log nutrition entry and update stats"""
        stats = self.get_user_stats()
        today = date.today()
        
        # Update nutrition stats
        stats.total_meals_logged += 1
        stats.total_calories_tracked += nutrition_data.get('calories', 0)
        stats.total_protein_grams += nutrition_data.get('protein', 0)
        
        if nutrition_data.get('goals_met', False):
            stats.nutrition_goals_hit += 1
        
        # Update nutrition streak
        if stats.last_nutrition_log:
            last_log_date = datetime.fromisoformat(stats.last_nutrition_log).date()
            days_diff = (today - last_log_date).days
            
            if days_diff <= 1:
                if days_diff == 1:
                    stats.current_nutrition_streak += 1
                stats.longest_nutrition_streak = max(stats.longest_nutrition_streak, stats.current_nutrition_streak)
            else:
                stats.current_nutrition_streak = 1
        else:
            stats.current_nutrition_streak = 1
        
        stats.last_nutrition_log = datetime.now().isoformat()
        
        # Update points
        points_earned = self.calculate_nutrition_points(nutrition_data)
        stats.total_points += points_earned
        stats.level = self.calculate_level(stats.total_points)
        
        self.save_user_stats(stats)
        self.check_achievements(stats)
        
        return points_earned
    
    def log_form_session(self, form_data: Dict[str, Any]):
        """Log form checking session and update stats"""
        stats = self.get_user_stats()
        
        # Update form stats
        stats.total_form_sessions += 1
        form_score = form_data.get('average_score', 0)
        
        # Update average form score
        if stats.total_form_sessions == 1:
            stats.average_form_score = form_score
        else:
            stats.average_form_score = ((stats.average_form_score * (stats.total_form_sessions - 1)) + form_score) / stats.total_form_sessions
        
        # Update best form score
        if form_score > stats.best_form_score:
            stats.best_form_score = form_score
            stats.form_improvements += 1
        
        # Update points
        points_earned = self.calculate_form_points(form_data)
        stats.total_points += points_earned
        stats.level = self.calculate_level(stats.total_points)
        
        self.save_user_stats(stats)
        self.check_achievements(stats)
        
        return points_earned
    
    def calculate_workout_points(self, workout_data: Dict[str, Any]) -> int:
        """Calculate points earned from workout"""
        base_points = 50
        duration_bonus = min(workout_data.get('duration_minutes', 0) // 10 * 5, 50)  # 5 points per 10 min, max 50
        difficulty_bonus = {'beginner': 0, 'intermediate': 10, 'advanced': 20}.get(workout_data.get('difficulty', 'beginner'), 0)
        completion_bonus = 25 if workout_data.get('completed', False) else 0
        
        return base_points + duration_bonus + difficulty_bonus + completion_bonus
    
    def calculate_nutrition_points(self, nutrition_data: Dict[str, Any]) -> int:
        """Calculate points earned from nutrition logging"""
        base_points = 20
        goals_bonus = 30 if nutrition_data.get('goals_met', False) else 0
        quality_bonus = min(int(nutrition_data.get('meal_score', 0) // 10), 20)  # Up to 20 points for quality
        
        return base_points + goals_bonus + quality_bonus
    
    def calculate_form_points(self, form_data: Dict[str, Any]) -> int:
        """Calculate points earned from form checking"""
        base_points = 15
        score_bonus = min(int(form_data.get('average_score', 0) // 5), 20)  # Up to 20 points for high scores
        improvement_bonus = 10 if form_data.get('improved', False) else 0
        
        return base_points + score_bonus + improvement_bonus
    
    def calculate_level(self, total_points: int) -> int:
        """Calculate user level based on total points"""
        for level in range(100, 0, -1):
            if total_points >= self.level_thresholds[level]:
                return level
        return 1
    
    def get_points_to_next_level(self, current_points: int, current_level: int) -> int:
        """Get points needed for next level"""
        if current_level >= 100:
            return 0
        
        next_level_threshold = self.level_thresholds[current_level + 1]
        return max(0, next_level_threshold - current_points)
    
    def check_achievements(self, stats: UserStats) -> List[Badge]:
        """Check and unlock new achievements"""
        newly_unlocked = []
        user_badges = self.get_user_badges()
        
        for badge_id, badge in self.badges_database.items():
            if badge_id in user_badges and user_badges[badge_id].unlocked:
                continue  # Already unlocked
            
            # Check if requirements are met
            if self._check_badge_requirements(badge, stats):
                badge.unlocked = True
                badge.unlocked_date = datetime.now().isoformat()
                badge.progress = 1.0
                
                # Award points
                stats.total_points += badge.points
                stats.badges_earned += 1
                stats.level = self.calculate_level(stats.total_points)
                
                newly_unlocked.append(badge)
                self.save_user_badge(badge)
            else:
                # Update progress
                progress = self._calculate_badge_progress(badge, stats)
                badge.progress = progress
                self.save_user_badge(badge)
        
        if newly_unlocked:
            self.save_user_stats(stats)
        
        return newly_unlocked
    
    def _check_badge_requirements(self, badge: Badge, stats: UserStats) -> bool:
        """Check if badge requirements are met"""
        req = badge.requirement
        
        # Streak requirements
        if 'login_streak' in req:
            return stats.current_login_streak >= req['login_streak']
        if 'workout_streak' in req:
            return stats.current_workout_streak >= req['workout_streak']
        if 'nutrition_streak' in req:
            return stats.current_nutrition_streak >= req['nutrition_streak']
        
        # Count requirements
        if 'workouts' in req:
            return stats.total_workouts >= req['workouts']
        if 'meals' in req:
            return stats.total_meals_logged >= req['meals']
        if 'form_sessions' in req:
            return stats.total_form_sessions >= req['form_sessions']
        
        # Score requirements
        if 'form_score' in req:
            return stats.best_form_score >= req['form_score']
        if 'level' in req:
            return stats.level >= req['level']
        
        # Special requirements
        if 'vit_profile' in req:
            profile = profile_storage.load_profile()
            return profile and hasattr(profile, 'hostel_block') and profile.hostel_block
        
        # Time-based requirements
        if 'days_active' in req:
            if stats.first_login:
                first_login = datetime.fromisoformat(stats.first_login).date()
                days_active = (date.today() - first_login).days + 1
                return days_active >= req['days_active']
        
        return False
    
    def _calculate_badge_progress(self, badge: Badge, stats: UserStats) -> float:
        """Calculate progress towards badge (0.0 to 1.0)"""
        req = badge.requirement
        
        # Streak progress
        if 'login_streak' in req:
            return min(1.0, stats.current_login_streak / req['login_streak'])
        if 'workout_streak' in req:
            return min(1.0, stats.current_workout_streak / req['workout_streak'])
        if 'nutrition_streak' in req:
            return min(1.0, stats.current_nutrition_streak / req['nutrition_streak'])
        
        # Count progress
        if 'workouts' in req:
            return min(1.0, stats.total_workouts / req['workouts'])
        if 'meals' in req:
            return min(1.0, stats.total_meals_logged / req['meals'])
        if 'form_sessions' in req:
            return min(1.0, stats.total_form_sessions / req['form_sessions'])
        
        # Score progress
        if 'form_score' in req:
            return min(1.0, stats.best_form_score / req['form_score'])
        if 'level' in req:
            return min(1.0, stats.level / req['level'])
        
        # Time progress
        if 'days_active' in req and stats.first_login:
            first_login = datetime.fromisoformat(stats.first_login).date()
            days_active = (date.today() - first_login).days + 1
            return min(1.0, days_active / req['days_active'])
        
        return 0.0
    
    def get_user_badges(self) -> Dict[str, Badge]:
        """Get user's badge collection"""
        badges_data = st.session_state.get('user_badges', {})
        user_badges = {}
        
        for badge_id, badge_dict in badges_data.items():
            if badge_id in self.badges_database:
                badge = Badge(**badge_dict)
                user_badges[badge_id] = badge
        
        # Add missing badges with default progress
        for badge_id, badge in self.badges_database.items():
            if badge_id not in user_badges:
                badge_copy = Badge(**asdict(badge))
                badge_copy.progress = 0.0
                user_badges[badge_id] = badge_copy
        
        return user_badges
    
    def save_user_badge(self, badge: Badge):
        """Save individual badge progress"""
        if 'user_badges' not in st.session_state:
            st.session_state.user_badges = {}
        
        st.session_state.user_badges[badge.badge_id] = asdict(badge)
    
    def get_leaderboard(self, limit: int = 50) -> List[LeaderboardEntry]:
        """Get VIT leaderboard (simulated for demo)"""
        # In a real app, this would fetch from a database
        # For demo, generate realistic leaderboard data
        
        leaderboard = []
        current_user_stats = self.get_user_stats()
        
        # Add current user
        leaderboard.append(LeaderboardEntry(
            user_id="current_user",
            username="You",
            total_points=current_user_stats.total_points,
            level=current_user_stats.level,
            badges_count=current_user_stats.badges_earned,
            current_streak=current_user_stats.current_workout_streak,
            rank=1
        ))
        
        # Generate sample competitors
        for i in range(min(limit - 1, 49)):
            # Generate realistic stats with some variation
            base_points = max(0, current_user_stats.total_points + random.randint(-500, 1000))
            level = self.calculate_level(base_points)
            badges = random.randint(0, min(30, level * 2))
            streak = random.randint(0, 20)
            
            leaderboard.append(LeaderboardEntry(
                user_id=f"user_{i}",
                username=f"VIT_Warrior_{random.randint(100, 999)}",
                total_points=base_points,
                level=level,
                badges_count=badges,
                current_streak=streak,
                rank=i + 2
            ))
        
        # Sort by points and assign ranks
        leaderboard.sort(key=lambda x: x.total_points, reverse=True)
        for i, entry in enumerate(leaderboard):
            entry.rank = i + 1
        
        return leaderboard[:limit]
    
    def generate_workout_share_card(self, workout_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate shareable workout achievement card"""
        stats = self.get_user_stats()
        
        card_data = {
            'title': f"💪 Workout Complete!",
            'subtitle': workout_data.get('name', 'Calisthenics Session'),
            'stats': [
                f"⏱️ {workout_data.get('duration_minutes', 0)} minutes",
                f"🔥 {workout_data.get('exercises_count', 0)} exercises",
                f"📊 Level {stats.level}",
                f"🏆 {stats.total_workouts} total workouts"
            ],
            'achievement': self._get_recent_achievement(),
            'app_name': "Calisthenics Coach Pro",
            'hashtags': ["#CalisthenicsCoachPro", "#VITFitness", "#BodyweightTraining"],
            'background_color': "#1a1a1a",
            'accent_color': "#00D4AA"
        }
        
        return card_data
    
    def _get_recent_achievement(self) -> Optional[str]:
        """Get most recent achievement for sharing"""
        user_badges = self.get_user_badges()
        recent_badges = [badge for badge in user_badges.values() if badge.unlocked]
        
        if recent_badges:
            # Sort by unlock date and get most recent
            recent_badges.sort(key=lambda x: x.unlocked_date or "", reverse=True)
            latest_badge = recent_badges[0]
            return f"🏅 Just earned: {latest_badge.name}"
        
        return None
    
    def get_weekly_adherence(self) -> Dict[str, float]:
        """Calculate weekly adherence percentages"""
        # This would typically analyze actual user data
        # For demo, return realistic adherence data
        
        return {
            'workout_adherence': random.uniform(0.6, 0.95),
            'nutrition_adherence': random.uniform(0.7, 0.9),
            'form_check_adherence': random.uniform(0.4, 0.8),
            'overall_adherence': random.uniform(0.65, 0.88)
        }
    
    def get_personal_records(self) -> Dict[str, Any]:
        """Get user's personal records"""
        stats = self.get_user_stats()
        
        return {
            'longest_workout_streak': stats.longest_workout_streak,
            'longest_login_streak': stats.longest_login_streak,
            'best_form_score': stats.best_form_score,
            'total_workouts': stats.total_workouts,
            'total_workout_minutes': stats.total_workout_minutes,
            'current_level': stats.level,
            'total_points': stats.total_points,
            'badges_earned': stats.badges_earned
        }
    
    def trigger_celebration(self, achievement_type: str, message: str):
        """Trigger celebration animation/sound"""
        celebration_data = {
            'type': achievement_type,
            'message': message,
            'emoji': self.achievement_sounds.get(achievement_type, '🎉'),
            'timestamp': datetime.now().isoformat()
        }
        
        # Store for UI to display
        if 'celebrations' not in st.session_state:
            st.session_state.celebrations = []
        
        st.session_state.celebrations.append(celebration_data)
        
        # Keep only recent celebrations
        if len(st.session_state.celebrations) > 10:
            st.session_state.celebrations = st.session_state.celebrations[-10:]

# Global service instance
gamification_service = GamificationService()