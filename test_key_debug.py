#!/usr/bin/env python3
"""Debug key matching"""

from completion_manifest import load_completion_manifest
from tasks import TopicTracker
from datetime import date

# Load manifest
manifest = load_completion_manifest('test_completion_manifest.csv')

# Create the key that TopicTracker.is_component_complete would create
key_test1 = ('Foundational', 'Resuscitation and Intubation', None, None)
key_test2 = ('Foundational', 'Resuscitation and Intubation', None, '')

print("Testing key formats:")
print(f"  key with (None, None): {repr(key_test1)}")
print(f"    In items? {key_test1 in manifest.completed_items}")

print(f"  key with (None, ''): {repr(key_test2)}")
print(f"    In items? {key_test2 in manifest.completed_items}")

print("\nActual keys in manifest:")
for k in manifest.completed_items.keys():
    print(f"  {repr(k)}")

# The problem is clear: TopicTracker passes None for video_name, but manifest stores ''


