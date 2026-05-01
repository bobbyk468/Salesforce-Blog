#!/usr/bin/env python3
"""
Fix broken links - handles both relative and absolute URLs
"""

import json
import re
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ROOT_DIR = Path(__file__).parent
MAP_FILE = ROOT_DIR / 'post_file_map.json'

def load_post_map():
    """Load the post file map to get all correct Blogger URLs."""
    with open(MAP_FILE, 'r') as f:
        return json.load(f)

def build_link_mapping(map_data):
    """Build mapping of broken links to correct ones - both relative and absolute."""
    broken_to_correct = {}

    # Find correct URLs from map
    about_url = None
    certifications_guide_url = None
    javascript_dev_url = None
    marketing_cloud_dev_url = None

    for match in map_data['matches']:
        title = match['post_title'].lower()
        url = match['post_url']

        if 'about' in title or 'krishna' in title:
            about_url = url
        elif 'certifications guide' in title and 'all' in title:
            certifications_guide_url = url
        elif 'javascript developer' in title and 'senior' not in title:
            javascript_dev_url = url
        elif 'marketing cloud' in title and 'developer' in title:
            marketing_cloud_dev_url = url

    # Map broken relative URLs to correct ones
    # Extract the correct path from the full URL for relative links
    if about_url:
        correct_path = '/' + '/'.join(about_url.split('/')[-2:])
        broken_to_correct['/p/about.html'] = correct_path
        broken_to_correct['href="/p/about.html"'] = f'href="{correct_path}"'

    if certifications_guide_url:
        correct_path = '/' + '/'.join(certifications_guide_url.split('/')[-2:])
        broken_to_correct['/p/salesforce-certifications-guide.html'] = correct_path
        broken_to_correct['href="/p/salesforce-certifications-guide.html"'] = f'href="{correct_path}"'

    if javascript_dev_url:
        correct_path = '/' + '/'.join(javascript_dev_url.split('/')[-2:])
        broken_to_correct['/p/salesforce-javascript-developer-i-js.html'] = correct_path
        broken_to_correct['href="/p/salesforce-javascript-developer-i-js.html"'] = f'href="{correct_path}"'

    if marketing_cloud_dev_url:
        correct_path = '/' + '/'.join(marketing_cloud_dev_url.split('/')[-2:])
        broken_to_correct['/p/salesforce-marketing-cloud-developer_21.html'] = correct_path
        broken_to_correct['href="/p/salesforce-marketing-cloud-developer_21.html"'] = f'href="{correct_path}"'

    return broken_to_correct

def fix_file(fpath, broken_to_correct):
    """Fix broken links in a single HTML file."""
    try:
        content = open(fpath, encoding='utf-8').read()
        original_content = content

        # Fix broken links - both with href and without
        for broken_url, correct_url in broken_to_correct.items():
            content = content.replace(broken_url, correct_url)

        # If content changed, write it back
        if content != original_content:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False

    except Exception as e:
        print(f"  Error processing {fpath.name}: {e}")
        return False

def main():
    print("=" * 70)
    print("Fixing Broken Internal Links (Complete Version)")
    print("=" * 70)

    # Load mappings
    print("\n[1/3] Loading post file map...")
    map_data = load_post_map()
    broken_to_correct = build_link_mapping(map_data)

    print(f"✅ Found {len(broken_to_correct)} link patterns to fix")
    print("\nMapping:")
    for broken, correct in list(broken_to_correct.items())[:4]:
        if 'href' not in broken:
            print(f"  {broken} → {correct}")

    # Fix all HTML files
    print("\n[2/3] Fixing HTML files...")
    html_files = list(BLOG_DIR.glob('*.html'))
    files_fixed = 0

    for i, fpath in enumerate(sorted(html_files), 1):
        if fpath.name.endswith('.backup'):
            continue

        if fix_file(fpath, broken_to_correct):
            files_fixed += 1
            if i % 20 == 0 or files_fixed <= 5:
                print(f"  [{i}/{len(html_files)}] ✅ Fixed: {fpath.name}")

    # Summary
    print("\n[3/3] Summary")
    print("=" * 70)
    print(f"✅ Files fixed: {files_fixed}/{len(html_files)}")
    print(f"📊 Link patterns fixed: {len(broken_to_correct) // 2}")

    print("\n" + "=" * 70)
    print("NEXT STEP: Redeploy to Blogger")
    print("=" * 70)
    print("Run: python3 blogger_upload.py")

if __name__ == '__main__':
    main()
