"""
Data parsers for ACEM study guide PDF and ACE written exam videos HTML.

Extracts learning objectives, topics, and video resources.
"""

import os
import csv
import json
from typing import Dict, List, Tuple
from pathlib import Path
from datetime import date

import pdfplumber
from bs4 import BeautifulSoup

import config


class ACEMStudyGuide:
    """Parser for ACEM Domain of Medical Expertise PDF"""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.topics = []
    
    def parse(self) -> List[Dict]:
        """
        Parse ACEM study guide PDF.
        
        Returns:
            List of dictionaries with keys:
            - topic: str
            - subtopic: str
            - objective: str
            - level: str (e.g., "Ex", "Kn")
            - category: str (e.g., "knowledge", "procedural")
        """
        if not os.path.exists(self.pdf_path):
            print(f"WARNING: ACEM PDF not found: {self.pdf_path}")
            return []
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # Try to extract table
                    tables = page.extract_tables()
                    if tables:
                        for table in tables:
                            self._process_table(table)
                    
                    # Also try text extraction for non-table content
                    text = page.extract_text()
                    if text:
                        self._process_text(text)
        
        except Exception as e:
            print(f"Error parsing ACEM PDF: {e}")
        
        return self.topics
    
    def _process_table(self, table: List[List[str]]):
        """Process a table extracted from PDF"""
        if not table or len(table) < 2:
            return
        
        # Try to identify column headers
        headers = table[0]
        header_lower = [h.lower() if h else "" for h in headers]
        
        # Find column indices
        topic_idx = None
        subtopic_idx = None
        objective_idx = None
        level_idx = None
        category_idx = None
        
        for i, h in enumerate(header_lower):
            if 'topic' in h and topic_idx is None:
                topic_idx = i
            elif 'subtopic' in h and subtopic_idx is None:
                subtopic_idx = i
            elif 'objective' in h or 'learning' in h:
                objective_idx = i
            elif 'level' in h:
                level_idx = i
            elif 'category' in h:
                category_idx = i
        
        # Process rows
        for row in table[1:]:
            if not any(row):  # Skip empty rows
                continue
            
            try:
                topic = row[topic_idx].strip() if topic_idx is not None else ""
                subtopic = row[subtopic_idx].strip() if subtopic_idx is not None else ""
                objective = row[objective_idx].strip() if objective_idx is not None else ""
                level = row[level_idx].strip() if level_idx is not None else ""
                category = row[category_idx].strip() if category_idx is not None else ""
                
                if objective:  # Only add if has objective
                    self.topics.append({
                        'topic': topic,
                        'subtopic': subtopic,
                        'objective': objective,
                        'level': level,
                        'category': category,
                    })
            
            except (IndexError, AttributeError):
                continue
    
    def _process_text(self, text: str):
        """
        Process extracted text to find objectives.
        
        This is a fallback for PDFs without proper tables.
        """
        # This is a simplified approach - may need refinement
        lines = text.split('\n')
        current_topic = None
        current_subtopic = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Heuristic: lines with certain patterns
            if line.isupper() and len(line) > 3:
                current_topic = line
            elif line.startswith('-'):
                current_subtopic = line[1:].strip()
            elif len(line) > 20:  # Likely an objective
                self.topics.append({
                    'topic': current_topic or 'Unclassified',
                    'subtopic': current_subtopic or '',
                    'objective': line,
                    'level': 'Unknown',
                    'category': 'Unknown',
                })
    
    @staticmethod
    def get_ex_level_objectives(topics: List[Dict]) -> List[Dict]:
        """Filter for "Ex" (high-level) objectives"""
        return [t for t in topics if t.get('level', '').upper() == 'EX']


class ACEVideosParser:
    """Parser for ACE Written Exam Videos HTML"""
    
    def __init__(self, html_path: str):
        self.html_path = html_path
        self.sections = {}
    
    def parse(self) -> Dict[str, List[str]]:
        """
        Parse ACE Written Exam Videos HTML.
        
        Returns:
            Dictionary mapping section names to lists of topics/lessons
        """
        if not os.path.exists(self.html_path):
            print(f"WARNING: ACE HTML not found: {self.html_path}")
            return {}
        
        try:
            with open(self.html_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            self._extract_structure(soup)
        
        except Exception as e:
            print(f"Error parsing ACE HTML: {e}")
        
        return self.sections
    
    def _extract_structure(self, soup):
        """Extract chapter/section structure and all videos from HTML"""
        # Find chapter items - look for any h2 with _chapter-item__title in class name (with hash suffix)
        title_elements = soup.find_all('h2')
        
        for title_elem in title_elements:
            try:
                # Check if this is a chapter title
                class_list = title_elem.get('class', [])
                is_chapter = any('_chapter-item__title' in c for c in class_list)
                
                if not is_chapter:
                    continue
                
                chapter_title = title_elem.get_text(strip=True)
                section_name = chapter_title
                
                # Find the content items that follow this title
                # Navigate up to find the chapters-item container
                parent = title_elem.find_parent()
                while parent:
                    if 'course-player__chapters-item' in parent.get('class', []):
                        break
                    parent = parent.find_parent()
                
                if parent:
                    videos = []
                    lessons = []
                    
                    # Find all content items (both videos and non-videos)
                    content_items = parent.find_all(class_='course-player__content-item__link')
                    
                    for item in content_items:
                        # Check if this is a video by looking for toga-icon-content-video
                        video_icon = item.find(class_='toga-icon-content-video')
                        lesson_text = item.get_text(strip=True)
                        
                        if lesson_text:
                            if video_icon:
                                # This is a video
                                videos.append(lesson_text)
                            else:
                                # This is other content
                                lessons.append(lesson_text)
                    
                    # Store videos separately with a "(Videos)" suffix to distinguish
                    if videos:
                        video_key = f"{section_name} (Videos)"
                        if video_key not in self.sections:
                            self.sections[video_key] = videos
                        else:
                            self.sections[video_key].extend(videos)
                    
                    if lessons:
                        if section_name not in self.sections:
                            self.sections[section_name] = lessons
                        else:
                            self.sections[section_name].extend(lessons)
            
            except Exception as e:
                continue
    
    def get_all_videos(self) -> List[Tuple[str, str]]:
        """
        Get all ACE videos with their topics.
        
        Returns:
            List of (topic_name, video_title) tuples
        """
        videos = []
        for section_name, items in self.sections.items():
            if "(Videos)" in section_name:
                topic_name = section_name.replace(" (Videos)", "")
                for video_title in items:
                    videos.append((topic_name, video_title))
        
        return videos
    
    def get_expert_topic_videos(self, acem_topics: List[Dict]) -> Dict[str, List[str]]:
        """
        Identify which ACE video topics are Expert-level based on ACEM study guide.
        
        Args:
            acem_topics: List of ACEM study guide topics with their levels
        
        Returns:
            Dict mapping topic names to lists of videos for Expert-level topics
        """
        expert_topics = {}
        
        # Get all Expert-level topics from ACEM guide
        expert_topic_names = set()
        for topic_dict in acem_topics:
            if topic_dict.get('level', '').upper() == 'EX':
                topic_name = topic_dict.get('topic', '')
                if topic_name:
                    expert_topic_names.add(topic_name.lower())
        
        # Find ACE videos that match Expert topics
        for section_name, items in self.sections.items():
            if "(Videos)" in section_name:
                topic_name = section_name.replace(" (Videos)", "")
                topic_lower = topic_name.lower()
                
                # Check if this topic is in the Expert topics list
                for expert_topic in expert_topic_names:
                    if expert_topic in topic_lower or topic_lower in expert_topic:
                        expert_topics[topic_name] = items
                        break
        
        return expert_topics
    
    @staticmethod
    def get_topics_for_phase(sections: Dict, phase: str) -> List[str]:
        """Get ACE topics relevant to given phase"""
        # This method references phases which we've removed - kept for backward compatibility
        # but returns empty list
        return []


def load_or_create_study_data(acem_pdf: str, ace_html: str) -> Tuple[List[Dict], Dict[str, List[str]]]:
    """
    Load study content from files or create minimal defaults.
    
    Args:
        acem_pdf: Path to ACEM study guide PDF
        ace_html: Path to ACE videos HTML
    
    Returns:
        Tuple of (acem_topics, ace_sections)
    """
    print("Loading study content...")
    
    # Parse ACEM guide
    print("  - Parsing ACEM study guide...")
    acem_parser = ACEMStudyGuide(acem_pdf)
    acem_topics = acem_parser.parse()
    print(f"    Loaded {len(acem_topics)} learning objectives")
    
    # Parse ACE videos
    print("  - Parsing ACE videos...")
    ace_parser = ACEVideosParser(ace_html)
    ace_sections = ace_parser.parse()
    print(f"    Loaded {len(ace_sections)} topic sections")
    
    return acem_topics, ace_sections


def save_parsed_data(acem_topics: List[Dict], ace_sections: Dict, 
                    output_dir: str = 'data'):
    """Save parsed data as JSON for reference"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Save ACEM topics
    with open(os.path.join(output_dir, 'acem_topics.json'), 'w') as f:
        json.dump(acem_topics, f, indent=2)
    
    # Save ACE sections
    with open(os.path.join(output_dir, 'ace_sections.json'), 'w') as f:
        json.dump(ace_sections, f, indent=2)
    
    print(f"Saved parsed data to {output_dir}/")

