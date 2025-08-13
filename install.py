#!/usr/bin/env python3
"""
Interview Scheduling Bot - Installation Script
Automatically installs dependencies and sets up the bot
"""

import subprocess
import sys
import os
import json

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        print("   Please upgrade Python and try again.")
        return False
    
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        # Install requirements
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        print("💡 Try running manually: pip install -r requirements.txt")
        return False
    except FileNotFoundError:
        print("❌ requirements.txt not found!")
        print("💡 Make sure you're in the correct directory.")
        return False

def setup_configuration():
    """Set up initial configuration"""
    print("\n⚙️ Setting up configuration...")
    
    try:
        from config import ConfigManager
        config_manager = ConfigManager()
        print("✅ Configuration initialized successfully!")
        
        # Display configuration summary
        print("\n📋 Current Configuration:")
        print(config_manager.get_config_summary())
        
        return True
    except Exception as e:
        print(f"❌ Error setting up configuration: {e}")
        return False

def setup_database():
    """Initialize the database"""
    print("\n🗄️ Setting up database...")
    
    try:
        from interview_bot import InterviewSchedulingBot
        bot = InterviewSchedulingBot()
        print("✅ Database initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False

def test_installation():
    """Test if installation was successful"""
    print("\n🧪 Testing installation...")
    
    try:
        # Test imports
        import streamlit
        import plotly
        import pandas
        from interview_bot import InterviewSchedulingBot
        from calendar_integration import CalendarManager
        from email_service import EmailService
        from config import ConfigManager
        
        print("✅ All modules imported successfully!")
        
        # Test basic functionality
        bot = InterviewSchedulingBot()
        response = bot.process_message("hello")
        
        if "Interview Scheduling Assistant" in response:
            print("✅ Bot functionality test passed!")
            return True
        else:
            print("⚠️ Bot test returned unexpected response")
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def display_next_steps():
    """Display next steps for the user"""
    print("\n" + "="*60)
    print("🎉 INSTALLATION COMPLETE!")
    print("="*60)
    
    print("""
🚀 READY TO USE! Here's what you can do:

📱 START THE WEB INTERFACE (Recommended):
   python run_web_app.py
   
   Then open: http://localhost:8501

💻 START COMMAND LINE INTERFACE:
   python interview_bot.py

🎬 RUN DEMO WITH SAMPLE DATA:
   python web_demo.py

⚙️ CONFIGURE SETTINGS:
   python config.py

🔧 NEXT STEPS:
1. Set up email credentials (optional):
   export INTERVIEW_BOT_EMAIL="your-email@company.com"
   export INTERVIEW_BOT_EMAIL_PASSWORD="your-app-password"

2. Configure calendar integration (optional):
   - Google Calendar: Set GOOGLE_CREDENTIALS_FILE
   - Outlook: Set OUTLOOK_CLIENT_ID and OUTLOOK_CLIENT_SECRET

3. Customize company settings in the web interface

📚 DOCUMENTATION:
   See README.md for detailed setup and usage instructions

🆘 NEED HELP?
   - Check troubleshooting section in README.md
   - Enable debug mode: export DEBUG_MODE=true
   - Run individual component tests

🎯 QUICK START:
   python run_web_app.py
    """)

def main():
    """Main installation function"""
    print("🤖 Interview Scheduling Bot - Installation Script")
    print("="*60)
    print("This script will install dependencies and set up the bot.\n")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Installation failed at dependency installation step.")
        sys.exit(1)
    
    # Set up configuration
    if not setup_configuration():
        print("\n❌ Installation failed at configuration setup step.")
        sys.exit(1)
    
    # Set up database
    if not setup_database():
        print("\n❌ Installation failed at database setup step.")
        sys.exit(1)
    
    # Test installation
    if not test_installation():
        print("\n⚠️ Installation completed but tests failed.")
        print("You may still be able to use the bot, but some features might not work.")
    
    # Display next steps
    display_next_steps()
    
    # Ask if user wants to start the web interface
    print("\n" + "="*60)
    start_web = input("🌐 Start the web interface now? (y/n): ").lower()
    
    if start_web == 'y':
        print("\n🚀 Starting web interface...")
        try:
            subprocess.run([sys.executable, 'run_web_app.py'])
        except KeyboardInterrupt:
            print("\n\n👋 Thanks for using the Interview Scheduling Bot!")
        except Exception as e:
            print(f"\n❌ Error starting web interface: {e}")
            print("💡 Try running manually: python run_web_app.py")
    else:
        print("\n💡 To start the web interface later, run: python run_web_app.py")
        print("👋 Installation complete! Enjoy using the Interview Scheduling Bot!")

if __name__ == "__main__":
    main() 