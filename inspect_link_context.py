"""Find the container around #0369a1 links and dark-text-on-dark-bg spans."""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

TARGETS = [
    'Salesforce Certification Salary Guide 2026',
    'Salesforce Agentforce Specialist Exam Guide 2026',
    'Salesforce B2B Commerce Developer Exam Guide 2026',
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
    print(f'\n{"="*60}\nPAGE: {title}\n{"="*60}')

    # Find #0369a1 links and surrounding 400 chars
    for m in re.finditer(r'color\s*:\s*#0369a1', content, re.IGNORECASE):
        start = max(0, m.start() - 300)
        end = min(len(content), m.end() + 100)
        ctx = content[start:end]
        print(f'\nLink context (300 chars before):')
        print(ctx[:400])
        print('---')
        break  # just first one

    # Find dark-text-on-dark-bg patterns
    DARK_ON_DARK = re.compile(
        r'background\s*:\s*(#0369a1|#166534|#c0440e|#047857|#2e7d32|#1565c0)[^;]*;[^"\']*color\s*:\s*(#[0-9a-fA-F]{3,6})',
        re.IGNORECASE
    )
    for m in DARK_ON_DARK.finditer(content):
        bg = m.group(1)
        txt = m.group(2)
        print(f'\nDark-on-dark: bg={bg}  text={txt}')
        ctx = content[max(0,m.start()-50):m.end()+100]
        print(f'  Context: {ctx[:200]}')
