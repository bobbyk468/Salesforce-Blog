"""
Fix all contrast-failing colors in the sales-professional-certifications page.

Colors found in API content and their contrast ratios on white:
  #667eea  → #4f46e5   (3.64 → 6.29:1)  purple text/border
  #1B9CFC  → #0052CC   (2.92 → 6.65:1)  blue text + badge bg (white text on it)
  #00B894  → #007A5E   (2.33 → 5.24:1)  green text + badge bg (white text on it)
  #E17055  → #B5451B   (3.17 → 5.50:1)  orange text + badge bg (white text on it)
  #777     → #666666   (4.15 → 5.74:1)  small gray text

Note: #6C5CE7 = 4.85:1 ✅  #D63031 = 4.86:1 ✅ — leave these.
      #667eea in gradient backgrounds (with white text) — gradient avg is dark, leave bg gradient.
      Only replace #667eea when used as TEXT color or border (non-text uses are decorative).
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Fetch all pages
all_pages = []
token = None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID,
        fields='items(id,title,url,content),nextPageToken',
        fetchBodies=True,
        pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f'Fetched {len(all_pages)} pages. Listing all:')
for p in all_pages:
    print(f'  [{p["id"]}] {p.get("title","(no title)")[:60]}  {p.get("url","")}')

print()

# ── Find the certifications page (search by URL slug) ────────────────────────
TARGET_SLUGS = ['sales-professional-certifications', 'sales-professional', 'certifications']
target = None
for slug in TARGET_SLUGS:
    for page in all_pages:
        url = page.get('url', '').lower()
        title = page.get('title', '').lower()
        if slug in url or slug in title:
            if page.get('content'):
                target = page
                print(f'Using page: [{page["id"]}] "{page.get("title","(no title)")}"  {page.get("url","")}')
                break
    if target:
        break

if not target:
    print('ERROR: Could not identify the target page. Please check the list above.')
    exit(1)

content = target['content']
print(f'Content length: {len(content)} chars\n')

# ── Replacements ──────────────────────────────────────────────────────────────
# Strategy for #667eea: it appears in gradients (OK with white text) AND as text color (fails).
# Replace ONLY text-color uses (color: #667eea) and border uses are decorative — skip borders.
# But safest: replace ALL #667eea with a darker shade that works everywhere.
# #4f46e5 on white = 6.29:1 ✅; white on #4f46e5 = 6.29:1 ✅ (safe in gradients too).

REPLACEMENTS = [
    # Purple: text color + border (gradient bg with white text also ✅ after replacement)
    ('#667eea',  '#4f46e5'),
    ('#667EEA',  '#4f46e5'),

    # Blue: text color on white + badge bg (white text on it)
    ('#1B9CFC',  '#0052CC'),
    ('#1b9cfc',  '#0052CC'),
    # Blue in gradient: linear-gradient(135deg, #1B9CFC ... — also replace, darker is fine with white
    # (already covered by above)

    # Green: text color on white + badge bg (white text on it)
    ('#00B894',  '#007A5E'),
    ('#00b894',  '#007A5E'),

    # Orange: text color on white + badge bg (white text on it)
    ('#E17055',  '#B5451B'),
    ('#e17055',  '#B5451B'),

    # Small gray text
    ('color: #777;',  'color: #666666;'),
    ("color: #777'",  "color: #666666'"),
    ('color: #777 ',  'color: #666666 '),
    ('color:#777;',   'color: #666666;'),

    # Also handle any remaining teal from original Lighthouse report
    # (may be in <style> blocks or not found yet — add just in case)
    ('rgb(6, 165, 154)',  'rgb(10, 107, 100)'),
    ('rgb(6,165,154)',    'rgb(10, 107, 100)'),
    ('#06a59a',           '#0a6b64'),
    ('#06A59A',           '#0a6b64'),

    # Purple in rgb format
    ('rgb(102, 126, 234)',  'rgb(79, 70, 229)'),
    ('rgb(102,126,234)',    'rgb(79, 70, 229)'),

    # Gray #888 in style blocks
    ('color: #888;',   'color: #666666;'),
    ("color: #888'",   "color: #666666'"),
    ('color:#888;',    'color: #666666;'),
    ('color: #888 ',   'color: #666666 '),
]

new_content = content
changes = []
for old, new in REPLACEMENTS:
    count = new_content.count(old)
    if count:
        new_content = new_content.replace(old, new)
        changes.append(f'  {count}x  {old!r}  →  {new!r}')

if not changes:
    print('No changes made — colors not found in stored content.')
    print('The failing colors may come from CSS classes in the theme, not inline styles.')
else:
    print('Changes:')
    for c in changes:
        print(c)

    service.pages().update(
        blogId=BLOG_ID,
        pageId=target['id'],
        body={'title': target['title'], 'content': new_content}
    ).execute()
    print(f'\n✅ Updated: {target.get("title","(no title)")}')
