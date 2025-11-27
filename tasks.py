"""
Task management for study scheduling.

Defines task types (prep, revision) and tracks their allocation status.
"""

from datetime import datetime, date, timedelta
from typing import Optional, List
from enum import Enum

import config


class TaskType(Enum):
    """Types of study tasks"""
    FOUNDATIONAL_CONTENT = "foundational"
    LIVE_ACE_PREP = "live_ace_prep"
    WEDNESDAY_PREP = "wednesday_prep"
    LIVE_SESSION_R1 = "live_r1"
    WEDNESDAY_R1 = "wednesday_r1"
    PHASE_CONTENT = "phase_content"
    ACE_BLOCK = "ace_block"
    GENERIC_REVISION = "generic_revision"
    PRE_STUDY = "pre_study"
    ACE_VIDEO = "ace_video"
    EXAM_CONDITION = "exam_condition"
    REVISION = "revision"


class StudyTask:
    """Base class for study tasks"""
    
    task_id_counter = 0
    
    def __init__(self, task_type: TaskType, topic: str, hours_total: float,
                 deadline: Optional[date] = None, earliest: Optional[date] = None,
                 latest: Optional[date] = None):
        StudyTask.task_id_counter += 1
        self.id = StudyTask.task_id_counter
        self.task_type = task_type
        self.topic = topic
        self.hours_total = hours_total
        self.hours_done = 0.0
        self.deadline = deadline  # For prep tasks
        self.earliest = earliest  # For revision tasks
        self.latest = latest      # For revision tasks
        self.allocations = []     # List of (date, hours) tuples
    
    def is_complete(self) -> bool:
        """Check if task hours are fully allocated"""
        return self.hours_done >= self.hours_total
    
    def get_priority(self) -> int:
        """Get priority for scheduling"""
        priorities = {
            TaskType.LIVE_ACE_PREP: config.PRIORITY_LIVE_ACE_PREP,
            TaskType.WEDNESDAY_PREP: config.PRIORITY_WEDNESDAY_PREP,
            TaskType.LIVE_SESSION_R1: config.PRIORITY_R1_REVISION,
            TaskType.WEDNESDAY_R1: config.PRIORITY_R1_REVISION,
            TaskType.PHASE_CONTENT: config.PRIORITY_PHASE_CONTENT,
            TaskType.ACE_BLOCK: config.PRIORITY_ACE_BLOCKS,
            TaskType.GENERIC_REVISION: config.PRIORITY_GENERIC_REVISION,
        }
        return priorities.get(self.task_type, 99)
    
    def remaining_hours(self) -> float:
        """Get remaining hours to allocate"""
        return max(0, self.hours_total - self.hours_done)
    
    def allocate(self, date: date, hours: float) -> bool:
        """
        Allocate hours to this task.
        
        Returns True if allocation successful, False if would exceed total.
        """
        if self.hours_done + hours > self.hours_total:
            return False
        
        self.hours_done += hours
        self.allocations.append((date, hours))
        return True
    
    def __repr__(self):
        return (f"Task(id={self.id}, type={self.task_type.value}, topic={self.topic}, "
                f"{self.hours_done}/{self.hours_total}h)")


class FoundationalTask(StudyTask):
    """Foundational prerequisite content that must be completed first"""
    
    def __init__(self, topic: str, hours: float = None):
        if hours is None:
            hours = config.FOUNDATIONAL_HOURS_PER_TOPIC
        super().__init__(
            TaskType.FOUNDATIONAL_CONTENT,
            topic,
            hours
        )


class LiveACEPrepTask(StudyTask):
    """Preparation for live ACE session"""
    
    def __init__(self, topic: str, session_date: date):
        super().__init__(
            TaskType.LIVE_ACE_PREP,
            topic,
            config.ACE_PREP_HOURS,
            deadline=session_date
        )
        self.session_date = session_date


class WednesdayPrepTask(StudyTask):
    """Preparation for Wednesday hospital teaching"""
    
    def __init__(self, topic: str, teaching_date: date, is_ent: bool = False):
        super().__init__(
            TaskType.WEDNESDAY_PREP,
            topic,
            config.WEDNESDAY_PREP_HOURS if not is_ent else 0,  # ENT gets no prep
            deadline=teaching_date
        )
        self.teaching_date = teaching_date
        self.is_ent = is_ent


class R1RevisionTask(StudyTask):
    """R1 revision (spaced repetition) for a session"""
    
    def __init__(self, topic: str, session_date: date, task_type: TaskType):
        # Earliest 3 days after, latest 10 days after
        super().__init__(
            task_type,
            f"Revision R1 - {topic}",
            config.R1_REVISION_HOURS,
            earliest=session_date + timedelta(days=config.R1_REVISION_EARLIEST_DAYS),
            latest=session_date + timedelta(days=config.R1_REVISION_LATEST_DAYS)
        )
        self.session_date = session_date


class PhaseContentTask(StudyTask):
    """Generic phase-based content task"""
    
    def __init__(self, content_name: str, hours: float, phase: str):
        super().__init__(
            TaskType.PHASE_CONTENT,
            content_name,
            hours
        )
        self.phase = phase


class ACEBlockTask(StudyTask):
    """ACE written exam video/notes block"""
    
    def __init__(self, topic: str, hours: float = None):
        if hours is None:
            hours = config.VIDEO_DURATION_HOURS
        super().__init__(
            TaskType.ACE_BLOCK,
            f"ACE Block - {topic}",
            hours
        )


class PreStudyTask(StudyTask):
    """Pre-study before first session for a topic"""
    
    def __init__(self, topic_name: str, first_session_date: date, hours: float, 
                 session_type: str = "Session"):
        """
        Args:
            topic_name: Name of the topic
            first_session_date: Date of the first session (live, wednesday, or video)
            hours: Number of hours to study
            session_type: Type of session this is prep for ("Live ACE", "Wednesday Teaching", "Video")
        """
        formatted_date = first_session_date.strftime('%d/%m/%y')
        task_label = f"Pre-Study: {topic_name} ({session_type} - {formatted_date})"
        
        super().__init__(
            TaskType.PRE_STUDY,
            task_label,
            hours,
            deadline=first_session_date  # Due by session date (can study up to and including that day)
        )
        self.topic_name = topic_name
        self.first_session_date = first_session_date
        self.session_type = session_type


class ACEVideoTask(StudyTask):
    """Study of a single ACE video"""
    
    def __init__(self, topic_name: str, video_title: str, priority: int = 5):
        super().__init__(
            TaskType.ACE_VIDEO,
            f"{topic_name}: {video_title}",
            config.VIDEO_DURATION_HOURS
        )
        self.topic_name = topic_name
        self.video_title = video_title
        self.priority = priority  # 1=Expert, 2=High, 3=Moderate, 4=Lower, 5=Default
    
    def get_priority(self) -> int:
        """Override priority for scheduling"""
        priorities = {
            TaskType.PRE_STUDY: config.PRIORITY_PRE_STUDY if hasattr(config, 'PRIORITY_PRE_STUDY') else 0,
            TaskType.ACE_VIDEO: self.priority,
            TaskType.EXAM_CONDITION: config.PRIORITY_EXAM_CONDITION if hasattr(config, 'PRIORITY_EXAM_CONDITION') else 1,
            TaskType.REVISION: config.PRIORITY_REVISION if hasattr(config, 'PRIORITY_REVISION') else 3,
        }
        return priorities.get(self.task_type, 10)


class ExamConditionTask(StudyTask):
    """Exam-condition practice session (evening before Wednesday teaching)"""
    
    def __init__(self, topic_name: str, wednesday_date: date):
        evening_before = wednesday_date - timedelta(days=1)
        super().__init__(
            TaskType.EXAM_CONDITION,
            f"Exam Condition Practice: {topic_name}",
            config.EXAM_CONDITION_SESSION_HOURS,
            deadline=wednesday_date
        )
        self.topic_name = topic_name
        self.wednesday_date = wednesday_date
        self.evening_before = evening_before


class RevisionTask(StudyTask):
    """Spaced repetition revision session"""
    
    def __init__(self, topic_name: str, earliest_date: date, latest_date: date, 
                 density_level: int = 1, hours: float = 2.0, session_type: str = "Session"):
        super().__init__(
            TaskType.REVISION,
            f"Revision: {topic_name} ({session_type})",
            hours,
            earliest=earliest_date,
            latest=latest_date
        )
        self.topic_name = topic_name
        self.density_level = density_level  # For tracking revision intensity
        self.session_type = session_type


class TopicStudyPlan:
    """Tracks study plan for a single topic across multiple appearances"""
    
    def __init__(self, topic_name: str, is_expert: bool = False):
        self.topic_name = topic_name
        self.is_expert = is_expert
        self.appearances = {
            'live_session': None,        # date when live ACE session occurs
            'wednesday_teaching': None,  # date when Wednesday teaching occurs
            'videos': [],                # list of video titles
        }
        self.first_study_date = None    # When this topic is first studied (pre-study)
        self.pre_study_hours = config.PRE_STUDY_HOURS_EXPERT if is_expert else config.PRE_STUDY_HOURS_OTHER
        self.revision_sessions = []     # List of (date, hours) for revision sessions scheduled
        self.pre_study_scheduled = False
        self.video_blocks_scheduled = [] # List of video blocks scheduled
    
    def add_live_session(self, session_date: date):
        """Register that this topic has a live session"""
        self.appearances['live_session'] = session_date
        if self.first_study_date is None or session_date < self.first_study_date:
            self.first_study_date = session_date
    
    def add_wednesday_teaching(self, teaching_date: date):
        """Register that this topic has Wednesday teaching"""
        self.appearances['wednesday_teaching'] = teaching_date
        if self.first_study_date is None or teaching_date < self.first_study_date:
            self.first_study_date = teaching_date
    
    def add_video(self, video_title: str):
        """Register a video for this topic"""
        if video_title not in self.appearances['videos']:
            self.appearances['videos'].append(video_title)
    
    def get_video_count(self) -> int:
        """Count how many videos are in this topic"""
        return len(self.appearances['videos'])
    
    def add_revision_session(self, session_date: date, hours: float = 2.0):
        """Add a scheduled revision session"""
        self.revision_sessions.append((session_date, hours))
    
    def get_revision_count(self) -> int:
        """Get number of revision sessions scheduled"""
        return len(self.revision_sessions)
    
    def get_session_count(self) -> int:
        """Get total number of times this topic appears (live + wednesday + videos)"""
        count = 0
        if self.appearances['live_session']:
            count += 1
        if self.appearances['wednesday_teaching']:
            count += 1
        count += len(self.appearances['videos'])
        return count


class TopicTracker:
    """Manages all topics and their study plans"""
    
    def __init__(self):
        self.topics = {}  # topic_name -> TopicStudyPlan
        self.completed_items = {}  # (topic_type, topic_name, session_date, video_name) -> {component -> bool}
    
    def get_or_create_topic(self, topic_name: str, is_expert: bool = False) -> TopicStudyPlan:
        """Get existing topic or create new one"""
        if topic_name not in self.topics:
            self.topics[topic_name] = TopicStudyPlan(topic_name, is_expert)
        return self.topics[topic_name]
    
    def register_live_session(self, topic_name: str, session_date: date, is_expert: bool = False):
        """Register a live ACE session topic"""
        topic = self.get_or_create_topic(topic_name, is_expert)
        topic.add_live_session(session_date)
    
    def register_wednesday_teaching(self, topic_name: str, teaching_date: date):
        """Register a Wednesday teaching topic"""
        topic = self.get_or_create_topic(topic_name)
        topic.add_wednesday_teaching(teaching_date)
    
    def register_video(self, topic_name: str, video_title: str, is_expert: bool = False):
        """Register an ACE video"""
        topic = self.get_or_create_topic(topic_name, is_expert)
        topic.add_video(video_title)
    
    def get_expert_topics(self) -> List[TopicStudyPlan]:
        """Get all Expert-level topics"""
        return [t for t in self.topics.values() if t.is_expert]
    
    def get_topics_by_first_study_date(self) -> List[TopicStudyPlan]:
        """Get topics sorted by when they should be first studied"""
        topics_with_dates = [(t, t.first_study_date) for t in self.topics.values() 
                             if t.first_study_date is not None]
        topics_with_dates.sort(key=lambda x: x[1])
        return [t for t, _ in topics_with_dates]
    
    def get_all_topics(self) -> List[TopicStudyPlan]:
        """Get all topics"""
        return list(self.topics.values())
    
    def apply_completion_manifest(self, manifest):
        """
        Apply a completion manifest to mark tasks as complete.
        
        Args:
            manifest: CompletionManifest object with completed items marked
        """
        self.completed_items = manifest.completed_items
    
    def is_component_complete(self, topic_type: str, topic_name: str, component: str,
                            session_date: Optional[date] = None, 
                            video_name: Optional[str] = None) -> bool:
        """
        Check if a component is marked complete in the manifest.
        
        Args:
            topic_type: Type of topic (Live ACE, Wednesday Teaching, etc.)
            topic_name: Name of the topic
            component: Component type (prestudy, main, r1, r2)
            session_date: Optional session date
            video_name: Optional video name
        
        Returns:
            True if marked complete, False otherwise
        """
        # Normalize empty values to match manifest storage
        if video_name is None:
            video_name = ''
        
        key = (topic_type, topic_name, session_date, video_name)
        if key not in self.completed_items:
            return False
        return self.completed_items[key].get(component, False)


def create_all_tasks(start_date: date, end_date: date) -> List[StudyTask]:
    """
    Create all tasks that need to be scheduled.
    
    Returns:
        List of StudyTask objects sorted by priority and deadline
    """
    tasks = []
    
    # CREATE FOUNDATIONAL TASKS FIRST (highest priority)
    for topic in config.FOUNDATIONAL_TOPICS:
        task = FoundationalTask(topic)
        tasks.append(task)
    
    # Create prep tasks for live ACE sessions
    for session_date, (topic, _, _) in config.ACE_LIVE_SESSIONS.items():
        if start_date <= session_date <= end_date:
            task = LiveACEPrepTask(topic, session_date)
            tasks.append(task)
    
    # Create prep tasks for Wednesday teaching
    for teaching_date, (topic, is_ent) in config.WEDNESDAY_TEACHING_SCHEDULE.items():
        if start_date <= teaching_date <= end_date:
            task = WednesdayPrepTask(topic, teaching_date, is_ent)
            if task.hours_total > 0:  # Only add if requires prep (not ENT)
                tasks.append(task)
    
    # Create R1 revision tasks for live sessions
    for session_date, (topic, _, _) in config.ACE_LIVE_SESSIONS.items():
        if start_date <= session_date <= end_date:
            task = R1RevisionTask(topic, session_date, TaskType.LIVE_SESSION_R1)
            tasks.append(task)
    
    # Create R1 revision tasks for Wednesday teaching
    for teaching_date, (topic, is_ent) in config.WEDNESDAY_TEACHING_SCHEDULE.items():
        if start_date <= teaching_date <= end_date and not is_ent:
            task = R1RevisionTask(topic, teaching_date, TaskType.WEDNESDAY_R1)
            tasks.append(task)
    
    # Sort by priority (lower number = higher priority) then deadline
    tasks.sort(key=lambda t: (t.get_priority(), t.deadline or t.latest or end_date))
    
    return tasks


def get_tasks_for_week(tasks: List[StudyTask], year: int, week: int) -> List[StudyTask]:
    """Filter tasks for a specific ISO week that haven't been completed yet"""
    week_tasks = []
    
    for task in tasks:
        if task.is_complete():
            continue
        
        # Check if task deadline/latest falls in this week
        target_date = task.deadline or task.latest or config.END_DATE
        iso_year, iso_week, _ = target_date.isocalendar()
        
        if iso_year == year and iso_week == week:
            week_tasks.append(task)
    
    return week_tasks

