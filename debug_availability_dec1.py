from datetime import date
from availability import build_availability_map
from calendar_integration import fetch_all_events

start = date(2025, 11, 28)
end = date(2025, 12, 2)

events = fetch_all_events(start, end, use_google=True)
availability = build_availability_map(start, end, events)

dec1 = date(2025, 12, 1)

print("Dec 1 availability:")
if dec1 in availability:
    day = availability[dec1]
    print(f"  is_post_pm: {day.is_post_pm}")
    print(f"  is_night_start: {day.is_night_start}")
    print(f"  is_post_night: {day.is_post_night}")
    print(f"  Candidate windows: {day.candidate_windows}")
    print(f"  Free windows: {day.free_windows}")


