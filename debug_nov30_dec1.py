from datetime import date
from availability import build_availability_map, classify_days
from calendar_integration import fetch_all_events
from config import is_pm_shift, is_night_shift

start = date(2025, 11, 28)
end = date(2025, 12, 2)

events = fetch_all_events(start, end, use_google=True)

# Check classification
availability = classify_days(start, end, events)

nov30 = date(2025, 11, 30)
dec1 = date(2025, 12, 1)

print("Nov 30 (Sunday):")
if nov30 in availability:
    day = availability[nov30]
    print(f"  is_post_pm: {day.is_post_pm}")
    print(f"  is_night_start: {day.is_night_start}")
    print(f"  Events:")
    for event in day.events:
        print(f"    - {event.start} to {event.end}: {event.title}")
        is_pm = is_pm_shift(event.title, event.start, event.end)
        is_ns = is_night_shift(event.title, event.start, event.end)
        print(f"      is_pm_shift: {is_pm}, is_night_shift: {is_ns}")

print("\nDec 1 (Monday):")
if dec1 in availability:
    day = availability[dec1]
    print(f"  is_post_pm: {day.is_post_pm}")
    print(f"  is_night_start: {day.is_night_start}")
    print(f"  Events:")
    for event in day.events:
        print(f"    - {event.start} to {event.end}: {event.title}")


