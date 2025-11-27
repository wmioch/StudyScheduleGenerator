"""
Study Timetable Generator - Main CLI entry point

Orchestrates all modules to generate a complete study schedule.
"""

import argparse
import sys
from datetime import datetime, date
from pathlib import Path

import config
import calendar_integration
import calendar_creator
import data_parsers
import availability as avail_module
import tasks
import scheduler
import output_generator
from completion_manifest import load_completion_manifest


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="ACEM Fellowship Study Timetable Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py
    Generate schedule (loads Google Calendar and Deputy shifts automatically)
  
  python main.py --create-calendar
    Generate schedule and automatically create/populate Google Calendar
  
  python main.py --create-calendar --reuse-calendar
    Reuse existing "ACEM Study Schedule" calendar and add events
  
  python main.py --create-calendar --reuse-calendar --clear-calendar
    Clear all events from existing calendar, then repopulate with new schedule
  
  python main.py --create-calendar --reuse-calendar --calendar-name "My Study Schedule"
    Reuse calendar named "My Study Schedule" and populate it
  
  python main.py --create-calendar --reuse-calendar --clear-calendar --calendar-name "My Study Schedule"
    Clear and repopulate custom-named calendar
        """
    )
    
    parser.add_argument(
        '--start-date', type=str, default='2025-11-18',
        help='Start date (YYYY-MM-DD) [default: %(default)s]'
    )
    parser.add_argument(
        '--end-date', type=str, default='2026-02-07',
        help='End date (YYYY-MM-DD) [default: %(default)s]'
    )
    parser.add_argument(
        '--deputy', type=str, default='deputy.ics',
        help='Path to Deputy roster .ics file [default: %(default)s]'
    )
    parser.add_argument(
        '--acem-pdf', type=str, default='acem_study_guide.pdf',
        help='Path to ACEM study guide PDF [default: %(default)s]'
    )
    parser.add_argument(
        '--ace-html', type=str, default='ace_videos.html',
        help='Path to ACE videos HTML export [default: %(default)s]'
    )
    parser.add_argument(
        '--output', type=str, default=config.OUTPUT_FOLDER,
        help='Output folder for CSVs [default: %(default)s]'
    )
    parser.add_argument(
        '--no-output', action='store_true',
        help='Do not generate output files (for testing)'
    )
    parser.add_argument(
        '--create-calendar', action='store_true',
        help='Automatically create and populate a Google Calendar with the study schedule'
    )
    parser.add_argument(
        '--calendar-name', type=str, default='ACEM Study Schedule',
        help='Name for the created calendar [default: %(default)s]'
    )
    parser.add_argument(
        '--reuse-calendar', action='store_true',
        help='Reuse existing calendar if it exists (default is to create new)'
    )
    parser.add_argument(
        '--clear-calendar', action='store_true',
        help='Delete all events from the calendar before populating (requires --reuse-calendar)'
    )
    parser.add_argument(
        '--completion-manifest', type=str, default=None,
        help='Path to topic completion checklist CSV to skip already-completed study tasks'
    )
    
    args = parser.parse_args()
    
    # Parse dates
    try:
        start_date = datetime.strptime(args.start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(args.end_date, '%Y-%m-%d').date()
    except ValueError as e:
        print(f"ERROR: Invalid date format: {e}")
        print("Use YYYY-MM-DD format")
        sys.exit(1)
    
    if start_date > end_date:
        print("ERROR: Start date must be before end date")
        sys.exit(1)
    
    print("=" * 70)
    print("ACEM Fellowship Study Timetable Generator")
    print("=" * 70)
    print()
    print(f"Planning window: {start_date} to {end_date}")
    print()
    
    try:
        # ============================================================
        # STEP 1: Load calendars and rosters
        # ============================================================
        print("STEP 1: Loading calendars and rosters...")
        print("-" * 70)
        
        events = calendar_integration.fetch_all_events(
            start_date, end_date,
            use_google=True,  # Always use Google Calendar
            deputy_ics_path=args.deputy
        )
        print()
        
        # ============================================================
        # STEP 2: Load and parse study content
        # ============================================================
        print("STEP 2: Loading study content...")
        print("-" * 70)
        
        acem_topics, ace_sections = data_parsers.load_or_create_study_data(
            args.acem_pdf,
            args.ace_html
        )
        print()
        
        # ============================================================
        # STEP 3: Build availability map
        # ============================================================
        print("STEP 3: Building availability map...")
        print("-" * 70)
        
        availability = avail_module.build_availability_map(
            start_date, end_date, events
        )
        print(f"[OK] Analyzed {len(availability)} days")
        print()
        
        # ============================================================
        # STEP 4: Create topic tracker and build study plan
        # ============================================================
        print("STEP 4: Building study plan with topics and videos...")
        print("-" * 70)
        
        # Create topic tracker
        topic_tracker = tasks.TopicTracker()
        
        # Register foundational topics first (must study before all others)
        for foundational_topic in config.FOUNDATIONAL_TOPICS:
            topic_tracker.get_or_create_topic(foundational_topic, is_expert=True)
        
        # Register live ACE sessions
        for session_date, (topic, _, _) in config.ACE_LIVE_SESSIONS.items():
            if start_date <= session_date <= end_date:
                topic_tracker.register_live_session(topic, session_date, is_expert=True)
        
        # Register Wednesday teaching sessions
        for teaching_date, (topic, is_ent) in config.WEDNESDAY_TEACHING_SCHEDULE.items():
            if start_date <= teaching_date <= end_date:
                topic_tracker.register_wednesday_teaching(topic, teaching_date)
        
        # Register ACE videos from parsed content
        if ace_sections:
            for section, items in ace_sections.items():
                if "(Videos)" in section:
                    topic_name = section.replace(" (Videos)", "")
                    for video in items:
                        # Try to determine if expert level (simplified heuristic)
                        is_expert = any(keyword in topic_name.lower() for keyword in 
                                      ['airway', 'respiratory', 'cardio', 'toxicology', 'resus', 'trauma'])
                        topic_tracker.register_video(topic_name, video, is_expert=is_expert)
        
        print(f"[OK] Discovered {len(topic_tracker.get_all_topics())} unique topics")
        print(f"[OK] Expert topics: {len(topic_tracker.get_expert_topics())}")
        print()
        
        # Load completion manifest if provided
        if args.completion_manifest:
            print("Loading completion manifest...")
            try:
                manifest = load_completion_manifest(args.completion_manifest)
                topic_tracker.apply_completion_manifest(manifest)
                completed_count = sum(len(v) for v in manifest.completed_items.values())
                print(f"[OK] Loaded completion manifest with {completed_count} completed items")
            except Exception as e:
                print(f"ERROR: Failed to load completion manifest: {e}")
                sys.exit(1)
            print()
        
        # ============================================================
        # STEP 5: Run scheduling algorithm
        # ============================================================
        print("STEP 5: Running multi-pass scheduling algorithm...")
        print("-" * 70)
        
        debug_log = []  # Capture detailed scheduling decisions
        result = scheduler.schedule_tasks(
            availability, topic_tracker,
            debug_log=debug_log
        )
        print()
        
        # ============================================================
        # STEP 6: Generate outputs
        # ============================================================
        output_dir = None
        if not args.no_output:
            print("STEP 6: Generating output files...")
            print("-" * 70)
            
            output_dir = output_generator.generate_all_outputs(
                availability,
                args.output,
                debug_log=debug_log,
                topic_tracker=topic_tracker
            )
            print()
            
            # Print summary report
            output_generator.print_summary_report(availability)
        else:
            print("STEP 6: Skipping output generation (--no-output flag)")
            output_generator.print_summary_report(availability)
        
        # ============================================================
        # STEP 7: (Optional) Create and populate Google Calendar
        # ============================================================
        calendar_id = None
        if args.create_calendar:
            print()
            print("STEP 7: Creating and populating Google Calendar...")
            print("-" * 70)
            
            calendar_id = calendar_creator.create_and_populate_calendar(
                availability,
                calendar_name=args.calendar_name,
                reuse_existing=args.reuse_calendar,
                clear_existing=args.clear_calendar
            )
            
            if calendar_id:
                print(f"[OK] Calendar created successfully!")
            else:
                print(f"WARNING: Calendar creation failed, but schedule files are ready")
            print()
        
        # Print final summary
        print("=" * 70)
        print("[OK] Schedule generation complete!")
        
        if output_dir:
            print(f"\nFiles saved to: {output_dir}")
        
        print()
        print("Next steps:")
        
        if args.create_calendar and calendar_id:
            print("1. Open Google Calendar to view your study schedule")
            print("2. Customize event colors if needed")
            print("3. Set reminders for important study sessions")
            print("4. Review debug_log.csv if you need to understand scheduling decisions")
        else:
            print("1. Review debug_log.csv to understand scheduling decisions")
            if output_dir:
                print("2. Import study_timetable.csv into Google Calendar")
            print("3. Track weekly hours in weekly_summary.csv")
        
        print("=" * 70)
        
    except KeyboardInterrupt:
        print("\n\nCancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

