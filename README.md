# ACEM Fellowship Study Timetable Generator

A sophisticated Python tool that generates a personalized study schedule for ACEM Fellowship written exam preparation, integrating multiple calendars, rosters, and study content with intelligent scheduling based on work shifts, fatigue rules, and learning priorities.

## Features

- **Multi-calendar integration**: Combines Google Calendar (personal & partner) with Deputy roster data
- **Intelligent fatigue detection**: Automatically identifies night shifts, PM shifts, and applies recovery rules
- **Prioritized scheduling**: Allocates study time based on live session prep, teaching prep, and revision
- **Weekly planning**: Manages 25-hour weekly study targets
- **Three CSV outputs**:
  - Study timetable (calendar-importable format)
  - Debug log with reasoning for each day
  - Weekly summary with hour totals

## Quick Start

### 1. Prerequisites

- Python 3.9+
- Google Cloud project with Calendar API enabled
- Deputy roster export (.ics file)
- ACEM Study Guide PDF
- ACE Written Exam Videos HTML export

### 2. Installation

```bash
pip install -r requirements.txt
```

### 3. Google Calendar API Setup

```bash
python setup_google_api.py
```

Follow the prompts to authenticate with Google. This will generate `token.json`.

### 4. Prepare Input Files

Place the following files in the project root:
- `deputy.ics` - Deputy roster export
- `acem_study_guide.pdf` - ACEM study guide PDF
- `ace_videos.html` - ACE Written Exam Videos page export

### 5. Run the Generator

```bash
python main.py --start-date 2025-11-18 --end-date 2026-02-07 --output output
```

## Output

The script generates three CSV files in a timestamped output folder:

1. **study_timetable.csv** - Import into Google Calendar
2. **debug_log.csv** - Understand scheduling decisions
3. **weekly_summary.csv** - Track hours per week

## Configuration

Edit `config.py` to customize:
- Study window times
- Weekly hour targets
- Fatigue recovery rules
- Phase definitions
- Fixed no-study dates

## How It Works

### Scheduling Algorithm

The system uses a 4-pass approach:

1. **Pass 1**: Allocate live ACE session prep (5h each, within 14 days before session)
2. **Pass 2**: Allocate Wednesday teaching prep (5h each, non-ENT sessions only)
3. **Pass 3**: Schedule R1 revision (2h each, 3-10 days after sessions)
4. **Pass 4**: Fill remaining windows with phase-based content and ACE blocks

### Fatigue Rules

- **Night shift**: Detected by "NS" in event name or midnight crossing
- **Post-night day**: Full recovery, no study or exercise
- **Post-PM shift**: Limited windows (13:00-16:00, 19:30-21:30 only)

### Study Phases

- **Early (Nov-Dec)**: Resuscitation & Intubation, Toxicology foundations
- **Middle (Dec-Jan)**: Toxicology + systems aligned with live sessions
- **Late (Jan-Feb)**: Surgery, Trauma, non-clinical topics

## Troubleshooting

### "credentials.json not found"
Run `python setup_google_api.py` and follow the setup instructions.

### Google Calendar events not fetching
Ensure:
- Your Google Cloud project has Calendar API enabled
- You authenticated with correct Google account
- Calendars are shared/accessible in your account

### Shift detection issues
Review `debug_log.csv` "BusyDetail" column to see detected events.

## Development

### Project Structure

```
├── config.py              # Constants and configuration
├── calendar_integration.py # Google Calendar & Deputy parsing
├── data_parsers.py        # ACEM PDF & ACE HTML parsing
├── availability.py        # Day classification & window logic
├── tasks.py              # Task management classes
├── scheduler.py          # Multi-pass scheduling algorithm
├── output_generator.py   # CSV output generation
├── main.py               # CLI entry point
├── setup_google_api.py   # Google API authentication
└── requirements.txt      # Python dependencies
```

## License

Created for personal use - ACEM Fellowship preparation.

## Support

For issues or customization needs, review the plan document and code comments for implementation details.


