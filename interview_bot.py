#!/usr/bin/env python3
"""
Interview Scheduling Bot
An AI-powered chatbot that can interact with candidates to find suitable interview times,
check hiring manager availability, and send calendar invites.
"""

import os
import re
import json
import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sqlite3
import pytz

class ConversationState(Enum):
    GREETING = "greeting"
    ASK_NAME = "ask_name"
    ASK_EMAIL = "ask_email"
    ASK_POSITION = "ask_position"
    COLLECTING_INFO = "collecting_info"
    SUGGESTING_TIMES = "suggesting_times"
    CONFIRMING = "confirming"
    COMPLETED = "completed"

@dataclass
class Candidate:
    name: str
    email: str
    phone: Optional[str] = None
    position: str = ""
    preferred_times: List[str] = None
    timezone: str = "UTC"

@dataclass
class TimeSlot:
    start_time: datetime.datetime
    end_time: datetime.datetime
    interviewer: str
    available: bool = True

class InterviewSchedulingBot:
    def __init__(self, config: Optional[Dict] = None, db_path: str = "interviews.db"):
        self.state = ConversationState.GREETING
        self.candidate = None
        self.suggested_slots = []
        self.confirmed_slot = None
        self.db_path = db_path
        self.init_database()
        
        # Load configuration
        self.config = config if config is not None else self._load_bot_config()
    
    def _load_bot_config(self) -> Dict:
        """Load configuration from config.json"""
        try:
            # Get absolute path to config file
            script_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(script_dir, "config.json")
            
            with open(config_path, "r") as f:
                config_data = json.load(f)
                # Flatten the configuration for the bot
                flat_config = {}
                for section_name, section_settings in config_data.items():
                    if isinstance(section_settings, dict):
                        for key, value in section_settings.items():
                            flat_config[key] = value
                return flat_config
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading config: {e}")
            return {} # Return empty config if not found or invalid
    
    def init_database(self):
        """Initialize SQLite database for storing interview data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Use CREATE TABLE IF NOT EXISTS to avoid data loss and ensure base schema exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_name TEXT NOT NULL,
                candidate_email TEXT NOT NULL,
                candidate_phone TEXT,
                position TEXT,
                interview_time TEXT,
                interviewer TEXT,
                status TEXT DEFAULT 'scheduled',
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interviewers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                employee_id TEXT,
                department TEXT,
                skills TEXT,
                grade TEXT,
                skill TEXT
            )
        ''')

        # Seed the interviewers table with a default hiring manager only if the table is empty
        cursor.execute("SELECT COUNT(*) FROM interviewers")
        if cursor.fetchone()[0] == 0:
            try:
                cursor.execute("""
                    INSERT INTO interviewers (name, email, employee_id, department, skills, grade, skill) 
                    VALUES ('Hiring Manager', 'hiring@company.com', '1001', 'HR', 'Recruiting, Sourcing', 'L5', 'Python')
                """)
            except sqlite3.IntegrityError:
                # Ignore if the default user somehow gets created in a race condition
                pass
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS availability (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interviewer_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                hour INTEGER NOT NULL,
                FOREIGN KEY (interviewer_id) REFERENCES interviewers(id)
            )
        ''')

        # Schema migration utility (run AFTER tables exist)
        def add_column_if_not_exists(table_name, column_name, column_type):
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [info[1] for info in cursor.fetchall()]
            if column_name not in columns:
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")

        add_column_if_not_exists("interviewers", "grade", "TEXT")
        add_column_if_not_exists("interviewers", "skill", "TEXT")
        add_column_if_not_exists("interviews", "notes", "TEXT")
        
        conn.commit()
        conn.close()
    
    def process_message(self, message: str) -> str:
        """Process incoming message and return appropriate response"""
        message = message.strip().lower()
        
        if self.state == ConversationState.GREETING:
            return self.handle_greeting(message)
        elif self.state == ConversationState.ASK_NAME:
            return self.handle_name_collection(message)
        elif self.state == ConversationState.ASK_EMAIL:
            return self.handle_email_collection(message)
        elif self.state == ConversationState.ASK_POSITION:
            return self.handle_position_collection(message)
        elif self.state == ConversationState.SUGGESTING_TIMES:
            return self.handle_time_selection(message)
        elif self.state == ConversationState.CONFIRMING:
            return self.handle_confirmation(message)
        else:
            return "Thank you! Your interview has been scheduled. You'll receive a calendar invite shortly."
    
    def handle_greeting(self, message: str) -> str:
        """Handle initial greeting and start info collection"""
        self.state = ConversationState.ASK_NAME
        self.candidate = Candidate(name="", email="")
        
        return (
            f"Hello! I'm the {self.config.get('company_name', 'Tech Company')} Interview Scheduling Assistant. "
            "I'm here to help you schedule your interview.\n\n"
            "First, could you please tell me your full name?"
        )

    def handle_name_collection(self, message: str) -> str:
        """Handle the collection of the user's name."""
        # Simple name extraction: take the whole message as the name.
        # In a real-world scenario, you'd want more sophisticated validation.
        self.candidate.name = message.strip().title()
        self.state = ConversationState.ASK_EMAIL
        return f"Thank you, {self.candidate.name}. What is your email address?"

    def handle_email_collection(self, message: str) -> str:
        """Handle the collection of the user's email."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, message)
        if emails:
            self.candidate.email = emails[0]
            self.state = ConversationState.ASK_POSITION
            return "Great. And what position are you applying for?"
        else:
            return "That doesn't look like a valid email address. Could you please try again?"

    def handle_position_collection(self, message: str) -> str:
        """Handle the collection of the user's desired position."""
        self.candidate.position = message.strip()
        self.state = ConversationState.SUGGESTING_TIMES
        return f"Perfect. I will now look for available time slots for the {self.candidate.position} position." + self.suggest_available_times()
    
    def suggest_available_times(self) -> str:
        """Generate and suggest available interview times"""
        available_slots = self.get_available_slots()
        
        if not available_slots:
            return (
                "I'm sorry, but there are no available slots in the next few days. "
                "Let me check with the hiring manager and get back to you with more options."
            )
        
        self.suggested_slots = available_slots[:5]  # Show top 5 options
        
        response = f"Great! Here are some available interview times for the {self.candidate.position} position:\n\n"
        
        for i, slot in enumerate(self.suggested_slots, 1):
            formatted_time = slot.start_time.strftime("%A, %B %d at %I:%M %p")
            response += f"{i}. {formatted_time} ({self.config['interview_duration']} minutes)\n"
        
        response += "\nPlease reply with the number of your preferred time slot, or let me know if none of these work for you."
        
        return response
    
    def _parse_datetime_flexible(self, dt_str: str) -> Optional[datetime.datetime]:
        """Parses a datetime string that could be in ISO format or a specific human-readable format."""
        if not dt_str:
            return None
        try:
            # First, try parsing as ISO format, which is the expected format.
            return datetime.datetime.fromisoformat(dt_str)
        except (ValueError, TypeError):
            try:
                # If that fails, try the human-readable format as a fallback for older data.
                # Format: "Weekday, Month Day at HH:MM AM/PM" (e.g., "Saturday, August 16 at 02:00 PM")
                dt = datetime.datetime.strptime(dt_str, "%A, %B %d at %I:%M %p")
                # The human-readable format lacks a year, so we assume the current year.
                # This is a reasonable assumption for a scheduling bot.
                return dt.replace(year=datetime.datetime.now().year)
            except (ValueError, TypeError):
                # If both formats fail, log the problematic string and return None.
                print(f"Warning: Could not parse datetime string '{dt_str}'. Skipping this booked time.")
                return None

    def get_available_slots(self, interviewer_name: str = None, preferred_time: str = "Any Time") -> List[TimeSlot]:
        """Get available interview time slots based on interviewer's availability"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 1. Build the query to fetch available slots
        # This now joins the interviewers and availability tables
        # to fetch slots from any manager who has set their schedule.
        query = """
            SELECT
                a.date,
                a.hour,
                i.name
            FROM availability a
            JOIN interviewers i ON a.interviewer_id = i.id
        """
        params = []
        if interviewer_name:
            query += " WHERE i.name = ?"
            params.append(interviewer_name)

        cursor.execute(query, params)
        available_slots_data = cursor.fetchall()
        print(f"Found {len(available_slots_data)} available slots in database from all managers.")

        # 2. Get all booked interviews to filter out conflicts
        cursor.execute("SELECT interviewer, interview_time FROM interviews WHERE status != 'cancelled'")
        booked_slots_data = cursor.fetchall()
        conn.close()

        booked_times = set()
        for row in booked_slots_data:
            interviewer, time_str = row[0], row[1]
            parsed_time = self._parse_datetime_flexible(time_str)
            if parsed_time:
                booked_times.add((interviewer, parsed_time.strftime('%Y-%m-%d %H:%M')))

        # 3. Filter slots based on availability and booked times
        slots = []
        for date_str, hour, manager_name in available_slots_data:
            try:
                slot_start = datetime.datetime.strptime(f"{date_str} {hour}", '%Y-%m-%d %H')
                
                # Exclude past time slots
                if pytz.utc.localize(slot_start) < datetime.datetime.now(pytz.utc):
                    continue
                
                slot_end = slot_start + datetime.timedelta(minutes=self.config.get('interview_duration', 60))
                slot_start_str = slot_start.strftime('%Y-%m-%d %H:%M')
                
                # Check if this specific manager is booked at this time
                if (manager_name, slot_start_str) in booked_times:
                    print(f"Skipping booked slot for {manager_name} at {slot_start_str}")
                    continue

                slots.append(TimeSlot(
                    start_time=pytz.utc.localize(slot_start),
                    end_time=pytz.utc.localize(slot_end),
                    interviewer=manager_name
                ))
            except ValueError as e:
                print(f"Error processing slot: {e}")
                continue

        print(f"Returning {len(slots)} available and unbooked slots.")
        return sorted(slots, key=lambda s: s.start_time)
    
    def is_slot_available(self, start_time: datetime.datetime, end_time: datetime.datetime) -> bool:
        """Check if a time slot is available (simplified implementation)"""
        # In a real implementation, this would check:
        # - Google Calendar API
        # - Existing interviews in database
        # - Interviewer's calendar
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM interviews 
            WHERE interview_time = ? AND status != 'cancelled'
        ''', (start_time.isoformat(),))
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count == 0
    
    def handle_time_selection(self, message: str) -> str:
        """Handle candidate's time slot selection"""
        # Look for numbers in the message
        numbers = re.findall(r'\d+', message)
        
        if not numbers:
            return "Please select a time slot by replying with the number (1-5) of your preferred option."
        
        try:
            selected_index = int(numbers[0]) - 1
            if 0 <= selected_index < len(self.suggested_slots):
                self.confirmed_slot = self.suggested_slots[selected_index]
                self.state = ConversationState.CONFIRMING
                
                formatted_time = self.confirmed_slot.start_time.strftime("%A, %B %d at %I:%M %p")
                return (
                    f"Perfect! You've selected {formatted_time} for your {self.candidate.position} interview.\n\n"
                    f"Interview Details:\n"
                    f"• Candidate: {self.candidate.name}\n"
                    f"• Email: {self.candidate.email}\n"
                    f"• Position: {self.candidate.position}\n"
                    f"• Date & Time: {formatted_time}\n"
                    f"• Duration: {self.config['interview_duration']} minutes\n\n"
                    f"Please confirm by typing 'yes' or 'confirm'. If you need to make changes, just let me know!"
                )
            else:
                return f"Please select a valid option (1-{len(self.suggested_slots)})."
                
        except ValueError:
            return "Please select a time slot by replying with the number of your preferred option."
    
    def handle_confirmation(self, message: str) -> str:
        """Handle final confirmation and schedule the interview"""
        confirmation_words = ['yes', 'confirm', 'ok', 'okay', 'correct', 'right']
        
        if any(word in message for word in confirmation_words):
            # Save to database
            self.save_interview()
            
            # Send calendar invite (simulated)
            self.send_calendar_invite()
            
            self.state = ConversationState.COMPLETED
            
            formatted_time = self.confirmed_slot.start_time.strftime("%A, %B %d at %I:%M %p")
            return (
                f"Excellent! Your interview has been successfully scheduled.\n\n"
                f"📅 Interview Confirmed:\n"
                f"• Date & Time: {formatted_time}\n"
                f"• Duration: {self.config['interview_duration']} minutes\n"
                f"• Position: {self.candidate.position}\n\n"
                f"You'll receive a calendar invite at {self.candidate.email} shortly. "
                f"The invite will include the meeting details and any preparation materials.\n\n"
                f"If you need to reschedule or have any questions, please contact us at {self.config['interviewer_email']}.\n\n"
                f"Thank you, and we look forward to speaking with you!"
            )
        else:
            return (
                "No problem! What would you like to change? I can:\n"
                "• Show you different time slots\n"
                "• Update your information\n"
                "• Start over\n\n"
                "Just let me know how I can help!"
            )
    
    def save_interview(self):
        """Save confirmed interview to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO interviews 
            (candidate_name, candidate_email, candidate_phone, position, interview_time, interviewer, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            self.candidate.name,
            self.candidate.email,
            self.candidate.phone,
            self.candidate.position,
            self.confirmed_slot.start_time.isoformat(),
            self.confirmed_slot.interviewer,
            "" # Passing empty string for notes from terminal.
        ))
        
        conn.commit()
        conn.close()
    
    def save_interview_from_form(self, candidate_info: Dict):
        """Save interview details from the form to the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Convert the human-readable time string to a datetime object, then to ISO format
        time_slot_str = candidate_info.get('time_slot')
        try:
            # This format string must match the format used in `render_time_selection_form`
            time_slot_dt = datetime.datetime.strptime(time_slot_str, "%A, %B %d at %I:%M %p")
            # When parsing, we don't know the year, so we assume the current year.
            # This is a limitation of this approach, but for a scheduling bot, it's usually fine.
            time_slot_dt = time_slot_dt.replace(year=datetime.datetime.now().year)
            time_slot_iso = time_slot_dt.isoformat()
        except (ValueError, TypeError):
            # If the format is somehow invalid, fallback to the raw string
            time_slot_iso = time_slot_str

        cursor.execute('''
            INSERT INTO interviews 
            (candidate_name, candidate_email, candidate_phone, position, interview_time, interviewer, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            candidate_info.get('name'),
            candidate_info.get('email'),
            candidate_info.get('phone'),
            f"{candidate_info.get('interview_category')} - {candidate_info.get('skill_category')}",
            time_slot_iso,
            "Hiring Manager", # Placeholder for interviewer
            "Interview scheduled via web form."
        ))
        
        interview_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return interview_id

    def get_scheduled_interviews(self) -> List[Dict]:
        """Fetch all scheduled interviews from the database."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM interviews ORDER BY created_at DESC")
        interviews = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return interviews

    def get_all_availability(self) -> List[Dict]:
        """Fetch all availability slots from the database."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT a.date, a.hour, i.name as interviewer_name
            FROM availability a
            JOIN interviewers i ON a.interviewer_id = i.id
            ORDER BY a.date, a.hour
        """)
        availability = [dict(row) for row in cursor.fetchall()]

        conn.close()
        return availability
    
    def save_hiring_manager_availability(self, manager_details: Dict, availability: List[Dict]):
        """Save hiring manager's details and availability to the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # First, insert or update the interviewer's details
        cursor.execute("""
            INSERT INTO interviewers (name, email, employee_id, grade, skill)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(email) DO UPDATE SET
                name=excluded.name,
                employee_id=excluded.employee_id,
                grade=excluded.grade,
                skill=excluded.skill
        """, (
            manager_details['name'],
            manager_details['email'],
            manager_details['associate_id'],
            manager_details['grade'],
            manager_details['skill']
        ))
        
        # Get the interviewer's ID
        cursor.execute("SELECT id FROM interviewers WHERE email = ?", (manager_details['email'],))
        interviewer_id = cursor.fetchone()[0]
        
        # Clear old availability for this interviewer
        cursor.execute("DELETE FROM availability WHERE interviewer_id = ?", (interviewer_id,))
        
        # Insert new availability
        for slot in availability:
            cursor.execute("""
                INSERT INTO availability (interviewer_id, date, hour)
                VALUES (?, ?, ?)
            """, (interviewer_id, slot['date'], slot['hour']))
            
        conn.commit()
        conn.close()
    
    def send_calendar_invite(self):
        """Send calendar invite (simulated - in real implementation would use calendar API)"""
        print(f"\n📧 Sending calendar invite to {self.candidate.email}...")
        print(f"📅 Interview scheduled for {self.confirmed_slot.start_time.strftime('%Y-%m-%d %H:%M')}")
        
        # In a real implementation, this would:
        # 1. Use Google Calendar API or Outlook API
        # 2. Create calendar event with meeting details
        # 3. Send invite to candidate and interviewer
        # 4. Include meeting link (Zoom, Teams, etc.)
    
    def reset_conversation(self):
        """Reset bot state for new conversation"""
        self.state = ConversationState.GREETING
        self.candidate = None
        self.suggested_slots = []
        self.confirmed_slot = None

    def update_interview_time(self, interview_id: int, new_time_str: str) -> bool:
        """Update an interview's time (used for rescheduling). Accepts human-readable or ISO string."""
        # Try flexible parse; if fails, store raw string
        try:
            # Try ISO first
            dt = datetime.datetime.fromisoformat(new_time_str)
        except Exception:
            try:
                dt = datetime.datetime.strptime(new_time_str, "%A, %B %d at %I:%M %p").replace(year=datetime.datetime.now().year)
            except Exception:
                dt = None
        new_time_iso = dt.isoformat() if dt else new_time_str
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE interviews SET interview_time = ?, status = ? WHERE id = ?",
            (new_time_iso, 'rescheduled', interview_id)
        )
        conn.commit()
        rows = cursor.rowcount
        conn.close()
        return rows > 0

    def cancel_interview(self, interview_id: int) -> bool:
        """Mark an interview as cancelled."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE interviews SET status = 'cancelled' WHERE id = ?",
            (interview_id,)
        )
        conn.commit()
        rows = cursor.rowcount
        conn.close()
        return rows > 0

def main():
    """Main function to run the interview scheduling bot"""
    print("🤖 Interview Scheduling Bot")
    print("=" * 50)
    print("Type 'quit' to exit, 'reset' to start over")
    print("=" * 50)
    
    bot = InterviewSchedulingBot()
    
    print("\n" + bot.process_message("hello"))
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == 'quit':
                print("\nThank you for using the Interview Scheduling Bot! Goodbye! 👋")
                break
            elif user_input.lower() == 'reset':
                bot.reset_conversation()
                print("\n🔄 Conversation reset. Starting over...")
                print(bot.process_message("hello"))
                continue
            
            if user_input:
                response = bot.process_message(user_input)
                print(f"\nBot: {response}")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            print("Please try again or type 'reset' to start over.")

if __name__ == "__main__":
    main() 