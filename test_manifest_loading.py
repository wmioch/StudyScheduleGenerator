#!/usr/bin/env python3
"""Test manifest loading functionality"""

from completion_manifest import load_completion_manifest

# Test loading the manifest
manifest = load_completion_manifest('test_completion_manifest.csv')

print("Completed items in manifest:")
for key, components in manifest.completed_items.items():
    topic_type, topic_name, session_date, video_name = key
    completed_list = [f"{comp}: {val}" for comp, val in components.items() if val]
    if completed_list:
        print(f"  {topic_type} - {topic_name} ({session_date}/{video_name}): {', '.join(completed_list)}")

print("\nTotal completed items:", sum(len(v) for v in manifest.completed_items.values()))

# Test is_component_complete function
print("\nTest checks:")
print(f"  Resuscitation main complete? {manifest.is_complete('Foundational', 'Resuscitation and Intubation', 'main')}")
print(f"  Resuscitation prestudy complete? {manifest.is_complete('Foundational', 'Resuscitation and Intubation', 'prestudy')}")
print(f"  Respiratory prestudy complete? {manifest.is_complete('Live ACE', 'Respiratory', 'prestudy')}")
print(f"  ENT main complete? {manifest.is_complete('Wednesday Teaching', 'ENT', 'main')}")
print(f"  Toxicology main complete? {manifest.is_complete('Foundational', 'Toxicology', 'main')}")


