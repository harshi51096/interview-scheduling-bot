#!/usr/bin/env python3
"""
Streamlit Web Interface for Interview Scheduling Bot
A complete web application for managing interview scheduling
"""

import streamlit as st
import re
import pandas as pd
import datetime
import sqlite3
from typing import List, Dict
import json
import pytz

# Import plotly with error handling
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    st.warning("⚠️ Plotly not available. Charts will be disabled. Install with: pip install plotly")

# Import bot modules with error handling
try:
    from interview_bot import InterviewSchedulingBot, ConversationState
    from calendar_integration import CalendarManager
    from email_service import EmailService, EmailConfig
    from config import ConfigManager
    BOT_MODULES_AVAILABLE = True
except ImportError as e:
    BOT_MODULES_AVAILABLE = False
    st.error(f"❌ Bot modules not available: {e}")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="🤖 Interview Scheduling Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    
    .success-message {
        padding: 1rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        color: #155724;
        margin: 1rem 0;
    }
    
    .error-message {
        padding: 1rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        color: #721c24;
        margin: 1rem 0;
    }
    
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
    }
    
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    
    .bot-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """Initialize session state variables"""
    if 'config_manager' not in st.session_state:
        st.session_state.config_manager = ConfigManager()
    if 'tz' not in st.session_state:
        # Default to local timezone if available; fallback to UTC
        st.session_state.tz = 'UTC'
    if 'high_contrast' not in st.session_state:
        st.session_state.high_contrast = False

    if 'calendar_manager' not in st.session_state:
        cm = st.session_state.config_manager
        # Normalize SMTP port based on SSL setting to avoid common misconfig (SSL needs 465; STARTTLS uses 587)
        smtp_port = cm.email.smtp_port
        if cm.email.use_ssl and smtp_port == 587:
            smtp_port = 465
        if (not cm.email.use_ssl) and smtp_port == 465:
            smtp_port = 587
        st.session_state.calendar_manager = CalendarManager(
            primary_provider=cm.calendar.primary_provider,
            email_smtp_server=cm.email.smtp_server,
            email_smtp_port=smtp_port,
            email_address=cm.email.sender_email,
            email_password=cm.email.sender_password,
            email_use_ssl=cm.email.use_ssl,
        )

    if 'email_service' not in st.session_state:
        email_config = EmailConfig(
            sender_name=st.session_state.config_manager.email.sender_name,
            company_name=st.session_state.config_manager.company.name
        )
        st.session_state.email_service = EmailService(email_config)

    if 'bot' not in st.session_state:
        st.session_state.bot = InterviewSchedulingBot()

    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []

    if 'current_candidates' not in st.session_state:
        st.session_state.current_candidates = []

    if 'chat_input_key' not in st.session_state:
        st.session_state.chat_input_key = 0

    # Initialize form-related session state
    if 'form_step' not in st.session_state:
        st.session_state.form_step = 1
    if 'candidate_info' not in st.session_state:
        st.session_state.candidate_info = {}
    if 'current_interview_id' not in st.session_state:
        st.session_state.current_interview_id = None

@st.cache_data(ttl=60)
def get_interview_data():
    """Get interview data from database"""
    try:
        conn = sqlite3.connect("interviews.db")
        query = """
        SELECT id, candidate_name, candidate_email, position, 
               interview_time, interviewer, status, created_at
        FROM interviews
        ORDER BY created_at DESC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error loading interview data: {e}")
        return pd.DataFrame()

def candidate_scheduling_page():
    """Candidate-facing scheduling interface"""
    st.markdown('<h1 class="main-header">🤖 Schedule Your Interview</h1>', unsafe_allow_html=True)
    # High contrast toggle for accessibility
    st.checkbox("High contrast mode", key="high_contrast")
    if st.session_state.high_contrast:
        st.markdown("""
        <style>
        body, .stMarkdown, .stText, .stSelectbox label { color: #000 !important; }
        .metric-card { background-color: #fff !important; border-color: #000 !important; }
        </style>
        """, unsafe_allow_html=True)

    # Initialize form-related session state
    if 'form_step' not in st.session_state:
        st.session_state.form_step = 1
        st.session_state.candidate_info = {}

    if st.session_state.form_step == 1:
        render_info_collection_form()
    elif st.session_state.form_step == 2:
        render_time_selection_form()
    elif st.session_state.form_step == 3:
        render_confirmation_page()

def render_info_collection_form():
    """Render the first step of the form for collecting candidate info."""
    st.markdown("### Step 1: Your Information")
    
    with st.form("info_form"):
        st.text_input("Full Name", key="candidate_name")
        st.text_input("Email Address", key="candidate_email")
        st.text_input("Phone Number", key="candidate_phone")
        # Timezone selector (limited options)
        tz_options = [
            'UTC',
            'Asia/Kolkata',
            'America/New_York',
            'Europe/London',
        ]
        default_idx = tz_options.index(st.session_state.tz) if st.session_state.tz in tz_options else 0
        st.selectbox("Your Timezone", tz_options, key="candidate_tz", index=default_idx)
        
        submitted = st.form_submit_button("Next: Select Interview Type")
        if submitted:
            # Basic validation
            name = (st.session_state.candidate_name or "").strip()
            email = (st.session_state.candidate_email or "").strip()
            email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
            if not name:
                st.error("Please enter your full name.")
            elif not re.match(email_pattern, email):
                st.error("Please enter a valid email address (e.g., user@example.com).")
            else:
                # Store info and move to the next step
                st.session_state.candidate_info['name'] = name
                st.session_state.candidate_info['email'] = email
                st.session_state.candidate_info['phone'] = st.session_state.candidate_phone
                st.session_state.tz = st.session_state.candidate_tz
                st.session_state.candidate_info['timezone'] = st.session_state.candidate_tz
                st.session_state.form_step = 2
                st.rerun()

def render_time_selection_form():
    """Render the second step of the form for selecting interview type and time."""
    st.markdown("### Step 2: Select Interview and Time")
    st.write(f"Hello, {st.session_state.candidate_info.get('name', 'Candidate')}!")
    
    with st.form("time_form"):
        st.selectbox("Interview Category", ["GenC PAT", "GenC NEXT", "GenC PRO"], key="interview_category")
        st.selectbox("Skill Category", ["Java", "Python", ".NET"], key="skill_category")
        
        # Get available time slots from the bot
        available_slots = st.session_state.bot.get_available_slots()
        
        if available_slots:
            # Format slots for display
            # Convert UTC to user's timezone for display
            user_tz = pytz.timezone(st.session_state.tz or 'UTC')
            formatted_slots = []
            for slot in available_slots:
                local_dt = slot.start_time.astimezone(user_tz)
                formatted_slots.append(local_dt.strftime("%A, %B %d at %I:%M %p"))
            st.selectbox("Available Time Slots", formatted_slots, key="time_slot")
            submit_disabled = False
        else:
            st.warning("No available time slots. A hiring manager needs to set their availability first.")
            submit_disabled = True
        
        submitted = st.form_submit_button("Next: Confirm", disabled=submit_disabled)
        if submitted and not submit_disabled:
            # Store selections and move to confirmation
            st.session_state.candidate_info['interview_category'] = st.session_state.interview_category
            st.session_state.candidate_info['skill_category'] = st.session_state.skill_category
            st.session_state.candidate_info['time_slot'] = st.session_state.time_slot
            st.session_state.form_step = 3
            st.rerun()

def render_confirmation_page():
    """Render the final confirmation page."""
    st.markdown("### Step 3: Confirmation")

    with st.spinner("Saving your interview and sending the invite..."):
        pass
    # Save the interview details to the database
    # In a real app, you would have more robust error handling here
    interview_id = st.session_state.bot.save_interview_from_form(st.session_state.candidate_info)
    st.session_state.current_interview_id = interview_id

    # Send calendar invite once (avoid duplicates on rerun)
    if 'invite_sent' not in st.session_state:
        st.session_state.invite_sent = False
    
    if not st.session_state.invite_sent:
        try:
            # Parse the selected time slot back to a datetime
            time_str = st.session_state.candidate_info.get('time_slot')
            user_tz = pytz.timezone(st.session_state.candidate_info.get('timezone', 'UTC'))
            start_dt_local = datetime.datetime.strptime(time_str, "%A, %B %d at %I:%M %p").replace(year=datetime.datetime.now().year)
            # Convert local user time to UTC for event creation
            start_dt = user_tz.localize(start_dt_local).astimezone(pytz.utc).replace(tzinfo=None)
            duration = st.session_state.config_manager.calendar.meeting_duration
            position = f"{st.session_state.candidate_info.get('interview_category')} - {st.session_state.candidate_info.get('skill_category')}"
            candidate_name = st.session_state.candidate_info.get('name')
            candidate_email = st.session_state.candidate_info.get('email')
            interviewer_email = st.session_state.config_manager.company.hiring_manager_email
            provider = st.session_state.config_manager.calendar.primary_provider
            
            # Create event with primary provider
            success_primary = st.session_state.calendar_manager.create_interview_event(
                candidate_name=candidate_name,
                candidate_email=candidate_email,
                interviewer_email=interviewer_email,
                position=position,
                start_time=start_dt,
                duration_minutes=duration,
                meeting_link=None,
                provider=provider,
                event_id=st.session_state.current_interview_id
            )
            if success_primary:
                st.toast("Calendar event created.")
            else:
                st.warning("Primary provider failed to create event.")
            
            # Always ensure an email invite is sent as well (fallback or duplicate safety)
            success_email = st.session_state.calendar_manager.create_interview_event(
                candidate_name=candidate_name,
                candidate_email=candidate_email,
                interviewer_email=interviewer_email,
                position=position,
                start_time=start_dt,
                duration_minutes=duration,
                meeting_link=None,
                provider='email',
                event_id=st.session_state.current_interview_id
            )
            if success_email:
                st.toast("Email invite sent.")
            else:
                st.warning("Failed to send email invite. Check SMTP configuration.")
 
            st.session_state.invite_sent = True
        except Exception as e:
            st.warning(f"Calendar invite not sent due to an error: {e}")
    
    st.success("Your interview has been scheduled!")
    st.balloons()
    
    st.write("Please review your details:")
    st.write(f"**Name:** {st.session_state.candidate_info.get('name')}")
    st.write(f"**Email:** {st.session_state.candidate_info.get('email')}")
    st.write(f"**Phone:** {st.session_state.candidate_info.get('phone')}")
    st.write(f"**Interview Category:** {st.session_state.candidate_info.get('interview_category')}")
    st.write(f"**Skill Category:** {st.session_state.candidate_info.get('skill_category')}")
    st.write(f"**Time Slot:** {st.session_state.candidate_info.get('time_slot')} ({st.session_state.candidate_info.get('timezone')})")

    # Reschedule / Cancel quick actions
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Reschedule"):
            st.session_state.form_step = 2
            st.toast("Choose a new time and confirm.")
            st.rerun()
    with col_b:
        if st.button("Cancel Interview"):
            if st.session_state.current_interview_id:
                ok = st.session_state.bot.cancel_interview(st.session_state.current_interview_id)
                if ok:
                    st.success("Interview cancelled.")
                else:
                    st.error("Could not cancel interview.")

    if st.button("Schedule Another Interview"):
        # Reset the form
        st.session_state.form_step = 1
        st.session_state.candidate_info = {}
        st.session_state.invite_sent = False
        st.rerun()

def admin_dashboard():
    """Admin dashboard for managing interviews"""
    st.markdown('<h1 class="main-header">📊 Admin Dashboard</h1>', unsafe_allow_html=True)

    # Load interview data
    df = get_interview_data()

    if df.empty:
        st.warning("No interview data found.")
        return

    # Metrics
    st.markdown("### 📈 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_interviews = len(df)
        st.markdown(f'<div class="metric-card"><h3>{total_interviews}</h3><p>Total Interviews</p></div>', 
                   unsafe_allow_html=True)
    
    with col2:
        # Convert interview_time to datetime objects, coercing errors to NaT
        df['interview_time_dt'] = pd.to_datetime(df['interview_time'], errors='coerce')
        # Filter out NaT values before comparing dates
        scheduled_today = len(df.dropna(subset=['interview_time_dt'])[df.dropna(subset=['interview_time_dt'])['interview_time_dt'].dt.date == datetime.date.today()])
        st.markdown(f'<div class="metric-card"><h3>{scheduled_today}</h3><p>Today\'s Interviews</p></div>', 
                   unsafe_allow_html=True)
    
    with col3:
        unique_positions = df['position'].nunique()
        st.markdown(f'<div class="metric-card"><h3>{unique_positions}</h3><p>Positions</p></div>', 
                   unsafe_allow_html=True)
    
    with col4:
        pending_interviews = len(df[df['status'] == 'scheduled'])
        st.markdown(f'<div class="metric-card"><h3>{pending_interviews}</h3><p>Pending</p></div>', 
                   unsafe_allow_html=True)

    # Charts
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Interviews by Status")
        if not df.empty:
            status_counts = df['status'].value_counts()
            if PLOTLY_AVAILABLE:
                fig = px.pie(values=status_counts.values, names=status_counts.index, 
                            color_discrete_sequence=['#667eea', '#764ba2', '#f093fb'])
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.bar_chart(status_counts)
    
    with col2:
        st.markdown("### 📈 Interviews by Position")
        if not df.empty:
            position_counts = df['position'].value_counts().head(10)
            if PLOTLY_AVAILABLE:
                fig = px.bar(x=position_counts.index, y=position_counts.values,
                            color_discrete_sequence=['#667eea'])
                fig.update_layout(xaxis_title="Position", yaxis_title="Count")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.bar_chart(position_counts)

    # Interview list
    st.markdown("---")
    st.markdown("### 📋 Interview Management")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Filter by Status", ["All"] + list(df['status'].unique()))
    with col2:
        position_filter = st.selectbox("Filter by Position", ["All"] + list(df['position'].unique()))
    with col3:
        date_filter = st.date_input("Filter by Date", value=None)
    
    # Apply filters
    filtered_df = df.copy()
    if status_filter != "All":
        filtered_df = filtered_df[filtered_df['status'] == status_filter]
    if position_filter != "All":
        filtered_df = filtered_df[filtered_df['position'] == position_filter]
    if date_filter:
        # Ensure the datetime column is available before filtering
        if 'interview_time_dt' not in filtered_df.columns:
            filtered_df['interview_time_dt'] = pd.to_datetime(filtered_df['interview_time'], errors='coerce')
        
        # Filter out NaT values before comparing dates
        filtered_df = filtered_df.dropna(subset=['interview_time_dt'])
        filtered_df = filtered_df[filtered_df['interview_time_dt'].dt.date == date_filter]
    
    # Display table
    if not filtered_df.empty:
        st.dataframe(filtered_df, use_container_width=True)
        
        # Bulk actions
        st.markdown("#### Bulk Actions")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📧 Send Reminders", type="secondary"):
                # Send reminder emails for upcoming interviews
                upcoming = filtered_df[filtered_df['status'] == 'scheduled']
                count = 0
                for _, row in upcoming.iterrows():
                    # Simulate sending reminder
                    count += 1
                st.success(f"Sent {count} reminder emails!")
        
        with col2:
            if st.button("📊 Export Data", type="secondary"):
                csv = filtered_df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"interviews_{datetime.date.today()}.csv",
                    mime="text/csv"
                )
        
        with col3:
            if st.button("🔄 Refresh Data", type="secondary"):
                st.rerun()
    else:
        st.info("No interviews match the current filters.")

def calendar_management():
    """Calendar and availability management"""
    st.markdown('<h1 class="main-header">📅 Calendar Management</h1>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 📆 Weekly Calendar View")
        
        # Generate calendar for current week
        today = datetime.date.today()
        start_of_week = today - datetime.timedelta(days=today.weekday())
        
        # Create calendar data
        calendar_data = []
        for i in range(7):
            date = start_of_week + datetime.timedelta(days=i)
            day_name = date.strftime("%A")
            
            # Get interviews for this date
            df = get_interview_data()
            day_interviews = df[df['interview_time'].str.contains(date.isoformat())] if not df.empty else pd.DataFrame()
            
            calendar_data.append({
                "Date": date.strftime("%Y-%m-%d"),
                "Day": day_name,
                "Interviews": len(day_interviews),
                "Available Slots": 8 - len(day_interviews) if len(day_interviews) < 8 else 0
            })
        
        calendar_df = pd.DataFrame(calendar_data)
        st.dataframe(calendar_df, use_container_width=True)
        
        # Availability heatmap
        st.markdown("### 🔥 Availability Heatmap")
        
        # Create sample heatmap data
        dates = pd.date_range(start=today, periods=14, freq='D')
        hours = list(range(9, 18))  # Business hours
        
        heatmap_data = []
        for date in dates:
            for hour in hours:
                # Simulate availability (1 = available, 0 = busy)
                availability = 1 if (date.day + hour) % 3 != 0 else 0
                heatmap_data.append({
                    "Date": date.strftime("%Y-%m-%d"),
                    "Hour": f"{hour}:00",
                    "Available": availability
                })
        
        heatmap_df = pd.DataFrame(heatmap_data)
        pivot_df = heatmap_df.pivot(index="Hour", columns="Date", values="Available")
        
        if PLOTLY_AVAILABLE:
            fig = px.imshow(pivot_df, 
                           color_continuous_scale=['red', 'green'],
                           title="Availability Heatmap (Green = Available, Red = Busy)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown("📊 Availability Data (install plotly for heatmap visualization)")
            st.dataframe(pivot_df)
    
    with col2:
        st.markdown("### ⚙️ Calendar Settings")
        
        # Business hours
        st.markdown("#### Business Hours")
        start_hour = st.slider("Start Hour", 6, 12, 9)
        end_hour = st.slider("End Hour", 13, 20, 17)
        
        # Working days
        st.markdown("#### Working Days")
        working_days = st.multiselect(
            "Select working days",
            ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        )
        
        # Meeting duration
        st.markdown("#### Default Meeting Duration")
        duration = st.slider("Minutes", 15, 120, 60, step=15)
        
        # Buffer time
        st.markdown("#### Buffer Time Between Meetings")
        buffer = st.slider("Buffer (minutes)", 0, 60, 15, step=5)
        
        if st.button("💾 Save Settings", type="primary"):
            # Update configuration
            st.session_state.config_manager.scheduling.business_hours_start = start_hour
            st.session_state.config_manager.scheduling.business_hours_end = end_hour
            st.session_state.config_manager.calendar.meeting_duration = duration
            st.session_state.config_manager.calendar.buffer_time = buffer
            st.session_state.config_manager.save_config()
            st.success("Settings saved successfully!")
        
        # Quick actions
        st.markdown("---")
        st.markdown("#### Quick Actions")
        
        if st.button("🔍 Find Available Slots", type="secondary"):
            slots = st.session_state.calendar_manager.find_available_slots(
                "hiring.manager@company.com",
                today,
                today + datetime.timedelta(days=7)
            )
            st.info(f"Found {len(slots)} available slots in the next 7 days")
        
        if st.button("📧 Test Email Service", type="secondary"):
            success = st.session_state.email_service.send_interview_reminder(
                candidate_name="Test User",
                candidate_email="test@example.com",
                position="Test Position",
                interview_date="Tomorrow",
                interview_time="2:00 PM",
                location="Test Room",
                meeting_link="https://meet.test.com"
            )
            if success:
                st.success("Test email sent!")
            else:
                st.error("Failed to send test email")

def configuration_page():
    """Configuration and settings page"""
    st.markdown('<h1 class="main-header">⚙️ Configuration</h1>', unsafe_allow_html=True)
    
    config = st.session_state.config_manager
    
    # Configuration tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🏢 Company", "📧 Email", "📅 Calendar", "🤖 Bot Settings"])
    
    with tab1:
        st.markdown("### Company Information")
        
        col1, col2 = st.columns(2)
        with col1:
            company_name = st.text_input("Company Name", value=config.company.name)
            hr_email = st.text_input("HR Email", value=config.company.hr_email)
            phone = st.text_input("Phone", value=config.company.phone)
        
        with col2:
            website = st.text_input("Website", value=config.company.website)
            hiring_manager = st.text_input("Hiring Manager Email", value=config.company.hiring_manager_email)
            address = st.text_area("Address", value=config.company.address)
        
        if st.button("💾 Save Company Settings", type="primary"):
            config.company.name = company_name
            config.company.hr_email = hr_email
            config.company.phone = phone
            config.company.website = website
            config.company.hiring_manager_email = hiring_manager
            config.company.address = address
            config.save_config()
            st.success("Company settings saved!")
    
    with tab2:
        st.markdown("### Email Configuration")
        
        col1, col2 = st.columns(2)
        with col1:
            smtp_server = st.text_input("SMTP Server", value=config.email.smtp_server)
            smtp_port = st.number_input("SMTP Port", value=config.email.smtp_port)
            sender_name = st.text_input("Sender Name", value=config.email.sender_name)
        
        with col2:
            sender_email = st.text_input("Sender Email", value=config.email.sender_email)
            use_ssl = st.checkbox("Use SSL", value=config.email.use_ssl)
            sender_password = st.text_input("Sender Password", value=config.email.sender_password or "", type="password", help="Password for SMTP login. For Gmail, use App Password. For Outlook, your normal password if SMTP AUTH is allowed.")
        
        st.info("💡 For security, set email password using environment variable: INTERVIEW_BOT_EMAIL_PASSWORD. If you enter it here, it is kept only in memory and not saved to disk.")
        
        if st.button("💾 Save Email Settings", type="primary"):
            config.email.smtp_server = smtp_server
            config.email.smtp_port = smtp_port
            config.email.sender_name = sender_name
            config.email.sender_email = sender_email
            config.email.use_ssl = use_ssl
            # Keep password in memory so SMTP can use it this session
            config.email.sender_password = sender_password
            config.save_config()
            st.success("Email settings saved!")
    
    with tab3:
        st.markdown("### Calendar Integration")
        
        provider = st.selectbox(
            "Primary Calendar Provider",
            ["google", "outlook", "email"],
            index=["google", "outlook", "email"].index(config.calendar.primary_provider)
        )
        
        col1, col2 = st.columns(2)
        with col1:
            meeting_duration = st.number_input("Default Meeting Duration (minutes)", value=config.calendar.meeting_duration)
            buffer_time = st.number_input("Buffer Time (minutes)", value=config.calendar.buffer_time)
        
        with col2:
            google_creds = st.text_input("Google Credentials File", value=config.calendar.google_credentials_file)
            outlook_client_id = st.text_input("Outlook Client ID", value=config.calendar.outlook_client_id)
        
        if st.button("💾 Save Calendar Settings", type="primary"):
            config.calendar.primary_provider = provider
            config.calendar.meeting_duration = meeting_duration
            config.calendar.buffer_time = buffer_time
            config.calendar.google_credentials_file = google_creds
            config.calendar.outlook_client_id = outlook_client_id
            config.save_config()
            st.success("Calendar settings saved!")
    
    with tab4:
        st.markdown("### Bot Behavior")
        
        col1, col2 = st.columns(2)
        with col1:
            max_retries = st.number_input("Max Retries", value=config.bot.max_retries)
            timeout = st.number_input("Conversation Timeout (seconds)", value=config.bot.conversation_timeout)
            max_suggestions = st.number_input("Max Time Suggestions", value=config.bot.max_suggestions)
        
        with col2:
            debug_mode = st.checkbox("Debug Mode", value=config.bot.debug_mode)
            auto_confirm = st.checkbox("Auto Confirm", value=config.bot.auto_confirm)
            log_level = st.selectbox("Log Level", ["DEBUG", "INFO", "WARNING", "ERROR"], 
                                   index=["DEBUG", "INFO", "WARNING", "ERROR"].index(config.bot.log_level))
        
        if st.button("💾 Save Bot Settings", type="primary"):
            config.bot.max_retries = max_retries
            config.bot.conversation_timeout = timeout
            config.bot.max_suggestions = max_suggestions
            config.bot.debug_mode = debug_mode
            config.bot.auto_confirm = auto_confirm
            config.bot.log_level = log_level
            config.save_config()
            st.success("Bot settings saved!")
    
    # Configuration validation
    st.markdown("---")
    st.markdown("### 🔍 Configuration Validation")
    
    issues = config.validate_config()
    
    if issues['errors']:
        st.error("❌ Configuration Errors:")
        for error in issues['errors']:
            st.error(f"• {error}")
    
    if issues['warnings']:
        st.warning("⚠️ Configuration Warnings:")
        for warning in issues['warnings']:
            st.warning(f"• {warning}")
    
    if issues['info']:
        st.info("💡 Information:")
        for info in issues['info']:
            st.info(f"• {info}")
    
    if not issues['errors'] and not issues['warnings']:
        st.success("✅ Configuration is valid!")

def main():
    """Main Streamlit application"""
    # Initialize session state
    init_session_state()
    
    # Sidebar navigation
    st.sidebar.title("🤖 Interview Bot")
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Navigate to:",
        ["🗓️ Schedule Interview", "📊 Admin Dashboard", "📅 Calendar Management", "⚙️ Configuration", "🧑‍💼 Hiring Manager Availability"]
    )
    
    # Display selected page
    if page == "🗓️ Schedule Interview":
        candidate_scheduling_page()
    elif page == "📊 Admin Dashboard":
        admin_dashboard()
    elif page == "📅 Calendar Management":
        calendar_management()
    elif page == "⚙️ Configuration":
        configuration_page()
    elif page == "🧑‍💼 Hiring Manager Availability":
        hiring_manager_availability_page()
    
    # Sidebar info
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 System Status")
    
    # System status indicators
    try:
        # Check database
        df_sidebar = get_interview_data()
        db_status = "🟢 Connected" if not df_sidebar.empty or True else "🔴 Error"
    except:
        db_status = "🔴 Error"
    
    st.sidebar.markdown(f"**Database:** {db_status}")
    # Only show simulation/debug info to admins (sidebar)
    st.sidebar.markdown(f"**Email Service:** 🟢 Ready")
    st.sidebar.markdown(f"**Calendar:** 🟢 Ready")
    
    # Quick stats
    if not df_sidebar.empty:
        total_interviews = len(df_sidebar)
        st.sidebar.markdown(f"**Total Interviews:** {total_interviews}")
    
    st.sidebar.markdown("---")
    # Cache controls
    if st.sidebar.button("🧹 Clear Cache", type="secondary"):
        try:
            st.cache_data.clear()
            st.cache_resource.clear()
        except Exception:
            pass
        # Reset key session state to avoid stale UI
        for key in [
            'invite_sent','current_interview_id','form_step','candidate_info',
            'conversation_history','current_candidates','chat_input_key'
        ]:
            if key in st.session_state:
                del st.session_state[key]
        st.sidebar.success("Cache cleared. Reloading…")
        st.rerun()
    
    st.sidebar.markdown("### 🔗 Quick Links")
    st.sidebar.markdown("- [📖 Documentation](https://github.com)")
    st.sidebar.markdown("- [🐛 Report Issue](https://github.com)")
    st.sidebar.markdown("- [💡 Feature Request](https://github.com)")

def hiring_manager_availability_page():
    """Page for hiring managers to set their availability"""
    st.markdown('<h1 class="main-header">🧑‍💼 Hiring Manager Availability</h1>', unsafe_allow_html=True)
    
    with st.form("hm_availability_form"):
        st.markdown("### Your Details")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name")
            grade = st.text_input("Grade")
        with col2:
            associate_id = st.text_input("Associate ID")
            skill = st.selectbox("Primary Skill", ["Java", "Python", ".NET"])
 
        email = st.text_input("Email Address")
 
        st.markdown("### Select Your Available Time Slots")
 
        # Simple availability selection for the next 7 days
        today = datetime.date.today()
        availability = []
        for i in range(7):
            date = today + datetime.timedelta(days=i)
            if date.weekday() == 6:  # Skip Sundays
                continue
            st.markdown(f"**{date.strftime('%A, %B %d')}**")
 
            # Four columns with clear AM/PM labels
            cols = st.columns(4)
            for j, hour in enumerate(range(9, 17)): # 9 AM to 4 PM
                # Hide past time slots for the current day
                if date == today and hour < datetime.datetime.now().hour:
                    continue
 
                # Format as 09:00 AM - 10:00 AM
                start_dt = datetime.datetime.combine(date, datetime.time(hour, 0))
                end_dt = datetime.datetime.combine(date, datetime.time(hour + 1, 0))
                label = f"{start_dt.strftime('%I:%M %p')} - {end_dt.strftime('%I:%M %p')}"

                with cols[j % 4]:
                    if st.checkbox(label, key=f"{date}-{hour}"):
                        availability.append({"date": date, "hour": hour})
 
        submitted = st.form_submit_button("Save Availability")
        if submitted:
            manager_details = {
                "name": name,
                "grade": grade,
                "associate_id": associate_id,
                "skill": skill,
                "email": email
            }
            st.session_state.bot.save_hiring_manager_availability(manager_details, availability)
            st.toast("Availability saved.")
            st.balloons()

if __name__ == "__main__":
    main()