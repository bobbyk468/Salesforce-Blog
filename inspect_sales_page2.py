"""
Deep inspect: find ALL occurrences of contrast-failing colors in the page,
and dump all inline style= attributes so we can see exact stored strings.
"""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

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

target = None
for page in all_pages:
    if 'sales-professional' in page.get('url', '').lower():
        target = page
        break

if not target:
    print('Page not found')
    exit(1)

content = target.get('content', '')
print(f'Page: {target["title"]}')
print(f'Content length: {len(content)} chars\n')

# ── 1. Find ALL occurrences of each suspect color ────────────────────────────
COLORS = [
    '#667eea',   # rgb(102,126,234) purple
    '#764ba2',   # gradient partner
    '#888',      # gray (also #888888)
    '#888888',
    '#06a59a', '#06A59A',  # rgb(6,165,154) teal
    'rgb(6',     # catch any rgb(6, ...) teal variants
    'rgb(102',   # catch purple rgb
    '#0ea5e9',   # another teal shade
    'rgb(14, 165', 'rgb(10, 107',  # possible already-replaced variants
]

for color in COLORS:
    positions = [m.start() for m in re.finditer(re.escape(color), content, re.IGNORECASE)]
    if positions:
        print(f'FOUND {color!r}  ({len(positions)} occurrence(s)):')
        for pos in positions[:5]:  # show up to 5
            snippet = content[max(0, pos-80):pos+len(color)+80].replace('\n', ' ')
            print(f'  pos {pos}: ...{snippet}...')
        print()
    else:
        print(f'NOT FOUND: {color!r}')

# ── 2. Dump ALL inline style= attributes ─────────────────────────────────────
print('\n\n══ ALL style= attributes in page content ══\n')
style_re = re.compile(r'style=["\']([^"\']{0,400})["\']', re.IGNORECASE)
matches = style_re.findall(content)
print(f'Total style= attributes: {len(matches)}\n')
for i, s in enumerate(matches):
    # only print those with color info
    if any(kw in s.lower() for kw in ['color', 'background', 'border', 'gradient']):
        print(f'[{i}] {s}')
