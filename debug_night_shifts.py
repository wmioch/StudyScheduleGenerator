from datetime import date
from availability import build_availability_map, classify_days
from calendar_integration import fetch_all_events
from config import is_night_shift

start = date(2025, 11, 18)
end = date(2025, 11, 30)

events = fetch_all_events(start, end, use_google=True)
availability = classify_days(start, end, events)

# Find all nights and their following post-night days
for d in sorted(availability.keys()):
    if availability[d].is_night_start:
        print(f"{d} - NIGHT_START")
        for event in availability[d].events:
            print(f"  - {event.start.time()} to {event.end.time()}: {event.title} (is_night_shift={is_night_shift(event.title, event.start, event.end)})")
    
    if availability[d].is_post_night:
        print(f"{d} - POST_NIGHT (day after night shift)")


