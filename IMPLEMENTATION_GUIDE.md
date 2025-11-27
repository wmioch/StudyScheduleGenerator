# Implementation Guide for Revised Scheduler

## Status: Phase 1 Complete - Data Structures Ready

### What's Done

1. ✅ **VIDEO_MAPPING.md** - Complete intelligent mapping of all 122 ACE videos to:
   - 8 Live ACE Sessions
   - ~20 Wednesday Teaching topics
   - Expert-level classification
   - Overlap identification

2. ✅ **TopicStudyPlan & TopicTracker Classes** in `tasks.py`
   - Tracks each topic across all appearances (live, wednesday, videos)
   - Identifies first study date for pre-study scheduling
   - Manages revision session tracking
   - Distinguishes Expert vs. non-Expert topics

### What Needs to Be Implemented

#### Phase 2: New Scheduler Multi-Pass Algorithm

The new `scheduler.py` will implement 6 passes:

**Pass 0: Topic Discovery & Consolidation**
- Build TopicTracker from config (live sessions, wednesday teaching, videos)
- Identify overlaps (e.g., topic in live session + wednesday teaching + videos)
- Determine first study date per topic
- Classify topics as Expert or not

**Pass 1: Pre-Study Sessions (1-14 days before first session)**
- For each topic that needs pre-study:
  - If first appearance is at a Wednesday teaching:
    - Schedule 4-6 hours pre-study (various days before)
    - PLUS 2-hour exam condition session evening before Wednesday
  - If first appearance is a live session or video:
    - Schedule 4-6 hours pre-study in the 1-14 days before
- Generate PreStudyTask instances for scheduler
- Mark topics as pre-study-scheduled

**Pass 2: Live ACE Sessions & Wednesday Teaching**
- These are FIXED from calendar/config
- No new scheduling needed (already done)
- Used as anchor points for revision

**Pass 3: ACE Videos (4+ per week, Expert priority)**
- Goal: All 122 videos by exam date (26 weeks)
- Strategy:
  1. Calculate videos needed per week: 122 / 26 ≈ 4.7 (use 4+ minimum)
  2. Create schedule with minimum 4 videos/week
  3. Prioritize Expert videos first (especially early weeks)
  4. Interleave with topic pre-study to align with live sessions
  5. Generate ACEVideoTask instances
- Each video = 1 task = 2 hours

**Pass 4: Exam Condition Sessions**
- Evening before each Wednesday teaching
- 2 hours dedicated to exam-style questions
- Topics that already studied (live session before) = pure revision
- Topics not yet studied = first opportunity to practice under exam conditions
- Generate ExamConditionTask instances

**Pass 5: Revision Sessions (Minimum 2 per topic)**
- For each topic with first study date:
  - Schedule minimum 2 spaced revision sessions:
    - Session 1: 3-10 days after first study
    - Session 2: Additional spacing for spaced repetition
  - Additional revisions added as exam approaches (28 days before)
- Generate RevisionTask instances
- Increasing frequency toward exam date

**Pass 6: Final Review & Optimization (Optional)**
- Fill remaining capacity
- Add additional high-yield revisions
- Optimize schedule for weekly 25-hour target

---

## New Task Types Needed

### In `tasks.py`, add to `TaskType` enum:

```python
class TaskType(Enum):
    # ... existing ...
    PRE_STUDY = "pre_study"           # 4-6 hours before first study of topic
    ACE_VIDEO = "ace_video"           # 2 hours per video
    EXAM_CONDITION = "exam_condition" # 2 hours evening before Wednesday
    REVISION = "revision"             # 2 hours revision session (replaces old R1)
```

### New Task Classes:

```python
class PreStudyTask(StudyTask):
    """Pre-study before first session for a topic"""
    def __init__(self, topic_name: str, first_session_date: date, hours: float):
        # Pre-study scheduled 1-14 days before first_session_date

class ACEVideoTask(StudyTask):
    """Study of a single ACE video"""
    def __init__(self, topic_name: str, video_title: str, priority: int):
        # 2 hours per video
        # priority determines scheduling order (Expert=1, High=2, etc.)

class ExamConditionTask(StudyTask):
    """Exam-condition practice session"""
    def __init__(self, topic_name: str, wednesday_date: date):
        # 2 hours evening before wednesday_date

class RevisionTask(StudyTask):
    """Spaced repetition revision"""
    def __init__(self, topic_name: str, earliest_date: date, latest_date: date, density_level: int):
        # 2 hours per session
        # Can be scheduled multiple times for same topic
```

---

## Key Scheduling Rules

### Conflict Prevention
- No two sessions same date/time
- Weekly maximum: 25 hours
- Respect existing calendar events (work, shifts, etc.)

### Pre-Study Timing
- Must be 1-14 days BEFORE first session for that topic
- If first session is Wednesday: pre-study any time before + exam session evening before
- If first session is live/video: pre-study in the 1-14 window before

### Video Distribution
- Minimum 4 per week across 26 weeks
- All 122 videos by exam date (week 26)
- Prioritize Expert videos (56% of total)
- Interleave to support topic pre-study (e.g., schedule Cardio videos before Cardio live session)

### Revision Density
- Base: 2 revisions per topic (spaced 3-10 days apart)
- Intensive: Additional revisions in final 28 days
- Topics with multiple appearances (live + wednesday + video): Track separately but study pre-study only once

### Exam Condition Sessions
- Evening before Wednesday teaching only
- 2 hours
- Mandatory for any Wednesday teaching that first studies a topic (after pre-study)
- Optional for repeated topics (good practice)

---

## Implementation Sequence

1. **Add new TaskType enums** to `tasks.py`
2. **Add new Task classes** to `tasks.py`
3. **Update config.py** with additional constants if needed
4. **Refactor scheduler.py:**
   - Remove old Pass 0-4 structure
   - Implement Pass 0: Topic Discovery
   - Implement Pass 1-5 as specified above
5. **Create video scheduling helper functions:**
   - Calculate weekly video quota
   - Determine video priority order (Expert first)
   - Distribute videos evenly with priority consideration
6. **Create revision scheduling helper functions:**
   - Generate revision schedule per topic
   - Apply density rules for final 28 days
7. **Update main.py** to use TopicTracker
8. **Test & Debug**

---

## Testing Strategy

After implementation:

1. **Count Check:** Verify all 122 videos are scheduled
2. **Pre-Study Check:** All topics have pre-study 1-14 days before first session
3. **Revision Check:** Each topic has 2+ revision sessions
4. **Exam Condition Check:** Wednesday teachings have evening sessions before
5. **Overlap Check:** No overlapping sessions
6. **Weekly Check:** No week exceeds 25 hours
7. **Coverage Check:** All topics have at least one study session before exam

---

## Files to Modify

1. `tasks.py` - Add new classes (TopicStudyPlan, TopicTracker, new Task types) ✅ DONE
2. `config.py` - Add constants for pre-study hours, revision scheduling ✅ DONE
3. `scheduler.py` - Complete rewrite of multi-pass algorithm
4. `data_parsers.py` - Enhanced video extraction ✅ DONE
5. `main.py` - Initialize TopicTracker, pass to scheduler
6. `output_generator.py` - Update debug log format if needed

---

## VIDEO MAPPING REFERENCE

From `VIDEO_MAPPING.md`:

| Category | Count | Examples |
|----------|-------|----------|
| Prerequisite | 4 | Exam strategy, Syllabus, Tips |
| Expert Airway/RSI | 8 | Airway 1-8 |
| Expert Respiratory | 7 | Resp 1-8 |
| Expert Cardiology | 12 | CVS 1-11 + Pacemakers |
| Expert Toxicology | 10 | Tox 1-10 |
| Expert Resuscitation | 5 | Resus 1-5 |
| Expert Neuro | 6 | Neuro 1,2,3,5,7,8 |
| Expert Trauma | 8 | Trauma 2-9 |
| Expert Paediatrics | 10 | Paeds 1,3,4,5,7,8,9,10,11,12 |
| ID | 5 | ID 1-4, 6 |
| Obstetrics/Gyn | 5 | Obs 2-6 |
| Renal | 5 | Renal 1-5 |
| Ortho | 4 | Hip, Ortho 1,2,4 |
| Gen Surg | 4 | Surgery 1,2,4,5 |
| Haem/Onc | 4 | HaemOnc 1-4 |
| Rheum/Derm | 2 | SCARs, Purpura |
| Opthal | 3 | Opthal 1,2,4 |
| Endo | 4 | Endo 1-4 |
| Immunology | 3 | Immunology videos |
| Admin | 3 | Admin 1-3 |
| Psych | 3 | Psych 1-3 |
| OSCE | 2 | OSCE Intro, Pearls |
| **TOTAL** | **~122** | |

**Expert videos: ~68 (56%)**



