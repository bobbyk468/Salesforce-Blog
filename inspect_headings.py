"""
Inspect heading order and breadcrumb link patterns across all static pages.
Shows which pages have h3-before-h2 issues or missing text-decoration on breadcrumbs.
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

HEADING_RE = re.compile(r'<(h[1-6])[^>]*>', re.IGNORECASE)
BREADCRUMB_LINK_RE = re.compile(r'color:#1e4db7;text-decoration:none', re.IGNORECASE)

print(f'Total pages: {len(all_pages)}\n')

heading_issues = []
breadcrumb_issues = []

for page in all_pages:
    content = page.get('content', '')
    title = page.get('title', '(no title)')[:60]
    url = page.get('url', '')

    # Check heading order
    headings = [int(m.group(1)[1]) for m in HEADING_RE.finditer(content)]
    has_skip = False
    for i in range(1, len(headings)):
        if headings[i] > headings[i-1] + 1:
            has_skip = True
            break
    if has_skip:
        heading_issues.append((title, url, headings[:20]))

    # Check breadcrumb links without underline
    if BREADCRUMB_LINK_RE.search(content):
        breadcrumb_issues.append((title, url))

print(f'══ Pages with heading order issues ({len(heading_issues)}) ══')
for title, url, h in heading_issues:
    print(f'  {title}')
    print(f'    headings: {h}')

print(f'\n══ Pages with color-only links ({len(breadcrumb_issues)}) ══')
for title, url in breadcrumb_issues:
    print(f'  {title}')

# Also show the admin page heading context in detail
print('\n══ Administrator page heading detail ══')
admin = next((p for p in all_pages if 'salesforce-administrator.html' in p.get('url','')), None)
if admin:
    content = admin['content']
    for m in HEADING_RE.finditer(content):
        start = m.start()
        end = content.find('</', start)
        snippet = content[start:min(end+10, start+120)].replace('\n',' ')
        print(f'  {snippet}')
