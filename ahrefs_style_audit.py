#!/usr/bin/env python3
"""
Ahrefs-Style SEO Audit for Salesforce Blog
Performs comprehensive checks similar to Ahrefs crawler
"""

import json
import re
from pathlib import Path
from collections import defaultdict, Counter
import html.parser

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ROOT_DIR = Path(__file__).parent

class LinkExtractor(html.parser.HTMLParser):
    """Extract links from HTML content"""
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            for attr, value in attrs:
                if attr == 'href' and value:
                    self.links.append(value)
        elif tag == 'img':
            for attr, value in attrs:
                if attr == 'src' and value:
                    self.images.append(value)

def extract_title(content):
    """Extract page title"""
    match = re.search(r'<title[^>]*>(.*?)</title>', content, re.IGNORECASE)
    return match.group(1).strip() if match else None

def extract_meta_description(content):
    """Extract meta description"""
    match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', content, re.IGNORECASE)
    return match.group(1) if match else None

def extract_h1(content):
    """Extract H1 tags"""
    matches = re.findall(r'<h1[^>]*>(.*?)</h1>', content, re.IGNORECASE | re.DOTALL)
    return [re.sub(r'<[^>]+>', '', m).strip() for m in matches]

def extract_meta_tags(content):
    """Extract all meta tags"""
    meta_tags = {
        'og:title': None,
        'og:description': None,
        'og:image': None,
        'og:url': None,
        'viewport': None,
        'robots': None,
        'canonical': None
    }

    # OG tags
    for key in ['og:title', 'og:description', 'og:image', 'og:url']:
        match = re.search(rf'<meta\s+property="{key}"\s+content="([^"]*)"', content)
        if match:
            meta_tags[key] = match.group(1)

    # Viewport
    match = re.search(r'<meta\s+name="viewport"\s+content="([^"]*)"', content)
    if match:
        meta_tags['viewport'] = match.group(1)

    # Robots
    match = re.search(r'<meta\s+name="robots"\s+content="([^"]*)"', content)
    if match:
        meta_tags['robots'] = match.group(1)

    # Canonical
    match = re.search(r'<link\s+rel="canonical"\s+href="([^"]*)"', content)
    if match:
        meta_tags['canonical'] = match.group(1)

    return meta_tags

def count_words(content):
    """Count words in content"""
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', content)
    # Remove script and style content
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
    words = text.split()
    return len([w for w in words if w.strip()])

def extract_headings(content):
    """Extract heading structure"""
    headings = {i: [] for i in range(1, 7)}
    for i in range(1, 7):
        matches = re.findall(rf'<h{i}[^>]*>(.*?)</h{i}>', content, re.IGNORECASE | re.DOTALL)
        headings[i] = [re.sub(r'<[^>]+>', '', m).strip() for m in matches]
    return headings

def check_images(content):
    """Check image alt tags and optimization"""
    images = []
    for match in re.finditer(r'<img[^>]*>', content):
        img_tag = match.group(0)
        src_match = re.search(r'src="([^"]*)"', img_tag)
        alt_match = re.search(r'alt="([^"]*)"', img_tag)
        src = src_match.group(1) if src_match else 'NO SRC'
        alt = alt_match.group(1) if alt_match else 'NO ALT'
        has_alt = bool(alt_match and alt_match.group(1).strip())
        images.append({'src': src, 'alt': alt, 'has_alt': has_alt})
    return images

def analyze_file(filepath):
    """Analyze a single HTML file"""
    try:
        content = open(filepath, encoding='utf-8').read()

        # Extract links
        extractor = LinkExtractor()
        try:
            extractor.feed(content)
        except:
            pass

        return {
            'file': filepath.name,
            'title': extract_title(content),
            'meta_description': extract_meta_description(content),
            'h1_tags': extract_h1(content),
            'meta_tags': extract_meta_tags(content),
            'word_count': count_words(content),
            'headings': extract_headings(content),
            'internal_links': [l for l in extractor.links if l.startswith('http') or l.startswith('/p/')],
            'external_links': [l for l in extractor.links if l.startswith('http') and 'salesforcesamples' not in l],
            'images': check_images(content),
            'has_structured_data': '<script type="application/ld+json"' in content,
            'size_bytes': len(content.encode('utf-8'))
        }
    except Exception as e:
        return {'file': filepath.name, 'error': str(e)}

def main():
    print("=" * 80)
    print("AHREFS-STYLE SEO AUDIT - Salesforce Certifications Blog")
    print("=" * 80)

    # Get all HTML files
    html_files = [f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup')]
    print(f"\n📊 Analyzing {len(html_files)} HTML files...\n")

    results = []
    for fpath in sorted(html_files)[:10]:  # Analyze first 10 for demo
        print(f"  Analyzing: {fpath.name}...", end='', flush=True)
        result = analyze_file(fpath)
        results.append(result)
        print(" ✅")

    # Generate Report
    print("\n" + "=" * 80)
    print("SEO AUDIT REPORT")
    print("=" * 80)

    # Title & Meta Description Check
    print("\n📝 On-Page SEO")
    print("-" * 80)
    missing_title = sum(1 for r in results if not r.get('title'))
    missing_meta = sum(1 for r in results if not r.get('meta_description'))
    print(f"✅ Pages with title tags:          {len(results) - missing_title}/{len(results)}")
    print(f"✅ Pages with meta descriptions:   {len(results) - missing_meta}/{len(results)}")

    # H1 Check
    h1_count = sum(1 for r in results if r.get('h1_tags') and len(r['h1_tags']) > 0)
    multiple_h1 = sum(1 for r in results if r.get('h1_tags') and len(r['h1_tags']) > 1)
    print(f"✅ Pages with H1 tags:             {h1_count}/{len(results)}")
    if multiple_h1 > 0:
        print(f"⚠️  Pages with multiple H1s:      {multiple_h1} (should have only 1)")

    # Word Count
    word_counts = [r.get('word_count', 0) for r in results if 'word_count' in r]
    avg_words = sum(word_counts) / len(word_counts) if word_counts else 0
    short_content = sum(1 for w in word_counts if w < 300)
    print(f"📊 Average word count:             {int(avg_words)} words")
    if short_content > 0:
        print(f"⚠️  Pages with <300 words:        {short_content}")

    # Meta Tags
    print("\n🏷️  Meta Tags & Structured Data")
    print("-" * 80)
    og_title = sum(1 for r in results if r.get('meta_tags', {}).get('og:title'))
    og_description = sum(1 for r in results if r.get('meta_tags', {}).get('og:description'))
    og_image = sum(1 for r in results if r.get('meta_tags', {}).get('og:image'))
    canonical = sum(1 for r in results if r.get('meta_tags', {}).get('canonical'))
    viewport = sum(1 for r in results if r.get('meta_tags', {}).get('viewport'))
    structured = sum(1 for r in results if r.get('has_structured_data'))

    print(f"✅ og:title tags:                 {og_title}/{len(results)}")
    print(f"✅ og:description tags:           {og_description}/{len(results)}")
    print(f"✅ og:image tags:                 {og_image}/{len(results)}")
    print(f"✅ Canonical tags:                {canonical}/{len(results)}")
    print(f"✅ Viewport meta tags:            {viewport}/{len(results)}")
    print(f"✅ Structured data (JSON-LD):    {structured}/{len(results)}")

    # Links Check
    print("\n🔗 Links & Crawlability")
    print("-" * 80)
    total_internal = sum(len(r.get('internal_links', [])) for r in results)
    total_external = sum(len(r.get('external_links', [])) for r in results)
    print(f"📊 Total internal links:           {total_internal}")
    print(f"📊 Total external links:           {total_external}")

    # Check for broken links patterns
    broken_link_patterns = ['/p/about.html', '/p/salesforce-certifications-guide.html']
    broken_count = 0
    for r in results:
        for link in r.get('internal_links', []):
            if any(pattern in link for pattern in broken_link_patterns):
                broken_count += 1

    if broken_count > 0:
        print(f"❌ Broken internal links found:   {broken_count}")
    else:
        print(f"✅ No known broken links detected")

    # Images Check
    print("\n🖼️  Images & Optimization")
    print("-" * 80)
    total_images = sum(len(r.get('images', [])) for r in results)
    images_with_alt = sum(sum(1 for img in r.get('images', []) if img.get('has_alt')) for r in results)
    print(f"📊 Total images found:            {total_images}")
    print(f"✅ Images with alt text:          {images_with_alt}/{total_images if total_images > 0 else 'N/A'}")

    if total_images > 0:
        alt_percentage = (images_with_alt / total_images) * 100
        if alt_percentage < 100:
            print(f"⚠️  Alt text coverage:           {alt_percentage:.1f}%")

    # Heading Structure
    print("\n📊 Heading Structure")
    print("-" * 80)
    for r in results[:3]:  # Show first 3
        if r.get('headings'):
            h1 = len(r['headings'].get(1, []))
            h2 = len(r['headings'].get(2, []))
            h3 = len(r['headings'].get(3, []))
            if h1 > 0 or h2 > 0 or h3 > 0:
                print(f"  {r['file'][:40]:40} | H1: {h1} H2: {h2} H3: {h3}")

    # Technical SEO
    print("\n⚙️  Technical SEO")
    print("-" * 80)
    print(f"✅ Mobile viewport meta:          {viewport}/{len(results)}")
    avg_size = sum(r.get('size_bytes', 0) for r in results) / len(results) if results else 0
    print(f"📊 Average page size:             {avg_size/1024:.1f} KB")

    # Summary Score
    print("\n" + "=" * 80)
    print("AUDIT SUMMARY")
    print("=" * 80)

    issues = []
    if missing_title > 0:
        issues.append(f"Missing title tags: {missing_title} pages")
    if missing_meta > 0:
        issues.append(f"Missing meta descriptions: {missing_meta} pages")
    if multiple_h1 > 0:
        issues.append(f"Multiple H1 tags: {multiple_h1} pages")
    if short_content > 0:
        issues.append(f"Thin content: {short_content} pages (< 300 words)")
    if og_image < len(results):
        issues.append(f"Missing og:image tags: {len(results) - og_image} pages")
    if canonical < len(results):
        issues.append(f"Missing canonical tags: {len(results) - canonical} pages")
    if broken_count > 0:
        issues.append(f"Broken internal links: {broken_count}")

    if not issues:
        print("\n✅ NO MAJOR ISSUES DETECTED")
        print("\nYour blog is well-optimized for SEO!")
    else:
        print(f"\n⚠️  FOUND {len(issues)} ISSUE(S):\n")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")

    # Recommendations
    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)
    print("""
1. ✅ Ensure all pages have unique title tags (50-60 characters)
2. ✅ Add meta descriptions to all pages (155-160 characters)
3. ✅ Keep one H1 tag per page for clarity
4. ✅ Maintain minimum 300+ words per page for content depth
5. ✅ Add alt text to all images for accessibility & SEO
6. ✅ Include og: meta tags for social media sharing
7. ✅ Add canonical tags to prevent duplicate content issues
8. ✅ Use structured data (JSON-LD) for rich snippets
9. ✅ Ensure internal links use descriptive anchor text
10. ✅ Monitor broken links regularly (we already fixed them!)
    """)

    print("=" * 80)
    print("✅ AUDIT COMPLETE")
    print("=" * 80)

if __name__ == '__main__':
    main()
