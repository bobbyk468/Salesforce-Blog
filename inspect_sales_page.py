"""
Inspect the sales-professional-certifications page content for contrast-failing colors.
Shows exact context around each color occurrence.
"""
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

all_pages = []
token = None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID,
        fields='items(id,title,url,content),nextPageToken',
        fetchBodies=True,
        pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

# Find target page
target = None
for page in all_pages:
    url = page.get('url', '')
    title = page.get('title', '')
    if 'sales-professional' in url.lower() or 'sales professional' in title.lower():
        target = page
        break

if not target:
    print('Page not found. All pages:')
    for p in all_pages:
        print(f'  {p.get("title","")[:60]}  {p.get("url","")}')
    exit(1)

print(f'Page: {target["title"]}')
print(f'URL:  {target.get("url","")}')
print()

content = target.get('content', '')
print(f'Content length: {len(content)} chars')
print()

SEARCH_TERMS = [
    'rgb(102, 126, 234)',
    'rgb(102,126,234)',
    '#6677ea', '#667eea', '6677',
    '#888',
    '#888888',
    'rgb(6, 165, 154)',
    'rgb(6,165,154)',
    '#06a59a', '#06A59A',
    'rgb(10, 107, 100)',  # already replaced?
    'rgb(67, 88, 194)',   # already replaced?
    '#666666',            # already replaced?
]

for term in SEARCH_TERMS:
    idx = content.lower().find(term.lower())
    if idx != -1:
        start = max(0, idx - 60)
        end = min(len(content), idx + len(term) + 60)
        snippet = content[start:end].replace('\n', ' ')
        print(f'FOUND {term!r}:')
        print(f'  ...{snippet}...')
        print()
    else:
        print(f'NOT FOUND: {term!r}')
