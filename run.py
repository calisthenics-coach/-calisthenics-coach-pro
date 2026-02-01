#!/usr/bin/env python3
"""
Calisthenics Coach Pro - Development Server
Simple script to run the Streamlit app with proper configuration
"""

import subprocess
import sys
import os
from pathlib import Path

def check_requirements():
    """Check if requirements are installed"""
    try:
        import streamlit
        import plotly
        import mediapipe
        import easyocr
        print("✅ All core dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def check_config():
    """Check if configuration files exist"""
    config_files = [
        '.streamlit/config.toml',
        'config/settings.py',
        'manifest.json',
        'sw.js'
    ]
    
    missing_files = []
    for file in config_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing configuration files: {missing_files}")
        return False
    
    print("✅ All configuration files are present")
    return True

def run_app():
    """Run the Streamlit application"""
    print("🚀 Starting Calisthenics Coach Pro...")
    print("📱 PWA features available in Chrome/Edge")
    print("🌐 Access at: http://localhost:8501")
    print("⚡ Press Ctrl+C to stop")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Shutting down Calisthenics Coach Pro")
    except Exception as e:
        print(f"❌ Error running app: {e}")

def main():
    """Main entry point"""
    print("🏋️ Calisthenics Coach Pro - Development Server")
    print("=" * 50)
    
    # Check dependencies
    if not check_requirements():
        sys.exit(1)
    
    # Check configuration
    if not check_config():
        print("⚠️  Some configuration files are missing, but app should still run")
    
    # Check for secrets file
    if not Path('.streamlit/secrets.toml').exists():
        print("⚠️  No secrets.toml found - API features will be limited")
        print("   Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml")
        print("   and add your API keys for full functionality")
    
    print()
    run_app()

if __name__ == "__main__":
    main()