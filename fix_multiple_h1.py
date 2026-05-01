"""
Fix Multiple H1 tags: for any page/post with >1 <h1> in content,
change 2nd+ <h1>...</h1> to <h2>...</h2>.
Safe: always includes title+content in update body.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

H1_OPEN  = re.compile(r'<h1(\s[^>]*)?>', re.IGNORECASE)
H1_CLOSE = re.compile(r'</h1>', re.IGNORECASE)

def fix_multiple_h1(content):
    """Replace 2nd+ <h1>...</h1> with <h2>...</h2>. Returns (new_content, count_fixed)."""
    # Find all h1 open tag positions
    opens = list(H1_OPEN.finditer(content))
    if len(opens) <= 1:
        return content, 0

    fixed = 0
    # Work backwards so positions stay valid
    for m in reversed(opens[1:]):  # skip first h1
        start = m.start()
        end = m.end()
        attrs = m.group(1) or ''
        # Find matching </h1>
        close = H1_CLOSE.search(content, end)
        if not close:
            continue
        inner = content[end:close.start()]
        replacement = f'<h2{attrs}>{inner}</h2>'
        content = content[:start] + replacement + content[close.end():]
        fixed += 1

    return content, fixed

# Collect all pages and posts
all_items = []

token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content),nextPageToken').execute()
    for p in resp.get('items', []):
        content = p.get('content', '')
        if len(list(H1_OPEN.finditer(content))) > 1:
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
        if len(list(H1_OPEN.finditer(content))) > 1:
            all_items.append(('post', p['id'], p.get('title',''), content))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f"Found {len(all_items)} items with multiple H1s\n")

updated = 0
for kind, id_, title, content in all_items:
    new_content, fixed = fix_multiple_h1(content)
    if fixed == 0:
        print(f"  SKIP (no change): {title[:60]}")
        continue

    try:
        body = {'title': title, 'content': new_content}
        if kind == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=id_, body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=id_, body=body).execute()
        print(f"  ✅ Fixed {fixed} H1→H2 [{kind}]: {title[:60]}")
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f"  ❌ Error [{kind}] {title[:60]}: {e}")

print(f"\nDone. Updated {updated}/{len(all_items)} items.")
