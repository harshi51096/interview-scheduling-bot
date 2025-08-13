#!/usr/bin/env python3
"""
Calendar Integration Module
Handles calendar operations including checking availability and creating calendar events.
Supports Google Calendar API and other calendar systems.
"""

import os
import json
import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import uuid

@dataclass
class CalendarEvent:
    """Represents a calendar event"""
    title: str
    start_time: datetime.datetime
    end_time: datetime.datetime
    attendees: List[str]
    description: str = ""
    location: str = ""
    meeting_link: str = ""
    event_id: str = None
    
    def __post_init__(self):
        if self.event_id is None:
            self.event_id = str(uuid.uuid4())

class CalendarProvider(ABC):
    """Abstract base class for calendar providers"""
    
    @abstractmethod
    def check_availability(self, email: str, start_time: datetime.datetime, 
                          end_time: datetime.datetime) -> bool:
        """Check if a person is available during a specific time slot"""
        pass
    
    @abstractmethod
    def create_event(self, event: CalendarEvent) -> bool:
        """Create a calendar event and send invites"""
        pass
    
    @abstractmethod
    def get_busy_times(self, email: str, start_date: datetime.date, 
                      end_date: datetime.date) -> List[Tuple[datetime.datetime, datetime.datetime]]:
        """Get busy time slots for a person within a date range"""
        pass

class GoogleCalendarProvider(CalendarProvider):
    """Google Calendar integration using Google Calendar API"""
    
    def __init__(self, credentials_path: str = "credentials.json"):
        self.credentials_path = credentials_path
        self.service = None
        self._init_service()
    
    def _init_service(self):
        """Initialize Google Calendar service"""
        try:
            # In a real implementation, this would use Google Calendar API
            # from google.oauth2.credentials import Credentials
            # from googleapiclient.discovery import build
            
            # For demo purposes, we'll simulate the service
            print(f"📅 Initializing Google Calendar service...")
            self.service = "google_calendar_service"  # Placeholder
            
        except Exception as e:
            print(f"Warning: Could not initialize Google Calendar service: {e}")
            print("Falling back to simulated calendar operations.")
    
    def check_availability(self, email: str, start_time: datetime.datetime, 
                          end_time: datetime.datetime) -> bool:
        """Check if a person is available during a specific time slot"""
        try:
            if not self.service:
                return self._simulate_availability_check(start_time, end_time)
            
            # Real implementation would use:
            # events_result = self.service.events().list(
            #     calendarId=email,
            #     timeMin=start_time.isoformat(),
            #     timeMax=end_time.isoformat(),
            #     singleEvents=True,
            #     orderBy='startTime'
            # ).execute()
            
            # For demo, simulate availability check
            return self._simulate_availability_check(start_time, end_time)
            
        except Exception as e:
            print(f"Error checking availability: {e}")
            return False
    
    def _simulate_availability_check(self, start_time: datetime.datetime, 
                                   end_time: datetime.datetime) -> bool:
        """Simulate availability check for demo purposes"""
        # Simulate some blocked times (e.g., lunch hours, existing meetings)
        hour = start_time.hour
        
        # Block lunch hours (12-1 PM)
        if 12 <= hour < 13:
            return False
        
        # Block some random slots to simulate real calendar conflicts
        if hour in [10, 14, 16] and start_time.day % 3 == 0:
            return False
        
        return True
    
    def create_event(self, event: CalendarEvent) -> bool:
        """Create a calendar event and send invites"""
        try:
            if not self.service:
                return self._simulate_event_creation(event)
            
            # Real implementation would create Google Calendar event
            # event_body = {
            #     'summary': event.title,
            #     'description': event.description,
            #     'start': {'dateTime': event.start_time.isoformat()},
            #     'end': {'dateTime': event.end_time.isoformat()},
            #     'attendees': [{'email': email} for email in event.attendees],
            #     'location': event.location,
            # }
            
            # result = self.service.events().insert(
            #     calendarId='primary',
            #     body=event_body,
            #     sendNotifications=True
            # ).execute()
            
            return self._simulate_event_creation(event)
            
        except Exception as e:
            print(f"Error creating calendar event: {e}")
            return False
    
    def _simulate_event_creation(self, event: CalendarEvent) -> bool:
        """Simulate calendar event creation for demo purposes"""
        print(f"📅 Creating calendar event: {event.title}")
        print(f"   📧 Inviting: {', '.join(event.attendees)}")
        print(f"   📅 Time: {event.start_time.strftime('%Y-%m-%d %H:%M')} - {event.end_time.strftime('%H:%M')}")
        return True
    
    def get_busy_times(self, email: str, start_date: datetime.date, 
                      end_date: datetime.date) -> List[Tuple[datetime.datetime, datetime.datetime]]:
        """Get busy time slots for a person within a date range"""
        busy_times = []
        
        # Simulate some busy times
        current_date = start_date
        while current_date <= end_date:
            # Add lunch break
            lunch_start = datetime.datetime.combine(current_date, datetime.time(12, 0))
            lunch_end = datetime.datetime.combine(current_date, datetime.time(13, 0))
            busy_times.append((lunch_start, lunch_end))
            
            # Add some meetings
            if current_date.weekday() < 5:  # Weekdays only
                meeting_start = datetime.datetime.combine(current_date, datetime.time(10, 0))
                meeting_end = datetime.datetime.combine(current_date, datetime.time(11, 0))
                busy_times.append((meeting_start, meeting_end))
            
            current_date += datetime.timedelta(days=1)
        
        return busy_times

class OutlookCalendarProvider(CalendarProvider):
    """Microsoft Outlook/Office 365 Calendar integration"""
    
    def __init__(self, client_id: str = None, client_secret: str = None):
        self.client_id = client_id
        self.client_secret = client_secret
        self.service = None
        self._init_service()
    
    def _init_service(self):
        """Initialize Outlook Calendar service"""
        try:
            # In a real implementation, this would use Microsoft Graph API
            print(f"📅 Initializing Outlook Calendar service...")
            self.service = "outlook_calendar_service"  # Placeholder
            
        except Exception as e:
            print(f"Warning: Could not initialize Outlook Calendar service: {e}")
            print("Falling back to simulated calendar operations.")
    
    def check_availability(self, email: str, start_time: datetime.datetime, 
                          end_time: datetime.datetime) -> bool:
        """Check availability using Microsoft Graph API"""
        # Similar implementation to Google Calendar but using Graph API
        return self._simulate_availability_check(start_time, end_time)
    
    def _simulate_availability_check(self, start_time: datetime.datetime, 
                                   end_time: datetime.datetime) -> bool:
        """Simulate availability check for Outlook"""
        hour = start_time.hour
        # Different pattern than Google for demo
        if 13 <= hour < 14:  # Different lunch hour
            return False
        if hour in [9, 15] and start_time.day % 2 == 0:
            return False
        return True
    
    def create_event(self, event: CalendarEvent) -> bool:
        """Create event using Microsoft Graph API"""
        return self._simulate_event_creation(event)
    
    def _simulate_event_creation(self, event: CalendarEvent) -> bool:
        """Simulate Outlook event creation"""
        print(f"📅 Creating Outlook event: {event.title}")
        print(f"   📧 Inviting: {', '.join(event.attendees)}")
        return True
    
    def get_busy_times(self, email: str, start_date: datetime.date, 
                      end_date: datetime.date) -> List[Tuple[datetime.datetime, datetime.datetime]]:
        """Get busy times from Outlook calendar"""
        # Similar to Google implementation
        return []

class EmailCalendarProvider(CalendarProvider):
    """Email-based calendar invites (fallback option)"""
    
    def __init__(self, smtp_server: str = "smtp.gmail.com", smtp_port: int = 587,
                 email: str = None, password: str = None, use_ssl: bool = True):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.email = email
        self.password = password
        self.use_ssl = use_ssl
    
    def check_availability(self, email: str, start_time: datetime.datetime, 
                          end_time: datetime.datetime) -> bool:
        """Email provider can't check availability, so return True"""
        return True
    
    def create_event(self, event: CalendarEvent) -> bool:
        """Send email invite with calendar attachment"""
        try:
            return self._send_email_invite(event)
        except Exception as e:
            print(f"Error sending email invite: {e}")
            return False
    
    def _send_email_invite(self, event: CalendarEvent) -> bool:
        """Send email with calendar invite"""
        # Create iCalendar content
        ical_content = self._create_ical_content(event)
        
        # Create email message
        msg = MIMEMultipart()
        msg['From'] = self.email or "noreply@company.com"
        msg['To'] = ", ".join(event.attendees)
        msg['Subject'] = f"Interview Invitation: {event.title}"
        
        # Email body
        base_url = os.getenv("PUBLIC_APP_URL", "http://localhost:8501")
        reschedule_link = f"{base_url}?reschedule_id={event.event_id}"
        cancel_link = f"{base_url}?cancel_id={event.event_id}"
        body = f"""
 Dear Candidate,
 
 You have been invited to an interview:
 
 📅 Event: {event.title}
 📅 Date: {event.start_time.strftime('%A, %B %d, %Y')}
 ⏰ Time: {event.start_time.strftime('%I:%M %p')} - {event.end_time.strftime('%I:%M %p')}
 📍 Location: {event.location or 'To be determined'}
 🔗 Meeting Link: {event.meeting_link or 'Will be provided separately'}
 
 Description:
 {event.description}
 
 Need to make a change?
 • Reschedule: {reschedule_link}
 • Cancel: {cancel_link}

 Please confirm your attendance by replying to this email.
 
 Best regards,
 Hiring Team
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach iCalendar part (as proper calendar MIME)
        if ical_content:
            calendar_part = MIMEText(ical_content, 'calendar; method=REQUEST')
            calendar_part.add_header('Content-Disposition', 'attachment; filename="interview_invite.ics"')
            msg.attach(calendar_part)
        
        # Send email (real if credentials provided, otherwise simulate)
        if self.email and self.password:
            try:
                if self.use_ssl:
                    server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
                else:
                    server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                    server.ehlo()
                    server.starttls()
                server.login(self.email, self.password)
                server.sendmail(self.email, event.attendees, msg.as_string())
                server.quit()
                print(f"📧 Email invite sent to: {', '.join(event.attendees)}")
                return True
            except Exception as e:
                print(f"Error sending SMTP email: {e}. Falling back to simulation.")
                # Fall through to simulated send
        
        # Simulated send
        print(f"📧 (Simulated) Sending email invite to: {', '.join(event.attendees)}")
        print(f"📅 Event: {event.title}")
        print(f"⏰ Time: {event.start_time.strftime('%Y-%m-%d %H:%M')}")
        return True
    
    def _create_ical_content(self, event: CalendarEvent) -> str:
        """Create iCalendar content for the event"""
        ical_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Interview Scheduling Bot//EN
METHOD:REQUEST
BEGIN:VEVENT
UID:{event.event_id}@company.com
DTSTAMP:{datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}
DTSTART:{event.start_time.strftime('%Y%m%dT%H%M%S')}
DTEND:{event.end_time.strftime('%Y%m%dT%H%M%S')}
SUMMARY:{event.title}
DESCRIPTION:{event.description}
LOCATION:{event.location}
ORGANIZER:mailto:{self.email or 'noreply@company.com'}
ATTENDEE:mailto:{';mailto:'.join(event.attendees)}
BEGIN:VALARM
TRIGGER:-PT15M
ACTION:DISPLAY
DESCRIPTION:Reminder: Interview in 15 minutes
END:VALARM
END:VEVENT
END:VCALENDAR"""
        
        return ical_content
    
    def get_busy_times(self, email: str, start_date: datetime.date, 
                      end_date: datetime.date) -> List[Tuple[datetime.datetime, datetime.datetime]]:
        """Email provider can't check busy times"""
        return []

class CalendarManager:
    """Manages multiple calendar providers and provides unified interface"""
    
    def __init__(self, primary_provider: str = "google", email_smtp_server: str = None,
                 email_smtp_port: int = None, email_address: str = None,
                 email_password: str = None, email_use_ssl: bool = True):
        self.providers = {}
        self.primary_provider = primary_provider
        self.email_smtp_server = email_smtp_server or "smtp.gmail.com"
        self.email_smtp_port = email_smtp_port or 465
        self.email_address = email_address
        self.email_password = email_password
        self.email_use_ssl = email_use_ssl
        
        # Initialize available providers
        self._init_providers()
    
    def _init_providers(self):
        """Initialize all available calendar providers"""
        try:
            # Try to initialize Google Calendar
            self.providers['google'] = GoogleCalendarProvider()
        except Exception as e:
            print(f"Could not initialize Google Calendar: {e}")
        
        try:
            # Try to initialize Outlook Calendar
            self.providers['outlook'] = OutlookCalendarProvider()
        except Exception as e:
            print(f"Could not initialize Outlook Calendar: {e}")
        
        # Always initialize email provider as fallback
        self.providers['email'] = EmailCalendarProvider(
            smtp_server=self.email_smtp_server,
            smtp_port=self.email_smtp_port,
            email=self.email_address,
            password=self.email_password,
            use_ssl=self.email_use_ssl,
        )
        
        print(f"📅 Available calendar providers: {list(self.providers.keys())}")
    
    def get_provider(self, provider_name: str = None) -> CalendarProvider:
        """Get a specific calendar provider"""
        if provider_name is None:
            provider_name = self.primary_provider
        
        if provider_name in self.providers:
            return self.providers[provider_name]
        
        # Fallback to email provider
        return self.providers['email']
    
    def check_availability(self, email: str, start_time: datetime.datetime, 
                          end_time: datetime.datetime, provider: str = None) -> bool:
        """Check availability using specified or primary provider"""
        calendar_provider = self.get_provider(provider)
        return calendar_provider.check_availability(email, start_time, end_time)
    
    def create_interview_event(self, candidate_name: str, candidate_email: str,
                               interviewer_email: str, position: str,
                               start_time: datetime.datetime, duration_minutes: int = 60,
                               meeting_link: str = None, provider: str = None,
                               event_id: str | None = None) -> bool:
        """Create an interview calendar event"""
        
        end_time = start_time + datetime.timedelta(minutes=duration_minutes)
        
        event = CalendarEvent(
            title=f"Interview: {candidate_name} - {position}",
            start_time=start_time,
            end_time=end_time,
            attendees=[candidate_email, interviewer_email],
            description=f"""
 Interview Details:
 • Candidate: {candidate_name}
 • Position: {position}
 • Duration: {duration_minutes} minutes
 
 Please join the meeting at the scheduled time.
             """.strip(),
            location="Conference Room / Video Call",
            meeting_link=meeting_link or "https://meet.company.com/interview",
            event_id=str(event_id) if event_id else None
        )
        
        calendar_provider = self.get_provider(provider)
        return calendar_provider.create_event(event)
    
    def find_available_slots(self, interviewer_email: str, start_date: datetime.date,
                           end_date: datetime.date, duration_minutes: int = 60,
                           business_hours: Tuple[int, int] = (9, 17),
                           provider: str = None) -> List[datetime.datetime]:
        """Find available time slots for interviews"""
        
        available_slots = []
        calendar_provider = self.get_provider(provider)
        
        current_date = start_date
        while current_date <= end_date:
            # Skip weekends
            if current_date.weekday() >= 5:
                current_date += datetime.timedelta(days=1)
                continue
            
            # Check hourly slots during business hours
            for hour in range(business_hours[0], business_hours[1]):
                slot_start = datetime.datetime.combine(current_date, datetime.time(hour, 0))
                slot_end = slot_start + datetime.timedelta(minutes=duration_minutes)
                
                # Check if this slot is available
                if calendar_provider.check_availability(interviewer_email, slot_start, slot_end):
                    available_slots.append(slot_start)
            
            current_date += datetime.timedelta(days=1)
        
        return available_slots

def main():
    """Demo the calendar integration"""
    print("📅 Calendar Integration Demo")
    print("=" * 40)
    
    # Initialize calendar manager
    calendar_manager = CalendarManager()
    
    # Demo availability check
    test_time = datetime.datetime.now() + datetime.timedelta(days=1, hours=2)
    test_end = test_time + datetime.timedelta(hours=1)
    
    print(f"\n🔍 Checking availability for tomorrow at {test_time.strftime('%H:%M')}")
    is_available = calendar_manager.check_availability(
        "interviewer@company.com", test_time, test_end
    )
    print(f"Available: {'✅ Yes' if is_available else '❌ No'}")
    
    # Demo finding available slots
    print(f"\n📅 Finding available slots for next 7 days...")
    start_date = datetime.date.today() + datetime.timedelta(days=1)
    end_date = start_date + datetime.timedelta(days=7)
    
    available_slots = calendar_manager.find_available_slots(
        "interviewer@company.com", start_date, end_date
    )
    
    print(f"Found {len(available_slots)} available slots:")
    for i, slot in enumerate(available_slots[:5]):  # Show first 5
        print(f"  {i+1}. {slot.strftime('%A, %B %d at %I:%M %p')}")
    
    # Demo creating an interview event
    if available_slots:
        print(f"\n📅 Creating demo interview event...")
        success = calendar_manager.create_interview_event(
            candidate_name="John Doe",
            candidate_email="john.doe@email.com",
            interviewer_email="hiring.manager@company.com",
            position="Software Engineer",
            start_time=available_slots[0],
            duration_minutes=60
        )
        print(f"Event created: {'✅ Success' if success else '❌ Failed'}")

if __name__ == "__main__":
    main() 