# Quick Start Guide

## 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Prepare Your Data Files
Place these files in the project root:
- `deputy.ics` - Export from Deputy scheduler
- `acem_study_guide.pdf` - ACEM Domain of Medical Expertise PDF
- `ace_videos.html` - ACE Written Exam Videos page (export as HTML)

*These are optional - the tool will warn if missing but continue with available data.*

### Step 3: (Optional) Set Up Google Calendar
To fetch from Google Calendar:

```bash
python setup_google_api.py
```

This will guide you through OAuth2 setup. You only need to do this once.

### Step 4: Generate Your Schedule

**Option A: Generate CSV (traditional)**
```bash
python main.py
```

**Option B: Automatically create Google Calendar (new!)**
```bash
python main.py --create-calendar
```

This creates a timestamped folder in `output/` with three CSVs (Option A) or automatically populates your Google Calendar (Option B).

---

## Next Steps

### Import to Google Calendar (if you used Option A)
1. Open `output/YYYYMMDD_HHMMSS/study_timetable.csv`
2. Go to Google Calendar → Settings → Import & Export → Select CSV file
3. Choose your calendar and import

### View Your Calendar (if you used Option B)
1. Open your Google Calendar
2. Your study schedule is automatically created and populated!
3. Customize event colors and set reminders as desired

### Review Your Schedule
1. Open `debug_log.csv` to understand scheduling decisions
2. Check `weekly_summary.csv` to see hours per week
3. Look for "FULLY_BUSY" days - these might need manual intervention

### Regenerate When Needed
- New roster changes? Update `deputy.ics` and run `python main.py`
- New classes scheduled? Update session dates in `config.py`
- Family events? Update partner calendar export

---

## Common Issues

### "deputy.ics not found"
- Download from Deputy scheduler
- Save to project root folder
- Re-run the script

### "credentials.json not found"
- Run `python setup_google_api.py`
- Follow the prompts (will open browser for Google login)
- Save the generated `credentials.json`

### "No events loaded"
- Check that file paths are correct
- Make sure files aren't corrupted
- Run with `--no-output` flag to test logic only:
  ```bash
  python main.py --no-output
  ```

### "Schedule shows fully busy days"
- Review `debug_log.csv` BusyDetail column
- Check for overlapping events
- Adjust shift buffers in `config.py` if needed

---

## Customization

### Change Study Windows
Edit `config.py`:
```python
BASELINE_STUDY_WINDOWS = [
    (time(9, 30), time(11, 30)),   # Change these times
    (time(13, 0), time(16, 0)),
    (time(19, 30), time(21, 30)),
]
```

### Change Weekly Target
```python
TARGET_WEEKLY_HOURS = 25.0  # Change to 30.0 for higher target
```

### Add No-Study Dates
```python
FIXED_NO_STUDY_DATES = {
    datetime(2025, 11, 18, tzinfo=TZ).date(),
    datetime(2025, 12, 20, tzinfo=TZ).date(),  # Add custom dates
    # ...
}
```

### Change Shift Buffers
```python
PRE_SHIFT_BUFFER_MINUTES = 90    # Change from 90 to 60
POST_SHIFT_BUFFER_MINUTES = 60   # Change from 60 to 30
```

---

## Advanced Usage

### Automatically Create Google Calendar
```bash
python main.py --create-calendar
```

### Reuse Existing Calendar
```bash
python main.py --create-calendar --reuse-calendar
```

### Custom Calendar Name
```bash
python main.py --create-calendar --calendar-name "My Study Plan"
```

### Use Only Deputy Roster (no Google Calendar)
```bash
python main.py --deputy /path/to/your/deputy.ics
```

### Custom Date Range
```bash
python main.py --start-date 2025-12-01 --end-date 2026-03-31
```

### Test Without Creating Files
```bash
python main.py --no-output
```

### Save to Custom Location
```bash
python main.py --output /path/to/my_schedules
```

### Full Example with All Options
```bash
python main.py \
  --start-date 2025-11-18 \
  --end-date 2026-02-07 \
  --deputy deputy.ics \
  --acem-pdf acem_study_guide.pdf \
  --ace-html ace_videos.html \
  --use-google \
  --create-calendar \
  --calendar-name "ACEM Fellowship Study" \
  --output my_study_schedule
```

---

## Help & Documentation

```bash
# See all available options
python main.py --help

# Run tests to validate setup
python test_logic.py

# View calendar creation guide
cat CALENDAR_CREATION_GUIDE.md

# View full implementation details
cat IMPLEMENTATION_SUMMARY.md

# View user guide
cat README.md
```

---

## What Gets Generated?

### study_timetable.csv
- Ready to import into Google Calendar
- Contains: Subject, dates, times, descriptions
- Use for calendar visualization

### debug_log.csv
- Day-by-day breakdown with reasoning
- Shows: study status, reason codes, busy details, recovery days
- Use for understanding and troubleshooting

### weekly_summary.csv
- Total hours per ISO week
- Use for tracking whether you're hitting 25h target

---

## Tips for Best Results

1. **Keep data up to date**: Re-export Deputy roster regularly
2. **Review weekly**: Check `weekly_summary.csv` to stay on track
3. **Use debug log**: If something seems wrong, check `debug_log.csv`
4. **Plan ahead**: Regenerate schedule when rosters/classes change
5. **Color code**: Use calendar colors to distinguish study types
6. **Export often**: Keep backups of CSVs in case you need to restore

---

## Getting Help

1. **Stuck on setup?** → Read `README.md`
2. **Schedule looks wrong?** → Check `debug_log.csv`
3. **Need more customization?** → Edit `config.py`
4. **Want to validate logic?** → Run `python test_logic.py`
5. **Need full details?** → Read `IMPLEMENTATION_SUMMARY.md`

---

## Now You're Ready!

Your study schedule generator is set up and ready to create a personalized timetable for your ACEM Fellowship exam preparation.

Start with: `python main.py`

Good luck with your studies! 📚

