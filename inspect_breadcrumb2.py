"""
Find ALL <nav> elements in the marketer certifications page content.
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
        blogId=BLOG_ID, fields='items(id,title,url,content),nextPageToken',
        fetchBodies=True, pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

target = next((p for p in all_pages if 'marketer-certifications' in p.get('url', '')), None)
content = target['content']

# Find ALL <nav> elements
nav_re = re.compile(r'<nav[^>]*>.*?</nav>', re.IGNORECASE | re.DOTALL)
navs = list(nav_re.finditer(content))
print(f'Total <nav> elements: {len(navs)}\n')
for i, m in enumerate(navs):
    print(f'── nav[{i}] pos {m.start()}–{m.end()} ──')
    print(m.group()[:600])
    print()

# Also dump 200 chars before the first nav to understand context
if navs:
    first = navs[0]
    print(f'\n── 200 chars before nav[0] ──')
    print(content[max(0, first.start()-200):first.start()])
