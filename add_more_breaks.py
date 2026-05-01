"""
Add <!--more--> jump break to all blog posts that don't have one.
Inserts after the first closing </div> that comes after at least 400 chars
of content — giving a teaser intro while hiding the bulk of content
from index/homepage views.
Safe: always includes title + content in body.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

MORE = '<!--more-->'

def find_insert_point(content):
    """Return index to insert <!--more--> or -1 if can't find a good spot."""
    # Look for the first </div> after at least 400 chars
    m = re.search(r'</div>', content[400:], re.IGNORECASE)
    if m:
        return 400 + m.end()
    # Fallback: first </p> after 300 chars
    m = re.search(r'</p>', content[300:], re.IGNORECASE)
    if m:
        return 300 + m.end()
    return -1

# Fetch all posts
token = None
posts = []
while True:
    resp = service.posts().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content),nextPageToken').execute()
    posts.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f"Total posts: {len(posts)}")
need_break = [p for p in posts if MORE not in p.get('content', '') and len(p.get('content','')) > 1000]
print(f"Posts needing <!--more-->: {len(need_break)}\n")

updated = 0
for p in need_break:
    content = p.get('content', '')
    idx = find_insert_point(content)
    if idx == -1:
        print(f"  ⚠️  No insert point: {p['title'][:60]}")
        continue
    new_content = content[:idx] + '\n' + MORE + '\n' + content[idx:]
    try:
        service.posts().update(blogId=BLOG_ID, postId=p['id'],
                               body={'title': p['title'], 'content': new_content}).execute()
        print(f"  ✅ Added <!--more--> at char {idx}: {p['title'][:60]}")
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f"  ❌ Error: {p['title'][:60]}: {e}")

print(f"\nDone. Added <!--more--> to {updated} posts.")
