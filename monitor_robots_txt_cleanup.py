#!/usr/bin/env python3
"""
Monitor robots.txt-based URL cleanup progress
Track how Google naturally excludes pages over 1-2 weeks
"""

import json
from pathlib import Path
from datetime import datetime

TRACKING_FILE = Path(__file__).parent / 'robots_cleanup_tracking.json'

def initialize_tracking():
    """Initialize tracking file"""
    tracking = {
        'method': 'robots.txt (automated)',
        'start_date': datetime.now().isoformat(),
        'expected_completion': 'Apr 30 - May 5, 2026 (1-2 weeks)',
        'initial_indexed': 156,
        'target_indexed': 126,
        'target_excluded': 30,
        'pages_to_block': 55,
        'monitoring_log': []
    }
    
    with open(TRACKING_FILE, 'w') as f:
        json.dump(tracking, f, indent=2)
    
    return tracking

def log_check(indexed_count, excluded_count, notes=''):
    """Log a weekly check of Search Console"""
    if not TRACKING_FILE.exists():
        initialize_tracking()
    
    with open(TRACKING_FILE) as f:
        tracking = json.load(f)
    
    check = {
        'date': datetime.now().isoformat(),
        'indexed': indexed_count,
        'excluded': excluded_count,
        'progress_pct': ((156 - indexed_count) / 30 * 100) if indexed_count <= 156 else 0,
        'notes': notes
    }
    
    tracking['monitoring_log'].append(check)
    
    with open(TRACKING_FILE, 'w') as f:
        json.dump(tracking, f, indent=2)
    
    return check

def display_status():
    """Display current cleanup status"""
    if not TRACKING_FILE.exists():
        initialize_tracking()
    
    with open(TRACKING_FILE) as f:
        tracking = json.load(f)
    
    print("=" * 80)
    print("ROBOTS.TXT CLEANUP PROGRESS MONITOR")
    print("=" * 80)
    
    print(f"\n🤖 Method: {tracking['method']}")
    print(f"📅 Started: {tracking['start_date'][:10]}")
    print(f"⏰ Expected completion: {tracking['expected_completion']}")
    
    print(f"\n📊 Target Results:")
    print(f"   • Initial indexed: {tracking['initial_indexed']} pages")
    print(f"   • Target indexed:  {tracking['target_indexed']} pages ✅")
    print(f"   • Pages to remove: {tracking['pages_to_block']} pages")
    
    if tracking['monitoring_log']:
        latest = tracking['monitoring_log'][-1]
        
        print(f"\n📈 Latest Check ({latest['date'][:10]}):")
        print(f"   • Currently indexed: {latest['indexed']} pages")
        print(f"   • Currently excluded: {latest['excluded']} pages")
        
        removed = tracking['initial_indexed'] - latest['indexed']
        remaining = tracking['target_indexed'] - latest['indexed']
        
        print(f"\n📊 Progress:")
        print(f"   • Removed so far: {removed} pages")
        print(f"   • Remaining to remove: {remaining} pages")
        print(f"   • Progress: {latest['progress_pct']:.0f}%")
        
        # Progress bar
        progress = int(latest['progress_pct'] / 5)
        bar = "█" * progress + "░" * (20 - progress)
        print(f"   [{bar}]")
        
        if latest['notes']:
            print(f"\n📝 Notes: {latest['notes']}")
        
        print(f"\n✅ Timeline:")
        print(f"   • Days elapsed: {(datetime.fromisoformat(latest['date']) - datetime.fromisoformat(tracking['start_date'])).days}")
        print(f"   • Expected: 14 days to complete")
    else:
        print(f"\n⏳ No checks logged yet")
        print(f"   Start by visiting Search Console → Coverage")
        print(f"   Check the 'Indexed' count weekly")
    
    print("\n" + "=" * 80)

def main():
    print("=" * 80)
    print("ROBOTS.TXT CLEANUP MONITORING")
    print("=" * 80)
    
    print("\n🎯 How to use this tracker:")
    print("\n1. WEEKLY: Check Search Console → Coverage")
    print("2. RUN: python3 monitor_robots_txt_cleanup.py --log [indexed] [excluded]")
    print("3. VIEW: python3 monitor_robots_txt_cleanup.py --status")
    
    print("\n" + "=" * 80)
    print("\nExample usage:")
    print("  # Log a check (e.g., 150 indexed, 6 excluded)")
    print("  python3 monitor_robots_txt_cleanup.py --log 150 6")
    print("\n  # View current status")
    print("  python3 monitor_robots_txt_cleanup.py --status")
    
    print("\n" + "=" * 80)
    
    print("\n📋 Expected Progress Timeline:")
    print("""
    Day 0-1:   robots.txt uploaded
               Indexed: 156 pages
               
    Day 3-4:   Google starts respecting robots.txt
               Indexed: 150-153 pages (small decrease)
               
    Day 7-10:  Google re-crawls and excludes pages
               Indexed: 140-145 pages (more removal)
               
    Day 14:    Full cleanup complete
               Indexed: 126 pages ✅
               Excluded: 30 pages ✅
    """)
    
    # Initialize if needed
    if not TRACKING_FILE.exists():
        initialize_tracking()
        print("✅ Tracking file created: robots_cleanup_tracking.json")
    
    display_status()
    
    print("\n" + "=" * 80)
    print("💡 TIP: Check Search Console weekly to see progress!")
    print("=" * 80)

if __name__ == '__main__':
    import sys
    
    if '--log' in sys.argv:
        try:
            idx = int(sys.argv[sys.argv.index('--log') + 1])
            exc = int(sys.argv[sys.argv.index('--log') + 2])
            notes = ' '.join(sys.argv[sys.argv.index('--log') + 3:]) if len(sys.argv) > sys.argv.index('--log') + 3 else ''
            
            check = log_check(idx, exc, notes)
            print(f"✅ Logged: {idx} indexed, {exc} excluded")
            display_status()
        except (ValueError, IndexError):
            print("❌ Usage: python3 monitor_robots_txt_cleanup.py --log [indexed] [excluded] [notes]")
    elif '--status' in sys.argv:
        display_status()
    else:
        main()
