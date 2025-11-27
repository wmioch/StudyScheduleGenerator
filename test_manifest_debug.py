#!/usr/bin/env python3
"""Debug manifest loading"""

from completion_manifest import load_completion_manifest
from datetime import date

# Test loading the manifest
manifest = load_completion_manifest('test_completion_manifest.csv')

print("Manifest completed_items keys and values:")
for key, components in manifest.completed_items.items():
    print(f"  {repr(key)}: {components}")

print("\n\nTesting is_complete with various args:")

# Test 1: Exact match
key1 = ('Foundational', 'Resuscitation and Intubation', None, '')
print(f"\nTest key: {repr(key1)}")
print(f"  In items? {key1 in manifest.completed_items}")
for k in manifest.completed_items.keys():
    if 'Resuscitation' in str(k):
        print(f"  Actual key: {repr(k)}")

# Test 2: Check with date
from datetime import date as ddate
key2 = ('Live ACE', 'Respiratory', ddate(2025, 11, 30), '')
print(f"\nTest key with date: {repr(key2)}")
print(f"  In items? {key2 in manifest.completed_items}")
for k in manifest.completed_items.keys():
    if 'Respiratory' in str(k):
        print(f"  Actual key: {repr(k)}")


