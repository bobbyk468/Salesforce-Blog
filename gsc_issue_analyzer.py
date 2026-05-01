#!/usr/bin/env python3
"""
Google Search Console Issue Analyzer & Validator
Analyzes GSC coverage issues and provides fix recommendations
"""

import json
from pathlib import Path
from datetime import datetime

# GSC Issues Data
GSC_ISSUES = {
    "Redirect error": {
        "count": 64,
        "source": "Website",
        "status": "Started",
        "severity": "CRITICAL",
        "description": "URLs with broken redirect chains or malformed redirects",
    },
    "Page with redirect": {
        "count": 14,
        "source": "Website",
        "status": "Started",
        "severity": "MEDIUM",
        "description": "Pages that redirect to another URL (may be intentional)",
    },
    "Blocked by robots.txt": {
        "count": 5,
        "source": "Website",
        "status": "Started",
        "severity": "INFO",
        "description": "Pages blocked by robots.txt (expected with new robots.txt)",
    },
    "Not found (404)": {
        "count": 1,
        "source": "Website",
        "status": "Started",
        "severity": "CRITICAL",
        "description": "Pages that return 404 error",
    },
    "Crawled - currently not indexed": {
        "count": 5,
        "source": "Google systems",
        "status": "Started",
        "severity": "MEDIUM",
        "description": "Pages crawled but not added to index (may index later)",
    },
    "Alternate page with proper canonical tag": {
        "count": 3,
        "source": "Website",
        "status": "Passed",
        "severity": "OK",
        "description": "Duplicate pages with correct canonical tags (expected)",
    },
    "Discovered - currently not indexed": {
        "count": 10,
        "source": "Google systems",
        "status": "Passed",
        "severity": "LOW",
        "description": "Pages found but not crawled yet (will be indexed naturally)",
    },
}

def print_header(text, level=1):
    """Print formatted header"""
    if level == 1:
        print("\n" + "=" * 100)
        print(text.center(100))
        print("=" * 100)
    else:
        print(f"\n{'─' * 100}")
        print(f"📋 {text}")
        print(f"{'─' * 100}")

def analyze_issues():
    """Analyze all GSC issues"""
    print_header("GOOGLE SEARCH CONSOLE ISSUE ANALYSIS")

    # Summary stats
    total_issues = sum(issue["count"] for issue in GSC_ISSUES.values())
    critical_issues = sum(
        issue["count"] for issue in GSC_ISSUES.values()
        if issue["severity"] == "CRITICAL"
    )

    print(f"\n📊 SUMMARY STATISTICS")
    print(f"{'─' * 100}")
    print(f"Total issue pages:     {total_issues}")
    print(f"Critical issues:       {critical_issues} pages (MUST FIX)")
    print(f"Medium priority:       {sum(issue['count'] for issue in GSC_ISSUES.values() if issue['severity'] == 'MEDIUM')} pages")
    print(f"Low/Info priority:     {sum(issue['count'] for issue in GSC_ISSUES.values() if issue['severity'] in ['LOW', 'INFO', 'OK'])} pages")

    # Detailed analysis by severity
    print_header("ISSUES BY SEVERITY", 2)

    # Critical issues
    print(f"\n🔴 CRITICAL (Must Fix Immediately)")
    for issue_name, details in GSC_ISSUES.items():
        if details["severity"] == "CRITICAL":
            print(f"\n   ► {issue_name}")
            print(f"     Pages: {details['count']}")
            print(f"     Description: {details['description']}")

    # Medium priority
    print(f"\n🟡 MEDIUM PRIORITY (Should Fix)")
    for issue_name, details in GSC_ISSUES.items():
        if details["severity"] == "MEDIUM":
            print(f"\n   ► {issue_name}")
            print(f"     Pages: {details['count']}")
            print(f"     Description: {details['description']}")

    # Low/OK
    print(f"\n🟢 LOW PRIORITY / EXPECTED (No Action Needed)")
    for issue_name, details in GSC_ISSUES.items():
        if details["severity"] in ["LOW", "INFO", "OK"]:
            print(f"\n   ► {issue_name}")
            print(f"     Pages: {details['count']}")
            print(f"     Description: {details['description']}")

def provide_solutions():
    """Provide solutions for each issue"""
    print_header("FIX RECOMMENDATIONS", 2)

    solutions = {
        "Redirect error": {
            "priority": "CRITICAL",
            "cause": [
                "Redirect chains (A→B→C instead of A→C)",
                "Redirect loop (A→B→A)",
                "Malformed redirect (invalid URL syntax)",
                "Old release-dependent URLs pointing to broken redirects",
            ],
            "solutions": [
                "1. Identify which 64 pages have redirect errors",
                "2. Check if they're old URL patterns (/p/, /2025/11/, etc.)",
                "3. Verify redirects in post_file_map.json are correct",
                "4. Use: curl -I https://salesforcesamples.blogspot.com/old-page",
                "5. Check if Blogger changed the redirect structure",
                "6. Update redirect mappings to point directly to new stable URLs",
                "7. Remove redirect chains",
            ],
            "tools": [
                "Check GSC Coverage Report → select 'Redirect error'",
                "Export list of affected URLs",
                "Test each with: curl -L -I [URL]",
                "Create fix_redirects.py script",
            ],
        },
        "Page with redirect": {
            "priority": "MEDIUM",
            "cause": [
                "Expected for old URL patterns → new stable URLs",
                "14 pages likely from our URL migration",
            ],
            "solutions": [
                "1. Verify redirects are working (302/301 and valid destination)",
                "2. Check if destination is a valid stable URL",
                "3. Monitor if pages eventually index properly",
                "4. If after 2 weeks they don't index, consider updating internal links",
            ],
            "expected": "This is EXPECTED due to stable URL migration",
        },
        "Blocked by robots.txt": {
            "priority": "EXPECTED",
            "cause": [
                "Exactly what we want - blocking archive pages",
                "Pages matching: /2024/, /2025/, /202*, /*/*/, /feeds/, etc.",
            ],
            "solutions": [
                "1. Verify these are pages we intended to block",
                "2. Check if the 5 pages are from our block list",
                "3. This is INTENDED behavior - no fix needed",
                "4. Monitor GSC - these should disappear from 'Excluded' list in 1-2 weeks",
            ],
            "expected": "This is EXPECTED and CORRECT",
        },
        "Not found (404)": {
            "priority": "CRITICAL",
            "cause": [
                "1 page is returning 404 status code",
                "Page doesn't exist on server",
                "May be deleted or moved without redirect",
            ],
            "solutions": [
                "1. Check GSC Coverage → 'Not found' → see which URL",
                "2. Test URL in browser: https://salesforcesamples.blogspot.com/[path]",
                "3. If page should exist:",
                "   - Check if it's in generated-pages/ folder",
                "   - Verify it was deployed to Blogger",
                "   - Check if post_file_map.json has correct mapping",
                "4. If page was deleted intentionally:",
                "   - Remove from sitemap.xml",
                "   - Request indexing removal in GSC",
                "5. Check Blogger for deleted posts that need redirects",
            ],
        },
        "Crawled - currently not indexed": {
            "priority": "MEDIUM",
            "cause": [
                "Google crawled pages but didn't add to index",
                "May be due to: thin content, noindex tag, soft 404, or low quality",
            ],
            "solutions": [
                "1. Check if these pages have noindex meta tag",
                "2. Verify page content is substantial (not duplicate/thin)",
                "3. Check if canonical tag points elsewhere",
                "4. Monitor - may index naturally in 1-2 weeks",
                "5. If critical pages, request crawl in GSC",
            ],
        },
        "Alternate page with proper canonical tag": {
            "priority": "NO ACTION",
            "cause": "This is expected - indicates proper duplicate handling",
            "solutions": [
                "✅ No action needed - this is correct",
                "These are properly configured alternate/duplicate pages",
            ],
        },
        "Discovered - currently not indexed": {
            "priority": "WAIT",
            "cause": "Google found pages but hasn't crawled them yet",
            "solutions": [
                "1. Wait 1-2 weeks for natural crawling",
                "2. Optionally request crawl in GSC: Coverage → Discovered",
                "3. Ensure pages are in sitemap.xml",
                "4. Check if pages have good internal linking",
            ],
        },
    }

    for issue_name, details in solutions.items():
        if issue_name in GSC_ISSUES:
            issue = GSC_ISSUES[issue_name]
            severity = details["priority"]

            # Severity emoji
            emoji = {"CRITICAL": "🔴", "MEDIUM": "🟡", "EXPECTED": "🟢",
                    "NO ACTION": "✅", "WAIT": "⏳"}.get(severity, "⚪")

            print(f"\n{emoji} {issue_name} ({issue['count']} pages)")
            print(f"   Priority: {severity}")
            print(f"   Cause: {', '.join(details.get('cause', []))}")
            print(f"\n   Solutions:")
            for solution in details.get("solutions", []):
                print(f"      {solution}")
            if "expected" in details:
                print(f"\n   ✅ {details['expected']}")

def action_plan():
    """Create prioritized action plan"""
    print_header("PRIORITIZED ACTION PLAN", 2)

    print("""
┌─────────────────────────────────────────────────────────────────────────────┐
│ IMMEDIATE ACTIONS (Do These First)                                          │
└─────────────────────────────────────────────────────────────────────────────┘

1️⃣  FIX REDIRECT ERRORS (64 pages) - CRITICAL
    └─ These are broken redirect chains from the URL migration
    └─ Impact: High - prevents pages from indexing
    └─ Action:
       • Go to GSC Coverage → Redirect error
       • Export the list of 64 URLs
       • Check if they're old URL patterns (/p/, /2025/11/, etc.)
       • Verify post_file_map.json has correct mappings
       • Create redirect mapping fixes
       • Deploy fixes to Blogger
    └─ Timeline: Do today/tomorrow

2️⃣  FIX 404 ERROR (1 page) - CRITICAL
    └─ One page is returning Not Found
    └─ Impact: Medium - blocks one page from indexing
    └─ Action:
       • Identify which URL in GSC
       • Check if it exists in Blogger
       • Either fix the URL or remove from sitemap
    └─ Timeline: Do today

┌─────────────────────────────────────────────────────────────────────────────┐
│ SECONDARY ACTIONS (Do Next Week)                                            │
└─────────────────────────────────────────────────────────────────────────────┘

3️⃣  MONITOR REDIRECT PAGES (14 pages) - MEDIUM
    └─ Pages with working redirects (expected after URL migration)
    └─ Action:
       • Wait 1 week for Google to process redirects
       • Re-check GSC in 7 days
       • If still not indexed, consider updating internal links
    └─ Timeline: Check next week

4️⃣  REVIEW CRAWLED NOT INDEXED (5 pages) - MEDIUM
    └─ Pages Google crawled but didn't index
    └─ Action:
       • Check if pages have good content
       • Verify no noindex tags
       • Monitor - may index naturally
    └─ Timeline: Monitor this week

┌─────────────────────────────────────────────────────────────────────────────┐
│ EXPECTED/NO ACTION (Already Correct)                                        │
└─────────────────────────────────────────────────────────────────────────────┘

5️⃣  BLOCKED BY ROBOTS.TXT (5 pages) ✅ - EXPECTED
    └─ This is intentional - these pages should be blocked
    └─ No action needed

6️⃣  CANONICAL TAGS (3 pages) ✅ - EXPECTED
    └─ Duplicate pages correctly tagged
    └─ No action needed

7️⃣  DISCOVERED PAGES (10 pages) ⏳ - WAIT
    └─ Not crawled yet - will happen naturally
    └─ No action needed now
    └─ Check in 1-2 weeks
""")

def main():
    print("\n")
    analyze_issues()
    provide_solutions()
    action_plan()

    # Save report
    print_header("SAVING REPORT", 2)

    report = {
        "analyzed_date": datetime.now().isoformat(),
        "total_issues": sum(issue["count"] for issue in GSC_ISSUES.values()),
        "critical_count": sum(
            issue["count"] for issue in GSC_ISSUES.values()
            if issue["severity"] == "CRITICAL"
        ),
        "issues": GSC_ISSUES,
        "action_items": [
            {"priority": 1, "issue": "Redirect error", "pages": 64, "action": "Fix broken redirects"},
            {"priority": 2, "issue": "Not found (404)", "pages": 1, "action": "Identify and fix 404 page"},
            {"priority": 3, "issue": "Page with redirect", "pages": 14, "action": "Monitor (expected)"},
            {"priority": 4, "issue": "Crawled - not indexed", "pages": 5, "action": "Monitor"},
            {"priority": 5, "issue": "Blocked by robots.txt", "pages": 5, "action": "No action (expected)"},
            {"priority": 6, "issue": "Discovered - not indexed", "pages": 10, "action": "Wait (expected)"},
            {"priority": 7, "issue": "Canonical tags", "pages": 3, "action": "No action (expected)"},
        ],
    }

    report_file = Path(__file__).parent / "gsc_analysis_report.json"
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)

    print(f"✅ Report saved to: gsc_analysis_report.json")

    print("\n" + "=" * 100)
    print("NEXT STEP: Check GSC Coverage for specific URLs of redirect errors & 404s".center(100))
    print("=" * 100 + "\n")

if __name__ == "__main__":
    main()
