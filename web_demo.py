#!/usr/bin/env python3
"""
Web Interface Demo Script
Demonstrates the Streamlit web interface capabilities
"""

import sqlite3
import datetime
import random
from interview_bot import InterviewSchedulingBot
from config import ConfigManager

def create_demo_data():
    """Create demo interview data for testing the web interface"""
    print("🎬 Creating demo data for web interface...")
    
    # Sample candidates and positions
    candidates = [
        ("Alice Johnson", "alice.johnson@email.com", "Senior Software Engineer"),
        ("Bob Smith", "bob.smith@email.com", "Data Scientist"),
        ("Carol Davis", "carol.davis@email.com", "Product Manager"),
        ("David Wilson", "david.wilson@email.com", "Frontend Developer"),
        ("Emma Brown", "emma.brown@email.com", "DevOps Engineer"),
        ("Frank Miller", "frank.miller@email.com", "Backend Developer"),
        ("Grace Lee", "grace.lee@email.com", "UX Designer"),
        ("Henry Taylor", "henry.taylor@email.com", "Machine Learning Engineer"),
        ("Ivy Chen", "ivy.chen@email.com", "Full Stack Developer"),
        ("Jack Rodriguez", "jack.rodriguez@email.com", "Cloud Architect")
    ]
    
    statuses = ["scheduled", "completed", "cancelled", "rescheduled"]
    interviewers = [
        "sarah.smith@company.com",
        "john.doe@company.com", 
        "lisa.wang@company.com",
        "mike.johnson@company.com"
    ]
    
    # Connect to database
    conn = sqlite3.connect("interviews.db")
    cursor = conn.cursor()
    
    # Clear existing demo data (optional)
    # cursor.execute("DELETE FROM interviews WHERE candidate_name LIKE '%Demo%'")
    
    # Create demo interviews
    base_date = datetime.datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    
    for i, (name, email, position) in enumerate(candidates):
        # Create interviews spread over the next 14 days
        days_offset = random.randint(0, 14)
        hour_offset = random.choice([0, 1, 2, 4, 5, 6, 7])  # Business hours
        
        interview_time = base_date + datetime.timedelta(days=days_offset, hours=hour_offset)
        status = random.choice(statuses)
        interviewer = random.choice(interviewers)
        
        cursor.execute('''
            INSERT INTO interviews 
            (candidate_name, candidate_email, position, interview_time, interviewer, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, email, position, interview_time.isoformat(), interviewer, status))
        
        print(f"✅ Created interview: {name} - {position} on {interview_time.strftime('%Y-%m-%d %H:%M')}")
    
    conn.commit()
    conn.close()
    
    print(f"🎉 Created {len(candidates)} demo interviews!")

def test_bot_conversation():
    """Test the bot conversation flow"""
    print("\n🤖 Testing bot conversation flow...")
    
    bot = InterviewSchedulingBot()
    
    # Test conversation
    test_messages = [
        "hello",
        "My name is Test User, email test@example.com, applying for Software Engineer",
        "2",
        "yes"
    ]
    
    print("\n" + "="*50)
    for i, message in enumerate(test_messages):
        if i == 0:
            print("Starting conversation...")
            response = bot.process_message(message)
        else:
            print(f"\nUser: {message}")
            response = bot.process_message(message)
        
        print(f"Bot: {response[:200]}..." if len(response) > 200 else f"Bot: {response}")
        
        if "successfully scheduled" in response.lower():
            break
    
    print("\n✅ Bot conversation test completed!")

def display_web_interface_info():
    """Display information about the web interface"""
    print("\n" + "="*60)
    print("🌐 STREAMLIT WEB INTERFACE")
    print("="*60)
    
    print("""
🚀 The web interface is now running! Here's what you can do:

📋 PAGES AVAILABLE:
├── 🗓️ Schedule Interview    - Candidate-facing chat interface
├── 📊 Admin Dashboard       - Analytics and interview management  
├── 📅 Calendar Management   - Availability and scheduling settings
└── ⚙️ Configuration        - System settings and preferences

🎯 KEY FEATURES:
• Real-time chat with the scheduling bot
• Beautiful dashboard with charts and metrics
• Interactive calendar with availability heatmap
• Interview management with filters and bulk actions
• Configuration panel for easy setup
• Responsive design for mobile and desktop

🔗 ACCESS:
• URL: http://localhost:8501
• The interface should open automatically in your browser
• If not, copy the URL above into your browser

💡 DEMO DATA:
• {len(get_interview_count())} sample interviews have been created
• Try different pages to see all features
• Admin dashboard shows charts and analytics
• Calendar page displays availability heatmap

🎮 THINGS TO TRY:
1. Go to "Schedule Interview" and chat with the bot
2. Check "Admin Dashboard" for analytics
3. View "Calendar Management" for availability
4. Update settings in "Configuration"
5. Test different filters and bulk actions
    """.format(len=lambda: 10))  # Placeholder for demo data count

def get_interview_count():
    """Get current interview count"""
    try:
        conn = sqlite3.connect("interviews.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM interviews")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except:
        return 0

def main():
    """Main demo function"""
    print("🎬 Interview Scheduling Bot - Web Interface Demo")
    print("="*60)
    
    # Check if we should create demo data
    current_count = get_interview_count()
    
    if current_count == 0:
        print("📊 No existing data found. Creating demo data...")
        create_demo_data()
    else:
        print(f"📊 Found {current_count} existing interviews in database.")
        create_new = input("Create additional demo data? (y/n): ").lower()
        if create_new == 'y':
            create_demo_data()
    
    # Test bot functionality
    print("\n🧪 Testing bot functionality...")
    test_bot_conversation()
    
    # Display web interface info
    display_web_interface_info()
    
    print("\n🎉 Demo setup complete!")
    print("\n💡 Pro tip: Keep this terminal open to see any debug output from the web app.")
    
    # Keep script running to show continuous demo
    try:
        print("\n⏳ Web interface is running... Press Ctrl+C to stop.")
        while True:
            import time
            time.sleep(10)
            # Could add periodic status updates here
    except KeyboardInterrupt:
        print("\n\n👋 Demo stopped. Web interface may still be running in background.")
        print("💡 To manually stop Streamlit: Find the process and kill it, or restart your terminal.")

if __name__ == "__main__":
    main() 