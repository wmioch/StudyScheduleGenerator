from datetime import date
from availability import build_availability_map, classify_days
from calendar_integration import fetch_all_events
from config import is_night_shift

start = date(2025, 11, 25)
end = date(2025, 11, 30)

events = fetch_all_events(start, end, use_google=True)
availability = build_availability_map(start, end, events)

nov29 = date(2025, 11, 29)

print("Nov 29 (Saturday):")
if nov29 in availability:
    print(f"  is_post_night: {availability[nov29].is_post_night}")
    print(f"  is_night_start: {availability[nov29].is_night_start}")
    print(f"  Free windows: {availability[nov29].free_windows}")
    print(f"  Events:")
    for event in availability[nov29].events:
        print(f"    - {event.start} to {event.end}: {event.title}")
        result = is_night_shift(event.title, event.start, event.end)
        print(f"      is_night_shift: {result}")


