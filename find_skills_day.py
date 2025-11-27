#!/usr/bin/env python
"""Find the Skills day event"""

import calendar_integration
from datetime import date

# Fetch all events
events = calendar_integration.fetch_all_events(
    date(2025, 11, 18), 
    date(2026, 2, 7),
    use_google=True,
    deputy_ics_path='deputy.ics'
)

print(f"\nTotal events fetched: {len(events)}\n")

# Search for "Skills day"
skills_day_events = [e for e in events if 'skills' in e.title.lower()]

if skills_day_events:
    print(f"Found {len(skills_day_events)} event(s) with 'Skills' in the title:")
    for event in skills_day_events:
        print(f"  {event.start} - {event.end}: {event.title}")
else:
    print("No events with 'Skills' found in the title")

# Search for Nov 19 events
print("\nAll events on Nov 19:")
nov_19_events = [e for e in events if e.start.date() == date(2025, 11, 19)]
for event in nov_19_events:
    print(f"  {event.start.time()} - {event.end.time()}: {event.title}")


