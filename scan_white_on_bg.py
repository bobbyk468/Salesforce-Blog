"""
Find all elements where white text AND a solid hex background are in the same
style attribute, and flag where white-on-bg ratio < 4.5:1.
"""
import re
from collections import Counter, defaultdict
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def linearize(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def luminance(r, g, b):
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)

def white_on_hex(hex_color):
    h = hex_color.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    if len(h) != 6: return None
    try:
        r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    except: return None
    L = luminance(r, g, b)
    return 1.05 / (L + 0.05)


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token: break
    return items

STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
WHITE_TEXT_RE = re.compile(r'(?<![a-z-])color\s*:\s*(?:#fff\b|#ffffff\b|white\b)', re.IGNORECASE)
BG_HEX_RE = re.compile(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})\b', re.IGNORECASE)

print('Fetching pages...')
pages = fetch_all(service.pages())
print('Fetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
all_items = pages + posts

bg_counter = Counter()  # failing bg -> count
bg_titles = defaultdict(set)

for item in all_items:
    title = item.get('title', '')
    content = item.get('content', '')

    for style_val in STYLE_ATTR_RE.findall(content):
        if not WHITE_TEXT_RE.search(style_val):
            continue
        for bg in BG_HEX_RE.findall(style_val):
            ratio = white_on_hex(bg)
            if ratio and ratio < 4.5:
                bg_counter[bg.lower()] += 1
                bg_titles[bg.lower()].add(title[:60])

print(f'\n=== SOLID BACKGROUNDS WITH WHITE TEXT FAILING < 4.5:1 ===')
for bg, count in bg_counter.most_common():
    ratio = white_on_hex(bg)
    titles_s = '; '.join(list(bg_titles[bg])[:3])
    print(f'  bg={bg:15s}  white-on-bg={ratio:.2f}  {count:3d}x  {titles_s}')
print(f'\nTotal unique failing bg colors: {len(bg_counter)}')
