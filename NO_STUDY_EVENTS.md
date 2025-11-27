# NO-STUDY EVENTS (Block all study during these times)

## YOUR WORK SHIFTS (Deputy)
- All [PPH] Reg/CMO shifts
- All [MPH] shifts (Night shifts)

## YOUR TRAINING/EDUCATION
- All Casey training sessions (ED, AM, PM, NS IC)
- CASEY cardiac training
- Your live ACE study sessions (Respiratory, Cardiology, First Nations Health, Resus & Shock, Geriatrics, Paediatrics, Obstets & Gynae, Immunology)

## YOUR MEDICAL APPOINTMENTS
- Abdominal ultrasound (2025-11-18)
- CASEY ED pocus one on one (2025-11-19)

## FAMILY COMMITMENTS (You must attend/facilitate)
- Willow Equine appointments (when you take Willow)
  - 2025-11-19 (13:30-14:30)
  - 2025-12-03 (13:30-14:30)
  - 2025-12-17 (13:30-14:30)
  - 2025-12-31 (13:30-14:30)
  - 2026-01-14 (13:30-14:30)
  - 2026-01-28 (13:30-14:30)

- Willow and Sabrina dentist checkup (2026-01-15, 15:40-16:40)

- Neuropsychology feedback telehealth (2025-11-28, 11:15-12:15)

- Petting zoo afternoon (2025-11-29, all day/afternoon)

- Bubble fasting bloods appointment (2025-11-27, 08:00-08:30)

- Bubble dentist clean (2025-12-18, 14:10-15:10)

## HOLIDAY PERIOD (Block entire period)
- 2026-01-02 to 2026-01-12 (10-day Holiday)

---

# AVAILABLE FOR STUDY (Do NOT block)

## Events to IGNORE (not your commitments)
- All Amanda waxing appointments
- All 6pm pt (Amanda's personal training)
- All babysitting Smith appointments
- All birthday events
- Year 12 valedictory dinner
- DSC student free day
- Bubble annual leave
- Public schools first day
- Bubble and Amanda anniversaries
- EMC roster release meetings
- PPH ED M&M Review Meeting
- VCE results out
- PFL Closed (ignore this closure notice)
- All family birthdays
- All other family/non-attending events

---

# FINAL NO-STUDY EVENTS CONFIGURATION

```python
# Events that completely block study time (match by keyword/title)
NO_STUDY_KEYWORDS = [
    # Your work shifts
    "[PPH]",
    "[MPH]",
    "Night",
    
    # Your training
    "Casey",  # All Casey training
    "Respiratory",  # Live ACE sessions
    "Cardiology",  # Live ACE sessions
    "First Nations Health",  # Live ACE sessions
    "Resus and Shock",  # Live ACE sessions
    "Geriatrics",  # Live ACE sessions
    "Paediatrics",  # Live ACE sessions
    "Obstets and Gynae",  # Live ACE sessions
    "Immunology",  # Live ACE sessions
    
    # Your medical
    "Abdominal ultrasound",
    "CASEY ED pocus",
    "CASEY (cardiac)",
    
    # Your family commitments
    "Willow Equine",  # When you take her
    "Willow and Sabrina dentist",  # Their checkup
    "Neuropsychology feedback",  # Your telehealth
    "Petting zoo",  # Family outing
    "fasting bloods",  # Caring for Bubble
    "Bubble dentist",  # Caring for Bubble
]

# Fixed date ranges to block (holidays, no-work periods)
NO_STUDY_DATES = [
    ("2026-01-02", "2026-01-12"),  # 10-day Holiday period
]
```



