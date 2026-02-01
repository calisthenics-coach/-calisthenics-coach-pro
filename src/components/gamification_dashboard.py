"""
Calisthenics Coach Pro - Gamification Dashboard
Comprehensive gamification interface with achievements, streaks, and social features
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, date, timedelta
import json
import math

from services.gamification_service import gamification_service, Achievement, PersonalRecord
from components.styling import F1StyleSystem, create_section_header
from utils.storage import profile_storage

class GamificationDashboard:
    """Comprehensive gamification dashboard with achievements and social features"""
    
    def __init__(self):
        self.initialize_session_state()
        
        # Achievement difficulty colors
        self.difficulty_colors = {
            'bronze': '#CD7F32',
            'silver': '#C0C0C0', 
            'gold': '#FFD700',
            'platinum': '#E5E4E2'
        }
        
        # Category icons
        self.category_icons = {
            'consistency': '📅',
            'fitness': '💪',
            'nutrition': '🥗',
            'social': '👥',
            'milestone': '🏆'
        }
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'show_celebrations' not in st.session_state:
            st.session_state.show_celebrations = True
        if 'selected_leaderboard_category' not in st.session_state:
            st.session_state.selected_leaderboard_category = 'overall'  
  
    def render_main_interface(self):
        """Render the main gamification dashboard interface"""
        # Record daily login
        login_result = gamification_service.record_daily_login()
        
        # Show celebrations if any
        self.show_celebrations()
        
        create_section_header(
            "🏆 Gamification Dashboard",
            "Track your progress, earn achievements, and compete with fellow VITians"
        )
        
        # Navigation tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview",
            "🏅 Achievements", 
            "🔥 Streaks & Calendar",
            "🏆 Leaderboard",
            "📱 Social & Sharing"
        ])
        
        with tab1:
            self.render_overview_dashboard()
        
        with tab2:
            self.render_achievements_dashboard()
        
        with tab3:
            self.render_streaks_calendar()
        
        with tab4:
            self.render_leaderboard()
        
        with tab5:
            self.render_social_features()
    
    def show_celebrations(self):
        """Display celebration notifications"""
        if not st.session_state.show_celebrations:
            return
        
        # Level up celebrations
        if 'level_up_celebration' in st.session_state and st.session_state.level_up_celebration:
            for celebration in st.session_state.level_up_celebration:
                st.success(celebration['message'])
            st.session_state.level_up_celebration = []
        
        # Achievement celebrations
        if 'achievement_celebrations' in st.session_state and st.session_state.achievement_celebrations:
            for celebration in st.session_state.achievement_celebrations:
                achievement = celebration['achievement']
                st.success(f"🏅 Achievement Unlocked: {achievement.icon} {achievement.name}!")
                st.balloons()
            st.session_state.achievement_celebrations = []
        
        # Personal record celebrations
        if 'pr_celebrations' in st.session_state and st.session_state.pr_celebrations:
            for celebration in st.session_state.pr_celebrations:
                st.success(celebration['message'])
            st.session_state.pr_celebrations = []
    
    def render_overview_dashboard(self):
        """Render overview dashboard with key metrics"""
        stats = gamification_service.get_user_stats()
        
        # User level and progress
        st.markdown("### 🎮 Player Profile")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Level display with progress to next level
            current_level = stats['level']
            current_exp = stats['experience']
            next_level_exp = (current_level ** 2) * 100
            level_progress = (current_exp % next_level_exp) / next_level_exp * 100
            
            F1StyleSystem.glass_card(f"""
            <div style="text-align: center;">
                <h2>🎖️</h2>
                <h3>Level {current_level}</h3>
                <p>{level_progress:.0f}% to Level {current_level + 1}</p>
            </div>
            """, variant="primary")
        
        with col2:
            F1StyleSystem.metric_card(
                f"{stats['total_points']:,}",
                "Total Points"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                str(len(stats['achievements_unlocked'])),
                "Achievements"
            )
        
        with col4:
            F1StyleSystem.metric_card(
                f"{stats['current_streaks']['workout']} days",
                "Workout Streak"
            )
        
        # Experience progress bar
        st.markdown("#### 📈 Level Progress")
        st.progress(level_progress / 100)
        st.markdown(f"**{current_exp:,} XP** / {next_level_exp:,} XP to next level")
        
        # Weekly overview
        st.markdown("### 📅 This Week's Progress")
        
        weekly_data = stats['weekly_stats']
        adherence_data = gamification_service.get_weekly_adherence_data()
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Weekly stats
            F1StyleSystem.glass_card(f"""
            <h4>📊 Weekly Stats</h4>
            <p><strong>Workouts:</strong> {weekly_data['workouts']}</p>
            <p><strong>Points Earned:</strong> {weekly_data['points_earned']}</p>
            <p><strong>New Achievements:</strong> {weekly_data['achievements_unlocked']}</p>
            """, variant="secondary")
        
        with col2:
            # Adherence donut charts
            self.render_adherence_donuts(adherence_data)
        
        # Personal records radar chart
        self.render_personal_records_radar(stats['personal_records'])
    
    def render_adherence_donuts(self, adherence_data: Dict[str, float]):
        """Render weekly adherence donut charts"""
        st.markdown("#### 🍩 Weekly Adherence")
        
        # Create subplot with donut charts
        fig = make_subplots(
            rows=2, cols=2,
            specs=[[{"type": "domain"}, {"type": "domain"}],
                   [{"type": "domain"}, {"type": "domain"}]],
            subplot_titles=('Workouts', 'Nutrition', 'Form Quality', 'Consistency')
        )
        
        adherence_items = [
            ('workout_adherence', 'Workouts', '#00D4AA'),
            ('nutrition_adherence', 'Nutrition', '#FF6B6B'),
            ('form_quality', 'Form Quality', '#4ECDC4'),
            ('consistency_score', 'Consistency', '#FFA726')
        ]
        
        positions = [(1, 1), (1, 2), (2, 1), (2, 2)]
        
        for (key, title, color), (row, col) in zip(adherence_items, positions):
            value = adherence_data[key]
            
            fig.add_trace(go.Pie(
                values=[value, 100 - value],
                labels=['Complete', 'Remaining'],
                hole=0.6,
                marker_colors=[color, '#2C2C2C'],
                showlegend=False,
                textinfo='none'
            ), row=row, col=col)
            
            # Add percentage text in center
            fig.add_annotation(
                text=f"{value:.0f}%",
                x=0.25 if col == 1 else 0.75,
                y=0.75 if row == 1 else 0.25,
                font_size=16,
                showarrow=False
            )
        
        fig.update_layout(
            title="Weekly Adherence Overview",
            template='plotly_dark',
            height=400,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_personal_records_radar(self, personal_records: Dict[str, Any]):
        """Render personal records radar chart"""
        st.markdown("### 🎯 Personal Records Radar")
        
        if not personal_records:
            st.info("Complete some workouts to see your personal records!")
            return
        
        # Prepare radar chart data
        categories = []
        values = []
        max_values = []
        
        # Sample PR categories with normalized values
        pr_categories = {
            'Push-ups': {'current': 25, 'max': 50},
            'Pull-ups': {'current': 8, 'max': 20},
            'Plank (min)': {'current': 3, 'max': 10},
            'Squats': {'current': 40, 'max': 100},
            'Form Score': {'current': 85, 'max': 100}
        }
        
        for category, data in pr_categories.items():
            categories.append(category)
            values.append(data['current'])
            max_values.append(data['max'])
        
        # Normalize values to 0-100 scale
        normalized_values = [(v / m) * 100 for v, m in zip(values, max_values)]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=normalized_values,
            theta=categories,
            fill='toself',
            name='Current PRs',
            line_color='#00D4AA',
            fillcolor='rgba(0, 212, 170, 0.3)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    tickfont_color='white'
                ),
                angularaxis=dict(
                    tickfont_color='white'
                )
            ),
            template='plotly_dark',
            title="Personal Records Overview",
            font=dict(color='white'),
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)    

    def render_achievements_dashboard(self):
        """Render achievements dashboard with badge system"""
        create_section_header(
            "🏅 Achievement System",
            "Unlock badges and earn points for your fitness journey"
        )
        
        # Achievement categories filter
        col1, col2 = st.columns([3, 1])
        
        with col1:
            selected_category = st.selectbox(
                "Filter by Category",
                options=['all', 'consistency', 'fitness', 'nutrition', 'social', 'milestone'],
                format_func=lambda x: f"{self.category_icons.get(x, '🏆')} {x.title()}" if x != 'all' else "🏆 All Categories"
            )
        
        with col2:
            show_locked = st.checkbox("Show Locked", value=True)
        
        # Get achievements
        achievements = gamification_service.achievements_db
        stats = gamification_service.get_user_stats()
        
        # Filter achievements
        filtered_achievements = []
        for achievement in achievements.values():
            if selected_category != 'all' and achievement.category != selected_category:
                continue
            if not show_locked and not achievement.unlocked and achievement.achievement_id not in stats['achievements_unlocked']:
                continue
            
            # Update unlock status
            if achievement.achievement_id in stats['achievements_unlocked']:
                achievement.unlocked = True
            
            # Calculate progress
            achievement.progress = gamification_service.get_achievement_progress(achievement.achievement_id)
            
            filtered_achievements.append(achievement)
        
        # Sort achievements (unlocked first, then by difficulty)
        filtered_achievements.sort(key=lambda x: (not x.unlocked, x.difficulty, x.name))
        
        # Achievement statistics
        total_achievements = len(achievements)
        unlocked_count = len(stats['achievements_unlocked'])
        total_points_from_achievements = sum(ach.points for ach in achievements.values() if ach.unlocked)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            F1StyleSystem.metric_card(
                f"{unlocked_count}/{total_achievements}",
                "Achievements Unlocked"
            )
        
        with col2:
            completion_rate = (unlocked_count / total_achievements) * 100
            F1StyleSystem.metric_card(
                f"{completion_rate:.1f}%",
                "Completion Rate"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                f"{total_points_from_achievements:,}",
                "Points from Badges"
            )
        
        # Achievement grid
        st.markdown("### 🎖️ Achievement Gallery")
        
        # Display achievements in grid
        cols_per_row = 3
        for i in range(0, len(filtered_achievements), cols_per_row):
            cols = st.columns(cols_per_row)
            
            for j, col in enumerate(cols):
                if i + j < len(filtered_achievements):
                    achievement = filtered_achievements[i + j]
                    self.render_achievement_card(achievement, col)
    
    def render_achievement_card(self, achievement: Achievement, container):
        """Render individual achievement card"""
        with container:
            # Determine card style based on unlock status
            if achievement.unlocked:
                border_color = self.difficulty_colors[achievement.difficulty]
                opacity = "1.0"
                status_icon = "✅"
            else:
                border_color = "#444444"
                opacity = "0.6"
                status_icon = "🔒"
            
            # Create achievement card
            card_html = f"""
            <div style="
                border: 2px solid {border_color};
                border-radius: 10px;
                padding: 15px;
                margin: 10px 0;
                background: rgba(255,255,255,0.05);
                opacity: {opacity};
                text-align: center;
            ">
                <div style="font-size: 2em;">{achievement.icon}</div>
                <h4>{achievement.name} {status_icon}</h4>
                <p style="font-size: 0.9em; color: #ccc;">{achievement.description}</p>
                <div style="margin: 10px 0;">
                    <span style="color: {border_color}; font-weight: bold;">
                        {achievement.difficulty.title()}
                    </span>
                    <span style="margin-left: 10px;">
                        💎 {achievement.points} pts
                    </span>
                </div>
            """
            
            if not achievement.unlocked:
                # Add progress bar for locked achievements
                progress = achievement.progress
                card_html += f"""
                <div style="margin-top: 10px;">
                    <div style="background: #333; border-radius: 10px; height: 8px;">
                        <div style="
                            background: {border_color};
                            width: {progress}%;
                            height: 100%;
                            border-radius: 10px;
                        "></div>
                    </div>
                    <small>{progress:.0f}% Complete</small>
                </div>
                """
            else:
                # Add unlock date for completed achievements
                if achievement.unlocked_date:
                    unlock_date = datetime.fromisoformat(achievement.unlocked_date).strftime('%Y-%m-%d')
                    card_html += f"""
                    <div style="margin-top: 10px;">
                        <small style="color: #4ECDC4;">Unlocked: {unlock_date}</small>
                    </div>
                    """
            
            card_html += "</div>"
            
            st.markdown(card_html, unsafe_allow_html=True)
    
    def render_streaks_calendar(self):
        """Render streaks and flame calendar"""
        create_section_header(
            "🔥 Streaks & Activity Calendar",
            "Track your consistency with flame calendar and streak tracking"
        )
        
        stats = gamification_service.get_user_stats()
        
        # Current streaks overview
        st.markdown("### 🔥 Current Streaks")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            workout_streak = stats['current_streaks']['workout']
            longest_workout = stats['longest_streaks']['workout']
            
            F1StyleSystem.glass_card(f"""
            <div style="text-align: center;">
                <h2>🏋️</h2>
                <h3>{workout_streak} Days</h3>
                <p>Workout Streak</p>
                <small>Best: {longest_workout} days</small>
            </div>
            """, variant="primary")
        
        with col2:
            nutrition_streak = stats['current_streaks']['nutrition']
            longest_nutrition = stats['longest_streaks']['nutrition']
            
            F1StyleSystem.glass_card(f"""
            <div style="text-align: center;">
                <h2>🥗</h2>
                <h3>{nutrition_streak} Days</h3>
                <p>Nutrition Streak</p>
                <small>Best: {longest_nutrition} days</small>
            </div>
            """, variant="secondary")
        
        with col3:
            login_streak = stats['current_streaks']['login']
            longest_login = stats['longest_streaks']['login']
            
            F1StyleSystem.glass_card(f"""
            <div style="text-align: center;">
                <h2>📱</h2>
                <h3>{login_streak} Days</h3>
                <p>Login Streak</p>
                <small>Best: {longest_login} days</small>
            </div>
            """, variant="success")
        
        # Flame calendar
        st.markdown("### 📅 Activity Calendar (Last 30 Days)")
        
        calendar_data = gamification_service.get_flame_calendar_data(30)
        self.render_flame_calendar(calendar_data)
        
        # Streak insights
        st.markdown("### 📊 Streak Insights")
        
        self.render_streak_trends(calendar_data)
    
    def render_flame_calendar(self, calendar_data: List[Dict[str, Any]]):
        """Render GitHub-style flame calendar"""
        # Create calendar grid (7 columns for days of week)
        weeks = []
        current_week = []
        
        for day_data in calendar_data:
            current_week.append(day_data)
            
            if len(current_week) == 7:
                weeks.append(current_week)
                current_week = []
        
        # Add remaining days
        if current_week:
            weeks.append(current_week)
        
        # Create calendar HTML
        calendar_html = """
        <div style="display: flex; flex-direction: column; gap: 5px; padding: 20px;">
        """
        
        # Week headers
        calendar_html += """
        <div style="display: flex; gap: 5px; margin-bottom: 10px;">
            <div style="width: 30px; text-align: center; font-size: 12px;">Mon</div>
            <div style="width: 30px; text-align: center; font-size: 12px;">Tue</div>
            <div style="width: 30px; text-align: center; font-size: 12px;">Wed</div>
            <div style="width: 30px; text-align: center; font-size: 12px;">Thu</div>
            <div style="width: 30px; text-align: center; font-size: 12px;">Fri</div>
            <div style="width: 30px; text-align: center; font-size: 12px;">Sat</div>
            <div style="width: 30px; text-align: center; font-size: 12px;">Sun</div>
        </div>
        """
        
        # Calendar grid
        for week in weeks:
            calendar_html += '<div style="display: flex; gap: 5px;">'
            
            for day_data in week:
                intensity = day_data['intensity']
                flame_emoji = day_data['flame_emoji']
                date_str = day_data['date']
                
                # Color based on intensity
                colors = ['#2C2C2C', '#FF6B6B', '#FF8E53', '#FF4500']
                bg_color = colors[intensity]
                
                calendar_html += f"""
                <div style="
                    width: 30px;
                    height: 30px;
                    background-color: {bg_color};
                    border-radius: 3px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 12px;
                    cursor: pointer;
                    border: 1px solid #444;
                " title="{date_str}: {flame_emoji}">
                    {flame_emoji if intensity > 0 else ''}
                </div>
                """
            
            calendar_html += '</div>'
        
        calendar_html += '</div>'
        
        st.markdown(calendar_html, unsafe_allow_html=True)
        
        # Calendar legend
        st.markdown("""
        **Legend:** ⚫ No activity | 🔥 Light activity | 🔥🔥 Moderate activity | 🔥🔥🔥 High activity
        """)
    
    def render_streak_trends(self, calendar_data: List[Dict[str, Any]]):
        """Render streak trend analysis"""
        # Calculate weekly activity
        weekly_activity = []
        for i in range(0, len(calendar_data), 7):
            week_data = calendar_data[i:i+7]
            week_activity = sum(day['intensity'] for day in week_data) / len(week_data)
            weekly_activity.append(week_activity)
        
        # Create trend chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=list(range(1, len(weekly_activity) + 1)),
            y=weekly_activity,
            mode='lines+markers',
            name='Weekly Activity',
            line=dict(color='#00D4AA', width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title="Weekly Activity Trend",
            xaxis_title="Week",
            yaxis_title="Average Activity Level",
            template='plotly_dark',
            height=300,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)   
 
    def render_leaderboard(self):
        """Render VIT leaderboard with anonymous rankings"""
        create_section_header(
            "🏆 VIT Leaderboard",
            "Compete with fellow VITians and climb the rankings"
        )
        
        # Leaderboard category selection
        col1, col2 = st.columns([2, 1])
        
        with col1:
            category = st.selectbox(
                "Leaderboard Category",
                options=['overall', 'consistency', 'form_master', 'nutrition_guru', 'streak_king'],
                format_func=lambda x: {
                    'overall': '🏆 Overall Points',
                    'consistency': '📅 Workout Consistency',
                    'form_master': '✨ Form Quality',
                    'nutrition_guru': '🥗 Nutrition Tracking',
                    'streak_king': '🔥 Login Streaks'
                }[x],
                index=['overall', 'consistency', 'form_master', 'nutrition_guru', 'streak_king'].index(
                    st.session_state.selected_leaderboard_category
                )
            )
            st.session_state.selected_leaderboard_category = category
        
        with col2:
            if st.button("🔄 Refresh Rankings"):
                st.rerun()
        
        # Get leaderboard data
        leaderboard_data = gamification_service.get_leaderboard_data(category, 20)
        
        # Current user stats
        current_user = next((entry for entry in leaderboard_data if entry.user_id == 'current_user'), None)
        
        if current_user:
            # User's current rank
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                F1StyleSystem.metric_card(
                    f"#{current_user.rank}",
                    "Your Rank"
                )
            
            with col2:
                F1StyleSystem.metric_card(
                    f"{current_user.total_points:,}",
                    "Your Points"
                )
            
            with col3:
                F1StyleSystem.metric_card(
                    f"{current_user.weekly_points}",
                    "This Week"
                )
            
            with col4:
                F1StyleSystem.metric_card(
                    f"{current_user.achievements_count}",
                    "Achievements"
                )
        
        # Leaderboard table
        st.markdown("### 🏅 Top Rankings")
        
        # Create leaderboard DataFrame
        leaderboard_df = []
        for entry in leaderboard_data[:15]:  # Top 15
            leaderboard_df.append({
                'Rank': f"#{entry.rank}",
                'Player': entry.username,
                'Points': f"{entry.total_points:,}",
                'Weekly': entry.weekly_points,
                'Achievements': entry.achievements_count,
                'Streak': f"{entry.streak_days} days"
            })
        
        df = pd.DataFrame(leaderboard_df)
        
        # Style the dataframe
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
        
        # Leaderboard insights
        st.markdown("### 📊 Leaderboard Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Points distribution
            points_data = [entry.total_points for entry in leaderboard_data[:10]]
            
            fig = px.bar(
                x=[f"#{i+1}" for i in range(len(points_data))],
                y=points_data,
                title="Top 10 Points Distribution",
                labels={'x': 'Rank', 'y': 'Total Points'},
                color=points_data,
                color_continuous_scale='Viridis'
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=300,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Weekly activity comparison
            weekly_data = [entry.weekly_points for entry in leaderboard_data[:10]]
            
            fig = px.pie(
                values=weekly_data,
                names=[f"#{i+1}" for i in range(len(weekly_data))],
                title="Weekly Points Share (Top 10)"
            )
            
            fig.update_layout(
                template='plotly_dark',
                height=300,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Competitive insights
        if current_user and current_user.rank > 1:
            next_rank_points = leaderboard_data[current_user.rank - 2].total_points
            points_needed = next_rank_points - current_user.total_points + 1
            
            st.info(f"💪 You need {points_needed:,} more points to reach rank #{current_user.rank - 1}!")
    
    def render_social_features(self):
        """Render social features and sharing capabilities"""
        create_section_header(
            "📱 Social & Sharing",
            "Share your achievements and connect with the VIT fitness community"
        )
        
        # Shareable workout cards
        st.markdown("### 🎴 Shareable Workout Cards")
        
        # Sample workout data for card generation
        sample_workouts = [
            {
                'name': 'Upper Body Blast',
                'duration': 45,
                'exercises_count': 6,
                'difficulty': 'Intermediate'
            },
            {
                'name': 'Core Crusher',
                'duration': 30,
                'exercises_count': 4,
                'difficulty': 'Advanced'
            },
            {
                'name': 'Full Body Flow',
                'duration': 60,
                'exercises_count': 8,
                'difficulty': 'Beginner'
            }
        ]
        
        selected_workout = st.selectbox(
            "Select Workout to Share",
            options=sample_workouts,
            format_func=lambda x: f"{x['name']} ({x['duration']}min, {x['difficulty']})"
        )
        
        if st.button("🎨 Generate Workout Card"):
            card_data = gamification_service.generate_workout_card(selected_workout)
            self.render_workout_card(card_data)
        
        # Achievement sharing
        st.markdown("### 🏅 Share Achievements")
        
        stats = gamification_service.get_user_stats()
        unlocked_achievements = [
            ach for ach in gamification_service.achievements_db.values()
            if ach.achievement_id in stats['achievements_unlocked']
        ]
        
        if unlocked_achievements:
            selected_achievement = st.selectbox(
                "Select Achievement to Share",
                options=unlocked_achievements,
                format_func=lambda x: f"{x.icon} {x.name}"
            )
            
            if st.button("📤 Share Achievement"):
                self.render_achievement_share_card(selected_achievement)
        else:
            st.info("Unlock some achievements to share them!")
        
        # Social stats
        st.markdown("### 📊 Social Impact")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            F1StyleSystem.glass_card("""
            <div style="text-align: center;">
                <h2>👥</h2>
                <h3>247</h3>
                <p>VIT Students Active</p>
            </div>
            """, variant="primary")
        
        with col2:
            F1StyleSystem.glass_card("""
            <div style="text-align: center;">
                <h2>🔥</h2>
                <h3>1,234</h3>
                <p>Workouts This Week</p>
            </div>
            """, variant="secondary")
        
        with col3:
            F1StyleSystem.glass_card("""
            <div style="text-align: center;">
                <h2>🏆</h2>
                <h3>89</h3>
                <p>Achievements Unlocked</p>
            </div>
            """, variant="success")
        
        # Community challenges
        st.markdown("### 🎯 Community Challenges")
        
        challenges = [
            {
                'name': '30-Day Push-up Challenge',
                'description': 'Complete 1000 push-ups in 30 days',
                'participants': 45,
                'days_left': 12,
                'reward': '500 points + Special Badge'
            },
            {
                'name': 'VIT Fitness Week',
                'description': 'Log workouts for 7 consecutive days',
                'participants': 78,
                'days_left': 3,
                'reward': '300 points + Community Badge'
            }
        ]
        
        for challenge in challenges:
            with st.expander(f"🎯 {challenge['name']} - {challenge['participants']} participants"):
                st.markdown(f"**Description:** {challenge['description']}")
                st.markdown(f"**Participants:** {challenge['participants']} VITians")
                st.markdown(f"**Time Left:** {challenge['days_left']} days")
                st.markdown(f"**Reward:** {challenge['reward']}")
                
                if st.button(f"Join Challenge", key=f"join_{challenge['name']}"):
                    st.success(f"Joined {challenge['name']}! Good luck! 🍀")
    
    def render_workout_card(self, card_data: Dict[str, Any]):
        """Render shareable workout card"""
        card_html = f"""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 15px;
            padding: 30px;
            color: white;
            text-align: center;
            margin: 20px 0;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        ">
            <h2>💪 {card_data['workout_name']}</h2>
            <div style="display: flex; justify-content: space-around; margin: 20px 0;">
                <div>
                    <h3>{card_data['duration']}min</h3>
                    <p>Duration</p>
                </div>
                <div>
                    <h3>{card_data['exercises_count']}</h3>
                    <p>Exercises</p>
                </div>
                <div>
                    <h3>{card_data['difficulty']}</h3>
                    <p>Level</p>
                </div>
            </div>
            <div style="margin: 20px 0;">
                <p><strong>Level {card_data['user_level']}</strong> • <strong>{card_data['user_points']:,} Points</strong></p>
                <p>🔥 {card_data['streak_days']} Day Streak • 🏅 {card_data['achievements_count']} Achievements</p>
            </div>
            <p style="font-style: italic; margin-top: 20px;">
                "{card_data['share_text']}"
            </p>
            <p style="font-size: 12px; opacity: 0.8;">
                Calisthenics Coach Pro • {card_data['completion_date']}
            </p>
        </div>
        """
        
        st.markdown(card_html, unsafe_allow_html=True)
        
        # Download/share options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📱 Copy Share Text"):
                st.success("Share text copied to clipboard!")
        
        with col2:
            if st.button("💾 Save Card"):
                st.success("Workout card saved!")
        
        with col3:
            if st.button("📤 Share to Social"):
                st.success("Shared to social media!")
    
    def render_achievement_share_card(self, achievement: Achievement):
        """Render shareable achievement card"""
        stats = gamification_service.get_user_stats()
        
        card_html = f"""
        <div style="
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            border-radius: 15px;
            padding: 30px;
            color: white;
            text-align: center;
            margin: 20px 0;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        ">
            <div style="font-size: 4em; margin-bottom: 10px;">{achievement.icon}</div>
            <h2>Achievement Unlocked!</h2>
            <h3>{achievement.name}</h3>
            <p style="font-size: 1.1em; margin: 15px 0;">{achievement.description}</p>
            <div style="
                background: rgba(255,255,255,0.2);
                border-radius: 10px;
                padding: 15px;
                margin: 20px 0;
            ">
                <p><strong>{achievement.difficulty.title()} Badge</strong> • <strong>💎 {achievement.points} Points</strong></p>
            </div>
            <div style="margin: 20px 0;">
                <p><strong>Level {stats['level']}</strong> • <strong>{stats['total_points']:,} Total Points</strong></p>
                <p>🏅 {len(stats['achievements_unlocked'])} Achievements Unlocked</p>
            </div>
            <p style="font-size: 12px; opacity: 0.8;">
                Calisthenics Coach Pro • VIT Fitness Community
            </p>
        </div>
        """
        
        st.markdown(card_html, unsafe_allow_html=True)

# Global instance
gamification_dashboard = GamificationDashboard()