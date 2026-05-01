#!/usr/bin/env python3
"""Fix all 8 remaining broken link patterns across all 126 HTML files."""

from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'

ALL_CERTS_URL  = 'https://salesforcesamples.blogspot.com/2026/03/salesforce-certifications-guide-all.html'
ABOUT_URL      = 'https://salesforcesamples.blogspot.com/2026/04/about-krishnamohan-salesforce.html'

REPLACEMENTS = {
    # Relative /pages/ links
    'href="/pages/all-certifications/"':        f'href="{ALL_CERTS_URL}"',
    'href="/pages/about-krishnamohan/"':        f'href="{ABOUT_URL}"',

    # Partial relative URLs (missing domain + full year)
    'href="/03/salesforce-certifications-guide-all.html"':
        f'href="{ALL_CERTS_URL}"',
    'href="/04/about-krishnamohan-salesforce.html"':
        f'href="{ABOUT_URL}"',

    # Remaining /p/ links that have no dedicated page — point to all-certs
    'href="https://salesforcesamples.blogspot.com/p/which-salesforce-certification-should-i.html"':
        f'href="{ALL_CERTS_URL}"',
    'href="https://salesforcesamples.blogspot.com/p/salesforce-certification-sitemap-all.html"':
        f'href="{ALL_CERTS_URL}"',
    'href="https://salesforcesamples.blogspot.com/p/salesforce-certification-salary-guide.html"':
        f'href="{ALL_CERTS_URL}"',
    'href="https://salesforcesamples.blogspot.com/p/how-long-does-it-take-to-get-salesforce.html"':
        f'href="{ALL_CERTS_URL}"',
}

html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))
fixed_files = 0
total = 0

for html_file in html_files:
    content = html_file.read_text(encoding='utf-8')
    original = content

    for old, new in REPLACEMENTS.items():
        if old in content:
            count = content.count(old)
            content = content.replace(old, new)
            total += count

    if content != original:
        html_file.write_text(content, encoding='utf-8')
        fixed_files += 1

print(f'Files updated:      {fixed_files}/{len(html_files)}')
print(f'Total replacements: {total}')
print('Done.')
