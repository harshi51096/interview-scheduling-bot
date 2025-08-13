#!/usr/bin/env python3
"""
Configuration Management Module
Handles settings, credentials, and environment variables for the interview scheduling bot.
"""

import os
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    path: str = "interviews.db"
    backup_enabled: bool = True
    backup_frequency: int = 24  # hours

@dataclass
class CalendarConfig:
    """Calendar integration configuration"""
    primary_provider: str = "google"  # google, outlook, email
    google_credentials_file: str = "google_credentials.json"
    outlook_client_id: str = ""
    outlook_client_secret: str = ""
    meeting_duration: int = 60  # minutes
    buffer_time: int = 15  # minutes between meetings

@dataclass
class EmailConfig:
    """Email service configuration"""
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    sender_email: str = ""
    sender_password: str = ""
    sender_name: str = "Interview Scheduling Bot"
    use_ssl: bool = True

@dataclass
class CompanyConfig:
    """Company-specific settings"""
    name: str = "Tech Company"
    website: str = "https://company.com"
    address: str = "123 Business Street, City, State 12345"
    phone: str = "+1 (555) 123-4567"
    hr_email: str = "hr@company.com"
    hiring_manager_email: str = "hiring@company.com"
    hiring_manager_name: str = "Hiring Manager"

@dataclass
class SchedulingConfig:
    """Interview scheduling configuration"""
    business_hours_start: int = 9  # 9 AM
    business_hours_end: int = 17   # 5 PM
    working_days: list = None      # [0,1,2,3,4] = Mon-Fri
    timezone: str = "UTC"
    advance_booking_days: int = 14  # How far ahead to look for slots
    min_notice_hours: int = 24     # Minimum notice for scheduling
    reminder_hours: int = 24       # Send reminder N hours before
    
    def __post_init__(self):
        if self.working_days is None:
            self.working_days = [0, 1, 2, 3, 4]  # Monday to Friday

@dataclass
class BotConfig:
    """Bot behavior configuration"""
    max_retries: int = 3
    conversation_timeout: int = 1800  # seconds (30 minutes)
    max_suggestions: int = 5
    debug_mode: bool = False
    log_level: str = "INFO"
    auto_confirm: bool = False

@dataclass
class SecurityConfig:
    """Security and privacy settings"""
    encrypt_database: bool = False
    data_retention_days: int = 365
    require_email_verification: bool = True
    rate_limit_requests: int = 100  # per hour per IP
    allowed_domains: list = None    # Email domain whitelist
    
    def __post_init__(self):
        if self.allowed_domains is None:
            self.allowed_domains = []

class ConfigManager:
    """Manages all configuration settings for the interview bot"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.database = DatabaseConfig()
        self.calendar = CalendarConfig()
        self.email = EmailConfig()
        self.company = CompanyConfig()
        self.scheduling = SchedulingConfig()
        self.bot = BotConfig()
        self.security = SecurityConfig()
        
        # Load configuration
        self.load_config()
        self.load_environment_variables()
    
    def load_config(self):
        """Load configuration from JSON file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config_data = json.load(f)
                
                # Update configurations
                if 'database' in config_data:
                    self._update_dataclass(self.database, config_data['database'])
                if 'calendar' in config_data:
                    self._update_dataclass(self.calendar, config_data['calendar'])
                if 'email' in config_data:
                    self._update_dataclass(self.email, config_data['email'])
                if 'company' in config_data:
                    self._update_dataclass(self.company, config_data['company'])
                if 'scheduling' in config_data:
                    self._update_dataclass(self.scheduling, config_data['scheduling'])
                if 'bot' in config_data:
                    self._update_dataclass(self.bot, config_data['bot'])
                if 'security' in config_data:
                    self._update_dataclass(self.security, config_data['security'])
                
                print(f"✅ Configuration loaded from {self.config_file}")
            else:
                print(f"📝 Creating default configuration file: {self.config_file}")
                self.save_config()
                
        except Exception as e:
            print(f"⚠️ Error loading configuration: {e}")
            print("Using default settings...")
    
    def load_environment_variables(self):
        """Load sensitive settings from environment variables"""
        # Email settings
        if os.getenv('INTERVIEW_BOT_EMAIL'):
            self.email.sender_email = os.getenv('INTERVIEW_BOT_EMAIL')
        if os.getenv('INTERVIEW_BOT_EMAIL_PASSWORD'):
            self.email.sender_password = os.getenv('INTERVIEW_BOT_EMAIL_PASSWORD')
        if os.getenv('INTERVIEW_BOT_SMTP_SERVER'):
            self.email.smtp_server = os.getenv('INTERVIEW_BOT_SMTP_SERVER')
        
        # Calendar settings
        if os.getenv('GOOGLE_CREDENTIALS_FILE'):
            self.calendar.google_credentials_file = os.getenv('GOOGLE_CREDENTIALS_FILE')
        if os.getenv('OUTLOOK_CLIENT_ID'):
            self.calendar.outlook_client_id = os.getenv('OUTLOOK_CLIENT_ID')
        if os.getenv('OUTLOOK_CLIENT_SECRET'):
            self.calendar.outlook_client_secret = os.getenv('OUTLOOK_CLIENT_SECRET')
        
        # Company settings
        if os.getenv('COMPANY_NAME'):
            self.company.name = os.getenv('COMPANY_NAME')
        if os.getenv('COMPANY_HR_EMAIL'):
            self.company.hr_email = os.getenv('COMPANY_HR_EMAIL')
        if os.getenv('COMPANY_HIRING_MANAGER_EMAIL'):
            self.company.hiring_manager_email = os.getenv('COMPANY_HIRING_MANAGER_EMAIL')
        
        # Bot settings
        if os.getenv('DEBUG_MODE'):
            self.bot.debug_mode = os.getenv('DEBUG_MODE').lower() == 'true'
        
        print("✅ Environment variables loaded")
    
    def _update_dataclass(self, obj, data: Dict[str, Any]):
        """Update dataclass fields with new data"""
        for key, value in data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
    
    def save_config(self):
        """Save current configuration to JSON file"""
        try:
            config_data = {
                'database': asdict(self.database),
                'calendar': asdict(self.calendar),
                'email': self._sanitize_email_config(asdict(self.email)),
                'company': asdict(self.company),
                'scheduling': asdict(self.scheduling),
                'bot': asdict(self.bot),
                'security': asdict(self.security)
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            print(f"✅ Configuration saved to {self.config_file}")
            
        except Exception as e:
            print(f"⚠️ Error saving configuration: {e}")
    
    def _sanitize_email_config(self, email_config: Dict[str, Any]) -> Dict[str, Any]:
        """Remove sensitive information from email config before saving"""
        sanitized = email_config.copy()
        # Don't save passwords to file - use environment variables instead
        if 'sender_password' in sanitized:
            sanitized['sender_password'] = ""
        return sanitized
    
    def get_config_summary(self) -> str:
        """Get a summary of current configuration"""
        summary = f"""
📋 Interview Bot Configuration Summary:

🏢 Company: {self.company.name}
📧 Email: {self.email.sender_email or 'Not configured'}
📅 Calendar Provider: {self.calendar.primary_provider}
🕒 Business Hours: {self.scheduling.business_hours_start}:00 - {self.scheduling.business_hours_end}:00
📊 Database: {self.database.path}
🔧 Debug Mode: {'Enabled' if self.bot.debug_mode else 'Disabled'}

Working Days: {', '.join(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][day] for day in self.scheduling.working_days)}
Meeting Duration: {self.calendar.meeting_duration} minutes
Advance Booking: {self.scheduling.advance_booking_days} days
Minimum Notice: {self.scheduling.min_notice_hours} hours
        """
        return summary.strip()
    
    def validate_config(self) -> Dict[str, list]:
        """Validate configuration and return any issues"""
        issues = {
            'errors': [],
            'warnings': [],
            'info': []
        }
        
        # Check email configuration
        if not self.email.sender_email:
            issues['warnings'].append("Email sender not configured - email notifications will be simulated")
        
        # Check calendar configuration
        if self.calendar.primary_provider == 'google' and not self.calendar.google_credentials_file:
            issues['warnings'].append("Google Calendar credentials not configured")
        
        if self.calendar.primary_provider == 'outlook' and (not self.calendar.outlook_client_id or not self.calendar.outlook_client_secret):
            issues['warnings'].append("Outlook Calendar credentials not configured")
        
        # Check business hours
        if self.scheduling.business_hours_start >= self.scheduling.business_hours_end:
            issues['errors'].append("Business hours start time must be before end time")
        
        if not self.scheduling.working_days:
            issues['errors'].append("At least one working day must be configured")
        
        # Check company information
        if not self.company.name:
            issues['warnings'].append("Company name not configured")
        
        # Security checks
        if self.bot.debug_mode:
            issues['info'].append("Debug mode is enabled - disable in production")
        
        return issues
    
    def setup_wizard(self):
        """Interactive setup wizard for first-time configuration"""
        print("🚀 Interview Bot Setup Wizard")
        print("=" * 50)
        
        # Company information
        print("\n📊 Company Information:")
        company_name = input(f"Company name [{self.company.name}]: ").strip()
        if company_name:
            self.company.name = company_name
        
        hr_email = input(f"HR email [{self.company.hr_email}]: ").strip()
        if hr_email:
            self.company.hr_email = hr_email
        
        # Email configuration
        print("\n📧 Email Configuration:")
        print("Note: For security, set INTERVIEW_BOT_EMAIL and INTERVIEW_BOT_EMAIL_PASSWORD environment variables")
        sender_name = input(f"Sender name [{self.email.sender_name}]: ").strip()
        if sender_name:
            self.email.sender_name = sender_name
        
        # Calendar configuration
        print("\n📅 Calendar Configuration:")
        print("Available providers: google, outlook, email")
        provider = input(f"Primary calendar provider [{self.calendar.primary_provider}]: ").strip()
        if provider in ['google', 'outlook', 'email']:
            self.calendar.primary_provider = provider
        
        # Scheduling configuration
        print("\n🕒 Scheduling Configuration:")
        try:
            start_hour = input(f"Business hours start (24h format) [{self.scheduling.business_hours_start}]: ").strip()
            if start_hour:
                self.scheduling.business_hours_start = int(start_hour)
            
            end_hour = input(f"Business hours end (24h format) [{self.scheduling.business_hours_end}]: ").strip()
            if end_hour:
                self.scheduling.business_hours_end = int(end_hour)
        except ValueError:
            print("⚠️ Invalid time format, using defaults")
        
        # Save configuration
        self.save_config()
        
        print("\n✅ Setup complete!")
        print("\n💡 Next steps:")
        print("1. Set environment variables for email credentials")
        print("2. Configure calendar API credentials if using Google/Outlook")
        print("3. Run the bot: python interview_bot.py")

def main():
    """Demo the configuration manager"""
    print("⚙️ Configuration Manager Demo")
    print("=" * 40)
    
    # Initialize configuration manager
    config_manager = ConfigManager()
    
    # Show configuration summary
    print(config_manager.get_config_summary())
    
    # Validate configuration
    print("\n🔍 Configuration Validation:")
    issues = config_manager.validate_config()
    
    if issues['errors']:
        print("\n❌ Errors:")
        for error in issues['errors']:
            print(f"  • {error}")
    
    if issues['warnings']:
        print("\n⚠️ Warnings:")
        for warning in issues['warnings']:
            print(f"  • {warning}")
    
    if issues['info']:
        print("\n💡 Info:")
        for info in issues['info']:
            print(f"  • {info}")
    
    if not issues['errors'] and not issues['warnings']:
        print("✅ Configuration is valid!")
    
    # Ask if user wants to run setup wizard
    run_setup = input("\nRun setup wizard? (y/n): ").lower()
    if run_setup == 'y':
        config_manager.setup_wizard()

if __name__ == "__main__":
    main() 