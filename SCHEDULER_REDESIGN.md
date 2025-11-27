# Scheduler Redesign Plan

## New Scheduling Architecture

### Phase Structure (Sequential Passes)

The new scheduler will implement a topic-based study system with the following sequential passes:

#### PASS 0: Topic Discovery & Consolidation
- Extract all topics from:
  - Live ACE sessions (fixed)
  - Wednesday teaching sessions (fixed)
  - ACE videos (122 total)
- Identify which topics appear in multiple sessions (e.g., Derm in Live + Wednesday)
- For overlapping topics: Only FIRST session gets pre-study; subsequent sessions are revision
- Prioritize Expert-level topics from ACEM guide for early video scheduling

#### PASS 1: Pre-Study Sessions
- For each topic's FIRST appearance, schedule pre-study sessions:
  - Expert topics: 6 hours
  - Other topics: 4 hours
- Scheduled 1-14 days BEFORE the first session for that topic
- Works backward from session date

#### PASS 2: Live ACE Sessions & Wednesday Teaching
- Already fixed in calendar
- These are the "core" sessions that trigger pre-study and revision

#### PASS 3: ACE Videos (4+ per week)
- Schedule ~4 videos minimum per week across all 6 months
- Prioritize Expert-level videos first
- Regular videos after Expert videos covered
- Each video = 2 hours of study
- Total: 122 videos / ~26 weeks = ~4.7 per week

#### PASS 4: Exam Condition Sessions
- Evening before each Wednesday teaching
- 4 hours dedicated to completing exam-style questions under time pressure
- Scheduled 18:00-22:00 or similar evening slot

#### PASS 5: Revision Sessions
- MINIMUM 2 revision sessions per topic after it's been first studied
- Initial revision at 3-10 days (spaced repetition)
- Additional revisions scheduled increasingly dense as exam approaches
- Densified revisions start 28 days before exam date
- Topics that appear in multiple places (A, B, C) only counted once for revision

#### PASS 6: Fill Remaining Capacity (Optional)
- After all core content scheduled, fill with additional optional revisions
- Respect weekly 25-hour cap

### Topic-Tracking System

Create a `TopicStudyPlan` class that tracks:
- Topic name
- Appears in: [live_session_date, wednesday_teaching_date, video_list]
- First study date: min(all appearance dates)
- Pre-study hours required: expert_level ? 6 : 4
- Pre-study status: scheduled / not_scheduled
- Revision sessions needed: 2 minimum + additional based on week
- Current revision sessions: [dates_scheduled]

### Video Scheduling Strategy

1. Extract all ACE videos from HTML with "toga-icon-content-video" marker
2. Link videos to ACEM topics where possible
3. Identify Expert-level videos using ACEM study guide levels
4. Schedule in order:
   - Week 1-2: Expert videos only
   - Week 3-26: Mix Expert and regular, maintaining 4+ per week minimum
5. Ensure all 122 videos scheduled by week 26

### Exam Density Revision

As exam approaches (28 days before = ~January 10 for Feb 7 exam):
- Initial revision count: 2 per topic
- Additional revisions added for final review
- For each topic: 1 additional revision per week in final month
- This creates increasing study density without early-stage pressure

### Key Constraints to Enforce

1. **Conflict Detection:** No overlapping study sessions on same day/time
2. **Weekly Cap:** Max 25 hours per ISO week
3. **Pre-Study Timing:** 1-14 days before first session for a topic
4. **Revision Spacing:** 3-10 days minimum after any session
5. **Video Rate:** Minimum 4 per week, all 122 by exam date
6. **Exam Sessions:** Evening before Wednesday teaching only
7. **Topic Uniqueness:** Each topic pre-studied once, subsequent appearances are revision

## Implementation Order

1. Create `TopicStudyPlan` class in `tasks.py`
2. Create `TopicTracker` class to manage all topics
3. Update `scheduler.py` with new passes
4. Update `create_all_tasks()` to generate all task types
5. Update data extraction to get all video information
6. Test with full schedule generation


