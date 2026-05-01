#!/usr/bin/env python3
"""
Fix broken Twitter/LinkedIn/Reddit share links.
Each page's share links embed the old /p/ URL as a url= parameter.
Replace with the page's actual canonical URL from post_file_map.json.
"""

import json, re, urllib.parse
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
MAP_FILE  = Path(__file__).parent / 'post_file_map.json'

data = json.load(open(MAP_FILE))
file_to_url = {m['file']: m['post_url'] for m in data['matches']}

# Share link platforms
SHARE_DOMAINS = r'(?:twitter\.com|www\.linkedin\.com|www\.reddit\.com|x\.com)'

fixed_files = 0
total_replacements = 0

html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))

for html_file in html_files:
    live_url = file_to_url.get(html_file.name)
    if not live_url:
        continue

    content = html_file.read_text(encoding='utf-8')
    original = content

    # Find all share href values and fix the url= parameter
    def fix_share_href(m):
        href = m.group(1)
        parsed = urllib.parse.urlparse(href)
        params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)

        if 'url' not in params:
            return m.group(0)

        old_shared = params['url'][0]
        if '/p/' not in old_shared and old_shared == live_url:
            return m.group(0)  # already correct

        # Replace with correct live URL
        params['url'] = [live_url]
        new_query = urllib.parse.urlencode(params, doseq=True)
        new_href = urllib.parse.urlunparse(parsed._replace(query=new_query))
        return f'href="{new_href}"'

    new_content = re.sub(
        rf'href="(https://{SHARE_DOMAINS}/[^"]+)"',
        fix_share_href,
        content
    )

    if new_content != original:
        html_file.write_text(new_content, encoding='utf-8')
        fixed_files += 1
        # Count how many share links were changed
        old_matches = re.findall(rf'href="https://{SHARE_DOMAINS}/[^"]*url=[^"]*"', original)
        new_matches = re.findall(rf'href="https://{SHARE_DOMAINS}/[^"]*url=[^"]*"', new_content)
        total_replacements += sum(1 for o, n in zip(old_matches, new_matches) if o != n)

print(f'Files updated:      {fixed_files}/{len(html_files)}')
print(f'Share links fixed:  {total_replacements}')
print('Done.')
