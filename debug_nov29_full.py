from datetime import date
from availability import build_availability_map, classify_days
from calendar_integration import fetch_all_events
from config import is_night_shift

start = date(2025, 11, 25)
end = date(2025, 11, 30)

events = fetch_all_events(start, end, use_google=True)

# Check classification
availability = classify_days(start, end, events)

nov28 = date(2025, 11, 28)
nov29 = date(2025, 11, 29)

print("Nov 28 (Friday):")
if nov28 in availability:
    print(f"  is_post_night: {availability[nov28].is_post_night}")
    print(f"  is_night_start: {availability[nov28].is_night_start}")
    print(f"  Events on Nov 28:")
    for event in availability[nov28].events:
        print(f"    - {event.start} to {event.end}: {event.title}")
        is_ns = is_night_shift(event.title, event.start, event.end)
        print(f"      is_night_shift: {is_ns}")

print("\nNov 29 (Saturday):")
if nov29 in availability:
    print(f"  is_post_night: {availability[nov29].is_post_night}")
    print(f"  is_night_start: {availability[nov29].is_night_start}")
    print(f"  Events on Nov 29:")
    for event in availability[nov29].events:
        print(f"    - {event.start} to {event.end}: {event.title}")
        is_ns = is_night_shift(event.title, event.start, event.end)
        print(f"      is_night_shift: {is_ns}")


