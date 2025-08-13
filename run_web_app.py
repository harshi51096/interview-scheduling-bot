#!/usr/bin/env python3
"""
Launcher script for the Interview Scheduling Bot Streamlit Web App
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['streamlit', 'plotly', 'pandas']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   • {package}")
        print("\n📦 Installing missing packages...")
        
        # Try to install missing packages automatically
        try:
            import subprocess
            import sys
            for package in missing_packages:
                print(f"Installing {package}...")
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print("✅ Packages installed successfully!")
            return True
        except Exception as e:
            print(f"❌ Auto-install failed: {e}")
            print("Please install manually:")
            print("   pip install streamlit plotly pandas")
            return False
    
    return True

def run_streamlit_app():
    """Run the Streamlit application"""
    print("🚀 Starting Interview Scheduling Bot Web Interface...")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Set Streamlit configuration
    os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
    
    # Run Streamlit app
    try:
        cmd = [
            sys.executable, '-m', 'streamlit', 'run', 'streamlit_app.py',
            '--server.port=8501',
            '--server.address=localhost',
            '--browser.serverAddress=localhost',
            '--browser.gatherUsageStats=false',
            '--theme.primaryColor=#667eea',
            '--theme.backgroundColor=#ffffff',
            '--theme.secondaryBackgroundColor=#f0f2f6',
            '--theme.textColor=#262730'
        ]
        
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Thanks for using the Interview Scheduling Bot!")
    except Exception as e:
        print(f"\n❌ Error running Streamlit app: {e}")
        print("💡 Try running manually: streamlit run streamlit_app.py")

if __name__ == "__main__":
    print("🤖 Interview Scheduling Bot - Web Interface Launcher")
    print("=" * 60)
    
    # Check if streamlit_app.py exists
    if not os.path.exists('streamlit_app.py'):
        print("❌ streamlit_app.py not found!")
        print("Please make sure you're in the correct directory.")
        sys.exit(1)
    
    run_streamlit_app() 