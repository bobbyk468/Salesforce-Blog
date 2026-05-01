#!/usr/bin/env python3
"""
Phase 1: Generate Stable URL Mapping
Creates a mapping of current release-dependent URLs to stable, release-agnostic URLs
"""

import json
import re
from pathlib import Path
from collections import defaultdict

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ROOT_DIR = Path(__file__).parent
MAP_FILE = ROOT_DIR / 'post_file_map.json'
OUTPUT_FILE = ROOT_DIR / 'stable_url_mapping.json'

def extract_cert_name(filename, title):
    """
    Extract the base certification name, removing release info and years
    Examples:
    - "ai-specialist-certification-2025-einstein-..." → "AI Specialist"
    - "salesforce-platform-developer-i-certification..." → "Platform Developer I"
    """
    # Remove file extension
    base = filename.replace('.html', '').replace('.backup', '')

    # Remove years and release info
    base = re.sub(r'-20\d{2}', '', base)  # Remove years like -2025, -2026
    base = re.sub(r'-(winter|spring|summer|fall)-\d{2}', '', base, flags=re.IGNORECASE)
    base = re.sub(r'-(domains|exam|guide|updated|syllabus|practice|objectives).*$', '', base, flags=re.IGNORECASE)

    # Clean up multiple hyphens and trailing hyphens
    base = re.sub(r'-+', '-', base).strip('-')

    # Convert to title case: "platform-developer-i" → "Platform Developer I"
    parts = base.split('-')

    # Special handling for roman numerals and special terms
    title_parts = []
    for part in parts:
        if part.lower() in ['i', 'ii', 'iii', 'iv', 'v']:
            title_parts.append(part.upper())
        elif part.lower() in ['a', 'b', 'c']:
            title_parts.append(part.upper())
        else:
            title_parts.append(part.capitalize())

    return ' '.join(title_parts)

def generate_slug(cert_name):
    """
    Generate URL slug from certification name
    Examples:
    - "Platform Developer I" → "platform-developer-i"
    - "AI Specialist" → "ai-specialist"
    """
    slug = cert_name.lower().replace(' ', '-')
    slug = re.sub(r'[^a-z0-9\-]', '', slug)
    slug = re.sub(r'-+', '-', slug).strip('-')
    return slug

def detect_cert_level(filename, title):
    """
    Detect certification level for grouping
    Examples: "Advanced", "Associate", "Professional"
    """
    title_lower = title.lower() + filename.lower()

    if 'advanced' in title_lower:
        return 'Advanced'
    elif 'associate' in title_lower or 'foundations' in title_lower:
        return 'Associate'
    elif 'architect' in title_lower:
        return 'Architect'
    elif 'professional' in title_lower and 'sales' in title_lower:
        return 'Sales Professional'
    elif 'accredited professional' in title_lower:
        return 'Accredited Professional'
    elif 'consultant' in title_lower:
        return 'Consultant'
    elif 'designer' in title_lower:
        return 'Designer'
    elif 'developer' in title_lower:
        return 'Developer'
    else:
        return 'General'

def main():
    print("=" * 80)
    print("PHASE 1: GENERATE STABLE URL MAPPING")
    print("=" * 80)

    # Load post map
    print("\n[1/4] Loading post_file_map.json...")
    with open(MAP_FILE) as f:
        post_map = json.load(f)

    print(f"✅ Loaded {len(post_map['matches'])} posts")

    # Create mapping of current URLs to stable ones
    print("\n[2/4] Generating stable URL mappings...")

    stable_mappings = []
    slug_to_mapping = {}  # Track to detect duplicates
    slug_counter = defaultdict(int)  # Count slug occurrences

    # First pass: count occurrences of each slug
    for match in post_map['matches']:
        filename = match['file']
        title = match['local_title'] or match['post_title']

        cert_name = extract_cert_name(filename, title)
        slug = generate_slug(cert_name)
        slug_counter[slug] += 1

    # Second pass: create mappings
    slug_tracker = defaultdict(int)  # Track which occurrence we're on

    for match in post_map['matches']:
        filename = match['file']
        title = match['local_title'] or match['post_title']
        post_url = match['post_url']
        post_id = match['post_id']

        cert_name = extract_cert_name(filename, title)
        slug = generate_slug(cert_name)
        level = detect_cert_level(filename, title)

        # If slug appears multiple times, add counter to distinguish
        slug_tracker[slug] += 1
        if slug_counter[slug] > 1:
            stable_filename = f"salesforce-{slug}-{slug_tracker[slug]}.html"
            stable_slug = f"{slug}-{slug_tracker[slug]}"
        else:
            stable_filename = f"salesforce-{slug}.html"
            stable_slug = slug

        # Construct stable URL path
        # Use /certifications/ for certs, /pages/ for special pages
        if 'about' in filename.lower():
            stable_url_path = f"/pages/about-krishnamohan/"
        elif 'certifications-guide' in filename.lower() or 'all' in title.lower() and 'guide' in title.lower():
            stable_url_path = f"/pages/all-certifications/"
        elif 'salary' in filename.lower():
            stable_url_path = f"/pages/salary-guide/"
        elif 'roadmap' in filename.lower():
            stable_url_path = f"/pages/certification-roadmap/"
        elif 'retake' in filename.lower() or 'failed' in filename.lower():
            stable_url_path = f"/pages/certification-retake/"
        else:
            stable_url_path = f"/certifications/{stable_slug}/"

        mapping = {
            'current_file': filename,
            'current_url': post_url,
            'stable_filename': stable_filename,
            'stable_url_path': stable_url_path,
            'blogger_post_id': post_id,
            'certification_name': title,
            'extracted_name': cert_name,
            'slug': stable_slug,
            'level': level,
            'post_title': match['post_title'],
            'post_date': post_url.split('/')[-2:] if '/' in post_url else []
        }

        stable_mappings.append(mapping)
        slug_to_mapping[stable_slug] = mapping

    # Sort by slug for easy reference
    stable_mappings.sort(key=lambda x: x['slug'])

    # Save mapping
    print(f"\n[3/4] Saving stable URL mapping...")
    mapping_data = {
        'generated_at': str(Path(MAP_FILE).stat().st_mtime),
        'total_pages': len(stable_mappings),
        'mappings': stable_mappings
    }

    with open(OUTPUT_FILE, 'w') as f:
        json.dump(mapping_data, f, indent=2)

    print(f"✅ Saved to {OUTPUT_FILE.name}")

    # Summary and statistics
    print("\n[4/4] Summary")
    print("=" * 80)

    levels = defaultdict(int)
    for mapping in stable_mappings:
        levels[mapping['level']] += 1

    print(f"\n✅ Total Pages Mapped: {len(stable_mappings)}/126")
    print(f"\n📊 Pages by Level:")
    for level, count in sorted(levels.items()):
        print(f"   {level:30s}: {count:3d} pages")

    # Check for potential conflicts
    print(f"\n📋 URL Path Breakdown:")
    url_paths = defaultdict(int)
    for mapping in stable_mappings:
        url_paths[mapping['stable_url_path'].split('/')[1]] += 1

    for path_type, count in sorted(url_paths.items()):
        print(f"   /{path_type:20s}: {count:3d} pages")

    # Show sample mappings
    print(f"\n📝 Sample Mappings (first 5):")
    for mapping in stable_mappings[:5]:
        print(f"\n   Current:  {mapping['current_file'][:50]}")
        print(f"   Stable:   {mapping['stable_filename']}")
        print(f"   URL Path: {mapping['stable_url_path']}")
        print(f"   Name:     {mapping['certification_name'][:60]}")

    print("\n" + "=" * 80)
    print("✅ PHASE 1 COMPLETE")
    print("=" * 80)
    print("\nNext step: Run restructure_pages_for_releases.py")
    print("This will create the restructured HTML files with release sections")

if __name__ == '__main__':
    main()
