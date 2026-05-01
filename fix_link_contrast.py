"""
Fix low-contrast link color: #15803d (green-700) → #166534 (green-800)
contrast ratio vs #f0fdf4 background: 4.8:1 → 6.8:1 (WCAG AA pass)
Also fixes any variant spellings (#15803D uppercase etc.)
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

# Match color:#15803d in any case, with or without space after colon
OLD_COLOR = re.compile(r'color:\s*#15803d', re.IGNORECASE)
NEW_COLOR = 'color:#166534'

all_items = []

token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content),nextPageToken').execute()
    for p in resp.get('items', []):
        if OLD_COLOR.search(p.get('content', '')):
            all_items.append(('page', p['id'], p['title'], p.get('content', '')))
    token = resp.get('nextPageToken')
    if not token:
        break

token = None
while True:
    resp = service.posts().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content),nextPageToken').execute()
    for p in resp.get('items', []):
        if OLD_COLOR.search(p.get('content', '')):
            all_items.append(('post', p['id'], p['title'], p.get('content', '')))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f"Found {len(all_items)} items to fix\n")

updated = 0
for kind, id_, title, content in all_items:
    cnt = len(OLD_COLOR.findall(content))
    new_content = OLD_COLOR.sub(NEW_COLOR, content)
    try:
        body = {'title': title, 'content': new_content}
        if kind == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=id_, body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=id_, body=body).execute()
        print(f"  ✅ {cnt}x #15803d→#166534 [{kind}]: {title[:60]}")
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f"  ❌ Error [{kind}] {title[:60]}: {e}")

print(f"\nDone. Fixed {updated} items.")
