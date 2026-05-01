"""
Find all breadcrumb-like HTML patterns in a specific page to identify the duplicate.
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

# Target the marketer certifications page
target = next((p for p in all_pages if 'marketer-certifications' in p.get('url', '')), None)
if not target:
    print('Page not found, trying administrator...')
    target = next((p for p in all_pages if 'salesforce-administrator.html' in p.get('url', '')), None)

content = target['content']
print(f'Page: {target["title"]}')
print(f'Content length: {len(content)}\n')

# Find anything that looks like a breadcrumb (Home ›, aria-label breadcrumb, etc.)
patterns = [
    (r'<nav[^>]*breadcrumb[^>]*>.*?</nav>', 'NAV with breadcrumb'),
    (r'<nav[^>]*Breadcrumb[^>]*>.*?</nav>', 'NAV with Breadcrumb'),
    (r'[Hh]ome\s*[›>»]\s*All\s*Certif', 'Home › All Certif text'),
]

for pat, label in patterns:
    matches = list(re.finditer(pat, content, re.IGNORECASE | re.DOTALL))
    print(f'── {label}: {len(matches)} match(es) ──')
    for i, m in enumerate(matches):
        snippet = content[max(0, m.start()-30):m.end()+30].replace('\n', ' ')
        print(f'  [{i}] pos {m.start()}: {snippet[:300]}')
    print()

# Also show 400 chars around each "Home" occurrence
print('── All "Home ›" occurrences ──')
for m in re.finditer(r'Home\s*[›>»]', content):
    start = max(0, m.start() - 20)
    end = min(len(content), m.start() + 400)
    print(f'  pos {m.start()}:')
    print(f'  {content[start:end].replace(chr(10), " ")}')
    print()
