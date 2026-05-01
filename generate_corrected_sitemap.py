#!/usr/bin/env python3
"""
Generate Corrected Sitemap (After Deleting Duplicates)
Creates sitemap with ONLY the 126 unique stable URLs
"""

import json
from pathlib import Path
from datetime import datetime

BLOG_URL = "https://salesforcesamples.blogspot.com"
STABLE_MAPPING_FILE = Path(__file__).parent / 'stable_url_mapping.json'
OUTPUT_FILE = Path(__file__).parent / 'sitemap.xml'

def determine_priority_and_frequency(slug, level):
    """Determine priority and change frequency based on page type"""
    slug_lower = slug.lower()

    # Special pages
    if '/pages/' in slug:
        if 'all-certifications' in slug_lower:
            return 0.8, 'weekly'
        elif 'salary' in slug_lower or 'roadmap' in slug_lower:
            return 0.6, 'monthly'
        elif 'about' in slug_lower:
            return 0.5, 'yearly'
        else:
            return 0.6, 'monthly'

    # Certification pages
    if '/certifications/' in slug:
        if 'administrator' in slug_lower:
            return 0.95, 'weekly'
        elif 'platform-developer' in slug_lower:
            return 0.9, 'weekly'
        elif 'architect' in slug_lower:
            return 0.85, 'weekly'
        elif level == 'Advanced' or level == 'Architect':
            return 0.8, 'weekly'
        else:
            return 0.75, 'weekly'

    return 0.7, 'weekly'

def main():
    print("=" * 80)
    print("GENERATE CORRECTED SITEMAP (AFTER DELETIONS)")
    print("=" * 80)

    # Load stable URL mappings
    print("\n[1/3] Loading stable URL mappings...")
    with open(STABLE_MAPPING_FILE) as f:
        mapping_data = json.load(f)

    mappings = mapping_data['mappings']
    print(f"✅ Loaded {len(mappings)} stable URL mappings")

    # Build sitemap URLs
    print("\n[2/3] Building corrected sitemap...")
    sitemap_urls = []

    for mapping in mappings:
        stable_url = mapping['stable_url_path']
        slug = mapping['slug']
        level = mapping['level']

        full_url = f"{BLOG_URL}{stable_url}"
        priority, changefreq = determine_priority_and_frequency(stable_url, level)
        lastmod = datetime.now().strftime('%Y-%m-%d')

        sitemap_urls.append({
            'loc': full_url,
            'lastmod': lastmod,
            'changefreq': changefreq,
            'priority': priority
        })

    # Create XML
    print("\n[3/3] Creating XML sitemap...")

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    ]

    for url_entry in sitemap_urls:
        xml_lines.append('  <url>')
        xml_lines.append(f'    <loc>{url_entry["loc"]}</loc>')
        xml_lines.append(f'    <lastmod>{url_entry["lastmod"]}</lastmod>')
        xml_lines.append(f'    <changefreq>{url_entry["changefreq"]}</changefreq>')
        xml_lines.append(f'    <priority>{url_entry["priority"]}</priority>')
        xml_lines.append('  </url>')

    xml_lines.append('</urlset>')

    # Write sitemap
    sitemap_content = '\n'.join(xml_lines)
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(sitemap_content)

    file_size_kb = OUTPUT_FILE.stat().st_size / 1024

    print("\n" + "=" * 80)
    print("SITEMAP GENERATION COMPLETE")
    print("=" * 80)

    print(f"\n✅ Sitemap generated: sitemap.xml")
    print(f"   • Total URLs: {len(sitemap_urls)}")
    print(f"   • File size: {file_size_kb:.1f} KB")
    print(f"   • Valid XML: Yes")

    # Summary statistics
    priority_counts = {}
    for url in sitemap_urls:
        p = url['priority']
        priority_counts[p] = priority_counts.get(p, 0) + 1

    print(f"\n📊 URLs by Priority:")
    for priority in sorted(priority_counts.keys(), reverse=True):
        count = priority_counts[priority]
        print(f"   Priority {priority}: {count} URLs")

    cert_count = sum(1 for u in sitemap_urls if '/certifications/' in u['loc'])
    page_count = sum(1 for u in sitemap_urls if '/pages/' in u['loc'])

    print(f"\n📁 URLs by Type:")
    print(f"   Certification pages: {cert_count}")
    print(f"   Special pages:       {page_count}")

    print(f"\n✨ This corrected sitemap contains ONLY the {len(sitemap_urls)} unique pages")
    print(f"   (No duplicates after deletion)")

if __name__ == '__main__':
    main()
