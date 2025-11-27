"""
Google Calendar creator and event insertion module.

Automatically creates a new study schedule calendar and populates it with study events.
"""

import os
from datetime import datetime, date, time
from typing import Dict, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import pytz

import config
from availability import DayAvailability


class GoogleCalendarCreator:
    """Create and manage Google Calendar for study schedule"""
    
    SCOPES = [
        'https://www.googleapis.com/auth/calendar',  # Full calendar access
        'https://www.googleapis.com/auth/calendar.events'
    ]
    CREDENTIALS_FILE = 'credentials.json'
    TOKEN_FILE = 'token.json'
    
    def __init__(self):
        self.service = None
        self.tz_obj = pytz.timezone('Australia/Melbourne')
    
    def authenticate(self) -> bool:
        """
        Authenticate with Google Calendar API (write access).
        
        Returns True if successful, False otherwise.
        """
        creds = None
        
        # Load existing token
        if os.path.exists(self.TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(self.TOKEN_FILE, self.SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.CREDENTIALS_FILE):
                    print(f"ERROR: {self.CREDENTIALS_FILE} not found")
                    print("Run 'python setup_google_api.py' to set up authentication")
                    return False
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.CREDENTIALS_FILE, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('calendar', 'v3', credentials=creds)
        return True
    
    def create_calendar(self, calendar_name: str = "ACEM Study Schedule") -> Optional[str]:
        """
        Create a new Google Calendar for the study schedule.
        
        Args:
            calendar_name: Name for the new calendar
        
        Returns:
            Calendar ID if successful, None otherwise
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        try:
            calendar_body = {
                'summary': calendar_name,
                'description': 'Auto-generated study schedule for ACEM Fellowship exam preparation',
                'timeZone': 'Australia/Melbourne',
            }
            
            created_calendar = self.service.calendars().insert(body=calendar_body).execute()
            calendar_id = created_calendar['id']
            
            print(f"[OK] Created calendar: {calendar_name}")
            print(f"  Calendar ID: {calendar_id}")
            
            return calendar_id
        
        except Exception as e:
            print(f"ERROR: Failed to create calendar: {e}")
            return None
    
    def find_calendar(self, calendar_name: str) -> Optional[str]:
        """
        Find an existing calendar by name.
        
        Args:
            calendar_name: Name of the calendar to find
        
        Returns:
            Calendar ID if found, None otherwise
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        try:
            result = self.service.calendarList().list().execute()
            calendars = result.get('items', [])
            
            for calendar in calendars:
                if calendar['summary'] == calendar_name:
                    return calendar['id']
            
            return None
        
        except Exception as e:
            print(f"ERROR: Failed to search for calendar: {e}")
            return None
    
    def insert_event(self, calendar_id: str, event_data: Dict) -> Optional[str]:
        """
        Insert a single event into the calendar.
        
        Args:
            calendar_id: Target calendar ID
            event_data: Event dictionary with keys: title, start, end, description
        
        Returns:
            Event ID if successful, None otherwise
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        try:
            event = {
                'summary': event_data['title'],
                'description': event_data.get('description', ''),
                'start': {
                    'dateTime': event_data['start'].isoformat(),
                    'timeZone': 'Australia/Melbourne',
                },
                'end': {
                    'dateTime': event_data['end'].isoformat(),
                    'timeZone': 'Australia/Melbourne',
                },
            }
            
            created_event = self.service.events().insert(
                calendarId=calendar_id,
                body=event
            ).execute()
            
            return created_event['id']
        
        except Exception as e:
            print(f"ERROR: Failed to insert event: {e}")
            return None
    
    def clear_calendar(self, calendar_id: str, verbose: bool = True) -> bool:
        """
        Delete all events from a calendar.
        
        Args:
            calendar_id: Target calendar ID
            verbose: Whether to print progress
        
        Returns:
            True if successful, False otherwise
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        try:
            if verbose:
                print(f"Clearing all events from calendar...")
            
            # Get all events with pagination support
            all_events = []
            page_token = None
            
            while True:
                result = self.service.events().list(
                    calendarId=calendar_id,
                    pageToken=page_token,
                    maxResults=100
                ).execute()
                
                all_events.extend(result.get('items', []))
                page_token = result.get('nextPageToken')
                
                if not page_token:
                    break
            
            deleted_count = 0
            
            for event in all_events:
                try:
                    self.service.events().delete(
                        calendarId=calendar_id,
                        eventId=event['id']
                    ).execute()
                    deleted_count += 1
                    if verbose and deleted_count % 10 == 0:
                        print(f"  - Deleted {deleted_count} events...")
                except Exception as e:
                    if verbose:
                        print(f"  WARNING: Failed to delete event {event['id']}: {e}")
            
            if verbose:
                print(f"[OK] Deleted {deleted_count} events")
            
            return True
        
        except Exception as e:
            print(f"ERROR: Failed to clear calendar: {e}")
            return False
    
    def populate_calendar(self, calendar_id: str, 
                         availability: Dict[date, DayAvailability],
                         verbose: bool = True) -> int:
        """
        Populate a calendar with all study events from availability map.
        
        Args:
            calendar_id: Target calendar ID
            availability: Dictionary mapping dates to DayAvailability objects
            verbose: Whether to print progress
        
        Returns:
            Number of events successfully inserted
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        event_count = 0
        error_count = 0
        
        if verbose:
            print(f"\nPopulating calendar with study events...")
        
        for current_date in sorted(availability.keys()):
            day_avail = availability[current_date]
            
            for event in day_avail.study_events:
                try:
                    start_time = event['start_time']
                    end_time = event['end_time']
                    title = event['title']
                    hours = event.get('hours', 0)
                    
                    # Create timezone-aware datetimes
                    start_dt = self.tz_obj.localize(
                        datetime.combine(current_date, start_time)
                    )
                    end_dt = self.tz_obj.localize(
                        datetime.combine(current_date, end_time)
                    )
                    
                    # Build description
                    description = f"Duration: {hours:.1f}h"
                    
                    # Add topic-specific guidance
                    title_lower = title.lower()
                    if 'prep' in title_lower:
                        description += "\n\nPrepare for upcoming session: review key concepts and create study notes."
                    elif 'revision' in title_lower:
                        description += "\n\nRevise previously covered material: test yourself and reinforce weak areas."
                    elif 'problem' in title_lower:
                        description += "\n\nWork through practice problems: focus on application and clinical reasoning."
                    elif 'mock' in title_lower:
                        description += "\n\nComplete a full mock exam: simulate exam conditions and timing."
                    elif 'focused' in title_lower:
                        description += "\n\nFocused deep-dive study: master key difficult topics."
                    else:
                        description += "\n\nStudy session: review content and complete practice questions."
                    
                    event_data = {
                        'title': title,
                        'start': start_dt,
                        'end': end_dt,
                        'description': description,
                    }
                    
                    event_id = self.insert_event(calendar_id, event_data)
                    
                    if event_id:
                        event_count += 1
                        if verbose and event_count % 10 == 0:
                            print(f"  - Inserted {event_count} events...")
                    else:
                        error_count += 1
                
                except Exception as e:
                    if verbose:
                        print(f"  WARNING: Failed to insert event '{title}': {e}")
                    error_count += 1
        
        if verbose:
            print(f"\n[OK] Successfully inserted {event_count} events")
            if error_count > 0:
                print(f"  ({error_count} events failed)")
        
        return event_count


def create_and_populate_calendar(availability: Dict[date, DayAvailability],
                                 calendar_name: str = "ACEM Study Schedule",
                                 reuse_existing: bool = True,
                                 clear_existing: bool = False) -> Optional[str]:
    """
    Create a new Google Calendar and populate it with study events.
    
    Args:
        availability: Dictionary mapping dates to DayAvailability objects
        calendar_name: Name for the calendar
        reuse_existing: If True, reuse existing calendar with same name; if False, always create new
        clear_existing: If True, delete all events from calendar before populating (only when reusing)
    
    Returns:
        Calendar ID if successful, None otherwise
    """
    creator = GoogleCalendarCreator()
    
    # Authenticate
    print("Authenticating with Google Calendar...")
    if not creator.authenticate():
        return None
    
    # Check for existing calendar
    if reuse_existing:
        print(f"Checking for existing calendar: {calendar_name}...")
        existing_id = creator.find_calendar(calendar_name)
        if existing_id:
            print(f"[OK] Found existing calendar")
            calendar_id = existing_id
            
            # Clear if requested
            if clear_existing:
                print()
                if not creator.clear_calendar(calendar_id, verbose=True):
                    print("WARNING: Failed to clear calendar, proceeding anyway...")
                print()
        else:
            print(f"Creating new calendar: {calendar_name}...")
            calendar_id = creator.create_calendar(calendar_name)
    else:
        print(f"Creating new calendar: {calendar_name}...")
        calendar_id = creator.create_calendar(calendar_name)
    
    if not calendar_id:
        return None
    
    # Populate the calendar
    event_count = creator.populate_calendar(calendar_id, availability, verbose=True)
    
    if event_count > 0:
        print(f"\n[OK] Calendar ready! Open your Google Calendar to view the schedule.")
        return calendar_id
    else:
        print(f"\nERROR: No events were added to the calendar.")
        return None

