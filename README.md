# 🤖 Interview Scheduling Bot

An AI-powered chatbot that automates the interview scheduling process by interacting with candidates to find suitable times, checking hiring manager availability, and sending calendar invites.

## 📋 Features

### 🤖 AI-Powered Conversation
- Natural language processing for candidate interactions
- Intelligent information extraction (name, email, position)
- Context-aware conversation flow
- Multi-step scheduling process

### 📅 Calendar Integration
- **Google Calendar API** support
- **Microsoft Outlook/Office 365** integration
- **Email-based calendar invites** as fallback
- Automatic availability checking
- Conflict detection and resolution

### 🌐 Modern Web Interface
- **Beautiful Streamlit dashboard** with multiple pages
- **Real-time chat interface** for candidates
- **Admin dashboard** with analytics and charts
- **Calendar management** with availability heatmaps
- **Configuration panel** for easy setup
- **Responsive design** works on all devices

### 📧 Email Notifications
- Professional HTML email templates
- Interview confirmation emails
- Reminder notifications
- Interviewer notifications
- Cancellation notices

### 💾 Data Management
- SQLite database for interview storage
- Candidate information tracking
- Interview history and analytics
- Configurable data retention
- **Visual analytics** with charts and metrics

### ⚙️ Configuration Management
- JSON-based configuration
- Environment variable support
- Interactive setup wizard
- **Web-based configuration** panel
- Security-focused credential handling

## 🚀 Quick Start

### Installation

1. **Clone or download the files**
```bash
# Make sure you have all the Python files in your directory
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Choose your interface:**

#### 🌐 Web Interface (Recommended)
```bash
python run_web_app.py
```
or
```bash
streamlit run streamlit_app.py
```
**Access at:** http://localhost:8501

#### 💻 Command Line Interface
```bash
python interview_bot.py
```

### First Time Setup

1. **Run the configuration wizard**:
```bash
python config.py
```

2. **Set environment variables** (optional but recommended):
```bash
# Email credentials
export INTERVIEW_BOT_EMAIL="your-email@company.com"
export INTERVIEW_BOT_EMAIL_PASSWORD="your-app-password"

# Company settings
export COMPANY_NAME="Your Company Name"
export COMPANY_HR_EMAIL="hr@company.com"

# Calendar credentials (if using Google/Outlook)
export GOOGLE_CREDENTIALS_FILE="path/to/credentials.json"
export OUTLOOK_CLIENT_ID="your-client-id"
export OUTLOOK_CLIENT_SECRET="your-client-secret"
```

## 📖 Usage Guide

### Basic Conversation Flow

1. **Start the bot**:
   ```bash
   python interview_bot.py
   ```

2. **Candidate interaction example**:
   ```
   Bot: Hello! I'm the Tech Company Interview Scheduling Assistant...
   
   You: Hi, my name is John Doe, email john@email.com, applying for Software Engineer
   
   Bot: Great! Here are some available interview times...
   
   You: I'd like option 2
   
   Bot: Perfect! You've selected Tuesday, December 17 at 2:00 PM...
   
   You: yes, confirm
   
   Bot: Excellent! Your interview has been successfully scheduled...
   ```

### Advanced Features

#### Calendar Integration Demo
```bash
python calendar_integration.py
```

#### Email Service Demo
```bash
python email_service.py
```

#### Configuration Management
```bash
python config.py
```

### 🌐 Web Interface Features

The Streamlit web interface provides a modern, user-friendly experience with multiple pages:

#### 🗓️ Candidate Scheduling Page
- **Chat interface** for natural conversation with the bot
- **Real-time messaging** with conversation history
- **Quick action buttons** for common tasks
- **Available time slots** display
- **Help and guidance** for candidates

#### 📊 Admin Dashboard
- **Key metrics** overview (total interviews, today's schedule, etc.)
- **Interactive charts** showing interview statistics
- **Interview management** with filtering and search
- **Bulk actions** (send reminders, export data)
- **Real-time data** updates

#### 📅 Calendar Management
- **Weekly calendar view** with interview counts
- **Availability heatmap** showing busy/free times
- **Calendar settings** (business hours, working days)
- **Meeting configuration** (duration, buffer time)
- **Quick availability** checks

#### ⚙️ Configuration Panel
- **Company settings** management
- **Email configuration** with validation
- **Calendar integration** setup
- **Bot behavior** customization
- **Real-time validation** of settings

## 🔧 Configuration

The bot uses a `config.json` file for settings. Key configurations include:

### Company Settings
```json
{
  "company": {
    "name": "Your Company",
    "hr_email": "hr@company.com",
    "hiring_manager_email": "hiring@company.com"
  }
}
```

### Scheduling Settings
```json
{
  "scheduling": {
    "business_hours_start": 9,
    "business_hours_end": 17,
    "working_days": [0, 1, 2, 3, 4],
    "advance_booking_days": 14
  }
}
```

### Calendar Settings
```json
{
  "calendar": {
    "primary_provider": "google",
    "meeting_duration": 60,
    "buffer_time": 15
  }
}
```

## 🔌 Calendar Integration

### Google Calendar Setup

1. **Create a Google Cloud Project**
2. **Enable the Calendar API**
3. **Create credentials** (OAuth 2.0 Client IDs)
4. **Download credentials.json**
5. **Set environment variable**:
   ```bash
   export GOOGLE_CREDENTIALS_FILE="path/to/credentials.json"
   ```

### Microsoft Outlook Setup

1. **Register app in Azure AD**
2. **Get Client ID and Secret**
3. **Set environment variables**:
   ```bash
   export OUTLOOK_CLIENT_ID="your-client-id"
   export OUTLOOK_CLIENT_SECRET="your-client-secret"
   ```

### Email Fallback

If calendar APIs aren't configured, the bot will send email invites with iCalendar attachments.

## 📧 Email Setup

### Gmail Setup
```bash
export INTERVIEW_BOT_EMAIL="your-email@gmail.com"
export INTERVIEW_BOT_EMAIL_PASSWORD="your-app-password"
```

### Custom SMTP
```bash
export INTERVIEW_BOT_SMTP_SERVER="your-smtp-server.com"
export INTERVIEW_BOT_EMAIL="your-email@company.com"
export INTERVIEW_BOT_EMAIL_PASSWORD="your-password"
```

## 🗃️ Database

The bot uses SQLite by default. The database includes:

- **interviews** table: Scheduled interviews
- **availability** table: Interviewer availability

### Database Schema

```sql
-- Interviews table
CREATE TABLE interviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_name TEXT NOT NULL,
    candidate_email TEXT NOT NULL,
    candidate_phone TEXT,
    position TEXT,
    interview_time TEXT,
    interviewer TEXT,
    status TEXT DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Availability table
CREATE TABLE availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    interviewer TEXT NOT NULL,
    date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    available BOOLEAN DEFAULT 1
);
```

## 🎛️ Bot Commands

When running the bot:

- `quit` - Exit the bot
- `reset` - Start a new conversation
- Type naturally - The bot understands conversational input

## 🧪 Testing

Run individual components:

```bash
# Test calendar integration
python calendar_integration.py

# Test email service
python email_service.py

# Test configuration
python config.py

# Run full bot
python interview_bot.py
```

## 🔒 Security Features

- **Environment variable support** for sensitive data
- **Email credential protection** (not stored in config files)
- **Data retention policies** (configurable)
- **Rate limiting** support
- **Domain whitelisting** for email addresses

## 📝 Customization

### Adding New Email Templates

Edit `email_service.py` and add to the `_load_email_templates()` method:

```python
'custom_template': EmailTemplate(
    subject="Custom Subject",
    body_text="Custom text content",
    body_html="<html>Custom HTML content</html>"
)
```

### Modifying Conversation Flow

Edit `interview_bot.py` and modify the state handling methods:

- `handle_greeting()`
- `handle_info_collection()`
- `handle_time_selection()`
- `handle_confirmation()`

### Adding Calendar Providers

Create a new class inheriting from `CalendarProvider` in `calendar_integration.py`.

## 🆘 Troubleshooting

### Common Issues

1. **Email not sending**
   - Check SMTP settings
   - Verify app passwords for Gmail
   - Check firewall/network restrictions

2. **Calendar integration not working**
   - Verify API credentials
   - Check API quotas and limits
   - Ensure proper scopes are configured

3. **Database errors**
   - Check file permissions
   - Verify SQLite installation
   - Check disk space

### Debug Mode

Enable debug mode for detailed logging:

```bash
export DEBUG_MODE=true
python interview_bot.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. Feel free to modify and distribute according to your needs.

## 🙋‍♀️ Support

For questions or issues:

1. Check the troubleshooting section
2. Review configuration settings
3. Enable debug mode for detailed logs
4. Check individual component demos

## 🔮 Future Enhancements

- **Web interface** for easier management
- **Multiple language support**
- **Advanced NLP** with sentiment analysis
- **Integration with HR systems**
- **Video conferencing automation**
- **Interview feedback collection**
- **Analytics dashboard**
- **Mobile app companion**

## 📊 Architecture

```
interview_bot.py          # Main bot logic and conversation handling
├── calendar_integration.py   # Calendar API integrations
├── email_service.py         # Email templates and sending
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
└── README.md              # This documentation
```

The bot follows a modular architecture where each component can be used independently or as part of the complete system.

---

**Made with ❤️ for streamlined interview scheduling** 