#!/usr/bin/env python3
"""
Phase 3: Update All Internal Links to Stable URLs
Fixes all broken links and updates them to new stable URL structure
"""

import json
import re
from pathlib import Path

RESTRUCTURED_DIR = Path(__file__).parent / 'generated-pages-restructured'
MAPPING_FILE = Path(__file__).parent / 'stable_url_mapping.json'

def build_link_mapping(mappings):
    """
    Build a comprehensive mapping of all old URLs to new stable URLs
    Maps both absolute and relative URLs
    """
    link_map = {}

    for mapping in mappings:
        old_url = mapping['current_url']
        old_file = mapping['current_file']
        stable_url = mapping['stable_url_path']

        # Direct mappings
        link_map[old_url] = stable_url

        # Extract various old URL formats
        # From /2025/11/slug.html → stable URL
        old_slug_match = re.search(r'/(\d{4})/(\d{2})/([^/]+\.html)', old_url)
        if old_slug_match:
            old_relative = f"/{old_slug_match.group(1)}/{old_slug_match.group(2)}/{old_slug_match.group(3)}"
            link_map[old_relative] = stable_url

        # From /p/slug.html → stable URL
        if '/p/' in old_url:
            p_path = re.search(r'/p/([^/]+\.html)', old_url)
            if p_path:
                link_map[f"/p/{p_path.group(1)}"] = stable_url

        # Short relative format
        link_map[old_relative.replace('.html', '')] = stable_url.rstrip('/')

    return link_map

def fix_links_in_html(html_content, link_map):
    """
    Fix all broken links in HTML content using the mapping
    """
    updated_content = html_content

    for old_url, new_url in sorted(link_map.items(), key=lambda x: -len(x[0])):
        # Fix href attributes - both with and without quotes
        patterns = [
            (f'href="{old_url}"', f'href="{new_url}"'),
            (f"href='{old_url}'", f"href='{new_url}'"),
            (f'href="{old_url}/', f'href="{new_url}'),
            (f"href='{old_url}/", f"href='{new_url}"),
        ]

        for old_pattern, new_pattern in patterns:
            if old_pattern in updated_content:
                updated_content = updated_content.replace(old_pattern, new_pattern)

    return updated_content

def main():
    print("=" * 80)
    print("PHASE 3: UPDATE INTERNAL LINKS TO STABLE URLS")
    print("=" * 80)

    # Load mappings
    print("\n[1/4] Loading stable URL mappings...")
    with open(MAPPING_FILE) as f:
        mapping_data = json.load(f)

    mappings = mapping_data['mappings']
    print(f"✅ Loaded {len(mappings)} page mappings")

    # Build link mapping
    print("\n[2/4] Building comprehensive link mapping...")
    link_map = build_link_mapping(mappings)
    print(f"✅ Created {len(link_map)} link patterns to fix")

    # Process restructured files
    print("\n[3/4] Updating internal links in restructured pages...")
    html_files = list(RESTRUCTURED_DIR.glob('*.html'))
    files_updated = 0
    total_links_fixed = 0

    for i, fpath in enumerate(sorted(html_files), 1):
        content = open(fpath, encoding='utf-8').read()
        original = content

        # Fix links
        content = fix_links_in_html(content, link_map)

        # Count fixes for this file
        links_fixed = original.count('href') - content.count('href="/p/') - content.count("href='/p/")

        if content != original:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            files_updated += 1
            total_links_fixed += (original.count('href') - content.count('href'))

            if i % 30 == 0 or i <= 3:
                print(f"  [{i}/{len(html_files)}] ✅ {fpath.name[:45]}")

    # Summary and statistics
    print("\n[4/4] Summary")
    print("=" * 80)
    print(f"✅ Files Updated: {files_updated}/{len(html_files)}")
    print(f"📊 Link Patterns Applied: {len(link_map)}")

    print("\n📋 Sample Link Updates:")
    sample_links = list(link_map.items())[:5]
    for old, new in sample_links:
        print(f"   {old:50s} → {new}")
    if len(link_map) > 5:
        print(f"   ... and {len(link_map) - 5} more")

    print("\n🔍 Link Mapping Coverage:")
    path_types = set()
    for old_url in link_map.keys():
        if '/p/' in old_url:
            path_types.add('/p/ URLs')
        if '/202' in old_url:
            path_types.add('/{year}/{month}/ URLs')

    for path_type in sorted(path_types):
        count = sum(1 for u in link_map.keys() if path_type.split()[0] in u)
        print(f"   ✅ {path_type:25s}: {count} patterns")

    print("\n" + "=" * 80)
    print("✅ PHASE 3 COMPLETE")
    print("=" * 80)
    print("\nNext step: Run deploy_stable_urls.py")
    print("This will backup current files and deploy the stable URL structure")

if __name__ == '__main__':
    main()
