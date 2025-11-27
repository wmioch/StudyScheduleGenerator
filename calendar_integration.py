"""
Calendar integration for fetching events from Google Calendar and Deputy roster.

Combines multiple calendar sources into a unified event list with normalized times.
"""

import os
from datetime import datetime, timezone as tz
from typing import List, Dict, Tuple, Optional
from pathlib import Path
import json

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import icalendar
from dateutil import parser as date_parser
import pytz

import config


class CalendarEvent:
    """Normalized calendar event"""
    
    def __init__(self, title: str, start: datetime, end: datetime, 
                 source: str, description: str = ""):
        self.title = title
        self.start = start  # Should be timezone-aware
        self.end = end      # Should be timezone-aware
        self.source = source  # 'google' or 'deputy'
        self.description = description
    
    def __repr__(self):
        return f"Event({self.title}, {self.start} - {self.end}, {self.source})"
    
    def __lt__(self, other):
        """For sorting by start time"""
        return self.start < other.start


class GoogleCalendarFetcher:
    """Fetch events from Google Calendar API"""
    
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    CREDENTIALS_FILE = 'credentials.json'
    TOKEN_FILE = 'token.json'
    
    def __init__(self):
        self.service = None
    
    def authenticate(self) -> bool:
        """
        Authenticate with Google Calendar API.
        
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
    
    def fetch_events(self, calendar_id: str, start_date: datetime, 
                    end_date: datetime) -> List[CalendarEvent]:
        """
        Fetch events from a specific calendar.
        
        Args:
            calendar_id: Google Calendar ID (or 'primary')
            start_date: Start of date range
            end_date: End of date range
        
        Returns:
            List of CalendarEvent objects
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")
        
        # Convert dates to RFC3339 format with timezone
        tz_obj = pytz.timezone('Australia/Melbourne')
        start = datetime.combine(start_date, datetime.min.time())
        end = datetime.combine(end_date, datetime.max.time())
        start = tz_obj.localize(start)
        end = tz_obj.localize(end)
        
        events = []
        page_token = None
        
        try:
            page_num = 1
            while True:
                result = self.service.events().list(
                    calendarId=calendar_id,
                    timeMin=start.isoformat(),
                    timeMax=end.isoformat(),
                    pageToken=page_token,
                    singleEvents=True,
                    orderBy='startTime',
                    maxResults=250  # Fetch up to 250 per page to minimize API calls
                ).execute()
                
                items = result.get('items', [])
                for item in items:
                    event = self._parse_google_event(item)
                    if event:
                        events.append(event)
                
                # Check if there are more pages
                page_token = result.get('nextPageToken')
                if page_token:
                    page_num += 1
                    # Silently fetch next page if pagination exists
                    continue
                else:
                    break
        
        except Exception as e:
            print(f"Error fetching from Google Calendar ({calendar_id}): {e}")
            return []
        
        return events
    
    @staticmethod
    def _parse_google_event(item: Dict) -> Optional[CalendarEvent]:
        """Parse a Google Calendar event into CalendarEvent"""
        try:
            title = item.get('summary', 'Untitled')
            description = item.get('description', '')
            
            # Parse start/end times
            start_data = item.get('start', {})
            end_data = item.get('end', {})
            
            # Handle all-day events
            if 'dateTime' in start_data:
                start = date_parser.isoparse(start_data['dateTime'])
            elif 'date' in start_data:
                # All-day event - convert to datetime
                date_obj = datetime.strptime(start_data['date'], '%Y-%m-%d')
                tz_obj = pytz.timezone('Australia/Melbourne')
                start = tz_obj.localize(datetime.combine(date_obj.date(), 
                                                         datetime.min.time()))
            else:
                return None
            
            if 'dateTime' in end_data:
                end = date_parser.isoparse(end_data['dateTime'])
            elif 'date' in end_data:
                date_obj = datetime.strptime(end_data['date'], '%Y-%m-%d')
                tz_obj = pytz.timezone('Australia/Melbourne')
                end = tz_obj.localize(datetime.combine(date_obj.date(), 
                                                       datetime.min.time()))
            else:
                return None
            
            # Ensure timezone awareness
            if start.tzinfo is None:
                tz_obj = pytz.timezone('Australia/Melbourne')
                start = tz_obj.localize(start)
            if end.tzinfo is None:
                tz_obj = pytz.timezone('Australia/Melbourne')
                end = tz_obj.localize(end)
            
            return CalendarEvent(title, start, end, 'google', description)
        
        except Exception as e:
            print(f"Error parsing Google event: {e}")
            return None


class DeputyRosterParser:
    """Parse Deputy roster from .ics file"""
    
    @staticmethod
    def parse_file(filepath: str) -> List[CalendarEvent]:
        """
        Parse Deputy roster .ics file.
        
        Args:
            filepath: Path to .ics file
        
        Returns:
            List of CalendarEvent objects
        """
        events = []
        
        try:
            with open(filepath, 'rb') as f:
                cal = icalendar.Calendar.from_ical(f.read())
            
            for component in cal.walk():
                if component.name != "VEVENT":
                    continue
                
                event = DeputyRosterParser._parse_ics_event(component)
                if event:
                    events.append(event)
        
        except Exception as e:
            print(f"Error parsing Deputy roster: {e}")
            return []
        
        return events
    
    @staticmethod
    def _parse_ics_event(component) -> Optional[CalendarEvent]:
        """Parse an iCalendar VEVENT"""
        try:
            title = str(component.get('summary', 'Untitled'))
            description = str(component.get('description', ''))
            
            dtstart = component.get('dtstart')
            dtend = component.get('dtend')
            
            if not dtstart or not dtend:
                return None
            
            # Extract datetime
            start = dtstart.dt
            end = dtend.dt
            
            # Ensure datetime objects (not just date)
            if isinstance(start, type(start)) and not hasattr(start, 'time'):
                # It's just a date, convert to datetime
                tz_obj = pytz.timezone('Australia/Melbourne')
                start = tz_obj.localize(datetime.combine(start, datetime.min.time()))
            
            if isinstance(end, type(end)) and not hasattr(end, 'time'):
                tz_obj = pytz.timezone('Australia/Melbourne')
                end = tz_obj.localize(datetime.combine(end, datetime.min.time()))
            
            # Ensure timezone awareness
            tz_obj = pytz.timezone('Australia/Melbourne')
            if start.tzinfo is None:
                start = tz_obj.localize(start)
            if end.tzinfo is None:
                end = tz_obj.localize(end)
            
            return CalendarEvent(title, start, end, 'deputy', description)
        
        except Exception as e:
            print(f"Error parsing ICS event: {e}")
            return None


def fetch_all_events(start_date, end_date, 
                     use_google: bool = True,
                     deputy_ics_path: str = 'deputy.ics') -> List[CalendarEvent]:
    """
    Fetch events from all sources (Google Calendar and Deputy).
    
    Args:
        start_date: Start date
        end_date: End date
        use_google: Whether to fetch from Google Calendar
        deputy_ics_path: Path to Deputy .ics file
    
    Returns:
        Combined sorted list of CalendarEvent objects
    """
    all_events = []
    
    # Fetch from Google Calendar
    if use_google:
        print("Fetching from Google Calendar...")
        fetcher = GoogleCalendarFetcher()
        if fetcher.authenticate():
            # Primary calendar
            print("  - Fetching primary calendar...")
            events = fetcher.fetch_events('primary', start_date, end_date)
            all_events.extend(events)
            print(f"    Found {len(events)} events")
            
            # Partner calendar
            print(f"  - Fetching {config.PARTNER_NAME} calendar...")
            events = fetcher.fetch_events(config.PARTNER_EMAIL, start_date, end_date)
            all_events.extend(events)
            print(f"    Found {len(events)} events")
            
            # Casey Shifts calendar (if configured)
            if hasattr(config, 'CASEY_SHIFTS_CALENDAR_EMAIL') and config.CASEY_SHIFTS_CALENDAR_EMAIL:
                print(f"  - Fetching Casey Shifts calendar...")
                events = fetcher.fetch_events(config.CASEY_SHIFTS_CALENDAR_EMAIL, start_date, end_date)
                all_events.extend(events)
                print(f"    Found {len(events)} events")
        else:
            print("  WARNING: Could not authenticate with Google Calendar")
    
    # Fetch from Deputy roster
    if os.path.exists(deputy_ics_path):
        print(f"Fetching from Deputy roster ({deputy_ics_path})...")
        events = DeputyRosterParser.parse_file(deputy_ics_path)
        all_events.extend(events)
        print(f"  Found {len(events)} shifts")
    else:
        print(f"WARNING: Deputy roster file not found: {deputy_ics_path}")
    
    # Sort by start time
    all_events.sort()
    
    print(f"\nTotal events loaded: {len(all_events)}")
    return all_events

