#!/usr/bin/env python
import calendar_integration
from datetime import date
from collections import defaultdict

# Load events
events = calendar_integration.fetch_all_events(
    date(2025, 11, 18), 
    date(2026, 2, 7),
    use_google=True,
    deputy_ics_path='deputy.ics'
)

# Organize by calendar source
by_source = defaultdict(list)
for event in events:
    by_source[event.source].append(event)

# Sort within each source
for source in by_source:
    by_source[source].sort(key=lambda e: e.start)

# Display all events
for source in sorted(by_source.keys()):
    print(f"\n{'='*90}")
    print(f"{source.upper()} CALENDAR - {len(by_source[source])} events")
    print('='*90)
    for i, event in enumerate(by_source[source], 1):
        start_date = event.start.strftime('%Y-%m-%d %H:%M')
        end_time = event.end.strftime('%H:%M') if event.start.date() == event.end.date() else event.end.strftime('%Y-%m-%d %H:%M')
        print(f"\n[{i}] {start_date} - {end_time}")
        print(f"    Title: {event.title}")
        if event.description:
            desc = event.description[:100].replace('\n', ' ')
            print(f"    Description: {desc}")


