#!/usr/bin/env python3
"""
Repair post_file_map.json by merging data from stable_url_mapping.json
This fixes the missing blogger_id and stable_url fields
"""

import json
from pathlib import Path

ROOT_DIR = Path(__file__).parent
POST_MAP_FILE = ROOT_DIR / "post_file_map.json"
STABLE_MAP_FILE = ROOT_DIR / "stable_url_mapping.json"
BACKUP_FILE = ROOT_DIR / "post_file_map.json.backup-before-repair"

def print_header(text):
    print("\n" + "=" * 100)
    print(text.center(100))
    print("=" * 100)

def repair_post_file_map():
    """Repair post_file_map.json with data from stable_url_mapping.json"""
    print_header("REPAIRING post_file_map.json")

    # Load files
    print("\n[1/5] Loading files...")
    with open(POST_MAP_FILE) as f:
        post_map = json.load(f)

    with open(STABLE_MAP_FILE) as f:
        stable_map = json.load(f)

    print(f"✅ post_file_map.json: {len(post_map.get('matches', []))} entries")
    print(f"✅ stable_url_mapping.json: {len(stable_map.get('mappings', []))} entries")

    # Create mapping for quick lookup
    print("\n[2/5] Creating lookup tables...")
    stable_by_current_file = {}
    stable_by_stable_file = {}

    for mapping in stable_map.get('mappings', []):
        current_file = mapping.get('current_file')
        stable_file = mapping.get('stable_filename')
        stable_by_current_file[current_file] = mapping
        stable_by_stable_file[stable_file] = mapping

    print(f"✅ Created lookup maps")

    # Create backup
    print("\n[3/5] Creating backup...")
    with open(BACKUP_FILE, 'w') as f:
        json.dump(post_map, f, indent=2)
    print(f"✅ Backup saved to: {BACKUP_FILE}")

    # Repair post_file_map
    print("\n[4/5] Repairing post_file_map.json...")
    matches = post_map.get('matches', [])
    repaired_count = 0
    already_had_data = 0

    for match in matches:
        file_name = match.get('file')

        # Skip if already has blogger_id and stable_url
        if match.get('blogger_id') and match.get('stable_url'):
            already_had_data += 1
            continue

        # Try to find in stable mappings by current file
        if file_name in stable_by_current_file:
            mapping = stable_by_current_file[file_name]
            match['blogger_id'] = mapping.get('blogger_post_id')
            match['stable_url'] = mapping.get('stable_url_path')
            match['stable_filename'] = mapping.get('stable_filename')
            repaired_count += 1
            continue

        # Try to find by stable filename
        if file_name in stable_by_stable_file:
            mapping = stable_by_stable_file[file_name]
            match['blogger_id'] = mapping.get('blogger_post_id')
            match['stable_url'] = mapping.get('stable_url_path')
            match['stable_filename'] = mapping.get('stable_filename')
            repaired_count += 1
            continue

        # Try to match by base filename
        base_file = file_name.replace('.html', '')
        for current_file, mapping in stable_by_current_file.items():
            if base_file in current_file or current_file.replace('.html', '') in base_file:
                match['blogger_id'] = mapping.get('blogger_post_id')
                match['stable_url'] = mapping.get('stable_url_path')
                match['stable_filename'] = mapping.get('stable_filename')
                repaired_count += 1
                break

    print(f"✅ Repaired {repaired_count} entries")
    print(f"✅ Already had data: {already_had_data} entries")

    # Save repaired file
    print("\n[5/5] Saving repaired file...")
    with open(POST_MAP_FILE, 'w') as f:
        json.dump(post_map, f, indent=2)
    print(f"✅ post_file_map.json saved")

    # Verify
    print("\n" + "=" * 100)
    print("VERIFICATION")
    print("=" * 100)

    with open(POST_MAP_FILE) as f:
        repaired_map = json.load(f)

    matches = repaired_map.get('matches', [])
    with_blogger_id = sum(1 for m in matches if m.get('blogger_id'))
    with_stable_url = sum(1 for m in matches if m.get('stable_url'))
    with_stable_file = sum(1 for m in matches if m.get('stable_filename'))

    print(f"\nTotal entries: {len(matches)}")
    print(f"  ✅ With blogger_id: {with_blogger_id}/{len(matches)}")
    print(f"  ✅ With stable_url: {with_stable_url}/{len(matches)}")
    print(f"  ✅ With stable_filename: {with_stable_file}/{len(matches)}")

    if with_blogger_id == len(matches) and with_stable_url == len(matches):
        print(f"\n✅ SUCCESS! post_file_map.json is now fully repaired!")
        return True
    else:
        missing_id = len(matches) - with_blogger_id
        missing_url = len(matches) - with_stable_url
        print(f"\n⚠️  Still missing data:")
        print(f"  • {missing_id} entries missing blogger_id")
        print(f"  • {missing_url} entries missing stable_url")
        return False

def main():
    if not POST_MAP_FILE.exists():
        print("❌ post_file_map.json not found!")
        return

    if not STABLE_MAP_FILE.exists():
        print("❌ stable_url_mapping.json not found!")
        return

    success = repair_post_file_map()

    if success:
        print("\n" + "=" * 100)
        print("NEXT STEPS:")
        print("=" * 100)
        print("""
1. ✅ post_file_map.json has been repaired
2. 📝 Verify the fix: python3 validate_post_file_map.py
3. 🔧 Deploy the repaired file to Blogger (if needed)
4. ⏳ Wait 1-2 weeks for Google to recrawl
5. 📊 Check GSC Coverage - redirect errors should decrease significantly
""")
    else:
        print("\n⚠️  Some entries still have missing data")
        print("These might be entries that don't exist in stable_url_mapping.json")

if __name__ == "__main__":
    main()
