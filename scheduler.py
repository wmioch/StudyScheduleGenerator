"""
Multi-pass scheduling algorithm for study task allocation.

Implements the new 8-pass scheduling process:
-1. Exercise sessions (highest priority - physical health paramount!)
   - Mon/Wed/Fri: 1-hour strength training
   - Tue/Thu: 30-minute cardio
0. Pre-Study for LIVE ACE sessions (tight deadlines, 4-6h each - some sessions very close)
1. Foundational content (Resuscitation, Toxicology - 20h each, mandatory - can be scheduled anytime, prioritized early)
2. Revision for LIVE ACE sessions (spaced 7+ days apart)
3. Exam Condition Sessions (evening before Wednesday teaching)
4. Pre-Study for Wednesday teaching sessions
5. Revision for Wednesday teaching sessions
6. ACE Video scheduling (each video with its own prestudy→video→revision cycle)
"""

from datetime import date, timedelta, time
from typing import List, Dict, Tuple, Set
import collections

import config
from availability import DayAvailability, calculate_window_duration
from tasks import (
    StudyTask, TaskType, TopicTracker, TopicStudyPlan,
    PreStudyTask, ACEVideoTask, ExamConditionTask, RevisionTask
)


class ScheduleResult:
    """Result of scheduling with statistics"""
    
    def __init__(self):
        self.total_hours_allocated = 0.0
        self.tasks_allocated = {}  # task_id -> hours_allocated
        self.incomplete_tasks = []
        self.days_with_study = 0
        self.week_hours = collections.defaultdict(float)  # (year, week) -> hours


def _has_time_conflict(day_avail: DayAvailability, start_time: time, 
                      end_time: time) -> bool:
    """Check if a time window conflicts with existing study events on that day."""
    for event in day_avail.study_events:
        event_start = event['start_time']
        event_end = event['end_time']
        
        if start_time < event_end and end_time > event_start:
            return True
    
    return False


def _add_minutes(t: time, minutes: int) -> time:
    """Add minutes to a time object"""
    total_minutes = t.hour * 60 + t.minute + minutes
    total_minutes = min(total_minutes, 24 * 60 - 1)
    return time(total_minutes // 60, total_minutes % 60)


def _calculate_weekly_availability_excluding_sundays(
    availability: Dict[date, DayAvailability], 
    sorted_dates: List[date],
    debug_log: List[str] = None
) -> Dict[Tuple[int, int], Tuple[float, Dict]]:
    """
    Calculate available STUDY hours per week, excluding Sundays.
    
    For each ISO week, sum up study hours available Mon-Sat.
    This uses FREE_WINDOWS (already calculated with busy intervals subtracted).
    Subtracts exercise time and applies post-shift buffers.
    
    Returns dict of (year, week) -> (total_hours, day_breakdown_dict)
    where day_breakdown_dict maps date -> list of windows and their durations
    """
    if debug_log is None:
        debug_log = []
    
    weekly_data = collections.defaultdict(lambda: {'hours': 0.0, 'days': {}})
    
    for target_date in sorted_dates:
        day_avail = availability[target_date]
        
        # Skip Sundays
        if target_date.weekday() == 6:  # 6 = Sunday
            continue
        
        # Skip if day already marked as no-study for fixed reasons
        if day_avail.is_fixed_no_study:
            continue
        
        year, week, _ = target_date.isocalendar()
        week_key = (year, week)
        
        # Use FREE_WINDOWS (which already accounts for busy intervals and post-shift buffers)
        free_windows = day_avail.free_windows
        
        # Get existing study events for this day (includes exercise)
        study_events_today = day_avail.study_events
        
        # Sum study hours available in those windows
        # FILTER: Only count windows of 1+ hour (sub-1-hour blocks aren't useful)
        # Also fragment windows by exercise time
        day_windows = []
        day_total = 0.0
        
        for window_start, window_end in free_windows:
            # Get all exercise events that overlap this window
            exercise_blocks = []
            for event in study_events_today:
                if 'exercise' in event.get('title', '').lower():
                    event_start = event['start_time']
                    event_end = event['end_time']
                    # If exercise overlaps this window, add it to blocks to remove
                    if event_start < window_end and event_end > window_start:
                        # Clamp to window boundaries
                        overlap_start = max(event_start, window_start)
                        overlap_end = min(event_end, window_end)
                        exercise_blocks.append((overlap_start, overlap_end))
            
            # Fragment the window by exercise blocks
            if not exercise_blocks:
                # No exercise - use entire window
                fragments = [(window_start, window_end)]
            else:
                # Sort exercise blocks and fragment
                exercise_blocks.sort()
                fragments = []
                current = window_start
                for ex_start, ex_end in exercise_blocks:
                    if current < ex_start:
                        fragments.append((current, ex_start))
                    current = max(current, ex_end)
                if current < window_end:
                    fragments.append((current, window_end))
            
            # Add fragments that are >= 1 hour
            for frag_start, frag_end in fragments:
                duration = calculate_window_duration(frag_start, frag_end)
                
                # Skip fragments under 1 hour
                if duration < 1.0:
                    continue
                
                day_windows.append({
                    'start': frag_start.strftime('%H:%M'),
                    'end': frag_end.strftime('%H:%M'),
                    'duration': duration
                })
                day_total += duration
                weekly_data[week_key]['hours'] += duration
        
        # Store day breakdown (always store, even if 0h)
        day_name = target_date.strftime('%a')
        weekly_data[week_key]['days'][target_date.strftime('%d/%m/%y')] = {
            'day_name': day_name,
            'total': day_total,
            'windows': day_windows
        }
    
    # Convert to tuple format for return
    result = {}
    for week_key, data in weekly_data.items():
        result[week_key] = (data['hours'], data['days'])
    
    return result


def schedule_tasks(availability: Dict[date, DayAvailability],
                  topic_tracker: TopicTracker = None,
                  debug_log: List[str] = None) -> ScheduleResult:
    """
    Main scheduling function implementing the 7-pass algorithm.
    
    Args:
        availability: Dict of date -> DayAvailability
        topic_tracker: TopicTracker for all topics and content
        debug_log: List for debug messages
    
    Returns:
        ScheduleResult with allocation details
    """
    result = ScheduleResult()
    
    if debug_log is None:
        debug_log = []
    
    print("\n=== Multi-Pass Study Scheduling (8-Pass) ===\n")
    
    # Initialize tracking
    week_hours = collections.defaultdict(float)
    sorted_dates = sorted(availability.keys())
    tasks_to_allocate = []
    
    if topic_tracker is None:
        topic_tracker = TopicTracker()
    
    # =========================================================================
    # PASS -1: Exercise sessions (HIGHEST PRIORITY - physical health paramount!)
    # =========================================================================
    print("Pass -1: Exercise sessions (physical health - HIGHEST PRIORITY)...")
    _schedule_exercise_sessions(sorted_dates, availability, week_hours, result, debug_log)
    print("  [OK] Exercise sessions scheduled\n")
    
    # =========================================================================
    # POST-EXERCISE: Sunday Preservation (now that exercise is scheduled)
    # =========================================================================
    print("Post-calculating Sunday availability (accounting for exercise)...\n")
    weekly_availability = _calculate_weekly_availability_excluding_sundays(
        availability, sorted_dates, debug_log
    )
    
    # Block Sundays where the week can reach 25h without them
    sundays_blocked = 0
    sundays_available = 0
    for target_date in sorted_dates:
        if target_date.weekday() != 6:  # Not a Sunday
            continue
        
        year, week, _ = target_date.isocalendar()
        week_key = (year, week)
        
        if week_key not in weekly_availability:
            continue
        
        available_hours, day_breakdown = weekly_availability[week_key]
        
        if available_hours >= 25.0:
            # This week can reach target without Sunday - block it
            availability[target_date].is_fixed_no_study = True
            debug_log.append(f"SUNDAY BLOCKED: {target_date} - Week {year}W{week} has {available_hours:.1f}h Mon-Sat")
            print(f"  [BLOCKED] {target_date} (Week {week}: {available_hours:.1f}h Mon-Sat >= 25h target)")
            
            # Show detailed breakdown
            for date_str, day_info in sorted(day_breakdown.items()):
                windows_str = "; ".join([f"{w['start']}-{w['end']} ({w['duration']:.1f}h)" 
                                        for w in day_info['windows']])
                print(f"    {day_info['day_name']:3s} {date_str}: {windows_str}")
            
            sundays_blocked += 1
        else:
            # This week needs Sunday to reach target
            debug_log.append(f"SUNDAY AVAILABLE: {target_date} - Week {year}W{week} only has {available_hours:.1f}h Mon-Sat")
            print(f"  [AVAILABLE] {target_date} (Week {week}: {available_hours:.1f}h Mon-Sat < 25h target)")
            
            # Show detailed breakdown
            for date_str, day_info in sorted(day_breakdown.items()):
                windows_str = "; ".join([f"{w['start']}-{w['end']} ({w['duration']:.1f}h)" 
                                        for w in day_info['windows']])
                print(f"    {day_info['day_name']:3s} {date_str}: {windows_str}")
            
            sundays_available += 1
    
    print(f"\nSunday Preservation: {sundays_blocked} blocked, {sundays_available} available\n")
    
    # =========================================================================
    # PASS 0: Pre-Study for LIVE ACE sessions (HIGHEST PRIORITY - some sessions very close)
    # =========================================================================
    print("Pass 0: Pre-study for LIVE ACE sessions...")
    pass0_tasks = []
    
    for topic_plan in topic_tracker.get_all_topics():
        # Only process if this topic has a live session
        if topic_plan.appearances['live_session'] is not None:
            # Skip if pre-study already completed
            if topic_tracker.is_component_complete('Live ACE', topic_plan.topic_name, 'prestudy',
                                                  topic_plan.appearances['live_session']):
                if debug_log:
                    debug_log.append(f"  [SKIP] Pre-study for {topic_plan.topic_name}: already completed")
                continue
            
            live_date = topic_plan.appearances['live_session']
            hours = config.PRE_STUDY_HOURS_EXPERT if topic_plan.is_expert else config.PRE_STUDY_HOURS_OTHER
            task = PreStudyTask(topic_plan.topic_name, live_date, hours, 
                               session_type="Live ACE")
            pass0_tasks.append(task)
    
    tasks_to_allocate.extend(pass0_tasks)
    print(f"  [+] Created {len(pass0_tasks)} pre-study tasks for LIVE sessions")
    
    # =========================================================================
    # PASS 1: Foundational content (mandatory - can be scheduled anytime, prioritized early)
    # =========================================================================
    print("Pass 1: Foundational content (mandatory)...")
    pass1_tasks = []
    
    for topic in config.FOUNDATIONAL_TOPICS:
        # Skip if already completed
        if topic_tracker.is_component_complete('Foundational', topic, 'main'):
            if debug_log:
                debug_log.append(f"  [SKIP] Foundational {topic}: already completed")
            continue
        
        topic_plan = topic_tracker.get_or_create_topic(topic, is_expert=True)
        # Foundational study can be scheduled anytime (no 7-day limit), but prioritized early
        # Set deadline to END_DATE so it can be scheduled anytime, but priority ensures early scheduling
        if sorted_dates:
            task = PreStudyTask(topic, config.END_DATE, 
                               config.FOUNDATIONAL_HOURS_PER_TOPIC,
                               session_type="Foundational")
            pass1_tasks.append(task)
    
    tasks_to_allocate.extend(pass1_tasks)
    print(f"  [+] Created {len(pass1_tasks)} foundational study tasks (20h each)")
    
    # =========================================================================
    # PASS 2: Revision for LIVE ACE sessions
    # =========================================================================
    print("Pass 2: Revision sessions for LIVE ACE sessions...")
    pass2_tasks = []
    
    for topic_plan in topic_tracker.get_all_topics():
        if topic_plan.appearances['live_session'] is not None:
            live_date = topic_plan.appearances['live_session']
            # Schedule minimum 2 revision sessions, spaced out (7+ days apart)
            for rev_num in range(config.REVISION_SESSIONS_PER_TOPIC):
                # Check which revisions are already complete
                component_name = 'r1' if rev_num == 0 else 'r2'
                if topic_tracker.is_component_complete('Live ACE', topic_plan.topic_name, component_name, live_date):
                    if debug_log:
                        debug_log.append(f"  [SKIP] {component_name.upper()} Revision for {topic_plan.topic_name}: already completed")
                    continue
                
                earliest = live_date + timedelta(days=config.R1_REVISION_EARLIEST_DAYS + (rev_num * 7))
                latest = min(
                    live_date + timedelta(days=config.R1_REVISION_LATEST_DAYS + (rev_num * 7)),
                    config.END_DATE - timedelta(days=1)
                )
                task = RevisionTask(topic_plan.topic_name, earliest, latest, 1, 
                                   session_type="Live ACE")
                pass2_tasks.append(task)
    
    tasks_to_allocate.extend(pass2_tasks)
    print(f"  [+] Created {len(pass2_tasks)} revision tasks for LIVE sessions")
    
    # =========================================================================
    # PASS 3: Exam Condition Sessions (evening before Wednesday teaching)
    # =========================================================================
    print("Pass 3: Exam condition sessions...")
    pass3_tasks = []
    
    for topic_plan in topic_tracker.get_all_topics():
        if topic_plan.appearances['wednesday_teaching'] is not None:
            wed_date = topic_plan.appearances['wednesday_teaching']
            
            # Skip if already completed
            if topic_tracker.is_component_complete('Wednesday Teaching', topic_plan.topic_name, 'main', wed_date):
                if debug_log:
                    debug_log.append(f"  [SKIP] Exam Condition for {topic_plan.topic_name}: already completed")
                continue
            
            task = ExamConditionTask(topic_plan.topic_name, wed_date)
            pass3_tasks.append(task)
    
    tasks_to_allocate.extend(pass3_tasks)
    print(f"  [+] Created {len(pass3_tasks)} exam condition tasks")
    
    # =========================================================================
    # PASS 4: Pre-Study for Wednesday teaching sessions
    # =========================================================================
    print("Pass 4: Pre-study for Wednesday teaching...")
    pass4_tasks = []
    
    for topic_plan in topic_tracker.get_all_topics():
        # Only process if this topic has Wednesday teaching but NO live session
        # (if it has a live session, prestudy is already handled in Pass 1)
        if (topic_plan.appearances['wednesday_teaching'] is not None and
            topic_plan.appearances['live_session'] is None):
            wed_date = topic_plan.appearances['wednesday_teaching']
            
            # Skip if pre-study already completed
            if topic_tracker.is_component_complete('Wednesday Teaching', topic_plan.topic_name, 'prestudy', wed_date):
                if debug_log:
                    debug_log.append(f"  [SKIP] Pre-study for {topic_plan.topic_name}: already completed")
                continue
            
            hours = config.PRE_STUDY_HOURS_EXPERT if topic_plan.is_expert else config.PRE_STUDY_HOURS_OTHER
            task = PreStudyTask(topic_plan.topic_name, wed_date, hours, 
                               session_type="Wednesday Teaching")
            pass4_tasks.append(task)
    
    tasks_to_allocate.extend(pass4_tasks)
    print(f"  [+] Created {len(pass4_tasks)} pre-study tasks for Wednesday teaching")
    
    # =========================================================================
    # PASS 5: Revision for Wednesday teaching sessions
    # =========================================================================
    print("Pass 5: Revision sessions for Wednesday teaching...")
    pass5_tasks = []
    
    for topic_plan in topic_tracker.get_all_topics():
        if topic_plan.appearances['wednesday_teaching'] is not None:
            wed_date = topic_plan.appearances['wednesday_teaching']
            # Schedule minimum 2 revision sessions, spaced out (7+ days apart)
            for rev_num in range(config.REVISION_SESSIONS_PER_TOPIC):
                # Check which revisions are already complete
                component_name = 'r1' if rev_num == 0 else 'r2'
                if topic_tracker.is_component_complete('Wednesday Teaching', topic_plan.topic_name, component_name, wed_date):
                    if debug_log:
                        debug_log.append(f"  [SKIP] {component_name.upper()} Revision for {topic_plan.topic_name}: already completed")
                    continue
                
                earliest = wed_date + timedelta(days=config.R1_REVISION_EARLIEST_DAYS + (rev_num * 7))
                latest = min(
                    wed_date + timedelta(days=config.R1_REVISION_LATEST_DAYS + (rev_num * 7)),
                    config.END_DATE - timedelta(days=1)
                )
                task = RevisionTask(topic_plan.topic_name, earliest, latest, 1,
                                   session_type="Wednesday Teaching")
                pass5_tasks.append(task)
    
    tasks_to_allocate.extend(pass5_tasks)
    print(f"  [+] Created {len(pass5_tasks)} revision tasks for Wednesday teaching")
    
    # Now allocate all priority tasks (Pass 0-5) using allocation logic
    print("\nAllocating tasks to available study windows...\n")
    
    _allocate_all_tasks(tasks_to_allocate, sorted_dates, availability, 
                       week_hours, result, debug_log)
    
    # =========================================================================
    # PASS 6: ACE Video scheduling (intelligent prestudy → video → revision)
    # =========================================================================
    print("\nPass 6: ACE video scheduling with intelligent pre-study allocation...")
    _schedule_ace_videos(sorted_dates, availability, topic_tracker, week_hours, result, debug_log)
    print("  [OK] Video scheduling complete\n")
    
    # Calculate statistics
    for day_avail in availability.values():
        if day_avail.study_events:
            result.days_with_study += 1
    
    for task in tasks_to_allocate:
        if not task.is_complete():
            result.incomplete_tasks.append(task)
    
    result.week_hours = dict(week_hours)
    
    # Print summary
    total_tasks = len([t for t in tasks_to_allocate if t.hours_total > 0])
    complete_tasks = len([t for t in tasks_to_allocate if t.is_complete()])
    
    print(f"\nScheduling Complete:")
    print(f"  {complete_tasks}/{total_tasks} task types fully allocated")
    print(f"  Total hours allocated: {result.total_hours_allocated:.1f}h")
    print(f"  Days with study: {result.days_with_study}")
    if result.incomplete_tasks:
        print(f"  Incomplete tasks: {len(result.incomplete_tasks)}")
    
    return result


def _allocate_all_tasks(tasks: List[StudyTask], sorted_dates: List[date],
                       availability: Dict[date, DayAvailability],
                       week_hours: Dict, result: ScheduleResult,
                       debug_log: List[str] = None):
    """
    Allocate all tasks using priority-based window filling.
    
    Strategy:
    1. Sort by priority
    2. For each task, try to allocate in available windows
    3. Respect weekly caps and conflict detection
    """
    if debug_log is None:
        debug_log = []
    
    # Sort tasks by priority
    tasks.sort(key=lambda t: (
        _get_task_priority(t),
        t.deadline if t.deadline else config.END_DATE,
        t.latest if t.latest else config.END_DATE
    ))
    
    for task in tasks:
        if task.is_complete():
            continue
        
        # Allocate this task across available windows
        _allocate_single_task(task, sorted_dates, availability, week_hours, result, debug_log)


def _get_task_priority(task: StudyTask) -> int:
    """Get priority number for a task (lower = higher priority)
    
    Pass order:
    0. Pre-study for LIVE sessions (some sessions very close - highest priority)
    1. Foundational (must complete, can be scheduled anytime but prioritized early)
    2. Revision for LIVE sessions  
    3. Exam condition sessions
    4. Pre-study for Wednesday teaching
    5. Revision for Wednesday teaching
    6. ACE videos
    """
    # Check if this is a foundational task
    if hasattr(task, 'session_type') and task.session_type == "Foundational":
        return 1  # Second priority (after LIVE pre-study)
    
    # Check if this is LIVE pre-study (highest priority)
    if hasattr(task, 'session_type') and task.session_type == "Live ACE":
        return 0  # Highest priority for LIVE pre-study
    
    priority_map = {
        TaskType.PRE_STUDY: 4,  # Default PRE_STUDY (Wednesday teaching) gets priority 4
        TaskType.LIVE_ACE_PREP: 0,
        TaskType.WEDNESDAY_PREP: 4,
        TaskType.EXAM_CONDITION: 3,
        TaskType.ACE_VIDEO: 6,
        TaskType.REVISION: 2,
    }
    base = priority_map.get(task.task_type, 10)
    
    # For ACE videos, prioritize by their internal priority attribute
    if hasattr(task, 'priority'):
        return base + task.priority / 10.0
    
    return base


def _allocate_single_task(task: StudyTask, sorted_dates: List[date],
                         availability: Dict[date, DayAvailability],
                         week_hours: Dict, result: ScheduleResult,
                         debug_log: List[str] = None):
    """
    Allocate a single task using bin-packing approach.
    
    New bin-packing logic:
    - Identifies available time windows (accounting for existing allocations)
    - Packs tasks flexibly into available time
    - Minimum 1h per task (3h for videos, indivisible)
    - Returns unallocated portion for retry in next window
    
    Respects:
    - Task deadline/earliest/latest dates
    - Weekly hour caps
    - Conflict detection
    - Minimum duration constraints
    """
    if debug_log is None:
        debug_log = []
    
    debug_log.append(f"\n=== Allocating: {task.topic} ({task.remaining_hours():.1f}h remaining) ===")
    
    # Determine date range to search
    if task.task_type == TaskType.EXAM_CONDITION:
        # Must schedule evening before specific date
        if hasattr(task, 'evening_before'):
            search_dates = [task.evening_before]
            debug_log.append(f"  Date range: [EXAM CONDITION - {task.evening_before}]")
        else:
            debug_log.append(f"  ERROR: Exam condition task missing evening_before")
            return
    elif task.earliest and task.latest:
        # Revision task with date window
        search_dates = [d for d in sorted_dates if task.earliest <= d <= task.latest]
        
        # For revision tasks, check if same topic already has revision scheduled
        # Enforce 7-day spacing between same-topic revision sessions
        if task.task_type == TaskType.REVISION:
            # Filter out dates within 7 days of existing revision for this topic
            filtered_dates = []
            for candidate_date in search_dates:
                # Check within 7 days (both before and after)
                # A 7-day minimum gap means no revisions within 6 days before or after
                has_recent_revision = False
                for offset in range(-6, 7):  # -6 to +6 days (checking 13-day window for 7-day gap)
                    check_date = candidate_date + timedelta(days=offset)
                    # Skip if checking the same date
                    if check_date == candidate_date:
                        continue
                    if check_date in availability:
                        check_avail = availability[check_date]
                        for event in check_avail.study_events:
                            # Check if event title contains both "Revision" and the topic name
                            # This catches both "Revision: TopicName" format
                            if 'Revision:' in event['title'] and task.topic_name in event['title']:
                                days_diff = abs((check_date - candidate_date).days)
                                has_recent_revision = True
                                debug_log.append(f"  SPACING BLOCKED: {candidate_date} - {task.topic_name} revision exists on {check_date} ({days_diff} days away, need 7+)")
                                break
                        if has_recent_revision:
                            break
                
                if not has_recent_revision:
                    filtered_dates.append(candidate_date)
            
            search_dates = filtered_dates
            debug_log.append(f"  Date range: {task.earliest} to {task.latest} (REVISION with 7-day spacing, {len(search_dates)} valid dates after filtering)")
        else:
            debug_log.append(f"  Date range: {task.earliest} to {task.latest}")
        
        # Reverse to search backward from latest date (spaced revision)
        search_dates = list(reversed(search_dates))
    elif task.deadline:
        # Prep task with deadline - prioritize dates closer to deadline
        search_dates = [d for d in sorted_dates if d <= task.deadline]
        debug_log.append(f"  Date range: up to deadline {task.deadline}")
        # Special handling for foundational tasks: schedule early (forward order)
        # For other prep tasks: search backward from deadline (as close as possible)
        if hasattr(task, 'session_type') and task.session_type == "Foundational":
            # Foundational tasks: schedule as early as possible (forward order)
            debug_log.append(f"  Foundational task - scheduling early (forward order)")
        else:
            # Other prep tasks: search backward from deadline
            search_dates = list(reversed(search_dates))
    else:
        # Fill anywhere - forward order
        search_dates = sorted_dates
        debug_log.append(f"  Date range: any date (forward fill)")
    
    if not search_dates:
        msg = f"  NO_DATES: {task.topic} - no valid dates in range"
        debug_log.append(msg)
        return
    
    debug_log.append(f"  Searching {len(search_dates)} dates...")
    
    # Try to allocate across dates using bin-packing
    for target_date in search_dates:
        if task.is_complete():
            debug_log.append(f"  Task complete!")
            break
        
        if target_date not in availability:
            continue
        
        day_avail = availability[target_date]
        
        # Skip if no study day
        if day_avail.is_fixed_no_study:
            continue
        
        # For revision tasks, enforce 7-day minimum spacing between allocations for THIS specific task
        if task.task_type == TaskType.REVISION and len(task.allocations) > 0:
            # Get dates where this task has already been allocated
            allocated_dates = [alloc[0] for alloc in task.allocations]
            
            # Check if target_date is within 7 days of any allocated date
            too_close = False
            for alloc_date in allocated_dates:
                days_diff = abs((target_date - alloc_date).days)
                if days_diff < 7:
                    debug_log.append(f"  SPACING ENFORCED: {target_date} - too close to existing {task.topic_name} revision on {alloc_date} ({days_diff} days, need 7+)")
                    too_close = True
                    break
            
            if too_close:
                continue
        
        debug_log.append(f"  Checking {target_date}...")
        
        # Get all available windows for this day (accounting for existing allocations)
        available_windows = _get_available_windows_for_date(day_avail, debug_log, target_date)
        
        if not available_windows:
            debug_log.append(f"  No available windows on {target_date}")
            continue
        
        # Special handling for exam condition: must be evening
        if task.task_type == TaskType.EXAM_CONDITION:
            available_windows = [(s, e, d) for s, e, d in available_windows if s.hour >= 17]
            if not available_windows:
                debug_log.append(f"  No evening windows for exam condition on {target_date}")
                continue
        
        # Try to pack task into available windows
        for window_start, window_end, window_duration in available_windows:
            if task.is_complete():
                break
            
            allocated = _bin_pack_task_into_window(
                task, target_date, window_start, window_end, window_duration,
                day_avail, week_hours, result, debug_log
            )
            
            if allocated > 0:
                # Continue to next window on this day if task not complete
                pass


def _schedule_exercise_sessions(sorted_dates: List[date], 
                                availability: Dict[date, DayAvailability],
                                week_hours: Dict, result: ScheduleResult,
                                debug_log: List[str]):
    """
    Schedule exercise sessions:
    - Mon/Wed/Fri: 1-hour strength training at 08:30 (or next available time)
    - Tue/Thu: 30-minute cardio at 08:30 (or next available time)
    
    This is Pass -1 - highest priority, scheduled before all study.
    """
    for target_date in sorted_dates:
        # Check if this is an exercise day (Mon=0, Tue=1, Wed=2, Thu=3, Fri=4)
        weekday = target_date.weekday()
        if weekday not in config.EXERCISE_DAYS:
            continue
        
        if target_date not in availability:
            continue
        
        day_avail = availability[target_date]
        
        # Skip if day has no study availability
        if day_avail.is_fixed_no_study or day_avail.is_night_start:
            debug_log.append(f"EXERCISE SKIP: {target_date} - no study day")
            continue
        
        year, week, _ = target_date.isocalendar()
        week_key = (year, week)
        
        # Determine if this is a cardio day (Tue=1, Thu=3) or strength day (Mon=0, Wed=2, Fri=4)
        is_cardio_day = weekday in [1, 3]  # Tuesday or Thursday
        exercise_duration_minutes = config.EXERCISE_DURATION_CARDIO_MINUTES if is_cardio_day else config.EXERCISE_DURATION_STRENGTH_MINUTES
        
        # Determine preferred exercise time based on day type and exercise type
        if day_avail.is_post_pm:
            # Post-PM day: exercise starts later
            if is_cardio_day:
                preferred_start, preferred_end = config.EXERCISE_WINDOW_POST_PM_CARDIO
            else:
                preferred_start, preferred_end = config.EXERCISE_WINDOW_POST_PM_MORNING
        else:
            # Normal day
            if is_cardio_day:
                preferred_start, preferred_end = config.EXERCISE_WINDOW_CARDIO
            else:
                preferred_start, preferred_end = config.EXERCISE_WINDOW_NORMAL
        
        # Check if preferred time is available
        if _can_fit_exercise(day_avail, preferred_start, preferred_end):
            _add_exercise_event(day_avail, preferred_start, preferred_end, 
                              week_hours, week_key, result, debug_log, target_date, exercise_duration_minutes)
            exercise_type = "Cardio" if is_cardio_day else "Strength"
            debug_log.append(f"EXERCISE ({exercise_type}): {target_date} at {preferred_start} (preferred)")
            continue
        
        # Fallback: find next available slot in day (30min for cardio, 1h for strength)
        allocated = False
        min_duration_hours = exercise_duration_minutes / 60.0
        for window_start, window_end in day_avail.free_windows:
            window_duration = calculate_window_duration(window_start, window_end)
            if window_duration >= min_duration_hours:
                # Try to fit exercise at start of this window
                exercise_end = _add_minutes(window_start, exercise_duration_minutes)
                if exercise_end <= window_end and _can_fit_exercise(day_avail, window_start, exercise_end):
                    _add_exercise_event(day_avail, window_start, exercise_end,
                                      week_hours, week_key, result, debug_log, target_date, exercise_duration_minutes)
                    exercise_type = "Cardio" if is_cardio_day else "Strength"
                    debug_log.append(f"EXERCISE ({exercise_type}): {target_date} at {window_start} (fallback)")
                    allocated = True
                    break
        
        if not allocated:
            exercise_type = "Cardio" if is_cardio_day else "Strength"
            debug_log.append(f"EXERCISE FAILED ({exercise_type}): {target_date} - no {exercise_duration_minutes}min window available")


def _schedule_ace_videos(sorted_dates: List[date], availability: Dict[date, DayAvailability],
                         topic_tracker: TopicTracker, week_hours: Dict, result: ScheduleResult,
                         debug_log: List[str]):
    """
    Schedule ACE videos with intelligent forward-backward allocation.
    
    For each video:
    1. Find next available 3-hour block (prefer latest in day)
    2. Work backward to allocate 4-6 hours pre-study within preceding 14 days
    3. If successful: book pre-study, video, and create revision tasks
    4. If unsuccessful: try next available 3-hour block
    """
    # Build list of videos sorted by Expert first, then HTML order
    topics_with_videos = [
        tp for tp in topic_tracker.get_all_topics() 
        if len(tp.appearances['videos']) > 0
    ]
    
    expert_topics = [tp for tp in topics_with_videos if tp.is_expert]
    regular_topics = [tp for tp in topics_with_videos if not tp.is_expert]
    ordered_topics = expert_topics + regular_topics
    
    videos_scheduled = 0
    videos_failed = 0
    
    for topic_plan in ordered_topics:
        for video_title in topic_plan.appearances['videos']:
            # Skip if video already completed
            if topic_tracker.is_component_complete('ACE Video', topic_plan.topic_name, 'main', None, video_title):
                if debug_log:
                    debug_log.append(f"  [SKIP] Video {topic_plan.topic_name}: {video_title}: already completed")
                videos_scheduled += 1  # Count as success since already done
                continue
            
            # Determine pre-study hours based on topic type
            prestudy_hours = config.PRE_STUDY_HOURS_EXPERT if topic_plan.is_expert else config.PRE_STUDY_HOURS_OTHER
            
            # Try to schedule this video
            scheduled = _try_schedule_video(
                topic_plan.topic_name, video_title, prestudy_hours,
                sorted_dates, availability, week_hours, result, debug_log
            )
            
            if scheduled:
                videos_scheduled += 1
            else:
                videos_failed += 1
                debug_log.append(f"VIDEO FAILED: {topic_plan.topic_name}: {video_title} - could not find suitable time")
    
    print(f"  [+] Successfully scheduled {videos_scheduled} videos")
    if videos_failed > 0:
        print(f"  [!] Failed to schedule {videos_failed} videos")


def _try_schedule_video(topic_name: str, video_title: str, prestudy_hours: float,
                       sorted_dates: List[date], availability: Dict[date, DayAvailability],
                       week_hours: Dict, result: ScheduleResult, debug_log: List[str]) -> bool:
    """
    Attempt to schedule a single video with its pre-study.
    Returns True if successful, False otherwise.
    """
    video_duration = config.VIDEO_DURATION_HOURS
    
    # Find all potential 3-hour video slots
    video_slots = []  # List of (date, start_time, end_time)
    
    for target_date in sorted_dates:
        if target_date not in availability:
            continue
        
        day_avail = availability[target_date]
        if day_avail.is_fixed_no_study:
            continue
        
        # Get available windows for this day
        available_windows = _get_available_windows_for_date(day_avail, debug_log, target_date)
        
        if not available_windows:
            continue
        
        # Find 3-hour blocks, preferring the last one in the day
        for window_start, window_end, window_duration in reversed(available_windows):
            if window_duration >= video_duration:
                # This window can fit the video
                # Prefer scheduling video at the end of this window
                video_start = _add_minutes(window_end, -int(video_duration * 60))
                video_end = window_end
                
                # Make sure video doesn't start before window
                if video_start >= window_start:
                    video_slots.append((target_date, video_start, video_end))
    
    if not video_slots:
        debug_log.append(f"VIDEO: {topic_name}: {video_title} - no 3h blocks available anywhere")
        return False
    
    # Try each video slot
    for video_date, video_start, video_end in video_slots:
        debug_log.append(f"\nVIDEO ATTEMPT: {topic_name}: {video_title} on {video_date} {video_start}-{video_end}")
        
        # Check weekly cap for the video itself
        year, week, _ = video_date.isocalendar()
        week_key = (year, week)
        
        if week_hours[week_key] + video_duration > config.TARGET_WEEKLY_HOURS:
            debug_log.append(f"  VIDEO SKIP: weekly cap exceeded for video")
            continue
        
        # Try to allocate pre-study in preceding 14 days
        prestudy_start_date = video_date - timedelta(days=14)
        prestudy_dates = [d for d in sorted_dates if prestudy_start_date <= d < video_date]
        
        if not prestudy_dates:
            debug_log.append(f"  VIDEO SKIP: no dates available for pre-study")
            continue
        
        # Try to book pre-study
        prestudy_allocated = _try_allocate_prestudy(
            topic_name, video_title, prestudy_hours, prestudy_dates,
            availability, week_hours, result, debug_log
        )
        
        if prestudy_allocated:
            # Success! Book the video
            _add_video_event(availability[video_date], video_start, video_end, topic_name, video_title,
                           week_hours, week_key, result, debug_log, video_date)
            
            # Create revision tasks
            # Schedule 2 revision sessions, spaced 7+ days apart after the video
            for rev_num in range(config.REVISION_SESSIONS_PER_TOPIC):
                earliest = video_date + timedelta(days=config.R1_REVISION_EARLIEST_DAYS + (rev_num * 7))
                latest = min(
                    video_date + timedelta(days=config.R1_REVISION_LATEST_DAYS + (rev_num * 7)),
                    config.END_DATE - timedelta(days=1)
                )
                # These revision tasks will be scheduled in the normal revision pass
                # For now, we just note them in the debug log
                debug_log.append(f"  VIDEO: Creating revision task for {video_title} ({earliest} to {latest})")
            
            debug_log.append(f"  VIDEO SUCCESS: {topic_name}: {video_title} scheduled on {video_date}")
            return True
        else:
            debug_log.append(f"  VIDEO SKIP: could not allocate pre-study")
            continue
    
    return False


def _try_allocate_prestudy(topic_name: str, video_title: str, prestudy_hours: float,
                          prestudy_dates: List[date], availability: Dict[date, DayAvailability],
                          week_hours: Dict, result: ScheduleResult, debug_log: List[str]) -> bool:
    """
    Try to allocate pre-study hours across available dates.
    Returns True if successful, False otherwise.
    """
    remaining_hours = prestudy_hours
    allocations = []  # (date, start_time, end_time, hours)
    
    # Work backwards through dates (latest first)
    for target_date in reversed(prestudy_dates):
        if remaining_hours <= 0:
            break
        
        if target_date not in availability:
            continue
        
        day_avail = availability[target_date]
        if day_avail.is_fixed_no_study:
            continue
        
        # Get available windows
        available_windows = _get_available_windows_for_date(day_avail, debug_log, target_date)
        
        if not available_windows:
            continue
        
        # Try to allocate from available windows
        for window_start, window_end, window_duration in available_windows:
            if remaining_hours <= 0:
                break
            
            # Check weekly cap
            year, week, _ = target_date.isocalendar()
            week_key = (year, week)
            
            hours_to_allocate = min(window_duration, remaining_hours)
            
            # Enforce 1-hour minimum (same as other study sessions)
            if hours_to_allocate < 1.0:
                continue
            
            if week_hours[week_key] + hours_to_allocate > config.TARGET_WEEKLY_HOURS:
                continue
            
            # Allocate this chunk
            allocations.append((target_date, window_start, window_end, hours_to_allocate))
            remaining_hours -= hours_to_allocate
    
    if remaining_hours <= 0:
        # Successfully allocated all pre-study - now book it
        for alloc_date, alloc_start, alloc_end, alloc_hours in allocations:
            actual_end = _add_minutes(alloc_start, int(alloc_hours * 60))
            day_avail = availability[alloc_date]
            
            year, week, _ = alloc_date.isocalendar()
            week_key = (year, week)
            
            day_avail.study_events.append({
                'start_time': alloc_start,
                'end_time': actual_end,
                'title': f"Pre-Study: {topic_name} (Video - {video_title})",
                'hours': alloc_hours,
                'task_id': f"PRESTUDY_VIDEO_{topic_name}",
            })
            
            week_hours[week_key] += alloc_hours
            result.total_hours_allocated += alloc_hours
            debug_log.append(f"    PRE-STUDY ALLOCATED: {alloc_date} {alloc_start}-{actual_end} ({alloc_hours:.1f}h)")
        
        return True
    else:
        debug_log.append(f"    Could not allocate full pre-study ({prestudy_hours - remaining_hours:.1f}h / {prestudy_hours:.1f}h)")
        return False


def _add_video_event(day_avail: DayAvailability, start_time: time, end_time: time,
                    topic_name: str, video_title: str, week_hours: Dict, week_key: Tuple,
                    result: ScheduleResult, debug_log: List[str], target_date: date):
    """Add a video event to the schedule."""
    day_avail.study_events.append({
        'start_time': start_time,
        'end_time': end_time,
        'title': f"{topic_name}: {video_title}",
        'hours': config.VIDEO_DURATION_HOURS,
        'task_id': f"VIDEO_{topic_name}_{video_title}",
    })
    week_hours[week_key] += config.VIDEO_DURATION_HOURS
    result.total_hours_allocated += config.VIDEO_DURATION_HOURS


def _can_fit_exercise(day_avail: DayAvailability, start_time: time, end_time: time) -> bool:
    """Check if exercise can fit in this time slot without conflicts."""
    # Check if it conflicts with existing study events
    if _has_time_conflict(day_avail, start_time, end_time):
        return False
    
    # Check if it overlaps with a free window (can extend before window start)
    # This allows 08:30-09:30 exercise even if the study window is 09:00-16:00
    for window_start, window_end in day_avail.free_windows:
        # Exercise can start before window and end within/at window start
        # Or be entirely within the window
        if end_time > window_start and start_time < window_end:
            return True
    
    return False


def _add_exercise_event(day_avail: DayAvailability, start_time: time, end_time: time,
                       week_hours: Dict, week_key: Tuple, result: ScheduleResult,
                       debug_log: List[str], target_date: date, duration_minutes: int = 60):
    """Add an exercise event to the schedule."""
    duration_hours = duration_minutes / 60.0
    day_avail.study_events.append({
        'start_time': start_time,
        'end_time': end_time,
        'title': 'Exercise',
        'hours': duration_hours,
        'task_id': 'EXERCISE',
    })
    week_hours[week_key] += duration_hours
    result.total_hours_allocated += duration_hours


def _get_available_windows_for_date(day_avail: DayAvailability, debug_log: List[str],
                                    target_date: date) -> List[Tuple[time, time, float]]:
    """
    Get all available time windows for a date, accounting for existing allocations.
    
    Returns list of (start_time, end_time, duration_hours) tuples.
    
    Enhanced logging to diagnose timing issues (e.g., why Dec 9 starts at 09:30).
    """
    available_windows = []
    
    debug_log.append(f"  TIME SLOT ANALYSIS for {target_date}:")
    debug_log.append(f"    Free windows defined: {[(str(s), str(e)) for s, e in day_avail.free_windows]}")
    debug_log.append(f"    Existing study events: {len(day_avail.study_events)}")
    for event in day_avail.study_events:
        debug_log.append(f"      - {event['start_time']}-{event['end_time']}: {event.get('title', 'Unknown')}")
    
    for window_start, window_end in day_avail.free_windows:
        # Check if this window has any conflicts
        if _has_time_conflict(day_avail, window_start, window_end):
            # Window is partially or fully blocked - need to fragment it
            debug_log.append(f"    Window {window_start}-{window_end} has conflicts, fragmenting...")
            current_time = window_start
            while current_time < window_end:
                # Find next conflict that overlaps with remaining window [current_time, window_end)
                next_conflict_start = None
                next_conflict_end = None
                
                for event in day_avail.study_events:
                    event_start = event['start_time']
                    event_end = event['end_time']
                    
                    # Check if event overlaps with the remaining window [current_time, window_end)
                    # Event overlaps if: event_end > current_time AND event_start < window_end
                    if event_end > current_time and event_start < window_end:
                        # This event conflicts with our window
                        # The effective conflict start is either the event start or current_time (whichever is later)
                        effective_start = max(event_start, current_time)
                        
                        # Keep track of the earliest conflicting event
                        if next_conflict_start is None or effective_start < next_conflict_start:
                            next_conflict_start = effective_start
                            next_conflict_end = event_end
                
                if next_conflict_start is None:
                    # No more conflicts in this window
                    duration = calculate_window_duration(current_time, window_end)
                    if duration >= 1.0:  # Minimum 1 hour
                        available_windows.append((current_time, window_end, duration))
                        debug_log.append(f"    ✓ Available: {current_time}-{window_end} ({duration:.1f}h)")
                    else:
                        debug_log.append(f"    ✗ Skipped: {current_time}-{window_end} ({duration:.1f}h < 1.0h minimum)")
                    break
                else:
                    # Add window before conflict
                    if current_time < next_conflict_start:
                        duration = calculate_window_duration(current_time, next_conflict_start)
                        if duration >= 1.0:  # Minimum 1 hour
                            available_windows.append((current_time, next_conflict_start, duration))
                            debug_log.append(f"    ✓ Available: {current_time}-{next_conflict_start} ({duration:.1f}h) [before conflict]")
                        else:
                            debug_log.append(f"    ✗ Skipped: {current_time}-{next_conflict_start} ({duration:.1f}h < 1.0h minimum)")
                    
                    # Move past conflict
                    debug_log.append(f"    → Moving past conflict ending at {next_conflict_end}")
                    current_time = next_conflict_end
        else:
            # Window is entirely free
            duration = calculate_window_duration(window_start, window_end)
            if duration >= 1.0:  # Minimum 1 hour
                available_windows.append((window_start, window_end, duration))
                debug_log.append(f"    ✓ Available: {window_start}-{window_end} ({duration:.1f}h) [fully free]")
            else:
                debug_log.append(f"    ✗ Skipped: {window_start}-{window_end} ({duration:.1f}h < 1.0h minimum)")
    
    debug_log.append(f"  RESULT: {len(available_windows)} available window(s)")
    return available_windows


def _bin_pack_task_into_window(task: StudyTask, target_date: date, 
                               window_start: time, window_end: time, window_duration: float,
                               day_avail: DayAvailability, week_hours: Dict, 
                               result: ScheduleResult, debug_log: List[str]) -> float:
    """
    Bin-pack a task into a specific time window.
    
    Returns hours actually allocated (may be less than task.remaining_hours()).
    
    For video tasks: requires 3h minimum indivisible block. Returns 0 if can't fit.
    For other tasks: allocates whatever fits (minimum 1h).
    """
    remaining = task.remaining_hours()
    
    # Special handling for video tasks
    if task.task_type == TaskType.ACE_VIDEO:
        if window_duration < 3.0:
            # Can't fit video - need 3h minimum
            debug_log.append(f"  VIDEO SKIP: {task.topic} needs 3h, only {window_duration:.1f}h available")
            return 0.0
        else:
            # Allocate full 3h block
            hours_to_allocate = 3.0
    else:
        # Regular task - allocate whatever fits (min 1h)
        hours_to_allocate = min(window_duration, remaining)
        if hours_to_allocate < 1.0:
            debug_log.append(f"  SKIP: {task.topic} - window too small ({window_duration:.1f}h < 1h)")
            return 0.0
    
    # Check weekly cap
    year, week, _ = target_date.isocalendar()
    week_key = (year, week)
    
    if week_hours[week_key] + hours_to_allocate > config.TARGET_WEEKLY_HOURS:
        debug_log.append(f"  WEEKLY CAP: {task.topic} - would exceed cap")
        return 0.0
    
    # Allocate!
    task.allocate(target_date, hours_to_allocate)
    week_hours[week_key] += hours_to_allocate
    result.total_hours_allocated += hours_to_allocate
    
    # Add to day's schedule
    event_end = _add_minutes(window_start, int(hours_to_allocate * 60))
    day_avail.study_events.append({
        'start_time': window_start,
        'end_time': event_end,
        'title': task.topic,
        'hours': hours_to_allocate,
        'task_id': task.id,
    })
    
    debug_log.append(f"  ALLOCATED: {task.topic} on {target_date} {window_start}-{event_end} ({hours_to_allocate:.1f}h)")
    
    return hours_to_allocate
