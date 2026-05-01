"""
Round 13 — fix 2 remaining pages:

A) Salesforce Marketing Cloud Administrator Exam Guide 2026:
   Missing </div> to close the <div style="background: #1e40af; ...color: white;">
   which causes exam-faq h2 (color:#333) and closing p (color:#666) to render on dark blue.
   Fix: insert </div> before <!-- Study Resources --> comment.

B) All Salesforce Certifications 2026 (page):
   color:#0070d2 links inside <section style="background:#e8f4fd">
   Contrast: 4.42:1 (fails 4.5:1). Fix: #0070d2 → #0052cc (6.09:1).
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def fix_mca(content):
    """Add missing </div> before <!-- Study Resources --> to close #1e40af container."""
    old = '</div>\n\n<!-- Study Resources -->'
    new = '</div>\n</div>\n\n<!-- Study Resources -->'
    return content.replace(old, new, 1)


def fix_all_certs(content):
    """Replace #0070d2 with #0052cc (passes on #e8f4fd tinted background)."""
    content = content.replace('color:#0070d2;', 'color:#0052cc;')
    content = content.replace('color: #0070d2;', 'color: #0052cc;')
    return content


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


print('Fetching pages...')
pages = fetch_all(service.pages())
print(f'  {len(pages)} pages')
pages_updated = 0
for p in pages:
    title = p.get('title', '')
    content = p.get('content', '')
    new_content = content

    if 'Marketing Cloud Administrator' in title:
        new_content = fix_mca(new_content)
    if 'All Salesforce Certifications 2026' in title:
        new_content = fix_all_certs(new_content)

    if new_content == content:
        continue
    try:
        service.pages().update(
            blogId=BLOG_ID, pageId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ page: {p["title"][:70]}')
        pages_updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'  {pages_updated} pages updated.')

print('\nFetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
print(f'  {len(posts)} posts')
posts_updated = 0
for p in posts:
    title = p.get('title', '')
    content = p.get('content', '')
    new_content = content

    if 'All Salesforce Certifications 2026' in title:
        new_content = fix_all_certs(new_content)

    if new_content == content:
        continue
    try:
        service.posts().update(
            blogId=BLOG_ID, postId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ post: {p["title"][:70]}')
        posts_updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
