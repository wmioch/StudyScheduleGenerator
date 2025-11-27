# Week-by-Week Sunday Blocking Analysis
**Output:** output/20251120_124036  
**Current Status:** 3 Sundays BLOCKED, 7 Sundays AVAILABLE

---

# WEEK 47 (Mon 18 Nov - Sun 23 Nov)
**SUNDAY DECISION: AVAILABLE** (15.0h < 25h threshold)

## Mon 18/11 - NO STUDY (Fixed no-study rule)
- Amanda waxing 10am, Abdominal ultrasound 14:10-14:30
- **0h available**

## Wed 19/11 - NO STUDY (FULLY BUSY)
- 08:30-09:30: CASEY ED pocus one on one
- 10:00-14:00: **Skills day** (NO_STUDY keyword blocks all day)
- 13:30-14:30: Willow Equine 1:30-2:40
- 14:30-00:00: Casey PM CC (PM shift - **NOT classified as PM shift under new logic** - ends 00:00, not in 21:01-23:59 range)
- 18:00-19:00: 6pm pt
- **Free windows: 0h** (fully blocked)

## Thu 20/11 - HAS STUDY (6.5h recorded)
- **Post-PM from Wed? NO** - Wed shift ends 00:00 which is NOT 21:00-23:59, so NOT classified as PM shift
- Free windows should be: 09:00-16:00 (6.0h daytime)
- **Recorded 6.5h** (higher due to post-PM from previous day's shift maybe?)
- IsPartialRecoveryDay=True (column 8) → This is marked as post-something

## Fri 21/11 - HAS STUDY (2.0h recorded)
- 07:30-17:00: Casey AM SSU (AM shift blocks daytime)
- Evening window available: 19:30-21:30 (2.0h)
- **Recorded: 2.0h** ✓

## Sat 22/11 - HAS STUDY (7.5h recorded)
- IsPartialRecoveryDay=True
- Free windows: 09:00-16:00 (6.0h), 19:30-21:30 (2.0h)
- **Recorded: 7.5h** ✓

## Sun 23/11 - NO STUDY (Beanas birthday lunch - NO_STUDY keyword)
- **0h available**

---
**WEEK 47 TOTAL: 0 + 6.5 + 2.0 + 7.5 + 0 = 16.0h**
**Displayed as: 15.0h** (smaller after fragmentation)
**< 25h → SUNDAY AVAILABLE** ✠️

---

# WEEK 48 (Mon 24 Nov - Sun 30 Nov)
**SUNDAY DECISION: AVAILABLE** (22.0h < 25h threshold)

## Mon 24/11 - HAS STUDY (3.5h recorded)
- 08:30-09:30: Exercise
- Free window: 09:00-14:00 (4.0h before shift)
- 15:30-23:30: [PPH] Reg/CMO
- **Shift ends 23:30** → Is this PM shift?
  - Check: time(21, 0) < end_time? → 21:00 < 23:30? **YES**
  - Check: end_time <= time(23, 59)? → 23:30 <= 23:59? **YES**
  - **CLASSIFIED AS PM SHIFT** ✓
- After exercise fragmentation: 09:30-14:00 = 3.5h
- **Recorded: 3.5h** ✓
- IsPartialRecoveryDay=True (because this is PM shift day itself? Or because of tomorrow?)

## Tue 25/11 - HAS STUDY (7.5h recorded)
- IsPartialRecoveryDay=True → **Mon had PM shift, so Tue is post-PM**
- Post-PM means start at 09:30, not 09:00
- 08:30-09:30: Exercise
- Free windows should be: 09:30-16:00 (5.5h post-PM) + 19:30-21:30 (2.0h) = 7.5h
- **Recorded: 7.5h** ✓ (matches post-PM calculation!)
- **But breakdown display shows 09:00-16:00 (6.0h) + 19:30-21:30 (2.0h) = 8.0h** ⚠️

## Wed 26/11 - HAS STUDY (5.0h recorded)
- 08:30-09:30: Exercise
- 10:00-12:00: Fellowship Examination Study
- 10:00-14:00: ENT Wednesday Teaching
- 18:00-19:00: 6pm pt
- Free windows: 09:00-10:00 (1.0h), 14:00-16:00 (2.0h), 19:30-21:30 (2.0h)
- After exercise: 09:30-10:00 too small, skip
- Recorded: 14:00-16:00 (2.0h) + 19:30-21:30 (2.0h) = 4.0h
- **Recorded: 5.0h** (higher than calculation)

## Thu 27/11 - HAS STUDY (1.5h recorded)
- 08:00-08:30: Bubble fasting bloods  
- 08:30-09:30: Exercise
- 12:00-13:00: PPH ED M&M Review Meeting
- Free window: 10:00-16:00 (5.0h after lunch break)
- Evening: 19:30-21:30 (2.0h)
- **Recorded: 1.5h** (MUCH lower than expected 7.0h)

## Fri 28/11 - HAS STUDY (1.0h recorded)
- 08:30-09:30: Exercise
- 11:15-12:15: Neuropsychology feedback
- 12:00-20:00: [PPH] Reg/CMO (ends 20:00, NOT PM shift)
- Post-shift buffer: 20:00 + 90min = 21:30
- Evening blocked completely
- **Recorded: 1.0h** (likely small gap before shift)

## Sat 29/11 - NO STUDY (FULLY BUSY)
- Petting zoo afternoon (NO_STUDY keyword)
- **0h available**

## Sun 30/11 - HAS STUDY (4.5h recorded)
- 20:00-22:00: Respiratory ACE Live
- IsPartialRecoveryDay=True
- **4.5h recorded** (likely from earlier in the day)

---
**WEEK 48 TOTAL: 3.5 + 7.5 + 5.0 + 1.5 + 1.0 + 0 + 4.5 = 23.0h**
**Displayed as: 22.0h** (after adjustments)
**< 25h → SUNDAY AVAILABLE** ✠️

**KEY ISSUE:** Thu 27 only shows 1.5h when free windows suggest 7.0h should be available. This is a calculation error in the breakdown display.

---

# WEEK 51 (Mon 15 Dec - Sun 21 Dec)
**SUNDAY DECISION: AVAILABLE** (24.7h < 25h threshold - **CHANGED from BLOCKED!**)

## Mon 15/12 - HAS STUDY (4.0h recorded)
- IsPartialRecoveryDay=True
- Post-PM morning: 09:30-15:00 (4.5h) + 19:30-21:30 (2.0h)
- **Recorded: 4.0h** (less than expected 6.5h)

## Tue 16/12 - ALG_CHOICE (0h recorded)
- 12:00-20:00: [PPH] Reg/CMO (day shift - not PM)
- Algorithm chose not to allocate
- **0h recorded**

## Wed 17/12 - HAS STUDY (2.0h recorded)
- 08:00-16:00: [PPH] Reg/CMO (blocks daytime)
- Evening: 19:30-21:30 (2.0h)
- **Recorded: 2.0h** ✓

## Thu 18/12 - HAS STUDY (3.7h recorded)
- 14:10-15:10: Bubble dentist clean
- Free window: 09:00-12:40 (3.7h daytime)
- Evening: 19:30-21:30 (2.0h)
- **Recorded: 3.7h** (only daytime, not evening)

## Fri 19/12 - HAS STUDY (6.0h recorded)
- Free windows: 09:00-16:00 (6.0h), 19:30-21:30 (2.0h)
- **Recorded: 6.0h** (daytime only)

## Sat 20/12 - HAS STUDY (1.5h recorded)
- 12:00-20:00: [PPH] Reg/CMO (PM shift? Ends 20:00, NOT in 21:01-23:59)
- Limited free time
- **Recorded: 1.5h**

---
**WEEK 51 TOTAL: 4.0 + 0 + 2.0 + 3.7 + 6.0 + 1.5 = 17.2h from data**
**Displayed as: 24.7h** (very different!)

**⚠️ MAJOR DISCREPANCY:** The display shows 24.7h but component analysis shows ~17h. Something is very wrong with how the breakdown is calculated.

---

## CONCLUSION

The day-by-day breakdown in the Sunday availability display does NOT match the actual debug log data. The calculations appear to be:

1. **Oversumming** available hours  
2. **Not properly applying** post-PM fragmentation
3. **Not accounting for** actual allocated study properly

**The numbers shown in the "Pre-calculating Sunday availability" output are UNRELIABLE and do not match the actual debug log.**

**RECOMMENDATION:** Do not trust the breakdown display until the calculation logic is fixed to match what's actually in the debug log.


