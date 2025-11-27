"""
Availability and window calculation logic.

Determines which hours are available for study each day based on shifts,
fatigue rules, family commitments, and other constraints.
"""

from datetime import datetime, time, timedelta
from typing import List, Tuple, Set
import pytz

import config
from calendar_integration import CalendarEvent


class DayAvailability:
    """Track availability for a single day"""
    
    def __init__(self, date):
        self.date = date
        
        # Flags
        self.is_night_start = False
        self.is_post_night = False
        self.is_post_pm = False
        self.is_fixed_no_study = False
        self.is_melbourne_no_study = False
        
        # Data
        self.events: List[CalendarEvent] = []
        self.busy_intervals: List[Tuple[time, time]] = []  # Times blocked by events
        self.candidate_windows: List[Tuple[time, time]] = []
        self.free_windows: List[Tuple[time, time]] = []
        self.study_events: List = []  # Events scheduled on this day
        
    def __repr__(self):
        return f"DayAvailability({self.date}, windows={len(self.free_windows)})"


def classify_days(start_date, end_date, 
                 events: List[CalendarEvent]) -> dict:
    """
    Classify each day in the date range.
    
    Returns:
        Dictionary mapping date -> DayAvailability
    """
    tz_obj = pytz.timezone('Australia/Melbourne')
    
    # Initialize all days
    current = start_date
    availability = {}
    
    while current <= end_date:
        day_avail = DayAvailability(current)
        availability[current] = day_avail
        current += timedelta(days=1)
    
    # Mark fixed no-study dates
    for no_study_date in config.FIXED_NO_STUDY_DATES:
        if no_study_date in availability:
            availability[no_study_date].is_fixed_no_study = True
    
    # Mark date ranges as fixed no-study
    for start_date_range, end_date_range in config.NO_STUDY_DATE_RANGES:
        current = start_date_range
        while current <= end_date_range:
            if current in availability:
                availability[current].is_fixed_no_study = True
            current += timedelta(days=1)
    
    # Classify shifts and apply fatigue rules
    night_shifts = []
    pm_shifts = []
    
    for event in events:
        event_date = event.start.date()
        
        # Only process events in our range
        if not (start_date <= event_date <= end_date):
            continue
        
        if event_date in availability:
            availability[event_date].events.append(event)
            
            # Detect shift type
            is_night = config.is_night_shift(event.title, event.start, event.end)
            is_pm = config.is_pm_shift(event.title, event.start, event.end)
            
            if is_night:
                night_shifts.append((event_date, event))
                availability[event_date].is_night_start = True
            elif is_pm:
                pm_shifts.append((event_date, event))
    
    # Apply recovery rules for night shifts
    for night_date, event in night_shifts:
        if night_date in availability:
            # Block evening study on night-start day
            pass  # Will be handled in window calculation
        
        # Mark next day as post-night recovery
        next_day = night_date + timedelta(days=1)
        if next_day in availability:
            availability[next_day].is_post_night = True
    
    # Mark days after PM shifts
    for pm_date, event in pm_shifts:
        next_day = pm_date + timedelta(days=1)
        if next_day in availability:
            availability[next_day].is_post_pm = True
    
    return availability


def calculate_busy_intervals(day_avail: DayAvailability, 
                            all_days: dict,
                            all_events: List[CalendarEvent]) -> List[Tuple[time, time]]:
    """
    Calculate busy time intervals for a day from calendar events.
    
    Respects NO_STUDY_EVENT_KEYWORDS config to block events that require no study.
    
    Returns:
        List of (start_time, end_time) tuples in time format
    """
    tz_obj = pytz.timezone('Australia/Melbourne')
    busy = []
    
    # Filter events for this day
    day_start = datetime.combine(day_avail.date, time(0, 0))
    day_end = datetime.combine(day_avail.date, time(23, 59, 59))
    day_start = tz_obj.localize(day_start)
    day_end = tz_obj.localize(day_end)
    
    for event in day_avail.events:
        # Skip exercise events for now
        if "exercise" in event.title.lower():
            continue
        
        # Check if this event should block study
        # Only include events matching NO_STUDY_EVENT_KEYWORDS
        should_block = any(keyword.lower() in event.title.lower() 
                          for keyword in config.NO_STUDY_EVENT_KEYWORDS)
        
        if not should_block:
            continue
        
        # Get event times within the day
        event_start_time = event.start.time() if event.start.date() == day_avail.date else time(0, 0)
        event_end_time = event.end.time() if event.end.date() == day_avail.date else time(23, 59)
        
        # Skip buffers for all-day events - they don't need travel time
        is_all_day = event.start.time() == time(0, 0) and event.end.time() == time(0, 0)
        
        # Add event time (but only actual time for all-day events, not 00:00-23:59)
        if is_all_day:
            # For all-day events, block the entire day but don't add buffers
            busy.append((time(0, 0), time(23, 59)))
        else:
            # For regular events, add the event time
            busy.append((event_start_time, event_end_time))
            
            # Check if this needs travel buffers
            is_shift = any(keyword.lower() in event.title.lower() 
                          for keyword in config.SHIFT_KEYWORDS)
            is_simulation = config.is_simulation_appointment(event.title, event.start, event.end)
            
            if is_shift or is_simulation:
                # Add pre-buffer (travel time to work/appointment)
                buffer_minutes = config.SIMULATION_BUFFER_MINUTES if is_simulation else config.PRE_SHIFT_BUFFER_MINUTES
                if event_start_time > time(0, 0):
                    pre_start = _subtract_minutes(event_start_time, buffer_minutes)
                    if pre_start >= time(0, 0):
                        busy.append((pre_start, event_start_time))
                
                # Add post-buffer (travel time from work/appointment)
                buffer_minutes = config.SIMULATION_BUFFER_MINUTES if is_simulation else config.POST_SHIFT_BUFFER_MINUTES
                if event_end_time < time(23, 59):
                    post_end = _add_minutes(event_end_time, buffer_minutes)
                    if post_end <= time(23, 59):
                        busy.append((event_end_time, post_end))
    
    # Add Wednesday teaching block
    if day_avail.date in config.WEDNESDAY_TEACHING_SCHEDULE:
        wed_start, wed_end = config.WEDNESDAY_TEACHING_TIME
        busy.append((wed_start, wed_end))
    
    # Add ACE live session blocks
    if day_avail.date in config.ACE_LIVE_SESSIONS:
        _, session_start, session_end = config.ACE_LIVE_SESSIONS[day_avail.date]
        busy.append((session_start, session_end))
    
    # Merge overlapping intervals
    busy = _merge_intervals(busy)
    
    return busy


def calculate_candidate_windows(day_avail: DayAvailability) -> List[Tuple[time, time]]:
    """
    Calculate candidate study windows based on day classification.
    
    Returns:
        List of (start_time, end_time) tuples
    """
    # Full recovery day - no windows
    if day_avail.is_post_night:
        return []
    
    # Fixed no-study day - no windows
    if day_avail.is_fixed_no_study or day_avail.is_melbourne_no_study:
        return []
    
    # Start with baseline windows
    windows = list(config.BASELINE_STUDY_WINDOWS)
    
    # Night-start day: Allow DAYTIME only (block evening study)
    if day_avail.is_night_start:
        # Keep daytime window but remove evening
        windows = [(time(9, 0), time(16, 0))]
        return windows
    
    # Post-PM day: restrict to fallback windows only
    if day_avail.is_post_pm:
        windows = list(config.FALLBACK_STUDY_WINDOWS)
    
    return windows


def calculate_free_windows(day_avail: DayAvailability, 
                          busy_intervals: List[Tuple[time, time]]) -> List[Tuple[time, time]]:
    """
    Calculate free study windows by subtracting busy intervals from candidate windows.
    
    Returns:
        List of (start_time, end_time) tuples representing available study time
    """
    candidate = calculate_candidate_windows(day_avail)
    
    if not candidate:
        return []
    
    # Subtract busy intervals from candidates
    free = []
    
    for cand_start, cand_end in candidate:
        # Find overlapping busy intervals
        overlaps = []
        for busy_start, busy_end in busy_intervals:
            # Check if busy interval overlaps with candidate window
            if busy_start < cand_end and busy_end > cand_start:
                overlap_start = max(busy_start, cand_start)
                overlap_end = min(busy_end, cand_end)
                overlaps.append((overlap_start, overlap_end))
        
        if not overlaps:
            # No overlaps - entire window is free
            free.append((cand_start, cand_end))
        else:
            # Split window by overlaps
            overlaps = _merge_intervals(overlaps)
            
            current = cand_start
            for busy_start, busy_end in overlaps:
                if current < busy_start:
                    free.append((current, busy_start))
                current = busy_end
            
            if current < cand_end:
                free.append((current, cand_end))
    
    return free


def calculate_window_duration(start_time: time, end_time: time) -> float:
    """
    Calculate duration of a time window in hours.
    
    Lunch breaks are NOT automatically subtracted - you'll work them into your study time naturally.
    """
    # Convert to minutes then to hours
    start_minutes = start_time.hour * 60 + start_time.minute
    end_minutes = end_time.hour * 60 + end_time.minute
    
    duration_minutes = end_minutes - start_minutes
    
    return duration_minutes / 60.0


# Helper functions

def _add_minutes(t: time, minutes: int) -> time:
    """Add minutes to a time object"""
    total_minutes = t.hour * 60 + t.minute + minutes
    total_minutes = min(total_minutes, 24 * 60 - 1)  # Cap at 23:59
    return time(total_minutes // 60, total_minutes % 60)


def _subtract_minutes(t: time, minutes: int) -> time:
    """Subtract minutes from a time object"""
    total_minutes = t.hour * 60 + t.minute - minutes
    total_minutes = max(total_minutes, 0)  # Floor at 00:00
    return time(total_minutes // 60, total_minutes % 60)


def _merge_intervals(intervals: List[Tuple]) -> List[Tuple]:
    """Merge overlapping time intervals"""
    if not intervals:
        return []
    
    # Sort by start time
    sorted_intervals = sorted(intervals)
    merged = [sorted_intervals[0]]
    
    for start, end in sorted_intervals[1:]:
        last_start, last_end = merged[-1]
        
        if start <= last_end:
            # Overlapping - merge
            merged[-1] = (last_start, max(last_end, end))
        else:
            # Non-overlapping - add new interval
            merged.append((start, end))
    
    return merged


def build_availability_map(start_date, end_date, 
                          events: List[CalendarEvent]) -> dict:
    """
    Build complete availability map for all days.
    
    Returns:
        Dictionary mapping date -> DayAvailability with all calculations done
    """
    print("Building availability map...")
    
    # Classify days
    availability = classify_days(start_date, end_date, events)
    
    # Calculate busy intervals and free windows for each day
    for date in sorted(availability.keys()):
        day = availability[date]
        
        # Calculate busy intervals
        day.busy_intervals = calculate_busy_intervals(day, availability, events)
        
        # Calculate free windows
        day.free_windows = calculate_free_windows(day, day.busy_intervals)
    
    return availability


def get_busy_detail_string(day: DayAvailability) -> str:
    """
    Create human-readable busy detail for debug output.
    
    Example: "08:00-17:30 [Shift]: Casey AM MIC | 10:00-14:00 [WedTeaching]: Renal"
    """
    if not day.events and not day.busy_intervals:
        return "No events scheduled"
    
    details = []
    
    # Add events
    for event in day.events:
        source_label = 'GoogleCalendar' if event.source == 'google' else 'Deputy'
        details.append(f"{event.start.time()}-{event.end.time()} [{source_label}]: {event.title}")
    
    # Add other busy blocks
    if day.date in config.WEDNESDAY_TEACHING_SCHEDULE:
        topic, _ = config.WEDNESDAY_TEACHING_SCHEDULE[day.date]
        start, end = config.WEDNESDAY_TEACHING_TIME
        details.append(f"{start}-{end} [WedTeaching]: {topic}")
    
    if day.date in config.ACE_LIVE_SESSIONS:
        topic, start, end = config.ACE_LIVE_SESSIONS[day.date]
        details.append(f"{start}-{end} [ACELive]: {topic}")
    
    return " | ".join(details) if details else "None"

