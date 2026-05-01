"""
Change ALL <h1>...</h1> in page/post content to <h2>.
The theme now renders post-title as <h1>, so content H1s are duplicates.
Safe: always includes title + content in update body.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

H1_PATTERN = re.compile(r'<h1(\s[^>]*)?>.*?</h1>', re.IGNORECASE | re.DOTALL)
H1_OPEN = re.compile(r'<h1(\s[^>]*)?>', re.IGNORECASE)

def convert_all_h1_to_h2(content):
    """Replace ALL <h1...>...</h1> with <h2...>...</h2>."""
    def replacer(m):
        full = m.group(0)
        # replace opening tag
        full = re.sub(r'<h1(\s[^>]*)?>', lambda x: f'<h2{x.group(1) or ""}>', full, flags=re.IGNORECASE)
        # replace closing tag
        full = re.sub(r'</h1>', '</h2>', full, flags=re.IGNORECASE)
        return full
    new_content = H1_PATTERN.sub(replacer, content)
    return new_content

all_items = []

token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content),nextPageToken').execute()
    for p in resp.get('items', []):
        content = p.get('content', '')
        if H1_OPEN.search(content):
            all_items.append(('page', p['id'], p.get('title',''), content))
    token = resp.get('nextPageToken')
    if not token:
        break

token = None
while True:
    resp = service.posts().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content),nextPageToken').execute()
    for p in resp.get('items', []):
        content = p.get('content', '')
        if H1_OPEN.search(content):
            all_items.append(('post', p['id'], p.get('title',''), content))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f"Found {len(all_items)} items with H1 in content\n")

updated = 0
for kind, id_, title, content in all_items:
    new_content = convert_all_h1_to_h2(content)
    if new_content == content:
        print(f"  SKIP (no change): {title[:60]}")
        continue
    try:
        body = {'title': title, 'content': new_content}
        if kind == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=id_, body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=id_, body=body).execute()
        h1_count = len(H1_OPEN.findall(content))
        print(f"  ✅ {h1_count}x H1→H2 [{kind}]: {title[:60]}")
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f"  ❌ Error [{kind}] {title[:60]}: {e}")

print(f"\nDone. Updated {updated}/{len(all_items)} items.")
