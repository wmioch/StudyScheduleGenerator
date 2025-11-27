"""
Configuration and constants for Study Timetable Generator.

Defines dates, phases, study windows, shifts, fatigue rules, and all scheduling constraints.
"""

from datetime import datetime, time, timedelta
from pytz import timezone

# ============================================================================
# CORE DATES & TIMEZONE
# ============================================================================

TZ = timezone('Australia/Melbourne')
START_DATE = datetime(2025, 11, 18, tzinfo=TZ).date()
END_DATE = datetime(2026, 2, 7, tzinfo=TZ).date()

# Planning window (inclusive)
PLANNING_START = START_DATE
PLANNING_END = END_DATE

# ============================================================================
# FOUNDATIONAL PREREQUISITE CONTENT
# ============================================================================

# Topics that must be studied first, before all other content
FOUNDATIONAL_TOPICS = [
    "Resuscitation and Intubation",
    "Toxicology",
]

# Hours allocated to each foundational topic (total across planning window)
FOUNDATIONAL_HOURS_PER_TOPIC = 20.0

# ============================================================================
# STUDY WINDOWS (daily candidate availability)
# ============================================================================

# Primary window: 09:00-16:00 (7 hours available)
# You'll work lunch into your schedule naturally
BASELINE_STUDY_WINDOWS = [
    (time(9, 0), time(16, 0)),     # 09:00-16:00 (7h available)
    (time(19, 30), time(21, 30)),  # 19:30-21:30 (2h evening backup)
]

# Fallback windows for post-PM days (later start, earlier finish)
# Post-PM shifts: Start at 09:30 (not 09:00), finish at 15:00 (not 16:00)
FALLBACK_STUDY_WINDOWS = [
    (time(9, 30), time(15, 0)),    # 09:30-15:00 (5.5h available)
    (time(19, 30), time(21, 30)),  # 19:30-21:30 (2h evening backup)
]

# ============================================================================
# EXERCISE SCHEDULING
# ============================================================================

EXERCISE_DAYS = [0, 1, 2, 3, 4]  # Monday(0), Tuesday(1), Wednesday(2), Thursday(3), Friday(4)
EXERCISE_WINDOW_NORMAL = (time(8, 30), time(9, 30))       # 08:30-09:30 (1h) - strength days (Mon/Wed/Fri)
EXERCISE_WINDOW_CARDIO = (time(8, 30), time(9, 0))       # 08:30-09:00 (30min) - cardio days (Tue/Thu)
EXERCISE_WINDOW_POST_PM_MORNING = (time(9, 30), time(10, 30))  # 09:30-10:30 (1h) - post-PM days (later start)
EXERCISE_WINDOW_POST_PM_EVENING = (time(19, 0), time(20, 0))   # 19:00-20:00 (1h) - if morning not available
EXERCISE_WINDOW_POST_PM_CARDIO = (time(9, 30), time(10, 0))   # 09:30-10:00 (30min) - cardio on post-PM days

# Exercise duration by day type
EXERCISE_DURATION_STRENGTH_MINUTES = 60  # Mon/Wed/Fri
EXERCISE_DURATION_CARDIO_MINUTES = 30    # Tue/Thu

# ============================================================================
# SHIFT & BUFFER RULES
# ============================================================================

PRE_SHIFT_BUFFER_MINUTES = 90    # 1.5h before shift start
POST_SHIFT_BUFFER_MINUTES = 90   # 1.5h after shift end (drive time home)

# Simulation appointment buffer rules
# Appointments with "Sim" or "Simulation" in title are in-person work events
SIMULATION_KEYWORDS = ["Sim", "Simulation"]
SIMULATION_BUFFER_MINUTES = 90   # 1.5h before and after for travel/prep

def is_night_shift(event_summary, event_start, event_end):
    """
    Detect if an event is a night shift.
    
    Returns True if:
    - Summary contains "NS", AND
    - Not an all-day event
    
    Also returns True if:
    - Event crosses midnight and ends between 06:00-10:00 AND
    - Not an all-day event
    
    All-day events don't trigger shift fatigue rules.
    """
    # Skip all-day events - they don't trigger shift rules
    if event_start.time() == time(0, 0) and event_end.time() == time(0, 0):
        return False
    
    if "NS" in event_summary:
        return True
    
    # Check if crosses midnight
    if event_end.date() > event_start.date():
        # Ends on next day - check end time
        if time(6, 0) <= event_end.time() <= time(10, 0):
            return True
    
    return False

def is_pm_shift(event_summary, event_start, event_end):
    """
    Detect if an event is a PM shift.
    
    A PM shift ends between 21:00 (exclusive) and 02:00 (inclusive).
    Handles two cases:
    1. Same-day shifts ending after 21:00 (21:01 to 23:59)
    2. Cross-midnight shifts ending 00:00 to 02:00 next day
    
    Returns True if:
    - Not a night shift AND
    - Ends in PM range AND
    - Not an ACE Live session (online study, not work shift) AND
    - Not an all-day event (all-day events don't trigger fatigue rules)
    """
    # Skip all-day events - they don't trigger shift rules
    if event_start.time() == time(0, 0) and event_end.time() == time(0, 0):
        return False
    
    # Don't count actual night shifts as PM shifts
    if is_night_shift(event_summary, event_start, event_end):
        return False
    
    # Exclude ACE Live sessions - they're online study, not work shifts
    # ACE Live sessions don't cause fatigue like PM shifts do
    for session_date, (topic, start, end) in ACE_LIVE_SESSIONS.items():
        if event_start.date() == session_date and event_start.time() == start:
            return False
    
    end_time = event_end.time()
    
    # Case 1: Same-day shift ending after 21:00 (21:01 to 23:59)
    if event_end.date() == event_start.date():
        if time(21, 0) < end_time <= time(23, 59):
            return True
    
    # Case 2: Cross-midnight shift ending 00:00 to 02:00 next day
    # But exclude events ending exactly at 00:00 (those are all-day events)
    if event_end.date() > event_start.date():
        if time(0, 0) < end_time <= time(2, 0):
            return True
    
    return False

def is_simulation_appointment(event_summary, event_start, event_end):
    """
    Detect if an event is a simulation appointment (in-person work event).
    
    Returns True if:
    - Event title contains "Sim" or "Simulation" AND
    - Not an all-day event (all-day events don't need travel buffers)
    
    Simulation appointments require 90-minute buffers before and after
    for travel and preparation.
    """
    # Skip all-day events - they don't need travel buffers
    if event_start.time() == time(0, 0) and event_end.time() == time(0, 0):
        return False
    
    # Check if title contains simulation keywords
    for keyword in SIMULATION_KEYWORDS:
        if keyword.lower() in event_summary.lower():
            return True
    
    return False

# ============================================================================
# FATIGUE & RECOVERY RULES
# ============================================================================

"""
Post-night shift recovery:
- Night-start day: No evening study (19:30-21:30 blocked)
- Day after night: FULL RECOVERY - no study, no exercise

Post-PM shift impact:
- No early morning study
- Only 13:00-16:00 and 19:30-21:30 windows
- Exercise moved to 19:00-20:00 instead of 08:30-09:30
"""

# ============================================================================
# FIXED NO-STUDY DATES
# ============================================================================

FIXED_NO_STUDY_DATES = {
    datetime(2025, 11, 18, tzinfo=TZ).date(),  # Today - written off
    datetime(2025, 12, 24, tzinfo=TZ).date(),  # Christmas Eve
    datetime(2025, 12, 25, tzinfo=TZ).date(),  # Christmas Day
    datetime(2025, 12, 26, tzinfo=TZ).date(),  # Boxing Day
}

# ============================================================================
# NO-STUDY EVENT KEYWORDS & DATES
# ============================================================================

# Event titles containing these keywords block all study time
# Work shifts that require travel buffer (90 minutes pre/post)
SHIFT_KEYWORDS = [
    "[PPH]",
    "[MPH]",
    "Casey",
    "Night",
]

NO_STUDY_EVENT_KEYWORDS = [
    # Your work shifts
    "[PPH]",
    "[MPH]",
    "Night",
    
    # Your training & skills days (in-person attendance required)
    "Casey",
    "Sim",               # Simulation appointments (in-person, requires buffer)
    "Simulation",        # Simulation appointments (in-person, requires buffer)
    "Skills day",        # In-person skills day attendance required
    "Respiratory",       # Live ACE sessions
    "Cardiology",        # Live ACE sessions
    "First Nations Health",
    "Resus and Shock",   # Live ACE sessions
    "Geriatrics",        # Live ACE sessions
    "Paediatrics",       # Live ACE sessions
    "Obstets and Gynae", # Live ACE sessions
    "Immunology",        # Live ACE sessions
    
    # Your medical appointments
    "Abdominal ultrasound",
    "CASEY ED pocus",
    "CASEY (cardiac)",
    
    # Family commitments (you must attend/facilitate)
    "Willow Equine",
    "Willow and Sabrina dentist",
    "Neuropsychology feedback",
    "Petting zoo",
    "fasting bloods",
    "Bubble dentist",
    "Beanas birthday lunch",  # Nov 23 - you must attend
]

# Date ranges to completely block (e.g., holidays, closures)
NO_STUDY_DATE_RANGES = [
    (datetime(2026, 1, 2, tzinfo=TZ).date(), datetime(2026, 1, 11, tzinfo=TZ).date()),  # 10-day Holiday (ends midnight 12th)
]

# ============================================================================
# WEDNESDAY TEACHING SCHEDULE
# ============================================================================

WEDNESDAY_TEACHING_TIME = (time(10, 0), time(14, 0))  # 10:00-14:00 (4h)

WEDNESDAY_TEACHING_SCHEDULE = {
    # date: (topic, is_ent)
    datetime(2025, 11, 26, tzinfo=TZ).date(): ("ENT", True),
    datetime(2025, 12, 3, tzinfo=TZ).date(): ("Rheumatology/Dermatology", False),
    datetime(2025, 12, 10, tzinfo=TZ).date(): ("Renal", False),
    datetime(2026, 1, 21, tzinfo=TZ).date(): ("General Surgery", False),
}

# Prep requirement for Wednesday teaching
WEDNESDAY_PREP_HOURS = 5.0
WEDNESDAY_PREP_DAYS_BEFORE = 14

# ============================================================================
# LIVE ACE COURSE SESSIONS
# ============================================================================

ACE_LIVE_SESSIONS = {
    # date: (topic, start_time, end_time)
    datetime(2025, 11, 30, tzinfo=TZ).date(): ("Respiratory", time(20, 0), time(22, 0)),
    datetime(2025, 12, 4, tzinfo=TZ).date(): ("Cardiology", time(20, 0), time(22, 0)),
    datetime(2025, 12, 8, tzinfo=TZ).date(): ("First Nations Health", time(20, 0), time(22, 0)),
    datetime(2025, 12, 14, tzinfo=TZ).date(): ("Resuscitation and Shock", time(20, 0), time(22, 0)),
    datetime(2026, 1, 7, tzinfo=TZ).date(): ("Geriatrics", time(20, 0), time(22, 0)),
    datetime(2026, 1, 21, tzinfo=TZ).date(): ("Paediatrics", time(20, 0), time(22, 0)),
    datetime(2026, 1, 28, tzinfo=TZ).date(): ("Obstetrics and Gynaecology", time(20, 0), time(22, 0)),
    datetime(2026, 2, 2, tzinfo=TZ).date(): ("Immunology", time(20, 0), time(22, 0)),
}

# Prep requirement for live sessions
ACE_PREP_HOURS = 5.0
ACE_PREP_DAYS_BEFORE = 14

# ============================================================================
# PRE-STUDY & REVISION SCHEDULING
# ============================================================================

# Pre-study before first session for a topic
PRE_STUDY_HOURS_EXPERT = 6.0  # Expert-level topics (longer pre-study)
PRE_STUDY_HOURS_OTHER = 4.0   # Non-expert topics

# R1 revision spacing (spaced repetition)
R1_REVISION_HOURS = 2.0
R1_REVISION_EARLIEST_DAYS = 3
R1_REVISION_LATEST_DAYS = 10

# Multiple revision sessions per topic
REVISION_SESSIONS_PER_TOPIC = 2  # Minimum scheduled
# Additional revisions will be scheduled densely as exam approaches (28 days before exam)
REVISION_DENSITY_DAYS_BEFORE_EXAM = 28

# Exam condition sessions
# Evening before Wednesday teaching - complete questions under exam time pressure
EXAM_CONDITION_SESSION_HOURS = 4.0  # Complete exam-style questions in time pressure

# ============================================================================
# ACE VIDEO SCHEDULING
# ============================================================================

# Approximately 122 videos total in the ACE Written Exam course
TOTAL_ACE_VIDEOS = 122

# Videos per week - minimum to get through all videos in 6 months
# 122 videos / 26 weeks ≈ 4.7 videos/week minimum
VIDEOS_PER_WEEK_MIN = 4
VIDEO_DURATION_HOURS = 3.0  # Duration per video study session (3h minimum indivisible block)

# ============================================================================
# WEEKLY STUDY TARGETS
# ============================================================================

TARGET_WEEKLY_HOURS = 25.0  # Target 25 hours per ISO week

# ============================================================================
# PRIORITY ORDER (for scheduling decisions)
# ============================================================================

PRIORITY_PRE_STUDY = 0              # Highest priority
PRIORITY_LIVE_ACE_PREP = 1
PRIORITY_WEDNESDAY_PREP = 2
PRIORITY_EXAM_CONDITION = 1         # Same as prep (must be evening before)
PRIORITY_R1_REVISION = 3
PRIORITY_REVISION = 3               # New revision tasks
PRIORITY_PHASE_CONTENT = 4
PRIORITY_ACE_BLOCKS = 5
PRIORITY_ACE_VIDEO = 4              # Expert=4, High=5, etc.
PRIORITY_GENERIC_REVISION = 6

# ============================================================================
# CALENDAR INTEGRATION
# ============================================================================

# Primary calendar ID
PRIMARY_CALENDAR = "primary"

# Additional calendars to fetch
ADDITIONAL_CALENDARS = [
    "Amanda Farmer",  # Partner's calendar (email)
    "ammer-again@hotmail.com",  # Partner's calendar (email)
    # Add Casey Shifts calendar - user needs to provide this email/ID
]

# Partner calendar rules (for Amanda's events)
PARTNER_NAME = "Amanda Farmer"
PARTNER_EMAIL = "ammer-again@hotmail.com"

# All-day events: block 10:00-16:00 only (not full day)
PARTNER_ALLDAY_BLOCK_START = time(10, 0)
PARTNER_ALLDAY_BLOCK_END = time(16, 0)

# Events to ignore from partner calendar
PARTNER_IGNORE_KEYWORDS = ["waxing", "appointment"]

# Casey Shifts calendar
CASEY_SHIFTS_CALENDAR_EMAIL = "u0rkgsqrdqn0sh78q1f3s4fvt8@group.calendar.google.com"

# ============================================================================
# REASON CODES FOR DEBUG LOG
# ============================================================================

class ReasonCode:
    """Reason codes for study/no-study decisions"""
    HAS_STUDY = "HAS_STUDY"
    NO_STUDY_RULE = "NO_STUDY_RULE"
    FULL_RECOVERY_NIGHT = "FULL_RECOVERY_NIGHT"
    FULLY_BUSY = "FULLY_BUSY"
    WEEKLY_CAP = "WEEKLY_CAP"
    ALG_CHOICE = "ALG_CHOICE"

# ============================================================================
# REVISION SESSIONS
# ============================================================================

# Revision sessions are scheduled to review topics (not to replace existing study)
ENABLE_REVISION_SESSIONS = True
REVISION_DAYS_AFTER_STUDY = (3, 10)  # Schedule revisions 3-10 days after studying a topic

# ============================================================================
# GOOGLE CALENDAR SETTINGS
# ============================================================================

CALENDAR_IDS = {
    'primary': 'primary',  # Your calendar
    'partner': PARTNER_EMAIL,
}

# ============================================================================
# OUTPUT SETTINGS
# ============================================================================

OUTPUT_FOLDER = 'output'
DATETIME_FORMAT = '%d/%m/%y'  # dd/mm/yy format (per user preference)
TIME_FORMAT = '%H:%M'         # 24-hour format

# CSV column names
CSV_COLUMNS_TIMETABLE = [
    'Subject', 'Start Date', 'Start Time', 'End Date', 'End Time',
    'All Day Event', 'Description'
]

CSV_COLUMNS_DEBUG = [
    'Date', 'HasStudy', 'ReasonCode', 'ReasonText', 'WeekHoursAfterScheduling',
    'NumStudyEvents', 'IsFullRecoveryNight', 'IsPartialRecoveryDay',
    'IsNightStartDay', 'IsFixedNoStudyDate', 'IsMelbourneNoStudy', 'BusyDetail'
]

CSV_COLUMNS_WEEKLY = [
    'ISOYear', 'ISOWeek', 'TotalStudyHours'
]

