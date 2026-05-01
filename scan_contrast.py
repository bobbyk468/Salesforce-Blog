"""
Scan ALL pages and posts to find inline color values that may fail WCAG AA contrast.
Outputs unique color values found in style attributes and embedded <style> blocks.
"""
import re, json
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

def fetch_all(method):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content,url),nextPageToken',
                           maxResults=50).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items

all_items = []
print('Fetching pages...')
pages = fetch_all(service.pages())
print(f'  {len(pages)} pages')
for p in pages:
    all_items.append(('page', p.get('title',''), p.get('content','')))

print('Fetching posts...')
posts = fetch_all(service.posts())
print(f'  {len(posts)} posts')
for p in posts:
    all_items.append(('post', p.get('title',''), p.get('content','')))

print(f'\nTotal: {len(all_items)} items\n')

# Find all color values used inline
COLOR_RE = re.compile(r'color\s*:\s*(#[0-9a-fA-F]{3,6}|rgb\([^)]+\))', re.IGNORECASE)
BG_RE = re.compile(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6}|rgb\([^)]+\))', re.IGNORECASE)

# Also find style attributes
STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
STYLE_BLOCK_RE = re.compile(r'<style[^>]*>(.*?)</style>', re.DOTALL | re.IGNORECASE)

# Count occurrences of each color
from collections import defaultdict, Counter
color_pages = defaultdict(set)  # color -> set of titles
fg_colors = Counter()
bg_colors = Counter()

for kind, title, content in all_items:
    # Inline styles
    for style_attr in STYLE_ATTR_RE.findall(content):
        for c in COLOR_RE.findall(style_attr):
            fg_colors[c.lower()] += 1
            color_pages[c.lower()].add(title[:50])
        for c in BG_RE.findall(style_attr):
            bg_colors[c.lower()] += 1

    # Style blocks
    for block in STYLE_BLOCK_RE.findall(content):
        for c in COLOR_RE.findall(block):
            fg_colors[c.lower()] += 1
            color_pages[c.lower()].add(title[:50])
        for c in BG_RE.findall(block):
            bg_colors[c.lower()] += 1

print('=== TOP FOREGROUND COLORS (in style attrs + style blocks) ===')
for color, count in fg_colors.most_common(40):
    pages_sample = list(color_pages[color])[:3]
    print(f'  {color:20s}  {count:4d}x  e.g.: {", ".join(pages_sample[:2])}')

print('\n=== TOP BACKGROUND COLORS ===')
for color, count in bg_colors.most_common(20):
    print(f'  {color:20s}  {count:4d}x')

# Known failing colors from PSI audit
KNOWN_FAILING = {
    '#1589ee': 'blue on white = 3.59:1',
    '#ff6b35': 'orange on white = 2.83:1',
    '#00a1e0': 'blue bg (white text) = 2.92:1',
    '#0070d2': 'blue on #f0f4f8 = 4.47:1',
    '#7c5e00': 'amber on white = 2.xx:1',
    '#667eea': 'purple = 3.64:1',
    '#06a59a': 'teal = 3.05:1',
    '#1b9cfc': 'blue = 2.92:1',
    '#00b894': 'green = 2.33:1',
    '#e17055': 'orange = 3.17:1',
    '#777':    'gray = 4.15:1',
    '#888':    'gray = 3.54:1',
}

print('\n=== KNOWN FAILING COLORS STILL PRESENT ===')
for color, reason in KNOWN_FAILING.items():
    count = fg_colors.get(color, 0) + fg_colors.get(color.upper(), 0)
    if count > 0:
        pages_sample = list(color_pages.get(color, color_pages.get(color.upper(), set())))[:3]
        print(f'  {color:20s}  {count:4d}x  {reason}')
        for p in pages_sample:
            print(f'    -> {p}')

# Save raw data
with open('scan_contrast_results.json', 'w') as f:
    json.dump({
        'fg_colors': dict(fg_colors),
        'bg_colors': dict(bg_colors),
    }, f, indent=2)
print('\nRaw data saved to scan_contrast_results.json')
