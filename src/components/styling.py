"""
Calisthenics Coach Pro - F1-Inspired Styling System
Provides reusable styling components and utilities for consistent theming
"""

import streamlit as st
from pathlib import Path

class F1StyleSystem:
    """F1-inspired styling system for consistent theming"""
    
    def __init__(self):
        self.load_custom_css()
    
    def load_custom_css(self):
        """Load custom CSS file"""
        css_file = Path(__file__).parent.parent.parent / "static" / "css" / "styles.css"
        
        if css_file.exists():
            with open(css_file) as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    
    @staticmethod
    def glass_card(content: str, variant: str = "default", class_name: str = ""):
        """Create a glassmorphism card component"""
        card_class = f"glass-card {class_name}"
        
        if variant == "primary":
            card_class += " glass-card--primary"
        elif variant == "secondary":
            card_class += " glass-card--secondary"
        elif variant == "danger":
            card_class += " glass-card--danger"
        
        st.markdown(f'<div class="{card_class}">{content}</div>', unsafe_allow_html=True)
    
    @staticmethod
    def metric_card(value: str, label: str, class_name: str = ""):
        """Create an enhanced metric card"""
        html = f"""
        <div class="metric-card {class_name}">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)
    
    @staticmethod
    def neon_text(text: str, color: str = "green"):
        """Create neon glowing text"""
        glow_class = "neon-glow" if color == "green" else "gold-glow"
        st.markdown(f'<span class="{glow_class}">{text}</span>', unsafe_allow_html=True)
    
    @staticmethod
    def animated_gradient_text(text: str):
        """Create animated gradient text"""
        st.markdown(f'<span class="animated-gradient-text">{text}</span>', unsafe_allow_html=True)
    
    @staticmethod
    def timer_display(time_str: str):
        """Create F1-style timer display"""
        html = f'<div class="timer-display">{time_str}</div>'
        st.markdown(html, unsafe_allow_html=True)
    
    @staticmethod
    def achievement_badge(icon: str, earned: bool = True):
        """Create achievement badge"""
        opacity = "1" if earned else "0.3"
        html = f"""
        <div class="achievement-badge" style="opacity: {opacity}">
            {icon}
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)
    
    @staticmethod
    def status_indicator(status: str, text: str = ""):
        """Create status indicator with color coding"""
        status_class = f"status-{status}"
        display_text = text or status.title()
        st.markdown(f'<span class="{status_class}">● {display_text}</span>', unsafe_allow_html=True)
    
    @staticmethod
    def grid_layout(columns: int = 2):
        """Create responsive grid layout"""
        grid_class = f"grid-{columns}"
        return st.container()
    
    @staticmethod
    def loading_shimmer(width: str = "100%", height: str = "20px"):
        """Create loading shimmer effect"""
        html = f"""
        <div class="shimmer" style="width: {width}; height: {height}; background: var(--glass-bg); border-radius: var(--radius-md);">
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)
    
    @staticmethod
    def floating_element(content: str):
        """Create floating animation element"""
        st.markdown(f'<div class="float">{content}</div>', unsafe_allow_html=True)
    
    @staticmethod
    def progress_bar_enhanced(progress: float, label: str = ""):
        """Create enhanced progress bar with animations"""
        progress_percent = min(100, max(0, progress * 100))
        html = f"""
        <div class="progress-container">
            {f'<div class="progress-label">{label}</div>' if label else ''}
            <div class="progress-bar">
                <div class="progress-fill" style="width: {progress_percent}%"></div>
            </div>
            <div class="progress-text">{progress_percent:.1f}%</div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)

class F1Colors:
    """F1 color palette constants"""
    NEON_GREEN = "#00ff88"
    NEON_GREEN_DARK = "#00cc6a"
    GOLD_ACCENT = "#ffd700"
    GOLD_ACCENT_DARK = "#ccaa00"
    RED_ACCENT = "#ff0040"
    RED_ACCENT_DARK = "#cc0033"
    BLUE_ACCENT = "#0099ff"
    BLUE_ACCENT_DARK = "#0077cc"
    PURPLE_ACCENT = "#8a2be2"
    ORANGE_ACCENT = "#ff6600"

class F1Animations:
    """F1 animation utilities"""
    
    @staticmethod
    def pulse_animation():
        """CSS for pulse animation"""
        return "animation: pulse 2s infinite;"
    
    @staticmethod
    def float_animation():
        """CSS for float animation"""
        return "animation: float 3s ease-in-out infinite;"
    
    @staticmethod
    def shimmer_animation():
        """CSS for shimmer animation"""
        return "animation: shimmer 2s infinite;"
    
    @staticmethod
    def gradient_animation():
        """CSS for gradient animation"""
        return "animation: gradient-shift 15s ease infinite;"

def inject_f1_theme():
    """Inject F1 theme into Streamlit app"""
    # Initialize styling system
    style_system = F1StyleSystem()
    
    # Add PWA meta tags
    st.markdown("""
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta name="theme-color" content="#00ff88">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <link rel="manifest" href="/manifest.json">
    """, unsafe_allow_html=True)
    
    # Add custom JavaScript for PWA functionality
    st.markdown("""
    <script src="/static/js/app.js"></script>
    <script>
        // Initialize PWA features
        if (typeof window.CalisthenicsCoachPro !== 'undefined') {
            console.log('Calisthenics Coach Pro PWA initialized');
        }
    </script>
    """, unsafe_allow_html=True)
    
    return style_system

# Utility functions for common styling patterns
def create_hero_section(title: str, subtitle: str = ""):
    """Create F1-style hero section"""
    html = f"""
    <div class="hero-section text-center mb-5">
        <h1 class="neon-glow">{title}</h1>
        {f'<p class="hero-subtitle">{subtitle}</p>' if subtitle else ''}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def create_section_header(title: str, description: str = ""):
    """Create section header with F1 styling"""
    html = f"""
    <div class="section-header mb-4">
        <h2>{title}</h2>
        {f'<p class="section-description">{description}</p>' if description else ''}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def create_stats_grid(stats: list):
    """Create responsive stats grid"""
    cols = st.columns(len(stats))
    for i, (value, label) in enumerate(stats):
        with cols[i]:
            F1StyleSystem.metric_card(value, label)

def create_feature_card(title: str, description: str, icon: str = "🏋️"):
    """Create feature showcase card"""
    html = f"""
    <div class="glass-card feature-card">
        <div class="feature-icon">{icon}</div>
        <h3>{title}</h3>
        <p>{description}</p>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)