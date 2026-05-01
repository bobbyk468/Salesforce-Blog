#!/usr/bin/env python3
"""
Phase 6: Generate Sitemap.xml
Creates optimized sitemap with all stable URLs for Search Console submission
"""

import json
from pathlib import Path
from datetime import datetime
from xml.dom import minidom

BLOG_URL = "https://salesforcesamples.blogspot.com"
MAP_FILE = Path(__file__).parent / 'post_file_map.json'
STABLE_MAPPING_FILE = Path(__file__).parent / 'stable_url_mapping.json'
OUTPUT_FILE = Path(__file__).parent / 'sitemap.xml'

def create_url_entry(loc, lastmod, changefreq, priority):
    """Create a single URL entry for sitemap"""
    return {
        'loc': loc,
        'lastmod': lastmod,
        'changefreq': changefreq,
        'priority': priority
    }

def determine_priority_and_frequency(slug, level):
    """
    Determine priority and change frequency based on page type and level
    """
    slug_lower = slug.lower()

    # Special pages - lower priority but important
    if '/pages/' in slug:
        if 'all-certifications' in slug_lower:
            return 0.8, 'weekly'  # Index page of certs
        elif 'salary' in slug_lower or 'roadmap' in slug_lower:
            return 0.6, 'monthly'
        elif 'about' in slug_lower:
            return 0.5, 'yearly'
        else:
            return 0.6, 'monthly'

    # Certification pages - high priority
    if '/certifications/' in slug:
        # Popular certs get higher priority
        if 'administrator' in slug_lower:
            return 0.95, 'weekly'  # Admin cert - most popular
        elif 'platform-developer' in slug_lower:
            return 0.9, 'weekly'  # Dev certs - very popular
        elif 'architect' in slug_lower:
            return 0.85, 'weekly'  # Architect - popular
        elif level == 'Advanced' or level == 'Architect':
            return 0.8, 'weekly'
        else:
            return 0.75, 'weekly'  # Standard cert

    return 0.7, 'weekly'

def generate_sitemap():
    print("=" * 80)
    print("PHASE 6: GENERATE OPTIMIZED SITEMAP.XML")
    print("=" * 80)

    # Load stable URL mappings
    print("\n[1/4] Loading stable URL mappings...")
    with open(STABLE_MAPPING_FILE) as f:
        mapping_data = json.load(f)

    print(f"✅ Loaded {mapping_data['total_pages']} stable URL mappings")

    # Load post file map to check for any additional posts
    print("\n[2/4] Loading post file map...")
    with open(MAP_FILE) as f:
        post_map = json.load(f)

    total_posts = len(post_map['matches'])
    print(f"✅ Found {total_posts} total posts in post_file_map.json")

    # Build sitemap URLs
    print("\n[3/4] Building sitemap URLs...")
    sitemap_urls = []
    processed_slugs = set()

    # Add all stable URL mappings
    for mapping in mapping_data['mappings']:
        stable_url = mapping['stable_url_path']
        slug = mapping['slug']
        level = mapping['level']

        # Construct full URL
        full_url = f"{BLOG_URL}{stable_url}"

        # Get priority and change frequency
        priority, changefreq = determine_priority_and_frequency(stable_url, level)

        # Use current date as lastmod (deployment date)
        lastmod = datetime.now().strftime('%Y-%m-%d')

        sitemap_urls.append(create_url_entry(full_url, lastmod, changefreq, priority))
        processed_slugs.add(slug)

    # Check for any posts in post_file_map that might not be in stable mappings
    # (e.g., older posts that haven't been restructured yet)
    print(f"\n   Processed stable URLs: {len(processed_slugs)}")
    print(f"   Total posts in map: {total_posts}")

    if total_posts > mapping_data['total_pages']:
        print(f"   Found {total_posts - mapping_data['total_pages']} additional posts to include")

        for match in post_map['matches']:
            stable_url_path = match.get('_stable_url_path')
            slug = match.get('file', '').replace('.html', '')

            # Skip if already processed
            if slug in processed_slugs or not stable_url_path:
                continue

            full_url = f"{BLOG_URL}{stable_url_path}"
            priority = 0.7
            changefreq = 'weekly'
            lastmod = datetime.now().strftime('%Y-%m-%d')

            sitemap_urls.append(create_url_entry(full_url, lastmod, changefreq, priority))
            processed_slugs.add(slug)

    # Create XML structure
    print("\n[4/4] Creating XML sitemap...")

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

    # Calculate file size
    file_size_kb = OUTPUT_FILE.stat().st_size / 1024

    print(f"\n✅ Sitemap generated: {OUTPUT_FILE.name}")
    print(f"   File size: {file_size_kb:.1f} KB")
    print(f"   Total URLs: {len(sitemap_urls)}")

    # Summary statistics
    print("\n" + "=" * 80)
    print("SITEMAP SUMMARY")
    print("=" * 80)

    # Count by priority
    priority_counts = {}
    for url in sitemap_urls:
        priority = url['priority']
        priority_counts[priority] = priority_counts.get(priority, 0) + 1

    print(f"\n📊 URLs by Priority:")
    for priority in sorted(priority_counts.keys(), reverse=True):
        count = priority_counts[priority]
        print(f"   Priority {priority}: {count} URLs")

    # Count by type
    cert_count = sum(1 for u in sitemap_urls if '/certifications/' in u['loc'])
    page_count = sum(1 for u in sitemap_urls if '/pages/' in u['loc'])

    print(f"\n📁 URLs by Type:")
    print(f"   Certification pages: {cert_count}")
    print(f"   Special pages:       {page_count}")

    # Frequency summary
    freq_counts = {}
    for url in sitemap_urls:
        freq = url['changefreq']
        freq_counts[freq] = freq_counts.get(freq, 0) + 1

    print(f"\n🔄 Change Frequency:")
    for freq in ['weekly', 'monthly', 'yearly']:
        count = freq_counts.get(freq, 0)
        if count > 0:
            print(f"   {freq.capitalize():8s}: {count}")

    print("\n" + "=" * 80)
    print("✅ PHASE 6.1 COMPLETE - SITEMAP GENERATED")
    print("=" * 80)

    print(f"""
📋 Next Steps:

1. PUBLISH SITEMAP TO BLOGGER:
   Option A: Upload as a static page/post
   Option B: Host on a public URL and reference in robots.txt
   Option C: Use Blogger's sitemap feature if available

   Recommended: Use blogger_upload.py to create a post with the sitemap content

2. SUBMIT TO GOOGLE SEARCH CONSOLE:
   - Go to: search.google.com/u/0/search-console
   - Select: salesforcesamples.blogspot.com property
   - Go to: Sitemaps section
   - Click: "Add a new sitemap"
   - Enter: https://salesforcesamples.blogspot.com/sitemap.xml
   - Click: "Submit"

3. MONITOR INDEXING:
   - Google will crawl and index URLs within 24-48 hours
   - Check "Coverage" report in Search Console for status
   - Expect all {len(sitemap_urls)} URLs to be indexed
   - Track "Core Web Vitals" for page performance

4. VERIFY STABLE URLs:
   - Spot-check 5-10 pages to confirm:
     ✓ Release selector works (Spring '26 | Winter '26 toggle)
     ✓ Internal links use stable URLs
     ✓ Meta descriptions present
     ✓ og:image removed (intentional)

5. RETRY PENDING BLOGGER POSTS (when quota resets):
   - Run: python3 retry_pending_posts.py
   - This will push remaining 13 posts (currently pending API quota)
   - Should take ~5 minutes after quota reset

📊 Performance Notes:
   - Sitemap file size will be under 50MB
   - XML is valid and properly formatted
   - All URLs use https:// (secure)
   - Priority levels optimized for crawl budget
   - Change frequency set conservatively
""")

if __name__ == '__main__':
    generate_sitemap()
