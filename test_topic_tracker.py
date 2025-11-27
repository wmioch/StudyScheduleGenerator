#!/usr/bin/env python3
"""Test TopicTracker with completion manifest"""

from completion_manifest import load_completion_manifest
from tasks import TopicTracker
from datetime import date

# Create tracker and load manifest
tracker = TopicTracker()
manifest = load_completion_manifest('test_completion_manifest.csv')
tracker.apply_completion_manifest(manifest)

print("Testing TopicTracker.is_component_complete():")

# Test 1: Foundational Resuscitation main
result = tracker.is_component_complete('Foundational', 'Resuscitation and Intubation', 'main')
print(f"  Foundational Resuscitation main: {result} (expected True)")

# Test 2: Respiratory prestudy on 2025-11-30
result = tracker.is_component_complete('Live ACE', 'Respiratory', 'prestudy', date(2025, 11, 30))
print(f"  Live ACE Respiratory prestudy on 30/11/25: {result} (expected True)")

# Test 3: ENT main on 2025-11-26
result = tracker.is_component_complete('Wednesday Teaching', 'ENT', 'main', date(2025, 11, 26))
print(f"  Wednesday Teaching ENT main on 26/11/25: {result} (expected True)")

# Test 4: Cardiology prestudy on 2025-12-04
result = tracker.is_component_complete('Live ACE', 'Cardiology', 'prestudy', date(2025, 12, 4))
print(f"  Live ACE Cardiology prestudy on 4/12/25: {result} (expected True)")

# Test 5: Toxicology main (should be False, not marked)
result = tracker.is_component_complete('Foundational', 'Toxicology', 'main')
print(f"  Foundational Toxicology main: {result} (expected False)")

print("\nManifest completed_items:")
for key, val in tracker.completed_items.items():
    print(f"  {key}: {val}")


