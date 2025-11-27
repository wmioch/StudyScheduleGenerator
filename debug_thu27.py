import csv
from datetime import date
import pytz

# Read the actual study timetable to see what's scheduled on Thu 27/11
print("="*80)
print("STUDY TIMETABLE for 27/11/25:")
print("="*80)
with open('output/20251120_125351/study_timetable.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if '27/11/25' in row['Date']:
            print(f"{row['Summary']:60s} {row['Date']:10s} {row['StartTime']:10s} - {row['EndTime']:10s}")

print("\n" + "="*80)
print("AVAILABILITY for 27/11/25:")
print("="*80)

# Check the availability module
from availability import build_availability_map
from calendar_integration import fetch_all_events

tz = pytz.timezone('Australia/Melbourne')
start = date(2025, 11, 18)
end = date(2025, 11, 30)

events = fetch_all_events(start, end, use_google=True)
availability = build_availability_map(start, end, events)

target = date(2025, 11, 27)
day_avail = availability[target]

print(f"\nDay: {target}")
print(f"  is_post_pm: {day_avail.is_post_pm}")
print(f"  is_night_start: {day_avail.is_night_start}")
print(f"  is_post_night: {day_avail.is_post_night}")
print(f"  Free windows: {day_avail.free_windows}")
print(f"  Events on day:")
for event in day_avail.events:
    print(f"    - {event.start.time()} to {event.end.time()}: {event.title}")

print("\n" + "="*80)
print("SCHEDULED EVENTS (study_events):")
print("="*80)
print(f"  Study events: {day_avail.study_events}")


