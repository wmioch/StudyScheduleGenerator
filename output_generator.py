"""
Output CSV generation for study timetable, debug log, weekly summary, and scheduling decisions log.
"""

import os
import csv
from datetime import datetime, date, time
from typing import Dict, List
import collections

import config
from availability import DayAvailability, get_busy_detail_string
from completion_manifest import generate_completion_manifest


class CSVGenerator:
    """Generate output CSVs"""
    
    @staticmethod
    def generate_timetable_csv(availability: Dict[date, DayAvailability],
                              output_path: str):
        """
        Generate study timetable CSV in calendar-import format.
        
        Columns: Subject, Start Date, Start Time, End Date, End Time, All Day Event, Description
        """
        rows = []
        
        for current_date in sorted(availability.keys()):
            day_avail = availability[current_date]
            
            for event in day_avail.study_events:
                start_time = event['start_time']
                end_time = event['end_time']
                title = event['title']
                hours = event.get('hours', 0)
                
                # Format dates and times
                date_str = current_date.strftime(config.DATETIME_FORMAT)
                start_time_str = start_time.strftime(config.TIME_FORMAT)
                end_time_str = end_time.strftime(config.TIME_FORMAT)
                
                # Build description
                description = f"Duration: {hours:.1f}h"
                
                # Add topic-specific guidance
                title_lower = title.lower()
                if 'prep' in title_lower:
                    description += "\n\nPrepare for upcoming session: review key concepts and create study notes."
                elif 'revision' in title_lower:
                    description += "\n\nR1 Revision: Active recall, SAQ-style answers, template refinement."
                elif 'resus' in title_lower or 'intubation' in title_lower:
                    description += "\n\nFocus: Adult RSI, ventilator settings, shock management."
                elif 'toxicology' in title_lower:
                    description += "\n\nFocus: Tox syndromes, assessment, modifiers."
                elif 'ace' in title_lower.upper():
                    description += "\n\nWatch ACE video/notes, make active notes, identify key learning points."
                
                rows.append({
                    'Subject': title,
                    'Start Date': date_str,
                    'Start Time': start_time_str,
                    'End Date': date_str,
                    'End Time': end_time_str,
                    'All Day Event': 'False',
                    'Description': description,
                })
        
        # Write CSV
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=config.CSV_COLUMNS_TIMETABLE)
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"[OK] Generated {output_path} ({len(rows)} events)")
    
    @staticmethod
    def generate_debug_log_csv(availability: Dict[date, DayAvailability],
                              output_path: str):
        """
        Generate debug log CSV with reasoning for each day.
        """
        rows = []
        
        for current_date in sorted(availability.keys()):
            day_avail = availability[current_date]
            
            # Determine reason code
            if day_avail.is_post_night:
                reason_code = config.ReasonCode.FULL_RECOVERY_NIGHT
                reason_text = "Full recovery day after night shift – no study."
                has_study = False
            elif day_avail.is_fixed_no_study or day_avail.is_melbourne_no_study:
                reason_code = config.ReasonCode.NO_STUDY_RULE
                reason_text = "Fixed no-study date or Melbourne trip – no study."
                has_study = False
            elif not day_avail.free_windows:
                reason_code = config.ReasonCode.FULLY_BUSY
                reason_text = "Day fully committed with work/events – no free windows."
                has_study = False
            elif day_avail.study_events:
                reason_code = config.ReasonCode.HAS_STUDY
                reason_text = "Study allocated based on priority scheduling algorithm."
                has_study = True
            else:
                reason_code = config.ReasonCode.ALG_CHOICE
                reason_text = "Free windows available but algorithm chose not to allocate (e.g., weekly target met)."
                has_study = False
            
            # Calculate week hours
            year, week, _ = current_date.isocalendar()
            week_hours = 0.0
            for event in day_avail.study_events:
                week_hours += event.get('hours', 0)
            
            # Format date
            date_str = current_date.strftime(config.DATETIME_FORMAT)
            
            # Get busy details
            busy_detail = get_busy_detail_string(day_avail)
            
            rows.append({
                'Date': date_str,
                'HasStudy': 'True' if has_study else 'False',
                'ReasonCode': reason_code,
                'ReasonText': reason_text,
                'WeekHoursAfterScheduling': f"{week_hours:.1f}",
                'NumStudyEvents': len(day_avail.study_events),
                'IsFullRecoveryNight': 'True' if day_avail.is_post_night else 'False',
                'IsPartialRecoveryDay': 'True' if day_avail.is_post_pm else 'False',
                'IsNightStartDay': 'True' if day_avail.is_night_start else 'False',
                'IsFixedNoStudyDate': 'True' if day_avail.is_fixed_no_study else 'False',
                'IsMelbourneNoStudy': 'True' if day_avail.is_melbourne_no_study else 'False',
                'BusyDetail': busy_detail,
            })
        
        # Write CSV
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=config.CSV_COLUMNS_DEBUG)
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"[OK] Generated {output_path} ({len(rows)} days)")
    
    @staticmethod
    def generate_weekly_summary_csv(availability: Dict[date, DayAvailability],
                                   output_path: str):
        """
        Generate weekly summary CSV with total study hours per week.
        """
        # Collect hours by week
        week_hours = collections.defaultdict(float)
        
        for current_date, day_avail in availability.items():
            year, week, _ = current_date.isocalendar()
            week_key = (year, week)
            
            for event in day_avail.study_events:
                week_hours[week_key] += event.get('hours', 0)
        
        rows = []
        for (year, week), hours in sorted(week_hours.items()):
            rows.append({
                'ISOYear': year,
                'ISOWeek': week,
                'TotalStudyHours': f"{hours:.1f}",
            })
        
        # Write CSV
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=config.CSV_COLUMNS_WEEKLY)
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"[OK] Generated {output_path} ({len(rows)} weeks)")


def generate_all_outputs(availability: Dict[date, DayAvailability],
                        output_folder: str = config.OUTPUT_FOLDER,
                        debug_log: List[str] = None,
                        topic_tracker=None) -> str:
    """
    Generate all output files (CSVs and scheduling log).
    
    Args:
        availability: Day availability dictionary
        output_folder: Output folder path
        debug_log: Optional list of detailed scheduling decisions
        topic_tracker: Optional TopicTracker for generating completion manifest
    
    Returns:
        Path to output directory
    """
    # Create timestamped output directory
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = os.path.join(output_folder, timestamp)
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"\n=== Generating Outputs ===\n")
    print(f"Output directory: {output_dir}\n")
    
    # Generate each CSV
    timetable_path = os.path.join(output_dir, 'study_timetable.csv')
    CSVGenerator.generate_timetable_csv(availability, timetable_path)
    
    day_log_path = os.path.join(output_dir, 'debug_log.csv')
    CSVGenerator.generate_debug_log_csv(availability, day_log_path)
    
    summary_path = os.path.join(output_dir, 'weekly_summary.csv')
    CSVGenerator.generate_weekly_summary_csv(availability, summary_path)
    
    # Generate completion manifest if topic tracker provided
    if topic_tracker:
        generate_completion_manifest(topic_tracker, output_dir)
    
    # Generate detailed scheduling log if provided
    if debug_log:
        scheduling_log_path = os.path.join(output_dir, 'scheduling_decisions.txt')
        with open(scheduling_log_path, 'w', encoding='utf-8') as f:
            f.write("=== Detailed Scheduling Decisions ===\n\n")
            for msg in debug_log:
                f.write(msg + '\n')
        print(f"[OK] Generated {scheduling_log_path} ({len(debug_log)} decisions)")
    
    return output_dir


def print_summary_report(availability: Dict[date, DayAvailability]):
    """Print summary statistics to console"""
    total_days = len(availability)
    study_days = sum(1 for d in availability.values() if d.study_events)
    no_study_days = sum(1 for d in availability.values() 
                       if d.is_fixed_no_study or d.is_melbourne_no_study)
    recovery_days = sum(1 for d in availability.values() if d.is_post_night)
    
    total_hours = sum(
        sum(event.get('hours', 0) for event in day.study_events)
        for day in availability.values()
    )
    
    # Calculate by week
    week_hours = collections.defaultdict(float)
    for day in availability.values():
        year, week, _ = day.date.isocalendar()
        for event in day.study_events:
            week_hours[(year, week)] += event.get('hours', 0)
    
    avg_weekly = total_hours / len(week_hours) if week_hours else 0
    
    print("\n=== Summary Report ===\n")
    print(f"Planning Window: {config.START_DATE} to {config.END_DATE}")
    print(f"Total days: {total_days}")
    print(f"  - Study days: {study_days}")
    print(f"  - Recovery days: {recovery_days}")
    print(f"  - Fixed no-study: {no_study_days}")
    print(f"  - Unscheduled: {total_days - study_days - recovery_days - no_study_days}")
    print(f"\nStudy Hours:")
    print(f"  - Total: {total_hours:.1f}h")
    print(f"  - Average per week: {avg_weekly:.1f}h")
    print(f"  - Target per week: {config.TARGET_WEEKLY_HOURS:.1f}h")
    print(f"  - Weeks at target: {sum(1 for h in week_hours.values() if h >= config.TARGET_WEEKLY_HOURS * 0.95)}/{len(week_hours)}")
    print()

