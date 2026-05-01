#!/usr/bin/env python3
"""
Fix sitemap.xml: ensure all 126 live pages are included, no extras.
Uses stable_url_mapping.json as the source of truth for live URLs.
Excludes: about page, certification-failed-retake (non-cert utility page).
"""

import json
import re
from datetime import date

SITEMAP_FILE = 'sitemap.xml'
MAPPING_FILE = 'stable_url_mapping.json'

# Pages to exclude from sitemap (non-indexable or non-cert utility pages)
SITEMAP_EXCLUDE = {
    'about-krishnamohan-salesforce.html',
    'salesforce-certification-failed-retake.html',
}

# Priority and change frequency by page type
def get_priority(fname):
    if fname in ('mainpage.html', 'complete-salesforce-certification-roadmap-2025-master-guide-to-all-87-certificat.html',
                 'salesforce-certifications-guide-all-certification-tracks.html'):
        return '1.0', 'weekly'
    if any(k in fname for k in ['certifications-2025', 'certifications.html', 'certifications-guide']):
        return '0.8', 'monthly'
    return '0.75', 'monthly'


LASTMOD = date.today().strftime('%Y-%m-%d')


def main():
    with open(MAPPING_FILE) as f:
        mappings = json.load(f)['mappings']

    # Build list of (url, priority, changefreq) for all eligible pages
    entries = []
    included = set()
    excluded_count = 0

    for m in sorted(mappings, key=lambda x: x['current_file']):
        fname = m['current_file']
        url = m['current_url']
        if fname in SITEMAP_EXCLUDE:
            excluded_count += 1
            continue
        priority, changefreq = get_priority(fname)
        entries.append((url, priority, changefreq))
        included.add(url)

    # Build XML
    url_blocks = []
    for url, priority, changefreq in entries:
        url_blocks.append(f'''  <url>
    <loc>{url}</loc>
    <lastmod>{LASTMOD}</lastmod>
    <changefreq>{changefreq}</changefreq>
    <priority>{priority}</priority>
  </url>''')

    sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:schemaLocation="http://www.sitemaps.org/schemas/sitemap/0.9
        http://www.sitemaps.org/schemas/sitemap/0.9/sitemap.xsd">

''' + '\n\n'.join(url_blocks) + '\n\n</urlset>\n'

    with open(SITEMAP_FILE, 'w', encoding='utf-8') as f:
        f.write(sitemap_xml)

    print(f'Sitemap written: {len(entries)} URLs (excluded {excluded_count})')
    print(f'File: {SITEMAP_FILE}')


if __name__ == '__main__':
    main()
