# Study Schedule - Event Classification Summary

## Overview
This document clarifies which calendar events block study time and which can be ignored.

You are **Bubble**, and your calendar contains events from multiple sources:
- Your primary Google Calendar (work, training, medical appointments, personal commitments)
- Amanda's Google Calendar (your partner - her personal appointments, family events)
- Deputy roster (your work shifts)

---

## EVENTS THAT BLOCK STUDY (Cannot Schedule Study During These Times)

### Your Work Shifts
- **All [PPH] Reg/CMO shifts** - Block entire shift time + 90min pre-buffer, 60min post-buffer
- **All [MPH] Night Shifts** - Block entire shift time + recovery period next day (full no-study day)
- **Special rule**: Night shift days have NO STUDY at all

### Your Training & Education
- **Casey training sessions**: All Casey ED, AM, PM, NS IC rotations
- **CASEY cardiac** one-to-one training (Jan 28, 09:00-10:00)
- **Your live ACE study sessions**:
  - Respiratory (Nov 30, 20:00-22:00)
  - Cardiology (Dec 4, 20:00-22:00)
  - First Nations Health (Dec 8, 20:00-22:00)
  - Resus and Shock (Dec 14, 20:00-22:30)
  - Geriatrics (Jan 7, 20:00-22:00)
  - Paediatrics (Jan 21, 20:00-22:30)
  - Obstetrics and Gynaecology (Jan 28, 20:00-22:00)
  - Immunology (Feb 2, 20:00-22:30)

### Your Medical Appointments
- Abdominal ultrasound (Nov 18, 14:10-15:10)
- CASEY ED pocus one on one (Nov 19, 08:30-09:30)

### Family Commitments (You Must Attend/Facilitate)
- **Willow Equine appointments** (you take Willow):
  - Nov 19 (13:30-14:30)
  - Dec 3 (13:30-14:30)
  - Dec 17 (13:30-14:30)
  - Dec 31 (13:30-14:30)
  - Jan 14 (13:30-14:30)
  - Jan 28 (13:30-14:30)

- **Willow and Sabrina dentist checkup** (Jan 15, 15:40-16:40)

- **Neuropsychology feedback telehealth** (Nov 28, 11:15-12:15) - Your personal appointment

- **Petting zoo afternoon outing** (Nov 29, all afternoon)

- **Bubble fasting bloods appointment** (Nov 27, 08:00-08:30) - Caring for Bubble (yourself)

- **Bubble dentist clean** (Dec 18, 14:10-15:10) - Caring for Bubble (yourself)

### Complete No-Study Periods
- **10-day Holiday** (Jan 2 - Jan 12, 2026)

---

## EVENTS THAT DO NOT BLOCK STUDY (Can Ignore)

### Amanda's Personal Appointments (Ignore)
- All 6pm pt sessions (Amanda's personal training)
- All Amanda waxing appointments
- All Willow Equine where NOT taking Willow
- Amanda nutritionist appointment (Jan 16)
- Amanda dentist appointments

### Family Events (Ignore)
- All birthday events (Wendy, Helen, Beana, George, Ross, Barrie, Kate, Lacey, Felix, Sienna, Drew, Colette)
- Year 12 valedictory dinner
- DSC student free day
- Bubble annual leave
- Public schools first day
- Bubble and Amanda anniversaries
- Wedding anniversary (Dec 10)
- VCE results out
- Barries birthday

### Your Administrative Meetings (Can Study)
- EMC roster release meetings
- PPH ED M&M Review Meeting

### Miscellaneous (Ignore)
- PFL Closed (closure notice only, not applicable)
- Babysitting Smith appointments

---

## IMPLEMENTATION IN CODE

The configuration is now stored in `config.py`:

```python
NO_STUDY_EVENT_KEYWORDS = [
    "[PPH]",                    # Work shifts
    "[MPH]",                    # Night shifts
    "Casey",                    # Training
    "Respiratory",              # Live ACE
    "Cardiology",               # Live ACE
    "First Nations Health",     # Live ACE
    "Resus and Shock",          # Live ACE
    "Geriatrics",               # Live ACE
    "Paediatrics",              # Live ACE
    "Obstets and Gynae",        # Live ACE
    "Immunology",               # Live ACE
    "Abdominal ultrasound",     # Medical
    "CASEY ED pocus",           # Medical
    "CASEY (cardiac)",          # Medical
    "Willow Equine",            # Family
    "Willow and Sabrina dentist",
    "Neuropsychology feedback",
    "Petting zoo",
    "fasting bloods",
    "Bubble dentist",
]

NO_STUDY_DATE_RANGES = [
    (datetime(2026, 1, 2, tzinfo=TZ).date(), 
     datetime(2026, 1, 12, tzinfo=TZ).date()),
]
```

The `availability.py` now filters events using these keywords - only events matching these keywords will block study time.

---

## Key Decisions Made

1. **Night shifts**: Entire day blocked from study (no evening sessions even)
2. **Day after night shift**: Full recovery day (no study at all)
3. **Live ACE sessions**: Must block these times for study (they are your study sessions)
4. **Family commitments**: Only YOUR personal commitments block study, not Amanda's or other family members' general events
5. **Holiday period**: Jan 2-12 is completely blocked (10 consecutive days)



