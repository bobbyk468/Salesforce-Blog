"""Inspect the 11 remaining failing pages for exact patterns."""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

TARGETS = [
    'Salesforce Slack Developer Exam Guide 2026',
    'Salesforce Industries CPQ Developer Exam Guide 2026',
    'Salesforce JavaScript Developer I Exam Guide 2026',
    'Salesforce Experience Cloud Consultant Exam Guide 2026',
    'Salesforce Marketing Cloud Administrator Exam Guide 2026',
    'Salesforce Advanced Administrator Exam Guide 2026',
    'Salesforce Tableau Consultant Exam Guide 2026',
    'Salesforce MuleSoft Integration Foundations Exam Guide 2026',
    'Salesforce Platform App Builder Certification Exam Guide',
]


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

for item in pages + posts:
    title = item.get('title', '')
    if not any(t in title for t in TARGETS):
        continue
    content = item.get('content', '')
    print(f'\n{"="*60}\n{title}\n{"="*60}')

    # 1. back-btn CSS
    if 'back-btn' in content:
        css_match = re.search(r'\.back-btn\s*\{[^}]+\}', content)
        if css_match:
            print(f'  back-btn CSS: {css_match.group()[:200]}')
        # Show a back-btn element
        elem = re.search(r'<a[^>]*class="back-btn"[^>]*>', content)
        if elem:
            print(f'  back-btn elem: {elem.group()[:150]}')

    # 2. summary color issues - show exact style
    summaries = re.findall(r'<summary[^>]*style="[^"]*color[^"]*"[^>]*>', content, re.IGNORECASE)
    for s in summaries[:3]:
        print(f'  summary: {s[:150]}')

    # 3. Dark on dark patterns - look for both hex and variants
    dark_on_dark = re.findall(r'background\s*:\s*#(?:c0440e|166534|0369a1|bf360c|2e7d32)[^;]*;[^"\']*color\s*:\s*#[0-9a-f]{6}', content, re.IGNORECASE)
    for d in dark_on_dark[:3]:
        print(f'  dark-on-dark: {d[:150]}')

    # 4. #975f00 bg with text
    if '#975f00' in content.lower():
        patterns = re.findall(r'background\s*:\s*#975f00[^"\']*', content, re.IGNORECASE)
        for p in patterns[:3]:
            print(f'  #975f00 bg: {p[:120]}')

    # 5. specific text colors
    for color in ['#D32F2F', '#d32f2f', '#DC2626', '#dc2626', '#7E57C2', '#7e57c2', '#A16207', '#a16207', '#2563EB', '#2563eb']:
        if color in content:
            ctx = re.findall(rf'[^"\'<>]*{re.escape(color)}[^"\'<>]*', content)
            for c in ctx[:2]:
                print(f'  {color}: {c[:120]}')

    # 6. #333 and #666 in colored contexts
    if '#333' in content or '#666' in content:
        # Check if there's a section with dark bg AND these colors
        for color in ['#333', '#666']:
            if color in content:
                # Find positions
                pos = content.find(color)
                if pos > 0:
                    ctx = content[max(0,pos-200):pos+50]
                    if any(bg in ctx for bg in ['#c0440e', '#bf360c', '#0052cc', '#1e4db7', 'linear-gradient']):
                        print(f'  {color} near dark bg: ...{ctx[-100:]}')
