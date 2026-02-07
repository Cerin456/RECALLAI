# run_recallai.py
#!/usr/bin/env python3
"""
RecallAI - Long-Form Memory System
Run this file to start the application
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check and install required dependencies"""
    required_packages = [
        'streamlit', 'plotly', 'pandas', 'numpy',
        'pydantic', 'streamlit-option-menu'
    ]
    
    print("🔍 Checking dependencies...")
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            print(f"⚠️  Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
    print("✅ All dependencies installed!")

def start_application():
    """Start the RecallAI application"""
    print("\n" + "="*50)
    print("🚀 Starting RecallAI - Intelligent Memory System")
    print("="*50)
    print("\n📊 Dashboard will open in your browser...")
    print("🌐 Access at: http://localhost:8501")
    print("\nPress Ctrl+C to stop the application")
    print("-"*50)
    
    # Run Streamlit app
    subprocess.run([
        "streamlit", "run", "recallai_app.py",
        "--server.port", "8501",
        "--server.headless", "false",
        "--theme.base", "light",
        "--theme.primaryColor", "#4F46E5",
        "--theme.backgroundColor", "#FFFFFF",
        "--theme.secondaryBackgroundColor", "#F8FAFC",
        "--theme.textColor", "#1F2937"
    ])

if __name__ == "__main__":
    check_dependencies()
    start_application()