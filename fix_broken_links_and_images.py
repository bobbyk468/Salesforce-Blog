#!/usr/bin/env python3
"""
Fix broken links and missing images in all HTML pages
Addresses Google Search Console issues for:
1. Broken internal links (404 errors)
2. Missing image files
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
    """Build a mapping of broken links to correct ones."""
    broken_to_correct = {
        'https://salesforcesamples.blogspot.com/p/about.html':
            'https://salesforcesamples.blogspot.com/2026/04/about-krishnamohan-salesforce.html',

        'https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide.html':
            'https://salesforcesamples.blogspot.com/2026/03/salesforce-certifications-guide-all.html',
    }

    # Build mapping for specific certification pages
    for match in map_data['matches']:
        title = match['post_title'].lower()
        url = match['post_url']

        # Map common broken link patterns
        if 'javascript developer' in title and 'senior' not in title:
            broken_to_correct['https://salesforcesamples.blogspot.com/p/salesforce-javascript-developer-i-js.html'] = url
        elif 'platform developer i' in title and 'ii' not in title:
            broken_to_correct['https://salesforcesamples.blogspot.com/p/salesforce-platform-developer-i.html'] = url
        elif 'marketing cloud' in title and 'developer' in title:
            broken_to_correct['https://salesforcesamples.blogspot.com/p/salesforce-marketing-cloud-developer_21.html'] = url
        elif 'advanced administrator' in title and 'exam' in title:
            broken_to_correct['https://salesforcesamples.blogspot.com/p/salesforce-advanced-administrator-exam.html'] = url
        elif 'sales cloud consultant' in title and 'exam' in title:
            broken_to_correct['https://salesforcesamples.blogspot.com/p/salesforce-sales-cloud-consultant-exam.html'] = url

    return broken_to_correct

def fix_file(fpath, broken_to_correct):
    """Fix broken links and images in a single HTML file."""
    try:
        content = open(fpath, encoding='utf-8').read()
        original_content = content

        # Fix broken links
        for broken_url, correct_url in broken_to_correct.items():
            # Fix both href and src attributes
            content = content.replace(f'href="{broken_url}"', f'href="{correct_url}"')
            content = content.replace(f'href=\'{broken_url}\'', f'href=\'{correct_url}\'')
            content = content.replace(f'href="{broken_url.replace("https://", "//")}', f'href="{correct_url}')

        # Fix the broken image URL - remove it or replace with a valid approach
        # Option: Remove the image reference since the image doesn't exist
        broken_image = 'https://salesforcesamples.blogspot.com/images/sf-certifications-og.png'

        # Remove og:image if it points to the broken image
        content = re.sub(
            r'<meta property="og:image" content="' + re.escape(broken_image) + '"[^>]*>',
            '',
            content
        )

        # Remove any image tags pointing to this URL
        content = re.sub(
            r'<img[^>]*src="' + re.escape(broken_image) + '"[^>]*/?>\s*',
            '',
            content,
            flags=re.IGNORECASE
        )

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
    print("Fixing Broken Links and Missing Images")
    print("=" * 70)

    # Load mappings
    print("\n[1/3] Loading post file map...")
    map_data = load_post_map()
    broken_to_correct = build_link_mapping(map_data)
    print(f"✅ Found {len(broken_to_correct)} broken link patterns to fix")

    # Fix all HTML files
    print("\n[2/3] Fixing HTML files...")
    html_files = list(BLOG_DIR.glob('*.html'))
    files_fixed = 0

    for i, fpath in enumerate(sorted(html_files), 1):
        if fpath.name.endswith('.backup'):
            continue

        if fix_file(fpath, broken_to_correct):
            files_fixed += 1
            print(f"  [{i}/{len(html_files)}] ✅ Fixed: {fpath.name}")
        else:
            print(f"  [{i}/{len(html_files)}] ⏭️  No changes: {fpath.name}")

    # Summary
    print("\n[3/3] Summary")
    print("=" * 70)
    print(f"✅ Files fixed: {files_fixed}/{len(html_files)}")
    print(f"📊 Broken link patterns fixed: {len(broken_to_correct)}")
    print("\nBroken links fixed:")
    for broken, correct in list(broken_to_correct.items())[:5]:
        print(f"  • {broken.split('/p/')[-1].split('/')[-1]}")
    if len(broken_to_correct) > 5:
        print(f"  ... and {len(broken_to_correct) - 5} more")

    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("1. Redeploy the fixed HTML files to Blogger:")
    print("   python3 blogger_upload.py")
    print("\n2. Check Google Search Console after 24-48 hours for updated crawl")
    print("   https://search.google.com/search-console")

if __name__ == '__main__':
    main()
