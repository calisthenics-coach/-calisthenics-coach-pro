"""
Calisthenics Coach Pro - Analytics Dashboard
Comprehensive analytics and visualization suite with advanced metrics
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, date, timedelta
import base64

from services.analytics_service import analytics_service
from components.styling import F1StyleSystem, create_section_header
from utils.storage import profile_storage

class AnalyticsDashboard:
    """Comprehensive analytics dashboard with advanced visualizations"""
    
    def __init__(self):
        self.colors = {
            'primary': '#00D4AA',
            'secondary': '#4ECDC4', 
            'accent': '#FF6B6B',
            'warning': '#FFD700',
            'success': '#96CEB4',
            'info': '#45B7D1'
        }
    
    def render_main_interface(self):
        """Render the main analytics dashboard"""
        create_section_header(
            "📊 Analytics Dashboard",
            "Comprehensive insights into your fitness journey with advanced visualizations"
        )
        
        # Generate comprehensive report
        with st.spinner("Generating analytics report..."):
            report = analytics_service.generate_comprehensive_report()
        
        # Navigation tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📈 Overview",
            "⚖️ Weight Trends",
            "🥩 Protein Analysis", 
            "🏋️ Workout Insights",
            "🔮 Projections"
        ])
        
        with tab1:
            self.render_overview_dashboard(report)
        
        with tab2:
            self.render_weight_trends(report['weight_trends'])
        
        with tab3:
            self.render_protein_analysis(report['protein_adherence'])
        
        with tab4:
            self.render_workout_insights(report['workout_analysis'])
        
        with tab5:
            self.render_projections(report['physique_projection'])
    
    def render_overview_dashboard(self, report: Dict[str, Any]):
        """Render overview dashboard with key metrics"""
        summary = report['summary_metrics']
        
        # Key metrics
        st.markdown("### 🎯 Key Performance Indicators")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(
                f"{summary['overall_progress_score']}/100",
                "Overall Progress Score"
            )
        
        with col2:
            workout_data = report['workout_analysis']
            F1StyleSystem.metric_card(
                f"{workout_data['consistency_score']:.1f}/100",
                "Workout Consistency"
            )
        
        with col3:
            protein_data = report['protein_adherence']
            avg_adherence = protein_data['insights'].get('average_adherence', 0)
            F1StyleSystem.metric_card(
                f"{avg_adherence:.1f}%",
                "Protein Adherence"
            )
        
        with col4:
            F1StyleSystem.metric_card(
                str(workout_data['total_workouts']),
                "Total Workouts"
            )
        
        # Progress overview chart
        st.markdown("### 📊 Progress Overview")
        self.render_progress_overview_chart(report)
        
        # Achievements and improvements
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🏆 Recent Achievements")
            achievements = summary.get('achievements', [])
            if achievements:
                for achievement in achievements:
                    st.success(f"✅ {achievement}")
            else:
                st.info("Keep working to unlock achievements!")
        
        with col2:
            st.markdown("### 🎯 Areas for Improvement")
            improvements = summary.get('areas_for_improvement', [])
            if improvements:
                for improvement in improvements:
                    st.warning(f"📈 {improvement}")
            else:
                st.success("🎉 All areas performing well!")
    
    def render_progress_overview_chart(self, report: Dict[str, Any]):
        """Render comprehensive progress overview chart"""
        # Create multi-metric progress chart
        metrics = {
            'Workout Consistency': report['workout_analysis']['consistency_score'],
            'Protein Adherence': report['protein_adherence']['insights'].get('average_adherence', 0),
            'Overall Progress': report['summary_metrics']['overall_progress_score']
        }
        
        fig = go.Figure()
        
        # Add bars for each metric
        fig.add_trace(go.Bar(
            x=list(metrics.keys()),
            y=list(metrics.values()),
            marker_color=[self.colors['primary'], self.colors['secondary'], self.colors['accent']],
            text=[f"{v:.1f}%" for v in metrics.values()],
            textposition='auto',
        ))
        
        # Add target line at 80%
        fig.add_hline(y=80, line_dash="dash", line_color="white", 
                     annotation_text="Target (80%)")
        
        fig.update_layout(
            title="Performance Metrics Overview",
            yaxis_title="Score (%)",
            template='plotly_dark',
            height=400,
            font=dict(color='white'),
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_weight_trends(self, weight_data: Dict[str, Any]):
        """Render weight trend analysis with goal projections"""
        create_section_header(
            "⚖️ Weight Trend Analysis",
            "Track your weight changes with intelligent goal projections"
        )
        
        data = weight_data['data']
        if not data:
            st.info("No weight data available. Start logging your weight to see trends!")
            return
        
        # Weight trend metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(
                f"{weight_data['current_weight']:.1f} kg",
                "Current Weight"
            )
        
        with col2:
            change_30d = weight_data['weight_change_30d']
            delta_color = "normal" if abs(change_30d) < 1 else "inverse" if change_30d > 0 else "normal"
            F1StyleSystem.metric_card(
                f"{change_30d:+.1f} kg",
                "30-Day Change"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                weight_data['trend_direction'].title(),
                "Trend Direction"
            )
        
        with col4:
            target_weight = data[0]['target'] if data else weight_data['current_weight']
            remaining = target_weight - weight_data['current_weight']
            F1StyleSystem.metric_card(
                f"{remaining:+.1f} kg",
                "To Target"
            )
        
        # Weight trend chart with projections
        st.markdown("### 📈 Weight Trend with Goal Projection")
        
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        
        fig = go.Figure()
        
        # Actual weight line
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['weight'],
            mode='lines+markers',
            name='Actual Weight',
            line=dict(color=self.colors['primary'], width=3),
            marker=dict(size=6)
        ))
        
        # Target weight line
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['target'],
            mode='lines',
            name='Target Weight',
            line=dict(color=self.colors['warning'], width=2, dash='dash')
        ))
        
        # Goal projection (next 30 days)
        future_dates = pd.date_range(start=df['date'].iloc[-1], periods=31, freq='D')[1:]
        current_trend = (df['weight'].iloc[-1] - df['weight'].iloc[-8]) / 7  # Weekly trend
        
        future_weights = []
        for i, future_date in enumerate(future_dates):
            projected_weight = df['weight'].iloc[-1] + (current_trend * (i + 1))
            future_weights.append(projected_weight)
        
        fig.add_trace(go.Scatter(
            x=future_dates,
            y=future_weights,
            mode='lines',
            name='Projection',
            line=dict(color=self.colors['accent'], width=2, dash='dot'),
            opacity=0.7
        ))
        
        fig.update_layout(
            title="Weight Trend Analysis",
            xaxis_title="Date",
            yaxis_title="Weight (kg)",
            template='plotly_dark',
            height=500,
            font=dict(color='white'),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Weight change distribution
        st.markdown("### 📊 Weight Change Distribution")
        
        # Calculate daily changes
        df['daily_change'] = df['weight'].diff()
        daily_changes = df['daily_change'].dropna()
        
        fig = px.histogram(
            x=daily_changes,
            nbins=20,
            title="Daily Weight Change Distribution",
            labels={'x': 'Daily Change (kg)', 'y': 'Frequency'},
            color_discrete_sequence=[self.colors['secondary']]
        )
        
        fig.update_layout(
            template='plotly_dark',
            height=300,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_protein_analysis(self, protein_data: Dict[str, Any]):
        """Render protein adherence analysis with speedometer gauges"""
        create_section_header(
            "🥩 Protein Adherence Analysis",
            "Monitor your protein intake with detailed adherence metrics"
        )
        
        data = protein_data['data']
        insights = protein_data['insights']
        
        if not data:
            st.info("No protein data available. Start logging your meals to see analysis!")
            return
        
        # Protein adherence speedometer gauges
        st.markdown("### 🏎️ Adherence Speedometers")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            self.render_speedometer_gauge(
                insights.get('average_adherence', 0),
                "Overall Adherence",
                "primary"
            )
        
        with col2:
            self.render_speedometer_gauge(
                insights.get('weekday_adherence', 0),
                "Weekday Adherence",
                "secondary"
            )
        
        with col3:
            self.render_speedometer_gauge(
                insights.get('weekend_adherence', 0),
                "Weekend Adherence",
                "accent"
            )
        
        # Protein intake timeline
        st.markdown("### 📈 Protein Intake Timeline")
        
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Daily Protein Intake', 'Adherence Percentage'),
            vertical_spacing=0.1
        )
        
        # Protein intake
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['actual_protein'],
                mode='lines+markers',
                name='Actual Protein',
                line=dict(color=self.colors['primary'], width=2),
                marker=dict(size=4)
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['target_protein'],
                mode='lines',
                name='Target Protein',
                line=dict(color=self.colors['warning'], width=2, dash='dash')
            ),
            row=1, col=1
        )
        
        # Adherence percentage
        fig.add_trace(
            go.Bar(
                x=df['date'],
                y=df['adherence_percentage'],
                name='Adherence %',
                marker_color=self.colors['secondary'],
                opacity=0.7
            ),
            row=2, col=1
        )
        
        fig.add_hline(y=80, line_dash="dash", line_color="white", row=2, col=1,
                     annotation_text="Target (80%)")
        
        fig.update_layout(
            template='plotly_dark',
            height=600,
            font=dict(color='white'),
            showlegend=True
        )
        
        fig.update_yaxes(title_text="Protein (g)", row=1, col=1)
        fig.update_yaxes(title_text="Adherence (%)", row=2, col=1)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Protein insights
        st.markdown("### 💡 Protein Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            F1StyleSystem.glass_card(f"""
            <h4>📊 Statistics</h4>
            <p><strong>Average Daily Protein:</strong> {insights.get('average_protein', 0):.1f}g</p>
            <p><strong>Consistency Rating:</strong> {insights.get('consistency_rating', 'Unknown')}</p>
            <p><strong>Best Day Type:</strong> {'Weekdays' if insights.get('weekday_adherence', 0) > insights.get('weekend_adherence', 0) else 'Weekends'}</p>
            """, variant="primary")
        
        with col2:
            recommendations = insights.get('recommendations', [])
            if recommendations:
                rec_html = "<h4>🎯 Recommendations</h4><ul>"
                for rec in recommendations:
                    rec_html += f"<li>{rec}</li>"
                rec_html += "</ul>"
                F1StyleSystem.glass_card(rec_html, variant="secondary")
            else:
                F1StyleSystem.glass_card("""
                <h4>🎉 Excellent Work!</h4>
                <p>Your protein intake is consistent and on target. Keep up the great work!</p>
                """, variant="success")
    
    def render_speedometer_gauge(self, value: float, title: str, color_key: str):
        """Render speedometer gauge for adherence metrics"""
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = value,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': title},
            delta = {'reference': 80},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': self.colors[color_key]},
                'steps': [
                    {'range': [0, 50], 'color': "rgba(255, 107, 107, 0.3)"},
                    {'range': [50, 80], 'color': "rgba(255, 215, 0, 0.3)"},
                    {'range': [80, 100], 'color': "rgba(0, 212, 170, 0.3)"}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 80
                }
            }
        ))
        
        fig.update_layout(
            template='plotly_dark',
            height=300,
            font=dict(color='white', size=12)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_workout_insights(self, workout_data: Dict[str, Any]):
        """Render workout intensity scatter plots and insights"""
        create_section_header(
            "🏋️ Workout Intensity Analysis",
            "Analyze workout patterns with volume vs consistency insights"
        )
        
        data = workout_data['data']
        if not data:
            st.info("No workout data available. Complete some workouts to see analysis!")
            return
        
        # Workout metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            F1StyleSystem.metric_card(
                f"{workout_data['consistency_score']:.1f}/100",
                "Consistency Score"
            )
        
        with col2:
            F1StyleSystem.metric_card(
                f"{workout_data['avg_duration']:.0f} min",
                "Avg Duration"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                f"{workout_data['avg_intensity']:.1f}/10",
                "Avg Intensity"
            )
        
        with col4:
            F1StyleSystem.metric_card(
                str(workout_data['total_workouts']),
                "Total Workouts"
            )
        
        # Workout intensity scatter plot
        st.markdown("### 🎯 Volume vs Consistency Analysis")
        
        df = pd.DataFrame(data)
        
        fig = px.scatter(
            df,
            x='volume',
            y='consistency',
            size='duration_minutes',
            color='intensity',
            hover_data=['workout_type', 'date'],
            title="Workout Volume vs Consistency",
            labels={
                'volume': 'Workout Volume',
                'consistency': 'Consistency Score',
                'intensity': 'Intensity',
                'duration_minutes': 'Duration (min)'
            },
            color_continuous_scale='Viridis'
        )
        
        fig.update_layout(
            template='plotly_dark',
            height=500,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Workout type distribution
        st.markdown("### 📊 Workout Type Distribution")
        
        workout_type_counts = df['workout_type'].value_counts()
        
        fig = px.pie(
            values=workout_type_counts.values,
            names=workout_type_counts.index,
            title="Workout Types Distribution",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig.update_layout(
            template='plotly_dark',
            height=400,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Workout intensity heatmap by day of week
        st.markdown("### 🗓️ Intensity by Day of Week")
        
        df['date'] = pd.to_datetime(df['date'])
        df['day_of_week'] = df['date'].dt.day_name()
        df['week'] = df['date'].dt.isocalendar().week
        
        # Create pivot table for heatmap
        heatmap_data = df.pivot_table(
            values='intensity',
            index='day_of_week',
            columns='week',
            aggfunc='mean',
            fill_value=0
        )
        
        fig = px.imshow(
            heatmap_data,
            title="Workout Intensity Heatmap by Day of Week",
            color_continuous_scale='RdYlBu_r',
            aspect='auto'
        )
        
        fig.update_layout(
            template='plotly_dark',
            height=300,
            font=dict(color='white')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_projections(self, projection_data: Dict[str, Any]):
        """Render 12-week physique projections"""
        create_section_header(
            "🔮 12-Week Physique Projections",
            "AI-powered predictions based on your current progress and goals"
        )
        
        if not projection_data:
            st.info("Complete your profile setup to see personalized projections!")
            return
        
        projections = projection_data['projections']
        goal = projection_data['goal']
        experience = projection_data['experience']
        
        # Projection overview
        st.markdown(f"### 📊 Projections for {goal.replace('_', ' ').title()} ({experience.title()} Level)")
        
        df = pd.DataFrame(projections)
        
        # Multi-metric projection chart
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Weight Projection', 'Body Composition', 'Muscle Gain', 'Fat Loss'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Weight projection
        fig.add_trace(
            go.Scatter(
                x=df['week'],
                y=df['weight'],
                mode='lines+markers',
                name='Projected Weight',
                line=dict(color=self.colors['primary'], width=3)
            ),
            row=1, col=1
        )
        
        # Body composition
        fig.add_trace(
            go.Scatter(
                x=df['week'],
                y=df['muscle_mass'],
                mode='lines',
                name='Muscle Mass',
                line=dict(color=self.colors['success'], width=2)
            ),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatter(
                x=df['week'],
                y=df['fat_mass'],
                mode='lines',
                name='Fat Mass',
                line=dict(color=self.colors['accent'], width=2)
            ),
            row=1, col=2
        )
        
        # Muscle gain
        fig.add_trace(
            go.Bar(
                x=df['week'],
                y=df['muscle_gain'],
                name='Muscle Gain',
                marker_color=self.colors['success'],
                opacity=0.7
            ),
            row=2, col=1
        )
        
        # Fat loss
        fig.add_trace(
            go.Bar(
                x=df['week'],
                y=df['fat_loss'],
                name='Fat Loss',
                marker_color=self.colors['accent'],
                opacity=0.7
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            template='plotly_dark',
            height=600,
            font=dict(color='white'),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Projection summary
        final_projection = projections[-1]
        initial_projection = projections[0]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            weight_change = final_projection['weight'] - initial_projection['weight']
            F1StyleSystem.metric_card(
                f"{weight_change:+.1f} kg",
                "Projected Weight Change"
            )
        
        with col2:
            F1StyleSystem.metric_card(
                f"+{final_projection['muscle_gain']:.1f} kg",
                "Projected Muscle Gain"
            )
        
        with col3:
            F1StyleSystem.metric_card(
                f"-{final_projection['fat_loss']:.1f} kg",
                "Projected Fat Loss"
            )
        
        with col4:
            bf_change = final_projection['body_fat_percentage'] - initial_projection['body_fat_percentage']
            F1StyleSystem.metric_card(
                f"{bf_change:+.1f}%",
                "Body Fat Change"
            )
        
        # QR Code for sharing projections
        st.markdown("### 📱 Share Your Projections")
        
        if st.button("🎨 Generate QR Code for Sharing"):
            projection_summary = {
                'goal': goal,
                'experience': experience,
                'projected_muscle_gain': final_projection['muscle_gain'],
                'projected_fat_loss': final_projection['fat_loss'],
                'duration_weeks': 12
            }
            
            qr_code = analytics_service.generate_qr_code_for_workout(projection_summary)
            
            if qr_code:
                # Display QR code
                qr_html = f'<img src="data:image/png;base64,{qr_code}" width="200">'
                st.markdown(qr_html, unsafe_allow_html=True)
                st.success("QR code generated! Share your fitness projections!")

# Global instance
analytics_dashboard = AnalyticsDashboard()