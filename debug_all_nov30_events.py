from datetime import date
from calendar_integration import fetch_all_events
from config import is_pm_shift

start = date(2025, 11, 25)
end = date(2025, 12, 2)

events = fetch_all_events(start, end, use_google=True)

nov30_events = [e for e in events if e.start.date() == date(2025, 11, 30)]

print("All events on Nov 30:")
for event in sorted(nov30_events, key=lambda e: e.start):
    print(f"  {event.start} to {event.end}: {event.title}")
    is_pm = is_pm_shift(event.title, event.start, event.end)
    print(f"    is_pm_shift: {is_pm}")


