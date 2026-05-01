"""
Scan all pages/posts for inline text colors that still fail WCAG AA (< 4.5:1 on white).
Reports exact hex codes + counts so we can build fix_contrast_round8.py.
"""
import re, math
from collections import Counter, defaultdict
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def fetch_all_pages():
    items, token = [], None
    while True:
        resp = service.pages().list(
            blogId=BLOG_ID,
            fields='items(id,title,content),nextPageToken',
            maxResults=50, pageToken=token
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


def fetch_all_posts():
    items, token = [], None
    while True:
        resp = service.posts().list(
            blogId=BLOG_ID, status='LIVE',
            fields='items(id,title,content),nextPageToken',
            maxResults=50, pageToken=token
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


def linearize(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(r, g, b):
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_on_white(hex_color):
    h = hex_color.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None
    L = luminance(r, g, b)
    return (1.05) / (L + 0.05)


# Regex: extract COLOR values from style="...color: #xxx..." (text color only)
# We look for `color:` but NOT `background-color:` or `border-color:`
TEXT_COLOR_RE = re.compile(
    r'(?<![a-z-])color\s*:\s*(#[0-9a-fA-F]{3,6})',
    re.IGNORECASE
)
STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
STYLE_BLOCK_RE = re.compile(r'<style[^>]*>(.*?)</style>', re.DOTALL | re.IGNORECASE)

# Already fixed — skip these
ALREADY_FIXED = {
    '#e91e63', '#e85063', '#ff9800', '#4caf50', '#ff6b35', '#1589ee', '#f4b400', '#00a1e0',
    '#06b6d4', '#0ea5e9', '#10b981', '#3b82f6', '#6366f1', '#8b5cf6', '#ec4899', '#ef4444',
    '#d97706', '#f59e0b', '#2196f3', '#1976d2', '#f57c00',
    '#e65100', '#00897b', '#388e3c', '#ff6b6b', '#00acc1',
    '#1e88e5', '#0f9d58', '#00bcd4', '#36c5f0', '#03a9f4', '#0288d1', '#0891b2',
    '#ca8a04', '#b28704', '#aeb6ff', '#b9770e', '#1e8449', '#22c55e', '#00838f',
    # common passing colors
    '#166534', '#1565c0', '#4338ca', '#6d28d9', '#be185d', '#b91c1c',
    '#047857', '#0369a1', '#0e7490', '#01579b', '#975f00', '#b45309',
    '#bf360c', '#2e7d32', '#00574f', '#005f69',
}

print('Fetching pages...')
pages = fetch_all_pages()
print(f'  {len(pages)} pages')
print('Fetching posts...')
posts = fetch_all_posts()
print(f'  {len(posts)} posts')

fg_counter = Counter()
color_titles = defaultdict(set)

all_items = [('page', p) for p in pages] + [('post', p) for p in posts]

for kind, item in all_items:
    title = item.get('title', '')
    content = item.get('content', '')

    def scan_css(css_text):
        for m in TEXT_COLOR_RE.finditer(css_text):
            c = m.group(1).lower()
            fg_counter[c] += 1
            color_titles[c].add(title[:60])

    for style_val in STYLE_ATTR_RE.findall(content):
        scan_css(style_val)
    for block in STYLE_BLOCK_RE.findall(content):
        scan_css(block)

print('\n=== TEXT COLORS FAILING < 4.5:1 ON WHITE (not yet fixed) ===')
failing = []
for color, count in fg_counter.most_common(200):
    if color in ALREADY_FIXED:
        continue
    ratio = contrast_on_white(color)
    if ratio is None:
        continue
    if ratio < 4.5:
        failing.append((color, ratio, count))

failing.sort(key=lambda x: x[2], reverse=True)
for color, ratio, count in failing:
    titles_sample = list(color_titles[color])[:3]
    print(f'  {color:20s}  ratio={ratio:.2f}  {count:4d}x  {"; ".join(titles_sample[:2])}')

print(f'\nTotal unique failing colors: {len(failing)}')

print('\n=== ALL UNIQUE TEXT COLORS FOUND (passing or not, for reference) ===')
for color, count in fg_counter.most_common(60):
    ratio = contrast_on_white(color)
    ratio_str = f'{ratio:.2f}' if ratio else '???'
    flag = ' <FAIL' if (ratio and ratio < 4.5) else ''
    if color not in ALREADY_FIXED or flag:
        print(f'  {color:20s}  {ratio_str}:1  {count:4d}x{flag}')
