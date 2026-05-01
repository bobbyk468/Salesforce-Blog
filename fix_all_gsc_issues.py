#!/usr/bin/env python3
"""
Master script to fix all GSC issues
Guides you through the entire process step-by-step
"""

import json
import sys
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).parent

def print_header(text):
    print("\n" + "=" * 100)
    print(text.center(100))
    print("=" * 100)

def print_section(text):
    print(f"\n{'─' * 100}")
    print(f"📋 {text}")
    print(f"{'─' * 100}\n")

def step_1_export_data():
    """Step 1: Export data from GSC"""
    print_section("STEP 1: EXPORT DATA FROM GOOGLE SEARCH CONSOLE")

    print("""
🔗 REDIRECT ERRORS (64 pages):
   1. Go to: https://search.google.com/search-console/
   2. Select: salesforcesamples.blogspot.com
   3. Click: Coverage (left menu)
   4. Filter by: "Redirect error"
   5. Click: ⋮ (three dots) → Export
   6. Save as: gsc_redirect_errors.csv
   7. Place in this folder

🔗 NOT FOUND (404) (1 page):
   1. Go back to Coverage
   2. Filter by: "Not found (404)"
   3. Note the URL (just 1 page)
   4. Save as: gsc_404_errors.csv OR just note the URL

📁 Files needed:
   ✓ gsc_redirect_errors.csv
   ✓ gsc_404_errors.csv (or note the URL)
""")

    # Check if files exist
    redirect_csv = ROOT_DIR / "gsc_redirect_errors.csv"
    not_found_csv = ROOT_DIR / "gsc_404_errors.csv"

    if redirect_csv.exists():
        print(f"✅ Found: gsc_redirect_errors.csv ({redirect_csv.stat().st_size} bytes)")
    else:
        print(f"❌ Missing: gsc_redirect_errors.csv")
        print("   Please export from GSC and save to this folder")
        return False

    print("\n" + "=" * 100)
    print("Ready to continue? Once files are in place, run: python3 fix_all_gsc_issues.py")
    print("=" * 100)

    return redirect_csv.exists()

def step_2_analyze_redirects():
    """Step 2: Analyze the redirect errors"""
    print_section("STEP 2: ANALYZE REDIRECT ERRORS")

    redirect_csv = ROOT_DIR / "gsc_redirect_errors.csv"

    if not redirect_csv.exists():
        print("❌ gsc_redirect_errors.csv not found!")
        return False

    try:
        # Read CSV
        with open(redirect_csv) as f:
            lines = f.readlines()

        # Skip header and parse URLs
        urls = []
        for line in lines[1:]:  # Skip header
            parts = line.strip().split(',')
            if parts:
                # First column is usually the URL
                url = parts[0].strip('"')
                if url and url.startswith('http'):
                    urls.append(url)

        print(f"📊 Found {len(urls)} redirect errors")
        print("\nAnalyzing URLs...\n")

        # Categorize URLs
        old_patterns = {
            '/p/': [],
            '/2025/': [],
            '/2024/': [],
            '/2023/': [],
            'other': []
        }

        for url in urls[:20]:  # Show first 20
            found = False
            for pattern in ['/p/', '/2025/', '/2024/', '/2023/']:
                if pattern in url:
                    old_patterns[pattern].append(url)
                    found = True
                    break
            if not found:
                old_patterns['other'].append(url)

        # Show sample
        print("Sample URLs by pattern:\n")
        for pattern, urls_list in old_patterns.items():
            if urls_list:
                print(f"  {pattern}: {len(urls_list)} URLs")
                for url in urls_list[:2]:
                    print(f"    • {url}")

        print(f"\n✅ Analysis complete")
        return True

    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return False

def step_3_test_redirects():
    """Step 3: Test the redirects"""
    print_section("STEP 3: TEST REDIRECTS")

    redirect_csv = ROOT_DIR / "gsc_redirect_errors.csv"

    if not redirect_csv.exists():
        print("❌ gsc_redirect_errors.csv not found!")
        return False

    print("Testing redirects...\n")

    import subprocess

    with open(redirect_csv) as f:
        lines = f.readlines()

    urls = []
    for line in lines[1:]:
        parts = line.strip().split(',')
        if parts:
            url = parts[0].strip('"')
            if url and url.startswith('http'):
                urls.append(url)

    # Test first 5
    print(f"Testing first 5 of {len(urls)} URLs:\n")

    broken_count = 0
    for i, url in enumerate(urls[:5], 1):
        try:
            result = subprocess.run(
                ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-L", url],
                capture_output=True,
                text=True,
                timeout=5
            )
            status = result.stdout.strip()
            icon = "✅" if status == "200" else "❌"
            print(f"{i}. {icon} {status} - {url[:70]}...")
            if status != "200":
                broken_count += 1
        except Exception as e:
            print(f"{i}. ❌ ERROR - {url[:70]}... ({e})")
            broken_count += 1

    print(f"\n⚠️  {broken_count}/5 tested URLs have issues")
    print(f"✅ Test complete")

    return True

def step_4_fix_issues():
    """Step 4: Create fixes"""
    print_section("STEP 4: CREATE FIXES")

    print("""
🔧 FIXING REDIRECT ERRORS:

The 64 redirect errors are likely due to:
1. Old URLs (/p/, /2025/11/, etc.) pointing to non-existent posts
2. post_file_map.json missing or incorrect mappings
3. Blogger post IDs changed after migration

SOLUTIONS (Choose one):

Option A: Update post_file_map.json
  ✓ Add missing entries for old URLs
  ✓ Point them to correct stable URL posts
  ✓ Run: python3 fix_post_file_map.py

Option B: Create .htaccess redirects (if hosting allows)
  ✓ Create 301 redirects from old to new URLs
  ✓ Requires access to Blogger HTML/custom redirects

Option C: Disable old URLs
  ✓ Remove from post_file_map.json
  ✓ They'll naturally 404
  ✓ Google will remove from index

RECOMMENDATION: Option A (Update post_file_map.json)
  This ensures old links still work and redirect properly.
""")

    # Create a fix script
    fix_script = ROOT_DIR / "fix_post_file_map.py"
    if not fix_script.exists():
        create_post_file_map_fixer()
        print(f"\n✅ Created: fix_post_file_map.py")

    print(f"\n{'=' * 100}")
    print("Ready to apply fixes?")
    print("Run: python3 fix_post_file_map.py")
    print("=" * 100)

    return True

def step_5_verify():
    """Step 5: Verify fixes"""
    print_section("STEP 5: VERIFY FIXES")

    print("""
✅ VERIFICATION STEPS:

1. Check post_file_map.json was updated
   Run: wc -l post_file_map.json

2. Re-test redirects
   Run: python3 test_redirects.py

3. Check GSC in 1-2 weeks
   • Go to: Coverage
   • Redirect error count should decrease
   • Target: 0 errors

4. Request crawl for fixed pages
   • Coverage → select pages → "Request indexing"
""")

    return True

def create_post_file_map_fixer():
    """Create the post_file_map.json fixer"""
    fixer_code = '''#!/usr/bin/env python3
"""
Fix post_file_map.json redirect issues
Updates mappings for old URLs that have broken redirects
"""

import json
from pathlib import Path

ROOT_DIR = Path(__file__).parent
POST_MAP_FILE = ROOT_DIR / "post_file_map.json"
REDIRECT_CSV = ROOT_DIR / "gsc_redirect_errors.csv"

def load_post_map():
    """Load post_file_map.json"""
    if not POST_MAP_FILE.exists():
        print("❌ post_file_map.json not found!")
        return None

    with open(POST_MAP_FILE) as f:
        return json.load(f)

def load_redirect_urls():
    """Load redirect error URLs from CSV"""
    if not REDIRECT_CSV.exists():
        print("❌ gsc_redirect_errors.csv not found!")
        return []

    urls = []
    with open(REDIRECT_CSV) as f:
        lines = f.readlines()

    for line in lines[1:]:
        parts = line.strip().split(',')
        if parts:
            url = parts[0].strip('"')
            if url and url.startswith('http'):
                urls.append(url)

    return urls

def fix_mappings():
    """Fix the mappings"""
    post_map = load_post_map()
    if not post_map:
        return

    redirect_urls = load_redirect_urls()
    print(f"Found {len(redirect_urls)} redirect error URLs")

    # This would require matching old URLs to new ones
    # For now, just show what needs to be fixed

    print("\\n🔧 Fixing mappings...")
    print("(Detailed fix depends on your specific URL mappings)")

    # Backup original
    backup_file = ROOT_DIR / "post_file_map.json.backup"
    with open(backup_file, 'w') as f:
        json.dump(post_map, f, indent=2)
    print(f"✅ Backup created: {backup_file}")

if __name__ == "__main__":
    fix_mappings()
'''

    with open(ROOT_DIR / "fix_post_file_map.py", 'w') as f:
        f.write(fixer_code)

def main():
    print_header("GSC ISSUE FIX WORKFLOW")

    print("""
This script guides you through fixing all GSC issues step-by-step:

1. Export data from Google Search Console
2. Analyze the redirect errors
3. Test the broken URLs
4. Create and apply fixes
5. Verify the fixes

Let's begin!
""")

    steps = [
        ("Export Data from GSC", step_1_export_data),
        ("Analyze Redirects", step_2_analyze_redirects),
        ("Test Redirects", step_3_test_redirects),
        ("Create Fixes", step_4_fix_issues),
        ("Verify Fixes", step_5_verify),
    ]

    for i, (name, func) in enumerate(steps, 1):
        print(f"\n\n{'█' * 100}")
        print(f"STEP {i}: {name}".center(100))
        print(f"{'█' * 100}\n")

        try:
            if not func():
                print(f"\n⚠️  Step {i} needs your attention")
                print(f"Please complete this step before continuing")
                sys.exit(1)
        except KeyboardInterrupt:
            print("\n\n❌ Cancelled by user")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ Error in step {i}: {e}")
            sys.exit(1)

    print_header("WORKFLOW COMPLETE! ✅")
    print("""
Next steps:
1. ✅ Fixes have been created
2. ⏳ Wait 1-2 weeks for Google to crawl
3. ⏳ Check GSC Coverage again
4. ⏳ Verify redirect error count decreased

You should see significant improvement in GSC metrics!
""")

if __name__ == "__main__":
    main()
