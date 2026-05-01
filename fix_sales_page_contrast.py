"""
Fix contrast failures on sales-professional-certifications static page.

Failing colors (all on white or with white text):
  rgb(102, 126, 234)  → rgb(67, 88, 194)   contrast 3.64→6.18:1  (purple text on white)
  #888 / #888888      → #666666             contrast 3.54→5.74:1  (gray subtext on white)
  rgb(6, 165, 154)    → rgb(10, 107, 100)   contrast 3.05→5.99:1  (teal text OR teal bg w/ white text)
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Find the sales-professional-certifications page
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

print(f'Fetched {len(all_pages)} static pages')

# Find the target page
target = None
for page in all_pages:
    url = page.get('url', '')
    title = page.get('title', '')
    if 'sales-professional' in url.lower() or 'sales professional' in title.lower():
        target = page
        print(f'Found: {title[:80]}  ({url})')
        break

if not target:
    print('ERROR: Could not find sales-professional page. Listing all pages:')
    for p in all_pages:
        print(f'  {p.get("title","")[:60]}  {p.get("url","")}')
    exit(1)

REPLACEMENTS = [
    # Purple/indigo text on white: rgb(102, 126, 234) → rgb(67, 88, 194) — 6.18:1 ✅
    ('rgb(102, 126, 234)',   'rgb(67, 88, 194)'),
    ('rgb(102,126,234)',     'rgb(67, 88, 194)'),

    # Low-contrast gray subtext: #888 → #666666 — 5.74:1 ✅
    # Use exact patterns to avoid over-replacing
    ('color: #888;',         'color: #666666;'),
    ('color:#888;',          'color: #666666;'),
    ('color: #888 ',         'color: #666666 '),  # no semicolon (end of attr)
    ("color: #888\"",        "color: #666666\""),
    ("color:#888\"",         "color: #666666\""),
    ("color: #888'",         "color: #666666'"),

    # Teal as text color and as button background: rgb(6, 165, 154) → rgb(10, 107, 100) — 5.99:1 ✅
    ('rgb(6, 165, 154)',     'rgb(10, 107, 100)'),
    ('rgb(6,165,154)',       'rgb(10, 107, 100)'),
]

content = target.get('content', '')
new_content = content

for old, new in REPLACEMENTS:
    new_content = new_content.replace(old, new)

if new_content == content:
    print('\nNo changes needed — all colors already fixed.')
else:
    # Show what changed
    for old, new in REPLACEMENTS:
        count = content.count(old)
        if count:
            print(f'  Replaced {count}x  {old!r}  →  {new!r}')

    service.pages().update(
        blogId=BLOG_ID,
        pageId=target['id'],
        body={'title': target['title'], 'content': new_content}
    ).execute()
    print(f'\n✅ Updated: {target["title"][:70]}')
