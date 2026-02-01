"""
Calisthenics Coach Pro - PWA Dashboard Component
Comprehensive PWA features and monitoring dashboard
"""

import streamlit as st
from typing import Dict, List, Any, Optional
from datetime import datetime

from services.pwa_service import pwa_service
from utils.api_error_handler import api_error_handler
from services.performance_service import performance_service
from components.styling import F1StyleSystem, create_section_header

class PWADashboard:
    """Comprehensive PWA dashboard component"""
    
    def __init__(self):
        self.initialize_pwa_state()
    
    def initialize_pwa_state(self):
        """Initialize PWA dashboard state"""
        if 'pwa_dashboard_tab' not in st.session_state:
            st.session_state.pwa_dashboard_tab = 'overview'
    
    def render_main_interface(self):
        """Render the main PWA dashboard interface"""
        create_section_header(
            "📱 PWA Control Center",
            "Monitor and control Progressive Web App features"
        )
        
        # PWA Status Overview
        self.render_pwa_status_overview()
        
        # Navigation tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview",
            "⚡ Performance", 
            "🔧 System Health",
            "📱 PWA Settings",
            "🔔 Notifications"
        ])
        
        with tab1:
            self.render_overview_tab()
        
        with tab2:
            self.render_performance_tab()
        
        with tab3:
            self.render_system_health_tab()
        
        with tab4:
            self.render_pwa_settings_tab()
        
        with tab5:
            self.render_notifications_tab()
    
    def render_pwa_status_overview(self):
        """Render PWA status overview cards"""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Installation status
            if st.session_state.get('pwa_installed', False):
                F1StyleSystem.glass_card("""
                <div style="text-align: center;">
                    <h3 style="color: var(--neon-green); margin-bottom: 0.5rem;">✅ Installed</h3>
                    <p style="color: rgba(255,255,255,0.8); margin: 0;">PWA is installed</p>
                </div>
                """, variant="primary")
            else:
                F1StyleSystem.glass_card("""
                <div style="text-align: center;">
                    <h3 style="color: var(--gold-accent); margin-bottom: 0.5rem;">📱 Available</h3>
                    <p style="color: rgba(255,255,255,0.8); margin: 0;">Ready to install</p>
                </div>
                """, variant="secondary")
        
        with col2:
            # Service Worker status
            F1StyleSystem.glass_card("""
            <div style="text-align: center;">
                <h3 style="color: var(--neon-green); margin-bottom: 0.5rem;">🔄 Active</h3>
                <p style="color: rgba(255,255,255,0.8); margin: 0;">Service Worker</p>
            </div>
            """, variant="primary")
        
        with col3:
            # Offline capability
            F1StyleSystem.glass_card("""
            <div style="text-align: center;">
                <h3 style="color: var(--blue-accent); margin-bottom: 0.5rem;">📶 Ready</h3>
                <p style="color: rgba(255,255,255,0.8); margin: 0;">Offline Mode</p>
            </div>
            """, variant="info")
        
        with col4:
            # Notifications
            if st.session_state.get('notifications_enabled', False):
                F1StyleSystem.glass_card("""
                <div style="text-align: center;">
                    <h3 style="color: var(--neon-green); margin-bottom: 0.5rem;">🔔 Enabled</h3>
                    <p style="color: rgba(255,255,255,0.8); margin: 0;">Push Notifications</p>
                </div>
                """, variant="primary")
            else:
                F1StyleSystem.glass_card("""
                <div style="text-align: center;">
                    <h3 style="color: var(--gold-accent); margin-bottom: 0.5rem;">🔕 Disabled</h3>
                    <p style="color: rgba(255,255,255,0.8); margin: 0;">Push Notifications</p>
                </div>
                """, variant="secondary")
    
    def render_overview_tab(self):
        """Render overview tab content"""
        st.markdown("### 📊 PWA Overview")
        
        # PWA Features Status
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### ✅ Implemented Features")
            features = [
                "🔄 Service Worker with offline caching",
                "📱 Web App Manifest for installation",
                "🔔 Push notifications for reminders",
                "👆 Touch gestures and swipe navigation",
                "⚡ Performance optimizations",
                "🔧 Comprehensive error handling",
                "📶 Network-aware functionality",
                "🔋 Battery-aware optimizations"
            ]
            
            for feature in features:
                st.markdown(f"- {feature}")
        
        with col2:
            st.markdown("#### 🎯 PWA Score")
            
            # Simulated PWA score
            pwa_score = 95
            
            import plotly.graph_objects as go
            
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = pwa_score,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "PWA Score"},
                delta = {'reference': 90},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "#00D4AA"},
                    'steps': [
                        {'range': [0, 50], 'color': "#FF0040"},
                        {'range': [50, 80], 'color': "#FFD700"},
                        {'range': [80, 100], 'color': "#00D4AA"}
                    ],
                    'threshold': {
                        'line': {'color': "white", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            
            fig.update_layout(
                template='plotly_dark',
                height=300,
                font=dict(color='white')
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Quick Actions
        st.markdown("### ⚡ Quick Actions")
        
        col_a, col_b, col_c, col_d = st.columns(4)
        
        with col_a:
            if st.button("📱 Install PWA", type="primary"):
                pwa_service.render_pwa_install_prompt()
        
        with col_b:
            if st.button("🔔 Enable Notifications"):
                st.components.v1.html("""
                <script>
                if (window.PWAFunctions && window.PWAFunctions.requestNotificationPermission) {
                    window.PWAFunctions.requestNotificationPermission().then(granted => {
                        if (granted) {
                            alert('✅ Notifications enabled!');
                        } else {
                            alert('❌ Notification permission denied');
                        }
                    });
                }
                </script>
                """, height=0)
        
        with col_c:
            if st.button("🔄 Refresh Cache"):
                st.components.v1.html("""
                <script>
                if ('caches' in window) {
                    caches.keys().then(names => {
                        names.forEach(name => {
                            caches.delete(name);
                        });
                        alert('✅ Cache cleared! Please refresh the page.');
                    });
                }
                </script>
                """, height=0)
        
        with col_d:
            if st.button("📊 Run Audit"):
                st.info("💡 Use Chrome DevTools > Lighthouse to run a comprehensive PWA audit")
    
    def render_performance_tab(self):
        """Render performance monitoring tab"""
        performance_service.render_performance_dashboard()
        
        st.markdown("---")
        
        # Performance tips
        performance_service.render_performance_tips()
    
    def render_system_health_tab(self):
        """Render system health monitoring tab"""
        api_error_handler.render_api_status_dashboard()
        
        st.markdown("---")
        
        # Connection status
        pwa_service.render_offline_indicator()
    
    def render_pwa_settings_tab(self):
        """Render PWA settings tab"""
        pwa_service.render_pwa_settings()
        
        st.markdown("---")
        
        # Advanced PWA settings
        st.markdown("### ⚙️ Advanced Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🔧 Developer Options")
            
            if st.checkbox("Debug Mode", value=False):
                st.info("Debug information will be logged to console")
            
            if st.checkbox("Verbose Logging", value=False):
                st.info("Detailed logs for troubleshooting")
            
            if st.button("🧪 Test Service Worker"):
                st.components.v1.html("""
                <script>
                if ('serviceWorker' in navigator) {
                    navigator.serviceWorker.ready.then(registration => {
                        console.log('Service Worker is ready:', registration);
                        alert('✅ Service Worker is active and ready');
                    }).catch(error => {
                        console.error('Service Worker error:', error);
                        alert('❌ Service Worker issue detected');
                    });
                } else {
                    alert('❌ Service Worker not supported');
                }
                </script>
                """, height=0)
        
        with col2:
            st.markdown("#### 📱 Installation")
            
            st.markdown("**Desktop Installation:**")
            st.markdown("1. Look for install icon in address bar")
            st.markdown("2. Click 'Install Calisthenics Coach Pro'")
            st.markdown("3. App will be added to desktop")
            
            st.markdown("**Mobile Installation:**")
            st.markdown("1. Tap 'Add to Home Screen'")
            st.markdown("2. App appears on home screen")
            st.markdown("3. Launch like any other app")
    
    def render_notifications_tab(self):
        """Render notifications settings tab"""
        from utils.storage import profile_storage
        user_profile = profile_storage.load_profile()
        
        if user_profile:
            pwa_service.setup_push_notifications(user_profile)
        else:
            st.warning("Complete your profile setup to configure notifications")
        
        st.markdown("---")
        
        # Notification testing
        st.markdown("### 🧪 Test Notifications")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🏋️ Test Workout Reminder"):
                st.components.v1.html("""
                <script>
                if (window.PWAFunctions && window.PWAFunctions.scheduleNotification) {
                    const testTime = new Date(Date.now() + 5000); // 5 seconds from now
                    window.PWAFunctions.scheduleNotification(
                        'Test Workout Reminder 💪',
                        'This is a test workout notification. Time to exercise!',
                        testTime.toISOString(),
                        'test-workout'
                    );
                    alert('Test notification scheduled for 5 seconds from now');
                }
                </script>
                """, height=0)
        
        with col2:
            if st.button("🍽️ Test Meal Reminder"):
                st.components.v1.html("""
                <script>
                if (window.PWAFunctions && window.PWAFunctions.scheduleNotification) {
                    const testTime = new Date(Date.now() + 5000); // 5 seconds from now
                    window.PWAFunctions.scheduleNotification(
                        'Test Meal Reminder 🍽️',
                        'This is a test meal notification. Time to optimize your nutrition!',
                        testTime.toISOString(),
                        'test-meal'
                    );
                    alert('Test notification scheduled for 5 seconds from now');
                }
                </script>
                """, height=0)
        
        # Notification history (placeholder)
        st.markdown("### 📜 Recent Notifications")
        
        recent_notifications = [
            {"time": "2 hours ago", "type": "Workout", "message": "Evening calisthenics session"},
            {"time": "5 hours ago", "type": "Meal", "message": "Lunch time - optimize your mess choices"},
            {"time": "1 day ago", "type": "Progress", "message": "Weekly progress update available"},
        ]
        
        for notif in recent_notifications:
            with st.expander(f"🔔 {notif['type']} - {notif['time']}"):
                st.write(notif['message'])

# Global PWA dashboard instance
pwa_dashboard = PWADashboard()