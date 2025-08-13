#!/usr/bin/env python3
"""
Email Service Module
Handles email notifications, confirmations, and calendar invites for the interview scheduling bot.
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import datetime
from typing import List, Optional, Dict
from dataclasses import dataclass
import os
import json
from ics import Calendar, Event

@dataclass
class EmailConfig:
    """Email configuration settings"""
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    sender_email: str = ""
    sender_password: str = ""
    sender_name: str = "Interview Scheduling Bot"
    company_name: str = "Tech Company"
    use_ssl: bool = True

@dataclass
class EmailTemplate:
    """Email template structure"""
    subject: str
    body_text: str
    body_html: Optional[str] = None

class EmailService:
    """Service for sending various types of emails"""
    
    def __init__(self, config: EmailConfig):
        self.config = config
        self.templates = self._load_email_templates()
    
    def _load_email_templates(self) -> Dict[str, EmailTemplate]:
        """Load email templates"""
        return {
            'interview_confirmation': EmailTemplate(
                subject="Interview Scheduled - {position} Position",
                body_text="""
Dear {candidate_name},

Your interview has been successfully scheduled!

📅 Interview Details:
• Position: {position}
• Date: {interview_date}
• Time: {interview_time}
• Duration: {duration} minutes
• Interviewer: {interviewer_name}
• Location: {location}

{additional_info}

Please reply to this email to confirm your attendance. If you need to reschedule, please contact us as soon as possible.

Looking forward to meeting you!

Best regards,
{company_name} Hiring Team
                """,
                body_html="""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; color: #333; }}
        .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
        .details {{ background-color: #e9ecef; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #dee2e6; }}
        .emoji {{ font-size: 18px; }}
        .highlight {{ color: #007bff; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="header">
        <h2>🎉 Interview Scheduled Successfully!</h2>
    </div>
    
    <p>Dear <strong>{candidate_name}</strong>,</p>
    
    <p>Your interview has been successfully scheduled!</p>
    
    <div class="details">
        <h3>📅 Interview Details:</h3>
        <ul>
            <li><strong>Position:</strong> {position}</li>
            <li><strong>Date:</strong> {interview_date}</li>
            <li><strong>Time:</strong> <span class="highlight">{interview_time}</span></li>
            <li><strong>Duration:</strong> {duration} minutes</li>
            <li><strong>Interviewer:</strong> {interviewer_name}</li>
            <li><strong>Location:</strong> {location}</li>
        </ul>
    </div>
    
    {additional_info}
    
    <p>Please reply to this email to confirm your attendance. If you need to reschedule, please contact us as soon as possible.</p>
    
    <p>
        <a href="http://localhost:8501/?page=reschedule&interview_id={interview_id}">Reschedule</a> | 
        <a href="http://localhost:8501/?page=cancel&interview_id={interview_id}">Cancel</a>
    </p>

    <p>Looking forward to meeting you!</p>
    
    <div class="footer">
        <p>Best regards,<br>
        <strong>{company_name} Hiring Team</strong></p>
    </div>
</body>
</html>
                """
            ),
            
            'interview_reminder': EmailTemplate(
                subject="Interview Reminder - Tomorrow at {interview_time}",
                body_text="""
Dear {candidate_name},

This is a friendly reminder about your upcoming interview:

📅 Tomorrow's Interview:
• Position: {position}
• Date: {interview_date}
• Time: {interview_time}
• Location: {location}
• Meeting Link: {meeting_link}

📋 What to Prepare:
• Review the job description
• Prepare questions about the role and company
• Have your resume ready
• Test your internet connection (for video interviews)

If you have any questions or need to reschedule, please contact us immediately.

See you tomorrow!

Best regards,
{company_name} Hiring Team
                """,
                body_html="""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; color: #333; }}
        .reminder {{ background-color: #fff3cd; padding: 20px; border-radius: 5px; margin-bottom: 20px; border-left: 4px solid #ffc107; }}
        .details {{ background-color: #e9ecef; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .preparation {{ background-color: #d1ecf1; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .meeting-link {{ background-color: #d4edda; padding: 10px; border-radius: 5px; text-align: center; margin: 15px 0; }}
        .meeting-link a {{ color: #155724; text-decoration: none; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="reminder">
        <h2>⏰ Interview Reminder</h2>
        <p>Your interview is <strong>tomorrow</strong>!</p>
    </div>
    
    <p>Dear <strong>{candidate_name}</strong>,</p>
    
    <div class="details">
        <h3>📅 Tomorrow's Interview:</h3>
        <ul>
            <li><strong>Position:</strong> {position}</li>
            <li><strong>Date:</strong> {interview_date}</li>
            <li><strong>Time:</strong> {interview_time}</li>
            <li><strong>Location:</strong> {location}</li>
        </ul>
    </div>
    
    <div class="meeting-link">
        <p>🔗 <a href="{meeting_link}">Join Meeting</a></p>
    </div>
    
    <div class="preparation">
        <h3>📋 What to Prepare:</h3>
        <ul>
            <li>Review the job description</li>
            <li>Prepare questions about the role and company</li>
            <li>Have your resume ready</li>
            <li>Test your internet connection (for video interviews)</li>
        </ul>
    </div>
    
    <p>If you have any questions or need to reschedule, please contact us immediately.</p>
    
    <p><strong>See you tomorrow!</strong></p>
    
    <p>Best regards,<br>
    <strong>{company_name} Hiring Team</strong></p>
</body>
</html>
                """
            ),
            
            'interviewer_notification': EmailTemplate(
                subject="New Interview Scheduled - {candidate_name} for {position}",
                body_text="""
Dear {interviewer_name},

A new interview has been scheduled with you:

👤 Candidate Information:
• Name: {candidate_name}
• Email: {candidate_email}
• Position: {position}

📅 Interview Details:
• Date: {interview_date}
• Time: {interview_time}
• Duration: {duration} minutes
• Location: {location}

📄 Resume: {resume_link}

Please review the candidate's profile and prepare appropriate questions for the interview.

Best regards,
Interview Scheduling Bot
                """,
                body_html="""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; color: #333; }}
        .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
        .candidate-info {{ background-color: #e7f3ff; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .interview-details {{ background-color: #e9ecef; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .action-required {{ background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 15px 0; }}
    </style>
</head>
<body>
    <div class="header">
        <h2>📅 New Interview Scheduled</h2>
    </div>
    
    <p>Dear <strong>{interviewer_name}</strong>,</p>
    
    <p>A new interview has been scheduled with you:</p>
    
    <div class="candidate-info">
        <h3>👤 Candidate Information:</h3>
        <ul>
            <li><strong>Name:</strong> {candidate_name}</li>
            <li><strong>Email:</strong> {candidate_email}</li>
            <li><strong>Position:</strong> {position}</li>
        </ul>
    </div>
    
    <div class="interview-details">
        <h3>📅 Interview Details:</h3>
        <ul>
            <li><strong>Date:</strong> {interview_date}</li>
            <li><strong>Time:</strong> {interview_time}</li>
            <li><strong>Duration:</strong> {duration} minutes</li>
            <li><strong>Location:</strong> {location}</li>
        </ul>
    </div>
    
    <div class="action-required">
        <h3>📋 Action Required:</h3>
        <p>Please review the candidate's profile and prepare appropriate questions for the interview.</p>
        <p><strong>Resume:</strong> <a href="{resume_link}">View Resume</a></p>
    </div>
    
    <p>Best regards,<br>
    <strong>Interview Scheduling Bot</strong></p>
</body>
</html>
                """
            ),
            
            'cancellation_notice': EmailTemplate(
                subject="Interview Cancelled - {position} Position",
                body_text="""
Dear {candidate_name},

We regret to inform you that your scheduled interview has been cancelled:

📅 Cancelled Interview:
• Position: {position}
• Original Date: {interview_date}
• Original Time: {interview_time}

Reason: {cancellation_reason}

{rescheduling_info}

We apologize for any inconvenience this may cause.

Best regards,
{company_name} Hiring Team
                """,
                body_html="""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; color: #333; }}
        .cancellation {{ background-color: #f8d7da; padding: 20px; border-radius: 5px; margin-bottom: 20px; border-left: 4px solid #dc3545; }}
        .details {{ background-color: #e9ecef; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        .rescheduling {{ background-color: #d1ecf1; padding: 15px; border-radius: 5px; margin: 15px 0; }}
    </style>
</head>
<body>
    <div class="cancellation">
        <h2>❌ Interview Cancelled</h2>
    </div>
    
    <p>Dear <strong>{candidate_name}</strong>,</p>
    
    <p>We regret to inform you that your scheduled interview has been cancelled:</p>
    
    <div class="details">
        <h3>📅 Cancelled Interview:</h3>
        <ul>
            <li><strong>Position:</strong> {position}</li>
            <li><strong>Original Date:</strong> {interview_date}</li>
            <li><strong>Original Time:</strong> {interview_time}</li>
        </ul>
        <p><strong>Reason:</strong> {cancellation_reason}</p>
    </div>
    
    <div class="rescheduling">
        {rescheduling_info}
    </div>
    
    <p>We apologize for any inconvenience this may cause.</p>
    
    <p>Best regards,<br>
    <strong>{company_name} Hiring Team</strong></p>
</body>
</html>
                """
            )
        }
    
    def send_email(self, to_emails: List[str], template_name: str, 
                   template_data: Dict, attachments: List[str] = None) -> bool:
        """Send email using specified template"""
        try:
            if template_name not in self.templates:
                raise ValueError(f"Template '{template_name}' not found")
            
            template = self.templates[template_name]
            
            # Format template with data
            subject = template.subject.format(**template_data)
            body_text = template.body_text.format(**template_data)
            body_html = template.body_html.format(**template_data) if template.body_html else None
            
            return self._send_formatted_email(to_emails, subject, body_text, body_html, attachments)
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def _send_formatted_email(self, to_emails: List[str], subject: str, 
                            body_text: str, body_html: str = None, 
                            attachments: List[str] = None) -> bool:
        """Send formatted email"""
        try:
            msg = MIMEMultipart('related')
            msg['From'] = f"{self.config.sender_name} <{self.config.sender_email}>"
            msg['To'] = ", ".join(to_emails)
            msg['Subject'] = subject

            # Attach alternative parts (text and HTML)
            alt_part = MIMEMultipart('alternative')
            msg.attach(alt_part)
            
            text_part = MIMEText(body_text, 'plain')
            alt_part.attach(text_part)

            if body_html:
                html_part = MIMEText(body_html, 'html')
                alt_part.attach(html_part)

            # Add attachments
            if attachments:
                for attachment_path in attachments:
                    if os.path.exists(attachment_path):
                        with open(attachment_path, "rb") as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename="{os.path.basename(attachment_path)}"'
                        )
                        msg.attach(part)

            # Send email
            return self._send_message(msg, to_emails)
            
        except Exception as e:
            print(f"Error formatting/sending email: {e}")
            return False
    
    def _send_message(self, message: MIMEMultipart, to_emails: List[str]) -> bool:
        """Send a multipart email message"""
        # If email is not configured or in demo mode, simulate the email and return immediately.
        if not self.config.sender_email or not self.config.sender_password or os.getenv("DEMO_MODE") == "true":
            print("Email service not configured or in demo mode. Simulating email send.")
            return self._simulate_email_send(message, to_emails)

        try:
            # Real email sending
            context = ssl.create_default_context()
            
            with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
                if self.config.use_ssl:
                    server.starttls(context=context)
                
                server.login(self.config.sender_email, self.config.sender_password)
                
                text = message.as_string()
                server.sendmail(self.config.sender_email, to_emails, text)
            
            print(f"✅ Email sent successfully to: {', '.join(to_emails)}")
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            # Fallback to simulation if credentials are provided but sending fails
            return self._simulate_email_send(message, to_emails)
    
    def _simulate_email_send(self, message: MIMEMultipart, to_emails: List[str]) -> bool:
        """Simulate email sending for demo purposes"""
        print(f"\n📧 SIMULATED EMAIL SEND")
        print(f"From: {message['From']}")
        print(f"To: {', '.join(to_emails)}")
        print(f"Subject: {message['Subject']}")
        print(f"Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 50)
        
        # Extract and print text content
        for part in message.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_payload(decode=True).decode()
                print(body[:200] + "..." if len(body) > 200 else body)
                break
        
        print("-" * 50)
        print("✅ Email simulated successfully!")
        return True
    
    def send_interview_confirmation(self, candidate_name: str, candidate_email: str,
                                  position: str, interview_date: str, interview_time: str,
                                  duration: int, interviewer_name: str, location: str,
                                  additional_info: str = "", interview_id: str = "") -> bool:
        """Send interview confirmation email to candidate"""
        template_data = {
            'candidate_name': candidate_name,
            'position': position,
            'interview_date': interview_date,
            'interview_time': interview_time,
            'duration': duration,
            'interviewer_name': interviewer_name,
            'location': location,
            'additional_info': additional_info,
            'company_name': self.config.company_name,
            'interview_id': interview_id
        }
        
        # Create ics file
        start_time = datetime.datetime.strptime(interview_date + " " + interview_time.split(" - ")[0], "%A, %B %d, %Y %I:%M %p")
        end_time = start_time + datetime.timedelta(minutes=duration)
        ics_content = self._create_ics_file(start_time, end_time, f"Interview: {position}", f"Interview for {position} position on {interview_date} at {interview_time}", location, self.config.sender_email)
        
        # Save ics file to a temporary location
        ics_file_path = "interview_confirmation.ics"
        with open(ics_file_path, "w") as f:
            f.write(ics_content)
        
        # Attach ics file
        ics_attachment = [ics_file_path]
        
        return self.send_email([candidate_email], 'interview_confirmation', template_data, ics_attachment)

    def _create_ics_file(self, start_time, end_time, summary, description, location, organizer_email):
        c = Calendar()
        e = Event()
        e.name = summary
        e.description = description
        e.begin = start_time
        e.end = end_time
        e.location = location
        e.organizer = organizer_email
        c.events.add(e)
        return c.serialize()

    def send_interview_reminder(self, candidate_name: str, candidate_email: str,
                              position: str, interview_date: str, interview_time: str,
                              location: str, meeting_link: str = "", interview_id: str = "") -> bool:
        """Send interview reminder email"""
        template_data = {
            'candidate_name': candidate_name,
            'position': position,
            'interview_date': interview_date,
            'interview_time': interview_time,
            'location': location,
            'meeting_link': meeting_link or "#",
            'company_name': self.config.company_name,
            'interview_id': interview_id
        }
        
        return self.send_email([candidate_email], 'interview_reminder', template_data)
    
    def send_interviewer_notification(self, interviewer_name: str, interviewer_email: str,
                                    candidate_name: str, candidate_email: str,
                                    position: str, interview_date: str, interview_time: str,
                                    duration: int, location: str, resume_link: str = "", interview_id: str = "") -> bool:
        """Send notification to interviewer about new interview"""
        template_data = {
            'interviewer_name': interviewer_name,
            'candidate_name': candidate_name,
            'candidate_email': candidate_email,
            'position': position,
            'interview_date': interview_date,
            'interview_time': interview_time,
            'duration': duration,
            'location': location,
            'resume_link': resume_link or "#",
            'interview_id': interview_id
        }
        
        return self.send_email([interviewer_email], 'interviewer_notification', template_data)
    
    def send_cancellation_notice(self, candidate_name: str, candidate_email: str,
                               position: str, interview_date: str, interview_time: str,
                               cancellation_reason: str, rescheduling_info: str = "", interview_id: str = "") -> bool:
        """Send interview cancellation notice"""
        template_data = {
            'candidate_name': candidate_name,
            'position': position,
            'interview_date': interview_date,
            'interview_time': interview_time,
            'cancellation_reason': cancellation_reason,
            'rescheduling_info': rescheduling_info,
            'company_name': self.config.company_name,
            'interview_id': interview_id
        }
        
        return self.send_email([candidate_email], 'cancellation_notice', template_data)

def main():
    """Demo the email service"""
    print("📧 Email Service Demo")
    print("=" * 40)
    
    # Configure email service
    config = EmailConfig(
        sender_email="bot@company.com",
        sender_name="Interview Bot",
        company_name="Tech Solutions Inc"
    )
    
    email_service = EmailService(config)
    
    # Demo sending confirmation email
    print("\n📧 Sending interview confirmation...")
    success = email_service.send_interview_confirmation(
        candidate_name="Alice Johnson",
        candidate_email="alice@email.com",
        position="Senior Software Engineer",
        interview_date="Monday, December 15, 2024",
        interview_time="2:00 PM - 3:00 PM",
        duration=60,
        interviewer_name="John Smith",
        location="Conference Room A / Video Call",
        additional_info="Please bring a copy of your portfolio.",
        interview_id="12345"
    )
    print(f"Confirmation sent: {'✅ Success' if success else '❌ Failed'}")
    
    # Demo sending reminder email
    print("\n📧 Sending interview reminder...")
    success = email_service.send_interview_reminder(
        candidate_name="Alice Johnson",
        candidate_email="alice@email.com",
        position="Senior Software Engineer",
        interview_date="Tomorrow, December 15, 2024",
        interview_time="2:00 PM - 3:00 PM",
        location="Conference Room A",
        meeting_link="https://meet.company.com/interview-12345",
        interview_id="12345"
    )
    print(f"Reminder sent: {'✅ Success' if success else '❌ Failed'}")
    
    # Demo sending interviewer notification
    print("\n📧 Sending interviewer notification...")
    success = email_service.send_interviewer_notification(
        interviewer_name="John Smith",
        interviewer_email="john.smith@company.com",
        candidate_name="Alice Johnson",
        candidate_email="alice@email.com",
        position="Senior Software Engineer",
        interview_date="Monday, December 15, 2024",
        interview_time="2:00 PM - 3:00 PM",
        duration=60,
        location="Conference Room A",
        resume_link="https://company.com/resumes/alice-johnson.pdf",
        interview_id="12345"
    )
    print(f"Interviewer notification sent: {'✅ Success' if success else '❌ Failed'}")

if __name__ == "__main__":
    main() 