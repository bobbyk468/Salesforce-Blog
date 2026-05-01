"""
Find all instances of white text (color:#fff) and show their surrounding style context
(background colors in the same style attribute or nearby elements).
"""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

TARGET_PAGES = [
    'Salesforce Advanced Administrator Exam Guide 2026',
    'Salesforce Slack Developer Exam Guide 2026',
    'Salesforce Agentforce Specialist Exam Guide 2026',
]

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

pages = fetch_all(service.pages())
posts = fetch_all(service.posts(), status='LIVE')
all_items = pages + posts

# Find style attributes containing white text
STYLE_WITH_WHITE = re.compile(
    r'<([a-z][a-z0-9]*)[^>]*style\s*=\s*["\']([^"\']*color\s*:\s*(?:#fff|#ffffff|white)[^"\']*)["\'][^>]*>',
    re.IGNORECASE
)

for item in all_items:
    title = item.get('title', '')
    if not any(t in title for t in TARGET_PAGES):
        continue

    content = item.get('content', '')
    print(f'\n{"="*60}')
    print(f'PAGE: {title}')
    print(f'{"="*60}')

    matches = list(STYLE_WITH_WHITE.finditer(content))
    print(f'Found {len(matches)} elements with white text\n')

    seen_styles = set()
    for m in matches:
        tag = m.group(1)
        style = m.group(2).strip()
        if style in seen_styles:
            continue
        seen_styles.add(style)

        # Extract colors from this style
        colors = re.findall(r'(?:background(?:-color)?|color)\s*:\s*(#[0-9a-fA-F]{3,6}|[a-z]+)', style, re.IGNORECASE)
        bg_colors = re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})', style, re.IGNORECASE)
        print(f'  <{tag}> style="{style[:120]}"')
        if bg_colors:
            for bg in bg_colors:
                # compute white on this background
                h = bg.lstrip('#')
                if len(h) == 3:
                    h = ''.join(c*2 for c in h)
                if len(h) == 6:
                    r2, g2, b2 = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
                    def lin(c):
                        c /= 255.0
                        return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
                    L = 0.2126*lin(r2) + 0.7152*lin(g2) + 0.0722*lin(b2)
                    ratio = 1.05 / (L + 0.05)
                    print(f'    bg={bg}  white-on-bg ratio={ratio:.2f}:1  {"FAIL" if ratio < 4.5 else "pass"}')
        else:
            print(f'    (no background color in same style attr — may be inherited)')
        print()
