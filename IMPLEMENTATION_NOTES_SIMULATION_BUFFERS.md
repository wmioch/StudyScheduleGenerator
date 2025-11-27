# Implementation Notes: Simulation Appointment Buffers

## What Was Implemented

Added automatic detection and buffering for simulation appointments in the Study Schedule Generator. When appointments labeled "Sim" or "Simulation" appear in your calendar, the system now automatically:

1. **Recognizes** them as in-person work events
2. **Applies 90-minute buffers** before and after (1.5 hours for travel and preparation)
3. **Blocks study time** for the entire duration (buffers + appointment)
4. **Excludes them** from scheduling study sessions

## Files Modified

### 1. `config.py`
- **Added configuration constants:**
  - `SIMULATION_KEYWORDS = ["Sim", "Simulation"]` - Keywords to detect simulation appointments
  - `SIMULATION_BUFFER_MINUTES = 90` - Buffer duration in minutes

- **Added new function:**
  - `is_simulation_appointment(event_summary, event_start, event_end)` - Detects if an event is a simulation appointment

- **Updated list:**
  - Added "Sim" and "Simulation" to `NO_STUDY_EVENT_KEYWORDS` to ensure they block study time

### 2. `availability.py`
- **Modified `calculate_busy_intervals()` function:**
  - Added check for simulation appointments: `is_simulation = config.is_simulation_appointment(event.title, event.start, event.end)`
  - Updated buffer logic to use 90-minute buffers for simulation appointments (same as work shifts)
  - Unified buffer handling for both shift-based and simulation-based appointments

### 3. `test_logic.py`
- **Enhanced test_shift_detection():**
  - Added Test 5: Detection of "Sim" keyword (returns True)
  - Added Test 6: Detection of "Simulation" keyword (returns True)
  - Added Test 7: Regular appointments not flagged as simulation (returns False)

- **Enhanced test_availability():**
  - Added simulation event to test data
  - Added Test 4: Verification that simulation events are registered
  - Added Test 4b: Verification of busy interval count
  - Added Test 4c: Verification of buffer time blocking (12:30-17:30 for 14:00-16:00 appointment)

### 4. `SIMULATION_APPOINTMENT_BUFFERS.md` (New)
- Comprehensive documentation for the feature
- Usage examples
- Configuration instructions
- Testing information

## How It Works

### Detection Flow
```
Event Title → Contains "Sim" or "Simulation"? 
   ↓ YES
Check if all-day event?
   ↓ NO (real appointment)
Mark for 90-minute buffering
   ↓
Block study time: [appointment - 90min, appointment + 90min]
```

### Buffer Application Example
**Event:** "Sim - Trauma" from 14:00-16:00

**Blocked time:**
- 12:30-14:00 (pre-buffer: 90 minutes before)
- 14:00-16:00 (appointment itself)
- 16:00-17:30 (post-buffer: 90 minutes after)
- **Total: 5 hours blocked**

### Integration with Scheduler
The blocked time is treated identically to work shifts:
1. Included in daily busy intervals
2. Subtracted from available study windows
3. Reduces available hours for that day
4. Impacts weekly hour calculations

## Testing Results

All tests pass successfully:

```
=== Testing Shift Detection ===
✓ Test 5 - 'Sim - Trauma' 14:00-16:00: True (expected True)
✓ Test 6 - 'Simulation Practice' 10:30-12:30: True (expected True)
✓ Test 7 - 'Meeting with supervisor' 15:00-16:00: False (expected False)

=== Testing Availability Calculation ===
✓ Simulation events detected and registered
✓ Pre-buffer blocking verified (12:30 blocked)
✓ Appointment blocking verified (14:00, 16:00 blocked)
✓ Overall busy intervals calculated correctly
```

## Backward Compatibility

- No breaking changes to existing functionality
- Works alongside existing shift detection (night shifts, PM shifts)
- Uses same buffer mechanism as work shifts
- All existing tests continue to pass

## Future Enhancements

Possible enhancements if needed:
1. Configurable buffer durations per event type
2. Different buffer times for pre vs. post appointment
3. Variable buffers based on event title patterns (e.g., "Local Sim" vs "Simulation")
4. Integration with location data to estimate travel times
5. Different recovery periods (similar to post-night shifts)

## Usage

No special setup required! Simply:
1. Add simulation appointments to your Google Calendar
2. Include "Sim" or "Simulation" in the event title
3. Run the generator
4. The scheduler will automatically account for the 90-minute buffers

Example calendar events:
- "Sim - Trauma"
- "Simulation Practice Session"
- "AM Sim: Resuscitation"
- "Clinical Simulation"


