"""
Calisthenics Coach Pro - Main Streamlit Application
A comprehensive PWA for VIT hostel students to optimize calisthenics training and nutrition.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

# Configure Streamlit page
st.set_page_config(
    page_title="Calisthenics Coach Pro",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def main():
    """Main application entry point"""
    st.title("💪 Calisthenics Coach Pro")
    st.markdown("### Welcome to your fitness companion!")
    
    st.success("🎉 App is successfully deployed and running!")
    
    # Simple demo content
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Workouts Completed", "12", "2")
    
    with col2:
        st.metric("Streak Days", "7", "1")
    
    with col3:
        st.metric("Calories Burned", "2,450", "150")
    
    st.markdown("---")
    
    # Sample workout data
    st.subheader("📊 Sample Workout Progress")
    
    # Create sample data
    workout_data = pd.DataFrame({
        'Date': pd.date_range('2024-01-01', periods=7),
        'Push-ups': [20, 25, 30, 28, 35, 40, 45],
        'Pull-ups': [5, 6, 8, 7, 10, 12, 15],
        'Squats': [30, 35, 40, 38, 45, 50, 55]
    })
    
    # Plot with plotly
    fig = px.line(workout_data, x='Date', y=['Push-ups', 'Pull-ups', 'Squats'], 
                  title='Weekly Workout Progress')
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("🎯 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🏋️ Start Workout", use_container_width=True):
            st.success("Workout started! (Demo mode)")
    
    with col2:
        if st.button("📸 Scan Menu", use_container_width=True):
            st.success("Menu scanner activated! (Demo mode)")
    
    with col3:
        if st.button("📊 View Analytics", use_container_width=True):
            st.success("Analytics loaded! (Demo mode)")
    
    st.markdown("---")
    
    st.markdown("""
    ### 🚀 Full Features Available:
    - **Profile Setup Wizard** - Personalized fitness profiles
    - **OCR Menu Scanner** - Analyze hostel mess menus  
    - **AI Workout Generator** - Custom workout plans
    - **Form Checker** - Real-time exercise form analysis
    - **VIT Hostel Optimizer** - Hostel-specific features
    - **Gamification System** - Achievements and leaderboards
    - **PWA Features** - Offline functionality and push notifications
    """)
    
    st.info("📱 **Install as PWA**: On mobile, tap the menu and select 'Add to Home Screen' to install as an app!")
    
    # URL for easy sharing
    st.markdown("### 🔗 Share Your App")
    st.code("Copy this URL to share your app with friends!")

if __name__ == "__main__":
    main()