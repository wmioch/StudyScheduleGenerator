#!/usr/bin/env python
"""Debug event matching logic"""

import config
from datetime import date

# Simulate Nov 19 events
test_events = [
    "CASEY ED pocus one on one",
    "Willow Equine 1:30-2:40", 
    "Casey PM CC",
    "6pm pt",
]

print("Testing NO_STUDY_EVENT_KEYWORDS matching:")
print(f"Keywords: {config.NO_STUDY_EVENT_KEYWORDS}\n")

for event_title in test_events:
    should_block = any(keyword.lower() in event_title.lower() 
                      for keyword in config.NO_STUDY_EVENT_KEYWORDS)
    print(f"Event: '{event_title}'")
    print(f"  Blocks study: {should_block}")
    
    if should_block:
        for keyword in config.NO_STUDY_EVENT_KEYWORDS:
            if keyword.lower() in event_title.lower():
                print(f"    [*] Matched keyword: '{keyword}'")
    print()

print("\nChecking date ranges:")
nov_19 = date(2025, 11, 19)
is_in_range = any(start <= nov_19 <= end 
                  for start, end in config.NO_STUDY_DATE_RANGES)
print(f"Nov 19 in NO_STUDY_DATE_RANGES: {is_in_range}")

