#!/usr/bin/env python3
"""
Validate post_file_map.json for redirect and mapping issues
Identifies entries that might cause GSC redirect errors
"""

import json
from pathlib import Path
from collections import defaultdict

ROOT_DIR = Path(__file__).parent
POST_MAP_FILE = ROOT_DIR / "post_file_map.json"
STABLE_MAP_FILE = ROOT_DIR / "stable_url_mapping.json"

def print_header(text):
    print("\n" + "=" * 100)
    print(text.center(100))
    print("=" * 100)

def validate_post_map():
    """Validate post_file_map.json"""
    print_header("VALIDATING post_file_map.json")

    if not POST_MAP_FILE.exists():
        print("❌ post_file_map.json not found!")
        return False

    with open(POST_MAP_FILE) as f:
        post_map = json.load(f)

    matches = post_map.get("matches", [])
    print(f"\n📊 Total entries: {len(matches)}")

    # Analyze issues
    issues = {
        "missing_blogger_id": [],
        "missing_file": [],
        "missing_stable_url": [],
        "old_url_patterns": [],
        "duplicate_files": defaultdict(list),
        "duplicate_urls": defaultdict(list),
    }

    for i, match in enumerate(matches):
        file_name = match.get("file")
        blogger_id = match.get("blogger_id")
        stable_url = match.get("stable_url")
        url = match.get("url")

        # Check for missing fields
        if not blogger_id or blogger_id == "":
            issues["missing_blogger_id"].append((i, file_name))

        if not file_name:
            issues["missing_file"].append(i)

        if not stable_url:
            issues["missing_stable_url"].append((i, file_name))

        # Check for old URL patterns
        if url and any(pattern in url for pattern in ['/p/', '/2025/', '/2024/', '/2023/']):
            issues["old_url_patterns"].append((i, url))

        # Track duplicates
        if file_name:
            issues["duplicate_files"][file_name].append(i)
        if url:
            issues["duplicate_urls"][url].append(i)

    # Filter to only actual duplicates
    actual_dup_files = {k: v for k, v in issues["duplicate_files"].items() if len(v) > 1}
    actual_dup_urls = {k: v for k, v in issues["duplicate_urls"].items() if len(v) > 1}

    # Report issues
    print(f"\n{'─' * 100}")
    print("ISSUE REPORT")
    print(f"{'─' * 100}\n")

    if issues["missing_blogger_id"]:
        print(f"🔴 Missing Blogger ID ({len(issues['missing_blogger_id'])} entries):")
        for idx, file_name in issues["missing_blogger_id"][:10]:
            print(f"   [{idx}] {file_name}")
        if len(issues["missing_blogger_id"]) > 10:
            print(f"   ... and {len(issues['missing_blogger_id']) - 10} more")

    if issues["missing_stable_url"]:
        print(f"\n🔴 Missing Stable URL ({len(issues['missing_stable_url'])} entries):")
        for idx, file_name in issues["missing_stable_url"][:10]:
            print(f"   [{idx}] {file_name}")

    if issues["old_url_patterns"]:
        print(f"\n🟡 Old URL Patterns ({len(issues['old_url_patterns'])} entries):")
        print(f"   These are old URLs that might cause redirect errors:")
        for idx, url in issues["old_url_patterns"][:10]:
            print(f"   [{idx}] {url}")
        if len(issues["old_url_patterns"]) > 10:
            print(f"   ... and {len(issues['old_url_patterns']) - 10} more")

    if actual_dup_files:
        print(f"\n⚠️  Duplicate Files ({len(actual_dup_files)} entries):")
        for file_name, indices in list(actual_dup_files.items())[:5]:
            print(f"   {file_name}: entries {indices}")

    if actual_dup_urls:
        print(f"\n⚠️  Duplicate URLs ({len(actual_dup_urls)} entries):")
        for url, indices in list(actual_dup_urls.items())[:5]:
            print(f"   {url}: entries {indices}")

    # Summary
    print(f"\n{'─' * 100}")
    print("SUMMARY")
    print(f"{'─' * 100}\n")

    total_issues = (
        len(issues["missing_blogger_id"]) +
        len(issues["missing_stable_url"]) +
        len(actual_dup_files) +
        len(actual_dup_urls)
    )

    print(f"Critical Issues: {len(issues['missing_blogger_id']) + len(issues['missing_stable_url'])}")
    print(f"Old URL Patterns: {len(issues['old_url_patterns'])}")
    print(f"Potential Duplicates: {len(actual_dup_files) + len(actual_dup_urls)}")
    print(f"Total Potential Problems: {total_issues}")

    if total_issues == 0:
        print("\n✅ post_file_map.json looks good!")
        return True
    else:
        print(f"\n⚠️  Found {total_issues} potential issues")
        print("These might contribute to GSC redirect errors")
        return False

def compare_with_stable_map():
    """Compare post_file_map.json with stable_url_mapping.json"""
    print_header("COMPARING WITH STABLE URL MAPPING")

    if not STABLE_MAP_FILE.exists():
        print("❌ stable_url_mapping.json not found!")
        return False

    with open(POST_MAP_FILE) as f:
        post_map = json.load(f)

    with open(STABLE_MAP_FILE) as f:
        stable_map = json.load(f)

    post_matches = post_map.get("matches", [])
    stable_mappings = stable_map.get("mappings", [])

    print(f"\npost_file_map.json: {len(post_matches)} entries")
    print(f"stable_url_mapping.json: {len(stable_mappings)} entries")

    # Check for mismatches
    post_files = {m.get("file"): m for m in post_matches}
    stable_files = {m.get("current_file"): m for m in stable_mappings}

    missing_in_post = set(stable_files.keys()) - set(post_files.keys())
    extra_in_post = set(post_files.keys()) - set(stable_files.keys())

    if missing_in_post:
        print(f"\n⚠️  Files in stable_url_mapping but not in post_file_map: {len(missing_in_post)}")
        for file in list(missing_in_post)[:5]:
            print(f"   • {file}")

    if extra_in_post:
        print(f"\n⚠️  Files in post_file_map but not in stable_url_mapping: {len(extra_in_post)}")
        for file in list(extra_in_post)[:5]:
            print(f"   • {file}")

    if not missing_in_post and not extra_in_post:
        print("\n✅ post_file_map.json and stable_url_mapping.json are in sync!")
        return True

    return len(missing_in_post) == 0 and len(extra_in_post) == 0

def main():
    print_header("POST FILE MAP VALIDATION")

    print("""
This script validates post_file_map.json for issues that might cause
Google Search Console redirect errors and broken links.
""")

    # Validate post_file_map.json
    is_valid = validate_post_map()

    # Compare with stable_url_mapping.json
    is_synced = compare_with_stable_map()

    # Final verdict
    print_header("FINAL VERDICT")

    if is_valid and is_synced:
        print("""
✅ post_file_map.json is valid and properly synced!

If you're still seeing redirect errors in GSC, they might be due to:
1. Blogger's internal redirect handling
2. Posts that were deleted
3. URLs that Google cached from old blog posts
4. External links pointing to old URLs

Recommendation:
- Wait 1-2 weeks for Google to recrawl
- Check GSC again for progress
- If redirect errors persist, they might be from external sources
""")
    else:
        print(f"""
⚠️  Issues found in post_file_map.json

Recommended fixes:
1. Review the critical issues above
2. Update missing blogger_id fields
3. Add missing stable_url mappings
4. Remove old URL patterns that aren't being redirected
5. Fix duplicate entries

Run: python3 fix_post_file_map.py
(Once the fix script is ready)
""")

    print("\n" + "=" * 100 + "\n")

if __name__ == "__main__":
    main()
