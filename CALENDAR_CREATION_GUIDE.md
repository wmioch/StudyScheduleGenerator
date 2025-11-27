# Automatic Calendar Creation Guide

## Overview

The Study Schedule Generator now includes the ability to **automatically create and populate a Google Calendar** with your study schedule. This eliminates the need to manually import CSV files into Google Calendar.

## Quick Start

### One-Command Calendar Creation

To generate your schedule and automatically create a Google Calendar:

```bash
python main.py --create-calendar
```

This will:
1. Generate your study schedule
2. Create a new Google Calendar named "ACEM Study Schedule"
3. Automatically populate it with all study events
4. Open your browser for Google authentication (if needed)

### Using an Existing Calendar

To reuse an existing calendar instead of creating a new one:

```bash
python main.py --create-calendar --reuse-calendar
```

### Custom Calendar Name

To create a calendar with a custom name:

```bash
python main.py --create-calendar --calendar-name "My Custom Study Schedule"
```

## Complete Examples

### Basic Usage
```bash
python main.py --create-calendar
```
Creates a new calendar with default dates and name.

### With Google Calendar Integration
```bash
python main.py --use-google --create-calendar
```
Reads your Google Calendar events and creates a new study schedule calendar.

### With All Options
```bash
python main.py \
  --start-date 2025-11-18 \
  --end-date 2026-03-31 \
  --use-google \
  --deputy deputy.ics \
  --create-calendar \
  --calendar-name "ACEM Fellowship Study Plan" \
  --reuse-calendar
```

### Still Generate CSV Files
```bash
python main.py --create-calendar --output my_schedule
```
Creates calendar AND generates CSV files in the `my_schedule` folder.

### Skip CSV Files (Calendar Only)
```bash
python main.py --create-calendar --no-output
```
Creates calendar but doesn't generate CSV files.

## Command-Line Options

### `--create-calendar`
**Type:** Flag (boolean)  
**Default:** False  
**Description:** Automatically create and populate a Google Calendar with the study schedule

### `--calendar-name`
**Type:** String  
**Default:** "ACEM Study Schedule"  
**Description:** Name for the new calendar

Example:
```bash
python main.py --create-calendar --calendar-name "Advanced Study Schedule"
```

### `--reuse-calendar`
**Type:** Flag (boolean)  
**Default:** False (always create new)  
**Description:** If a calendar with the same name exists, reuse it instead of creating a new one

When enabled:
- If the calendar exists: events are added to it
- If the calendar doesn't exist: a new one is created

Example:
```bash
python main.py --create-calendar --reuse-calendar
```

## Authentication Setup

### First Time Setup

When you run the calendar creation feature for the first time, the system will:

1. Check for `credentials.json` (Google OAuth credentials)
2. If not found, display a helpful message pointing you to run:
   ```bash
   python setup_google_api.py
   ```
3. Follow the interactive setup wizard to authenticate with Google

### Automatic Re-authentication

Once authenticated, the system saves a token (`token.json`) for future use. You won't need to authenticate again unless:
- You delete `token.json`
- Your Google authentication expires
- You revoke access to the application

## Event Details

Each study event in your calendar includes:

### Event Title
- e.g., "Preparation - Emergency Medicine", "Mock Exam - Full ACEM"

### Event Description
Includes important study information:
- **Phase**: Which study phase (preparation, core, mock, etc.)
- **Duration**: How long the study session is
- **Guidance**: Type-specific tips (e.g., "Review key concepts" for prep sessions)

### Event Time
- Automatically scheduled in your timezone (Australia/Melbourne)
- Respects your availability constraints
- Avoids shifts and other commitments

## Workflow

### Traditional Workflow (Before)
```
1. Run main.py
2. Get study_timetable.csv
3. Open Google Calendar
4. Go to Settings → Import & Export
5. Select CSV file
6. Confirm import
7. Calendar is populated
```

### New Workflow (After)
```
1. Run main.py --create-calendar
2. Done! Calendar is automatically created and populated
```

## Combining with Other Features

### Create Calendar + Review Study Materials
```bash
python main.py \
  --acem-pdf acem_study_guide.pdf \
  --ace-html ace_videos.html \
  --create-calendar
```

### Create Calendar + Track Weekly Hours
Calendar is created, CSV files are generated for tracking:
```bash
python main.py --create-calendar
# Both calendar AND weekly_summary.csv are created
```

### Create Calendar + Debug Scheduling
```bash
python main.py --create-calendar
# Calendar is created AND debug_log.csv is generated
# Use debug_log.csv to understand scheduling decisions
```

## Advanced Usage

### Batch Processing - Multiple Study Plans

Create multiple calendar versions for different study approaches:

```bash
# Aggressive study plan - 30 hours per week
cp config.py config_aggressive.py
# Edit config_aggressive.py to set TARGET_WEEKLY_HOURS = 30.0

python main.py \
  --create-calendar \
  --calendar-name "ACEM - Aggressive Plan"
```

### Regenerate Schedule

If you need to regenerate your schedule due to roster changes:

```bash
python main.py \
  --create-calendar \
  --reuse-calendar \
  --calendar-name "ACEM Study Schedule"
```

This will add new events to your existing calendar. Note: existing events are not removed.

## Troubleshooting

### "credentials.json not found"
**Solution:** Run `python setup_google_api.py` to authenticate with Google

### "Calendar creation failed"
**Possible causes:**
- Google authentication failed
- Network connectivity issue
- Google API rate limiting
- Incorrect calendar name (too long or special characters)

**Solution:** 
1. Check your internet connection
2. Try again with a simpler calendar name
3. Check that credentials.json exists
4. Try running `python setup_google_api.py` to refresh authentication

### Calendar created but no events appear
**Possible causes:**
- Events scheduled outside date range
- Schedule generation found no available time slots

**Solution:**
1. Check debug_log.csv to see what was scheduled
2. Verify your start and end dates
3. Check your availability is properly set

### Too many events in calendar
**Solution:** The calendar is created fresh each run. If using `--reuse-calendar`, previous events remain. To clean up:
1. Delete the calendar from Google Calendar
2. Run again (a new empty calendar will be created)

## Performance Notes

- First run: 5-15 seconds (depends on schedule size)
- Subsequent runs: 3-10 seconds (with calendar reuse)
- Event insertion: ~50-100 events per minute
- Full schedule (200+ events): 2-5 minutes

## Comparison: Manual Import vs Automatic Creation

| Feature | Manual Import | Automatic Creation |
|---------|---------------|-------------------|
| Manual steps | 6-7 clicks | 1 command |
| Time required | 5-10 minutes | 30 seconds |
| Error risk | Medium | Minimal |
| Google authentication | Already done | Setup once |
| CSV files | Generated | Optional |
| Debugging info | Available | Available |
| Batch operations | Not practical | Easy |

## FAQ

**Q: Does this replace CSV export?**  
A: No, both options are available. Use `--create-calendar` for automatic creation, or skip it to use CSV export.

**Q: Can I edit events after they're created?**  
A: Yes, you can edit any event in Google Calendar. The generator doesn't lock events.

**Q: What if I want to update my schedule?**  
A: Run the generator again. With `--reuse-calendar`, new events will be added to the existing calendar.

**Q: Can I delete the calendar and start over?**  
A: Yes, delete it from Google Calendar and run again to create a fresh one.

**Q: Does this work with mobile Google Calendar?**  
A: Yes, events sync automatically to all your devices.

**Q: Can I color-code the events?**  
A: Yes, after creation, select events and apply colors in Google Calendar.

## Tips & Tricks

### Set Reminders
After creation, go to your calendar settings and set default reminders for all study events.

### Export to Other Apps
After creating the calendar, you can export it as ICS for use in other calendar applications.

### Share with Others
You can share your study calendar with tutors, study partners, or accountability partners.

### Create Filtered Views
Create calendar views that show only certain types of study sessions using search.

### Mobile Access
On mobile, the calendar appears automatically in your Google Calendar app.

## Security & Privacy

- Your authentication tokens are stored locally in `token.json`
- Events are stored in your personal Google Calendar
- No study data is sent to third parties
- You can revoke access at any time through Google Account settings

## Getting Help

If you encounter issues:

1. Check `debug_log.csv` for scheduling details
2. Review this guide's Troubleshooting section
3. Run `python main.py --help` for all available options
4. Consult `README.md` for general project information

## What's Next?

After your calendar is created:
1. **Review**: Open Google Calendar and review your study schedule
2. **Customize**: Add colors, adjust times if needed, set reminders
3. **Share**: Share with study partners or mentors if helpful
4. **Track**: Monitor your progress using `weekly_summary.csv`
5. **Regenerate**: Run the generator again if your schedule changes


