"""
Find all linear-gradient backgrounds in failing pages and check if any color stops
fail 4.5:1 contrast with white text.
"""
import re
from collections import Counter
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
    return 1.05 / (L + 0.05)


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


# Match gradient backgrounds that also have white text in the same element or child
GRADIENT_RE = re.compile(r'linear-gradient\s*\([^)]+\)', re.IGNORECASE)
HEX_IN_GRADIENT = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')

# Also find elements that have gradient background AND white text in same style attr
STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)

print('Fetching pages...')
pages = fetch_all(service.pages())
print('Fetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
all_items = pages + posts

# Collect all unique gradients containing a stop that fails with white
failing_gradients = {}  # gradient_str -> list of (stop_color, ratio)
gradient_pages = {}     # gradient_str -> set of page titles

for item in all_items:
    title = item.get('title', '')
    content = item.get('content', '')

    for style_val in STYLE_ATTR_RE.findall(content):
        # Check if this style has white text
        has_white_text = bool(re.search(r'(?<![a-z-])color\s*:\s*(?:#fff\b|#ffffff\b|white\b)', style_val, re.IGNORECASE))
        # Check if there's a gradient background
        gradients = GRADIENT_RE.findall(style_val)
        if not gradients:
            continue
        if not has_white_text:
            # Parent might have gradient without white text in same attr
            # Still collect for analysis
            pass

        for grad in gradients:
            stops = HEX_IN_GRADIENT.findall(grad)
            failing_stops = []
            for stop in stops:
                full = stop if len(stop) == 6 else ''.join(c*2 for c in stop)
                ratio = contrast_on_white('#' + full)
                if ratio and ratio < 4.5:
                    failing_stops.append(('#' + full, ratio))

            if failing_stops:
                grad_key = grad[:100]
                if grad_key not in failing_gradients:
                    failing_gradients[grad_key] = failing_stops
                    gradient_pages[grad_key] = set()
                gradient_pages[grad_key].add(title[:60])

print(f'\n=== GRADIENT BACKGROUNDS WITH FAILING COLOR STOPS (< 4.5:1 with white) ===')
print(f'Found {len(failing_gradients)} unique failing gradients\n')

for grad, stops in sorted(failing_gradients.items(), key=lambda x: -len(gradient_pages[x[0]])):
    page_list = list(gradient_pages[grad])
    print(f'Gradient: {grad[:100]}')
    for stop, ratio in stops:
        print(f'  FAILING stop: {stop}  ratio={ratio:.2f}:1')
    print(f'  Pages ({len(page_list)}): {"; ".join(page_list[:3])}')
    print()

# Also show unique failing stop colors and their counts
stop_counter = Counter()
for stops in failing_gradients.values():
    for color, ratio in stops:
        stop_counter[color] += 1

print('\n=== UNIQUE FAILING GRADIENT STOP COLORS ===')
for color, count in stop_counter.most_common():
    ratio = contrast_on_white(color)
    print(f'  {color}  ratio={ratio:.2f}:1  appears in {count} gradient(s)')
