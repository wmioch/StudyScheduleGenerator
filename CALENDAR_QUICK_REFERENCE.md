# Calendar Creation - Quick Reference Card

## TL;DR - Just the Commands

### First Time
```bash
python main.py --create-calendar
```
That's it! Everything is automatic.

### Update Your Schedule
```bash
python main.py --create-calendar --reuse-calendar
```

### Custom Calendar Name
```bash
python main.py --create-calendar --calendar-name "Study Plan 2026"
```

## Command Cheat Sheet

| What | Command |
|------|---------|
| **Create calendar** | `python main.py --create-calendar` |
| **Reuse existing** | `python main.py --create-calendar --reuse-calendar` |
| **Custom name** | `python main.py --create-calendar --calendar-name "My Schedule"` |
| **Calendar only** | `python main.py --create-calendar --no-output` |
| **With all options** | See below |
| **Get help** | `python main.py --help` |

## Full Command with All Options

```bash
python main.py \
  --start-date 2025-11-18 \
  --end-date 2026-02-07 \
  --use-google \
  --deputy deputy.ics \
  --acem-pdf acem_study_guide.pdf \
  --ace-html ace_videos.html \
  --create-calendar \
  --calendar-name "ACEM Fellowship Study" \
  --reuse-calendar \
  --output my_schedule
```

## Option Reference

```
--create-calendar         Create and populate Google Calendar
--calendar-name TEXT      Name for calendar (default: "ACEM Study Schedule")
--reuse-calendar          Reuse existing calendar (default: always create new)
--no-output              Skip CSV file generation (calendar is still created)
```

## Workflow Comparison

### Before (Manual)
```
Run tool → Get CSV → Open Google Calendar → Import CSV → Done (5 min)
```

### Now (Automatic)
```
Run tool → Calendar auto-created and populated → Done (30 sec)
```

## First-Time Setup

1. Have Google account ready
2. Run: `python main.py --create-calendar`
3. Browser opens automatically (authenticate)
4. Calendar is created and populated
5. Open Google Calendar - your schedule is there!

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "credentials.json not found" | Run `python setup_google_api.py` |
| Calendar creation failed | Check internet, try again |
| No events in calendar | Check debug_log.csv for scheduling details |
| Want to start over | Delete calendar in Google, run again |

## FAQ

**Q: Do I lose CSV files?**  
A: No, run with `--create-calendar` to get both

**Q: Can I edit events?**  
A: Yes, edit directly in Google Calendar

**Q: Can I share the calendar?**  
A: Yes, use Google Calendar's sharing feature

**Q: What if I run it again?**  
A: Use `--reuse-calendar` to add events to existing calendar

**Q: Can I rename the calendar?**  
A: Yes, use `--calendar-name "New Name"`

## Files Generated

```
output/YYYYMMDD_HHMMSS/
├── study_timetable.csv      (optional, use CSV import if needed)
├── debug_log.csv            (scheduling decisions)
└── weekly_summary.csv       (hours per week)

+ Google Calendar
└── ACEM Study Schedule      (or custom name)
    └── [All your study events automatically added]
```

## Next Steps After Creation

1. ✅ Calendar created - open Google Calendar
2. Add reminders to events (optional)
3. Share with study partners (optional)
4. Color-code by study type (optional)
5. Track progress using weekly_summary.csv

## Common Use Cases

### Case 1: Basic Setup
```bash
python main.py --create-calendar
```
→ Done! Calendar ready in Google Calendar app

### Case 2: Update Existing Plan
```bash
python main.py --create-calendar --reuse-calendar
```
→ New events added to existing calendar

### Case 3: Multiple Study Plans
```bash
# First plan
python main.py --create-calendar --calendar-name "Aggressive Study Plan"

# Second plan (different config)
# Edit config.py, then:
python main.py --create-calendar --calendar-name "Relaxed Study Plan"
```

### Case 4: Archive Old Calendar
```bash
# Create new calendar with new name
python main.py --create-calendar --calendar-name "ACEM Study Schedule v2"
# Keep old calendar for reference
```

## Performance Notes

- 50 events: 2-3 seconds
- 150 events: 5-10 seconds  
- 300+ events: 15-30 seconds

(Very fast - most time spent generating the schedule, not populating calendar)

## Security Check

✅ No passwords stored  
✅ OAuth2 authentication  
✅ Tokens cached locally  
✅ Your calendar, your data  
✅ Can revoke access anytime  

## Support

- Full guide: `CALENDAR_CREATION_GUIDE.md`
- Get help: `python main.py --help`
- See all options: Check QUICKSTART.md

## Pro Tips

1. **Backup**: Export calendar periodically as ICS
2. **Color code**: Color events by study type
3. **Share**: Share with accountability partner
4. **Mobile**: Calendar auto-syncs to mobile
5. **Reminders**: Set default reminders in calendar settings
6. **Print**: Print calendar weekly to stay accountable
7. **Export**: Export month to PDF for reference

---

**Everything working? Great! Your study schedule is automatically managed by Google Calendar. Focus on studying!**


