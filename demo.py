#!/usr/bin/env python3
"""
Interview Scheduling Bot - Complete Demo
Demonstrates all components working together
"""

import sys
import datetime
from interview_bot import InterviewSchedulingBot
from calendar_integration import CalendarManager
from email_service import EmailService, EmailConfig
from config import ConfigManager

def demo_complete_flow():
    """Demonstrate the complete interview scheduling flow"""
    print("🎬 Interview Scheduling Bot - Complete Demo")
    print("=" * 60)
    
    # Initialize configuration
    print("\n1️⃣ Initializing Configuration...")
    config_manager = ConfigManager()
    print(config_manager.get_config_summary())
    
    # Initialize calendar manager
    print("\n2️⃣ Setting up Calendar Integration...")
    calendar_manager = CalendarManager()
    
    # Initialize email service
    print("\n3️⃣ Setting up Email Service...")
    email_config = EmailConfig(
        sender_name="Demo Interview Bot",
        company_name="Demo Tech Company"
    )
    email_service = EmailService(email_config)
    
    # Demo automated scheduling
    print("\n4️⃣ Demonstrating Automated Scheduling...")
    
    # Simulate candidate data
    candidate_data = {
        'name': 'Alice Johnson',
        'email': 'alice.johnson@email.com',
        'position': 'Senior Software Engineer',
        'phone': '+1-555-0123'
    }
    
    # Find available slots
    print(f"\n🔍 Finding available slots for {candidate_data['name']}...")
    today = datetime.date.today()
    end_date = today + datetime.timedelta(days=7)
    
    available_slots = calendar_manager.find_available_slots(
        "hiring.manager@company.com",
        today,
        end_date,
        duration_minutes=60
    )
    
    if available_slots:
        selected_slot = available_slots[0]
        print(f"✅ Selected slot: {selected_slot.strftime('%A, %B %d at %I:%M %p')}")
        
        # Create calendar event
        print(f"\n📅 Creating calendar event...")
        success = calendar_manager.create_interview_event(
            candidate_name=candidate_data['name'],
            candidate_email=candidate_data['email'],
            interviewer_email="hiring.manager@company.com",
            position=candidate_data['position'],
            start_time=selected_slot,
            duration_minutes=60
        )
        
        if success:
            print("✅ Calendar event created successfully!")
            
            # Send confirmation email
            print(f"\n📧 Sending confirmation email...")
            email_success = email_service.send_interview_confirmation(
                candidate_name=candidate_data['name'],
                candidate_email=candidate_data['email'],
                position=candidate_data['position'],
                interview_date=selected_slot.strftime('%A, %B %d, %Y'),
                interview_time=selected_slot.strftime('%I:%M %p'),
                duration=60,
                interviewer_name="Sarah Smith",
                location="Conference Room A / Video Call"
            )
            
            if email_success:
                print("✅ Confirmation email sent!")
                
                # Send interviewer notification
                print(f"\n📬 Notifying interviewer...")
                interviewer_success = email_service.send_interviewer_notification(
                    interviewer_name="Sarah Smith",
                    interviewer_email="sarah.smith@company.com",
                    candidate_name=candidate_data['name'],
                    candidate_email=candidate_data['email'],
                    position=candidate_data['position'],
                    interview_date=selected_slot.strftime('%A, %B %d, %Y'),
                    interview_time=selected_slot.strftime('%I:%M %p'),
                    duration=60,
                    location="Conference Room A"
                )
                
                if interviewer_success:
                    print("✅ Interviewer notified!")
    
    print(f"\n🎉 Demo completed successfully!")
    return True

def demo_conversation_bot():
    """Demonstrate the conversational interface"""
    print("\n" + "="*60)
    print("🤖 Conversational Bot Demo")
    print("="*60)
    
    bot = InterviewSchedulingBot()
    
    # Simulate a conversation
    test_messages = [
        "hello",
        "My name is John Doe, email is john.doe@email.com, applying for Data Scientist position",
        "2",
        "yes"
    ]
    
    print("\n🎭 Simulating candidate conversation...")
    response = bot.process_message("hello")
    print(f"Bot: {response}")
    
    for i, message in enumerate(test_messages[1:], 1):
        print(f"\nCandidate: {message}")
        response = bot.process_message(message)
        print(f"Bot: {response}")
        
        if i >= 3:  # Stop after confirmation
            break
    
    print("\n✅ Conversation demo completed!")

def demo_individual_components():
    """Demonstrate individual components"""
    print("\n" + "="*60)
    print("🔧 Individual Components Demo")
    print("="*60)
    
    print("\n📅 Calendar Integration Demo:")
    print("-" * 30)
    
    # Calendar demo
    calendar_manager = CalendarManager()
    test_time = datetime.datetime.now() + datetime.timedelta(days=1, hours=2)
    test_end = test_time + datetime.timedelta(hours=1)
    
    print(f"Checking availability for {test_time.strftime('%Y-%m-%d %H:%M')}...")
    is_available = calendar_manager.check_availability(
        "test@company.com", test_time, test_end
    )
    print(f"Available: {'✅ Yes' if is_available else '❌ No'}")
    
    print("\n📧 Email Service Demo:")
    print("-" * 30)
    
    # Email demo
    email_config = EmailConfig(sender_name="Demo Bot")
    email_service = EmailService(email_config)
    
    print("Sending demo reminder email...")
    email_service.send_interview_reminder(
        candidate_name="Demo User",
        candidate_email="demo@email.com",
        position="Demo Position",
        interview_date="Tomorrow",
        interview_time="2:00 PM",
        location="Conference Room",
        meeting_link="https://meet.company.com/demo"
    )
    
    print("\n⚙️ Configuration Demo:")
    print("-" * 30)
    
    # Config demo
    config_manager = ConfigManager()
    issues = config_manager.validate_config()
    
    print("Configuration validation:")
    if issues['warnings']:
        for warning in issues['warnings']:
            print(f"⚠️ {warning}")
    if not issues['errors'] and not issues['warnings']:
        print("✅ All configurations valid!")

def main():
    """Main demo function"""
    print("🚀 Welcome to the Interview Scheduling Bot Demo!")
    print("This demo showcases all the features and capabilities.")
    print("\nSelect a demo option:")
    print("1. Complete Flow Demo (automated scheduling)")
    print("2. Conversational Bot Demo (chat interface)")
    print("3. Individual Components Demo")
    print("4. Run All Demos")
    print("5. Exit")
    
    try:
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            demo_complete_flow()
        elif choice == '2':
            demo_conversation_bot()
        elif choice == '3':
            demo_individual_components()
        elif choice == '4':
            demo_complete_flow()
            demo_conversation_bot() 
            demo_individual_components()
        elif choice == '5':
            print("Thanks for trying the Interview Scheduling Bot! 👋")
            return
        else:
            print("Invalid choice. Please run the demo again.")
            
    except KeyboardInterrupt:
        print("\n\nDemo interrupted. Goodbye! 👋")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main() 