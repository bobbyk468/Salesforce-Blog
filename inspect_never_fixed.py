"""
Inspect pages that have consistently failed but never been fixed.
Find ALL white-text-on-background combos (same style attr) + all failing gradients.
"""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

TARGETS = [
    'Salesforce Marketing Cloud Email Specialist Exam Guide 2026',
    'Salesforce MC Account Engagement Specialist 2026',
    'Salesforce MC Account Engagement Consultant 2026',
    'Salesforce Slack Developer Exam Guide 2026',
    'Salesforce B2B Commerce Developer Exam Guide 2026',
    'Salesforce Experience Cloud Consultant Exam Guide 2026',
    'Salesforce Tableau Consultant Exam Guide 2026',
    'Salesforce MuleSoft Integration Foundations Exam Guide 2026',
    'Salesforce MuleSoft Catalyst Consultant Exam Guide 2026',
    'Salesforce Certification Salary Guide 2026',
    'Salesforce Certification Glossary 2026: 60+ Key Terms',
    'How Long Does It Take to Get a Salesforce Certification? (2026 Data)',
]


def linearize(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def luminance(r, g, b):
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)

def white_on_hex(h):
    h = h.lstrip('#')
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

pages = fetch_all(service.pages())
posts = fetch_all(service.posts(), status='LIVE')
all_items = pages + posts

STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
WHITE_TEXT_RE = re.compile(r'(?<![a-z-])color\s*:\s*(?:#fff\b|#ffffff\b|white\b)', re.IGNORECASE)
BG_HEX_RE = re.compile(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})\b', re.IGNORECASE)
GRADIENT_HEX_RE = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
GRADIENT_STYLE_RE = re.compile(r'linear-gradient\s*\([^)]+\)', re.IGNORECASE)

for item in all_items:
    title = item.get('title', '')
    if not any(t in title for t in TARGETS):
        continue

    content = item.get('content', '')
    print(f'\n{"="*60}\nPAGE: {title}\n{"="*60}')

    failures = []

    for style_val in STYLE_ATTR_RE.findall(content):
        if not WHITE_TEXT_RE.search(style_val):
            continue

        # Check solid bg in same style attr
        for bg in BG_HEX_RE.findall(style_val):
            ratio = white_on_hex(bg)
            if ratio and ratio < 4.5:
                failures.append(f'  FAIL solid: bg={bg}  white-on-bg={ratio:.2f}  [{style_val[:100]}]')

        # Check gradient stops in same style attr
        for grad in GRADIENT_STYLE_RE.findall(style_val):
            for stop in GRADIENT_HEX_RE.findall(grad):
                full = stop if len(stop)==6 else ''.join(c*2 for c in stop)
                ratio = white_on_hex('#'+full)
                if ratio and ratio < 4.5:
                    failures.append(f'  FAIL gradient stop: #{full}  ratio={ratio:.2f}  [{grad[:80]}]')

    if failures:
        for f in sorted(set(failures)):
            print(f)
    else:
        print('  No white-text-on-dark-bg failures found in same-attr scan.')
        print('  (Issue might be from inherited background or PSI caching)')
