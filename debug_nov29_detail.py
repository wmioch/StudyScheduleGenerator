from datetime import date
from availability import build_availability_map
from calendar_integration import fetch_all_events

start = date(2025, 11, 28)
end = date(2025, 11, 30)

events = fetch_all_events(start, end, use_google=True)
availability = build_availability_map(start, end, events)

nov29 = date(2025, 11, 29)

print("Nov 29 detailed info:")
if nov29 in availability:
    day = availability[nov29]
    print(f"  is_post_night: {day.is_post_night}")
    print(f"  is_night_start: {day.is_night_start}")
    print(f"  is_post_pm: {day.is_post_pm}")
    print(f"  is_fixed_no_study: {day.is_fixed_no_study}")
    print(f"  is_melbourne_no_study: {day.is_melbourne_no_study}")
    print(f"  Candidate windows: {day.candidate_windows}")
    print(f"  Busy intervals: {day.busy_intervals}")
    print(f"  Free windows: {day.free_windows}")
    print(f"  Events:")
    for event in day.events:
        print(f"    - {event.start} to {event.end}: {event.title}")


