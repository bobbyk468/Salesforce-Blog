"""
Deep inspect specific pages for ANY contrast issue:
- All hex colors with white text in same style attr (with contrast computed)
- All solid background colors with white text
- rgba() backgrounds with white text
- Colors too similar to white
"""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

TARGETS = [
    'Salesforce Industries CPQ Developer Exam Guide 2026',
    'Salesforce OmniStudio Developer Exam Guide 2026',
    'Salesforce MC Account Engagement Specialist 2026',
    'Salesforce Tableau Consultant Exam Guide 2026',
    'Salesforce Certification Salary Guide 2026',
]


def linearize(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def luminance(r, g, b):
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)

def contrast_on_white(hex_color):
    h = hex_color.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    if len(h) != 6: return None
    try:
        r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    except: return None
    L = luminance(r, g, b)
    return 1.05 / (L + 0.05)

def white_on_bg(hex_color):
    r = contrast_on_white(hex_color)
    if r is None: return None
    # contrast_on_white gives contrast of hex vs white (where hex is darker)
    # for white-on-hex we need to check: white is L=1, hex is L_hex
    h = hex_color.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    if len(h) != 6: return None
    try:
        rv, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    except: return None
    L = luminance(rv, g, b)
    if L > 0.5:
        # bg is lighter than mid-gray, so white text would fail
        return (1.05) / (L + 0.05)  # white(L=1) on bg... actually it's (1+0.05)/(L+0.05)
    else:
        return (1.05) / (L + 0.05)


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token: break
    return items

pages = fetch_all(service.pages())
posts = fetch_all(service.posts(), status='LIVE')
all_items = pages + posts

# Patterns
STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
WHITE_TEXT_RE = re.compile(r'(?<![a-z-])color\s*:\s*(?:#fff\b|#ffffff\b|white\b)', re.IGNORECASE)
BG_HEX_RE = re.compile(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})\b', re.IGNORECASE)
BG_RGBA_RE = re.compile(r'background(?:-color)?\s*:\s*rgba?\s*\([^)]+\)', re.IGNORECASE)
GRADIENT_RE = re.compile(r'linear-gradient\s*\([^)]+\)', re.IGNORECASE)

for item in all_items:
    title = item.get('title', '')
    if not any(t in title for t in TARGETS):
        continue

    content = item.get('content', '')
    print(f'\n{"="*65}')
    print(f'PAGE: {title}')
    print(f'{"="*65}')

    # 1. Elements where white text AND background-color are in same style attr
    print('\n--- [A] Same-attr: white text + background ---')
    for style_val in STYLE_ATTR_RE.findall(content):
        if not WHITE_TEXT_RE.search(style_val):
            continue
        bgs = BG_HEX_RE.findall(style_val)
        rgba_bgs = BG_RGBA_RE.findall(style_val)
        grads = GRADIENT_RE.findall(style_val)
        if not bgs and not rgba_bgs and not grads:
            print(f'  NO BG: "{style_val[:100]}"')
        for bg in bgs:
            ratio = white_on_bg(bg)
            flag = 'FAIL' if ratio and ratio < 4.5 else 'ok'
            print(f'  bg={bg}  white-on-bg={ratio:.2f}  {flag}  [{style_val[:80]}]')
        for rgba in rgba_bgs:
            print(f'  rgba bg: {rgba[:50]}  (needs context for actual contrast)')
        for grad in grads:
            # Check all hex stops
            stops = re.findall(r'#[0-9a-fA-F]{3,6}', grad)
            fail_stops = []
            for s in stops:
                r = white_on_bg(s)
                if r and r < 4.5:
                    fail_stops.append(f'{s}({r:.2f})')
            if fail_stops:
                print(f'  GRADIENT has failing stops: {", ".join(fail_stops)}')
            else:
                print(f'  gradient ok: {grad[:80]}')

    # 2. Look for light-colored non-gradient backgrounds (solid colors where white text fails)
    print('\n--- [B] All solid hex backgrounds (any context) with white-on-bg ratio ---')
    seen = set()
    for style_val in STYLE_ATTR_RE.findall(content):
        for bg in BG_HEX_RE.findall(style_val):
            bg_l = bg.lower()
            if bg_l in seen: continue
            seen.add(bg_l)
            ratio = white_on_bg(bg_l)
            if ratio and ratio < 4.5:
                print(f'  FAIL: bg={bg_l}  white-on-bg={ratio:.2f}')
