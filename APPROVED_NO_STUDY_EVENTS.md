# APPROVED NO-STUDY EVENTS LIST

**Status**: Ready for implementation  
**Approved by**: User (Bubble)

---

## Summary

Based on your clarifications, the following events and time periods **BLOCK ALL STUDY**:

### Work & Training (21 keywords configured)
```python
NO_STUDY_EVENT_KEYWORDS = [
    # Your work shifts
    "[PPH]",                    # All day/evening shifts at Princess Park Hospital
    "[MPH]",                    # All shifts at Melbourne Private Hospital
    "Night",                    # Night shift indicator
    
    # Your Casey training rotations
    "Casey",                    # All Casey training sessions (ED, AM, PM, NS IC)
    
    # Your live ACE study sessions (8 sessions - these are YOUR study, not to be blocked)
    "Respiratory",              # Nov 30, 20:00-22:00
    "Cardiology",               # Dec 4, 20:00-22:00
    "First Nations Health",     # Dec 8, 20:00-22:00
    "Resus and Shock",          # Dec 14, 20:00-22:30
    "Geriatrics",               # Jan 7, 20:00-22:00
    "Paediatrics",              # Jan 21, 20:00-22:30
    "Obstets and Gynae",        # Jan 28, 20:00-22:00
    "Immunology",               # Feb 2, 20:00-22:30
    
    # Your medical appointments
    "Abdominal ultrasound",     # Nov 18
    "CASEY ED pocus",           # Nov 19
    "CASEY (cardiac)",          # Jan 28
    
    # Family commitments (you facilitate/attend)
    "Willow Equine",            # When you take Willow to appointments
    "Willow and Sabrina dentist", # Their dental checkup (Jan 15)
    "Neuropsychology feedback", # Your telehealth appointment (Nov 28)
    "Petting zoo",              # Family outing (Nov 29)
    "fasting bloods",           # Caring for Bubble (Nov 27)
    "Bubble dentist",           # Caring for Bubble (Dec 18)
]
```

### Complete No-Study Date Ranges
```python
NO_STUDY_DATE_RANGES = [
    (Jan 2, 2026 - Jan 12, 2026),  # 10-day Holiday period
]
```

---

## Events Explicitly Marked as "Can Ignore" (Study CAN Proceed)

✓ All Amanda's personal appointments (waxing, trainer sessions, dentist, etc.)  
✓ All family birthday events  
✓ EMC roster release meetings  
✓ PPH ED M&M Review Meeting  
✓ PFL Closed notice  
✓ Babysitting Smith  
✓ All other non-blocking calendar events  

---

## Special Fatigue Rules Already Implemented

1. **Night shift days**: NO study at all (not just evening)
2. **Day after night shift**: Full recovery day (NO study)
3. **PM shift days**: No early morning study (restricted windows)

---

## Implementation Status

✓ Configuration added to `config.py`  
✓ Event filtering logic updated in `availability.py`  
✓ Holiday date ranges configured  
✓ All modules tested and importing correctly  

**Ready to run scheduler with these new constraints!**



