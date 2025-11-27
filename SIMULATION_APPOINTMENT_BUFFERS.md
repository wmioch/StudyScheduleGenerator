# Simulation Appointment Buffers

## Overview

The Study Schedule Generator now automatically detects simulation appointments in your calendar and applies appropriate buffers to account for travel and preparation time.

## How It Works

### Automatic Detection

Any calendar event with "**Sim**" or "**Simulation**" in the title will be automatically recognized as a simulation appointment that requires travel/preparation buffers.

**Examples of events that will be detected:**
- "Sim - Trauma"
- "Simulation Practice"
- "Sim: Resuscitation"
- "Morning Simulation"

### Buffer Application

When a simulation appointment is detected:

1. **Pre-appointment buffer**: 90 minutes before the appointment start time
   - Used for travel to the facility and preparation
   - Marked as unavailable for study

2. **Post-appointment buffer**: 90 minutes after the appointment end time
   - Used for travel home and recovery
   - Marked as unavailable for study

### Example

If you have a simulation appointment from **14:00 to 16:00**:

- **Pre-buffer**: 12:30 - 14:00 (blocked)
- **Appointment**: 14:00 - 16:00 (blocked)
- **Post-buffer**: 16:00 - 17:30 (blocked)
- **Total blocked time**: 5 hours

During this entire window, the scheduler will not schedule any study sessions.

## Configuration

The buffer rules are defined in `config.py`:

```python
# Simulation appointment buffer rules
SIMULATION_KEYWORDS = ["Sim", "Simulation"]
SIMULATION_BUFFER_MINUTES = 90   # 1.5h before and after for travel/prep
```

### Customizing Buffer Duration

To change the buffer duration (default is 90 minutes):

1. Open `config.py`
2. Find the `SIMULATION_BUFFER_MINUTES` setting
3. Change the value to your preferred number of minutes

For example, to use 2-hour buffers:
```python
SIMULATION_BUFFER_MINUTES = 120   # 2 hours before and after
```

### Adding More Keywords

To recognize additional appointment titles:

1. Open `config.py`
2. Find the `SIMULATION_KEYWORDS` list
3. Add new keywords as needed

For example:
```python
SIMULATION_KEYWORDS = ["Sim", "Simulation", "Practice Station", "Clinical Scenario"]
```

## Integration with Study Schedule

The simulation appointment buffers are treated the same way as work shift buffers:

1. They're included in the availability calculation
2. They're marked as "busy time" in the daily calendar analysis
3. They reduce the available study windows for that day
4. The scheduler respects these blocked periods when planning study sessions

## How to Use

No special action is required! Simply add your simulation appointments to your Google Calendar with "Sim" or "Simulation" in the title, and the generator will automatically:

1. Detect them
2. Apply the 90-minute buffers
3. Exclude them from study scheduling
4. Account for them in weekly hour calculations

## Testing

The feature includes comprehensive tests in `test_logic.py`:

- Detection of "Sim" keyword appointments
- Detection of "Simulation" keyword appointments
- Verification that regular appointments are not flagged
- Verification that buffers are properly applied
- Verification that busy intervals are correctly calculated

Run the tests with:
```bash
python test_logic.py
```

## Related Features

- **Work Shifts**: Automatically detected from "[PPH]", "[MPH]", and "Casey" keywords with 90-minute buffers
- **Night Shifts**: Special handling with full recovery day after
- **Medical Appointments**: Can be blocked by adding to `NO_STUDY_EVENT_KEYWORDS`
- **Family Commitments**: Can be blocked by adding to `NO_STUDY_EVENT_KEYWORDS`


