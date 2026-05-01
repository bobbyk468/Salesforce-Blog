#!/usr/bin/env python3
"""
Fix all broken internal links across all generated-pages HTML files.

Two types of broken links:
  1. /p/slug.html  format  → actual live /year/month/slug.html URLs
  2. /certifications/slug/ format → actual live /year/month/slug.html URLs

Builds the mapping from post_file_map.json, then replaces in all HTML files.
"""

import json, re
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
MAP_FILE  = Path(__file__).parent / 'post_file_map.json'

# ── Build file → live URL map ─────────────────────────────────────────────────
data = json.load(open(MAP_FILE))
file_to_url = {m['file']: m['post_url'] for m in data['matches']}
# Also build slug → live URL (filename without .html)
slug_to_url = {Path(m['file']).stem: m['post_url'] for m in data['matches']}

BASE = 'https://salesforcesamples.blogspot.com'


def best_match_url(slug):
    """Find the live URL for a given slug via exact or prefix matching."""
    # 1. Exact match
    if slug in slug_to_url:
        return slug_to_url[slug]
    # 2. Prefix: slug is a prefix of a known file stem
    candidates = [(k, v) for k, v in slug_to_url.items() if k.startswith(slug)]
    if len(candidates) == 1:
        return candidates[0][1]
    if len(candidates) > 1:
        # Pick shortest match (closest to slug)
        candidates.sort(key=lambda x: len(x[0]))
        return candidates[0][1]
    # 3. Partial: slug is contained in a known file stem
    candidates = [(k, v) for k, v in slug_to_url.items() if slug in k]
    if candidates:
        candidates.sort(key=lambda x: len(x[0]))
        return candidates[0][1]
    return None


# ── Build replacement dictionaries ───────────────────────────────────────────

# 1. /p/ links
p_link_re = re.compile(r'https://salesforcesamples\.blogspot\.com/p/([\w-]+(?:_[\w]+)?)\.html')

def replace_p_link(m):
    slug = m.group(1)
    url = best_match_url(slug)
    if url:
        return url
    return m.group(0)  # keep original if no match found

# 2. /certifications/ relative links
cert_link_re = re.compile(r'href="(/certifications/([\w-]+)/)"')

def replace_cert_link(m):
    full = m.group(1)     # e.g. /certifications/salesforce-ai-specialist-certification/
    slug = m.group(2)     # e.g. salesforce-ai-specialist-certification
    url = best_match_url(slug)
    if url:
        return f'href="{url}"'
    return m.group(0)


# ── Process all HTML files ────────────────────────────────────────────────────
html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))

fixed_files = 0
total_replacements = 0
unmatched = set()

for html_file in html_files:
    content = html_file.read_text(encoding='utf-8')
    original = content

    # Replace /p/ links
    def rep_p(m):
        slug = m.group(1)
        url = best_match_url(slug)
        if url:
            return url
        unmatched.add(m.group(0))
        return m.group(0)
    content = p_link_re.sub(rep_p, content)

    # Replace /certifications/ links
    def rep_cert(m):
        slug = m.group(2)
        url = best_match_url(slug)
        if url:
            return f'href="{url}"'
        unmatched.add(m.group(1))
        return m.group(0)
    content = cert_link_re.sub(rep_cert, content)

    if content != original:
        # Count changes
        n = sum(1 for a, b in zip(original.split('"'), content.split('"')) if a != b)
        total_replacements += n
        html_file.write_text(content, encoding='utf-8')
        fixed_files += 1

print(f"Files updated:      {fixed_files}/{len(html_files)}")
print(f"Total replacements: {total_replacements}")

if unmatched:
    print(f"\nUnmatched links ({len(unmatched)}) — kept as-is:")
    for u in sorted(unmatched)[:20]:
        print(f"  {u}")

print("\nDone. Redeploy pages to push the fixes live.")
