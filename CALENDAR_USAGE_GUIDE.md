# Google Calendar Integration Guide

## Overview

The study scheduler now includes three convenient flags for managing your Google Calendar:

- **`--create-calendar`** - Create/populate a Google Calendar with your study schedule
- **`--reuse-calendar`** - Reuse an existing calendar instead of creating a new one
- **`--clear-calendar`** - Delete all events from the calendar before repopulating

---

## Command Examples

### Scenario 1: First Time Setup (Create New Calendar)

```bash
python main.py --create-calendar
```

**What it does:**
1. Generates your study schedule
2. Creates a new Google Calendar named **"ACEM Study Schedule"**
3. Populates it with 156+ study events

**Result:** New calendar created with all study events

---

### Scenario 2: Update Existing Calendar (Keep Old Events)

```bash
python main.py --create-calendar --reuse-calendar
```

**What it does:**
1. Generates your study schedule
2. Finds existing "ACEM Study Schedule" calendar
3. Adds new events to that calendar

**Result:** New events added alongside old events (no deletion)

**⚠️ Warning:** This can create duplicates if you run it multiple times. Old events remain on the calendar.

---

### Scenario 3: Replace Calendar (Clear & Repopulate) ✨ NEW

```bash
python main.py --create-calendar --reuse-calendar --clear-calendar
```

**What it does:**
1. Generates your study schedule
2. Finds existing "ACEM Study Schedule" calendar
3. **Deletes ALL events** from that calendar
4. Populates it with fresh study events

**Result:** Calendar contains only the latest study schedule (clean slate)

**✅ Use this when:** You've regenerated the schedule and want it to replace the old one exactly

---

### Scenario 4: Custom Calendar Names

```bash
# First time with custom name
python main.py --create-calendar --calendar-name "ACEM Finals - V2"

# Update existing custom calendar
python main.py --create-calendar --reuse-calendar --calendar-name "ACEM Finals - V2"

# Clear and repopulate custom calendar
python main.py --create-calendar --reuse-calendar --clear-calendar --calendar-name "ACEM Finals - V2"
```

---

## Full Command Reference

### Basic Syntax

```bash
python main.py [options]
```

### Calendar-Related Options

```
--create-calendar
    Enable Google Calendar creation/population
    Default: False
    
--reuse-calendar
    Reuse existing calendar with the same name (if found)
    Only works with --create-calendar
    Default: False (always create new calendar)
    
--clear-calendar
    Delete all events before populating calendar
    Only works with --reuse-calendar
    Default: False (add events to existing)
    
--calendar-name NAME
    Name for the calendar
    Default: "ACEM Study Schedule"
```

### Combined Examples

```bash
# Default: Generate schedule + create new calendar
python main.py --create-calendar

# Recommended workflow: Update calendar with latest schedule
python main.py --create-calendar --reuse-calendar --clear-calendar

# Specific calendar names
python main.py --create-calendar --calendar-name "My Study Plan"
python main.py --create-calendar --reuse-calendar --clear-calendar --calendar-name "My Study Plan"
```

---

## Decision Tree

Use this flowchart to decide which command to run:

```
Do you want to create/populate a Google Calendar?
│
├─ NO → python main.py
│   (Just generate CSV files)
│
└─ YES → python main.py --create-calendar
   │
   ├─ Is this your FIRST time?
   │  └─ YES → Just use: python main.py --create-calendar
   │
   └─ Are you UPDATING an existing calendar?
      │
      ├─ YES, keep old events →
      │  python main.py --create-calendar --reuse-calendar
      │
      └─ YES, replace all events →
         python main.py --create-calendar --reuse-calendar --clear-calendar
```

---

## Workflow Examples

### Example 1: Initial Setup

Day 1 - Create your study calendar:
```bash
python main.py --create-calendar
```

✅ Creates "ACEM Study Schedule" calendar with 156 events

---

### Example 2: Weekly Updates (Add-Only)

Week 1-4 - Update schedule as you progress:
```bash
python main.py --create-calendar --reuse-calendar
```

✅ Adds new events to existing calendar (old events preserved)

**⚠️ Note:** This may create duplicate events if schedule hasn't changed. Use `--clear-calendar` for clean updates.

---

### Example 3: Major Regeneration (Clean Update)

Month 2 - Regenerate entire schedule after feedback:
```bash
python main.py --create-calendar --reuse-calendar --clear-calendar
```

✅ Calendar now contains ONLY the latest schedule

All old events deleted, all new events added fresh

---

### Example 4: Multiple Calendars

Track different scenarios in separate calendars:

```bash
# Conservative plan
python main.py --create-calendar --calendar-name "ACEM - Conservative"

# Aggressive plan
python main.py --create-calendar --calendar-name "ACEM - Aggressive"

# Update one without affecting the other
python main.py --create-calendar --reuse-calendar --clear-calendar --calendar-name "ACEM - Conservative"
```

---

## What Gets Created

When you use `--create-calendar`, each study event includes:

**Event Title:** Topic name + Session type
- Example: "Pre-Study: Cardiology"
- Example: "Revision: Respiratory"
- Example: "ACE Block - Airway Management"

**Event Time:** Exact start and end times scheduled by algorithm

**Event Description:** Includes:
- Duration (hours)
- Study guidance
- Topic-specific hints

**Event Calendar:** The specified calendar (default: "ACEM Study Schedule")

---

## Troubleshooting

### Q: I ran it twice and now have duplicate events

**A:** Use `--clear-calendar` to remove old events:
```bash
python main.py --create-calendar --reuse-calendar --clear-calendar
```

### Q: I want to create a fresh calendar but keep the old one

**A:** Use a different calendar name:
```bash
python main.py --create-calendar --calendar-name "ACEM Study Schedule v2"
```

### Q: The calendar wasn't created, what went wrong?

**A:** Check the error messages. Common issues:
1. Not authenticated - run `python setup_google_api.py` first
2. Network issue - try again
3. Google API quota - wait a few minutes

### Q: Can I schedule events without creating a calendar?

**A:** Yes! Omit `--create-calendar`:
```bash
python main.py
```
This generates CSV files you can import manually.

### Q: Can I manually delete some events from the calendar?

**A:** Yes! You can delete any event in Google Calendar directly. When you re-run the scheduler with `--reuse-calendar --clear-calendar`, it will regenerate all events.

---

## Best Practices

### ✅ DO:

- Use `--reuse-calendar --clear-calendar` when you've regenerated the schedule
- Create separate calendars for different study scenarios
- Delete and regenerate rather than trying to manually update events
- Keep the calendar synchronized with your CSV files

### ❌ DON'T:

- Run the same command twice without clearing (creates duplicates)
- Delete individual events if you plan to regenerate (use `--clear-calendar` instead)
- Edit event titles or times manually (regenerate instead)
- Create the calendar manually in Google Calendar (let the script do it)

---

## Default Behavior

| Flag | Default | Effect |
|------|---------|--------|
| `--create-calendar` | Not set | Only generate CSV files |
| `--reuse-calendar` | Not set (when --create-calendar used) | Always create new calendar |
| `--clear-calendar` | Not set | Keep existing events |
| `--calendar-name` | "ACEM Study Schedule" | Custom names allowed |

---

## Summary

The new `--clear-calendar` flag gives you full control:

```
python main.py --create-calendar --reuse-calendar --clear-calendar
```

This is your recommended command for regular schedule updates. It:
1. ✅ Generates the latest study schedule
2. ✅ Finds your existing calendar
3. ✅ Clears all old events
4. ✅ Populates with fresh events
5. ✅ Gives you a clean, up-to-date calendar

Perfect for when you need to regenerate your schedule mid-way through your study period!


