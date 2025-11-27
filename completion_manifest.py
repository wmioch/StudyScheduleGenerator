"""
Topic completion manifest generation and loading.

Generates a CSV checklist of all scheduled topics with completion status fields.
Allows users to mark topics as complete and reload the manifest to skip them in future runs.
"""

import csv
from datetime import date
from typing import Dict, List, Set, Tuple, Optional
from pathlib import Path

from tasks import TopicTracker, TopicStudyPlan, TaskType


class CompletionManifest:
    """Manages topic completion status"""
    
    def __init__(self):
        # Key format: (topic_type, topic_name, session_date, video_name)
        # Value: dict with keys 'prestudy', 'main', 'r1', 'r2'
        self.completed_items: Dict[Tuple, Dict[str, bool]] = {}
    
    def mark_complete(self, topic_type: str, topic_name: str, component: str,
                     session_date: Optional[date] = None, video_name: Optional[str] = None):
        """Mark a specific component as complete"""
        key = (topic_type, topic_name, session_date, video_name)
        if key not in self.completed_items:
            self.completed_items[key] = {'prestudy': False, 'main': False, 'r1': False, 'r2': False}
        self.completed_items[key][component] = True
    
    def is_complete(self, topic_type: str, topic_name: str, component: str,
                   session_date: Optional[date] = None, video_name: Optional[str] = None) -> bool:
        """Check if a component is marked complete"""
        key = (topic_type, topic_name, session_date, video_name)
        if key not in self.completed_items:
            return False
        return self.completed_items[key].get(component, False)


def generate_completion_manifest(topic_tracker: TopicTracker, output_path: str) -> str:
    """
    Generate a completion checklist CSV from the topic tracker.
    
    Args:
        topic_tracker: TopicTracker with all registered topics
        output_path: Directory to save the manifest to
    
    Returns:
        Path to the generated CSV file
    """
    output_file = Path(output_path) / 'topic_completion_checklist.csv'
    
    rows = []
    
    # Add instruction header
    rows.append({
        'Topic Type': '# INSTRUCTIONS:',
        'Topic Name': 'Fill in Y or N for each component.',
        'Session Date': 'PreStudy = pre-study phase, Main = live/teaching/video session,',
        'Video Name': 'R1 = first revision (7-10 days after), R2 = second revision.',
        'PreStudy Completed': 'Only mark Main/R1/R2 if that component was scheduled.',
        'Main Session Completed': 'Once filled, load with: --completion-manifest topic_completion_checklist.csv',
        'R1 Revision Completed': '',
        'R2 Revision Completed': ''
    })
    rows.append({})  # Blank row
    
    # Get all topics sorted by type and date
    topics_by_type: Dict[str, List[Tuple[TopicStudyPlan, Optional[date], Optional[str]]]] = {
        'Foundational': [],
        'Live ACE': [],
        'Wednesday Teaching': [],
        'ACE Video': [],
        'Exam Condition': []
    }
    
    for topic in topic_tracker.get_all_topics():
        # Foundational topic (appears once)
        if not topic.appearances['live_session'] and not topic.appearances['wednesday_teaching'] and not topic.appearances['videos']:
            topics_by_type['Foundational'].append((topic, None, None))
            continue
        
        # Live ACE session
        if topic.appearances['live_session']:
            topics_by_type['Live ACE'].append((topic, topic.appearances['live_session'], None))
        
        # Wednesday teaching
        if topic.appearances['wednesday_teaching']:
            topics_by_type['Wednesday Teaching'].append((topic, topic.appearances['wednesday_teaching'], None))
        
        # ACE videos
        for video in topic.appearances['videos']:
            topics_by_type['ACE Video'].append((topic, None, video))
    
    # Sort each category by date
    for category in topics_by_type:
        topics_by_type[category].sort(key=lambda x: x[1] or x[2] or date.today())
    
    # Generate rows
    for category in ['Foundational', 'Live ACE', 'Wednesday Teaching', 'Exam Condition', 'ACE Video']:
        if topics_by_type[category]:
            # Category header
            rows.append({
                'Topic Type': f'--- {category} ---',
                'Topic Name': '',
                'Session Date': '',
                'Video Name': '',
                'PreStudy Completed': '',
                'Main Session Completed': '',
                'R1 Revision Completed': '',
                'R2 Revision Completed': ''
            })
            
            # Topic rows
            for topic, session_date, video_name in topics_by_type[category]:
                row = {
                    'Topic Type': category,
                    'Topic Name': topic.topic_name,
                    'Session Date': session_date.strftime('%d/%m/%y') if session_date else '',
                    'Video Name': video_name or '',
                    'PreStudy Completed': 'N',
                    'Main Session Completed': 'N',
                    'R1 Revision Completed': 'N',
                    'R2 Revision Completed': 'N'
                }
                rows.append(row)
    
    # Write CSV
    with open(output_file, 'w', newline='') as f:
        fieldnames = ['Topic Type', 'Topic Name', 'Session Date', 'Video Name',
                     'PreStudy Completed', 'Main Session Completed', 
                     'R1 Revision Completed', 'R2 Revision Completed']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            if row:  # Skip blank rows
                writer.writerow(row)
    
    print(f"[OK] Generated {output_file}")
    return str(output_file)


def load_completion_manifest(manifest_path: str) -> CompletionManifest:
    """
    Load and parse a completed checklist CSV.
    
    Args:
        manifest_path: Path to the completed checklist CSV
    
    Returns:
        CompletionManifest with all marked-complete items
    
    Raises:
        FileNotFoundError: If manifest file doesn't exist
        ValueError: If manifest format is invalid
    """
    manifest_path = Path(manifest_path)
    
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest file not found: {manifest_path}")
    
    manifest = CompletionManifest()
    
    try:
        with open(manifest_path, 'r') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                # Skip header rows and blank rows
                if not row.get('Topic Type') or row['Topic Type'].startswith('#') or row['Topic Type'].startswith('---'):
                    continue
                
                topic_type = row.get('Topic Type', '').strip()
                topic_name = row.get('Topic Name', '').strip()
                session_date_str = row.get('Session Date', '').strip()
                video_name = row.get('Video Name', '').strip()
                
                if not topic_name:
                    continue
                
                # Parse session date
                session_date = None
                if session_date_str:
                    try:
                        # Parse dd/mm/yy format
                        parts = session_date_str.split('/')
                        if len(parts) == 3:
                            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                            # Handle 2-digit year
                            if year < 100:
                                year += 2000 if year < 50 else 1900
                            session_date = date(year, month, day)
                    except (ValueError, IndexError):
                        pass
                
                # Check completion flags
                prestudy = row.get('PreStudy Completed', 'N').strip().upper() == 'Y'
                main = row.get('Main Session Completed', 'N').strip().upper() == 'Y'
                r1 = row.get('R1 Revision Completed', 'N').strip().upper() == 'Y'
                r2 = row.get('R2 Revision Completed', 'N').strip().upper() == 'Y'
                
                # Mark components as complete
                if prestudy:
                    manifest.mark_complete(topic_type, topic_name, 'prestudy', session_date, video_name)
                if main:
                    manifest.mark_complete(topic_type, topic_name, 'main', session_date, video_name)
                if r1:
                    manifest.mark_complete(topic_type, topic_name, 'r1', session_date, video_name)
                if r2:
                    manifest.mark_complete(topic_type, topic_name, 'r2', session_date, video_name)
    
    except Exception as e:
        raise ValueError(f"Failed to parse manifest: {e}")
    
    return manifest


