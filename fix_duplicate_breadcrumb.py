"""
Remove duplicate breadcrumb nav blocks from pages/posts.
Some pages have <nav aria-label="Breadcrumb">...</nav> appearing twice.
Keeps the FIRST occurrence (which has bold current-page segment) and removes the second.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

BREADCRUMB_RE = re.compile(
    r'<nav\s[^>]*aria-label=["\']Breadcrumb["\'][^>]*>.*?</nav>',
    re.IGNORECASE | re.DOTALL
)


def remove_duplicate_breadcrumbs(content):
    matches = list(BREADCRUMB_RE.finditer(content))
    if len(matches) <= 1:
        return content  # nothing to do

    # Remove all occurrences after the first
    # Work backwards so positions stay valid
    new_content = content
    for m in reversed(matches[1:]):
        new_content = new_content[:m.start()] + new_content[m.end():]
    return new_content


def fetch_all_pages():
    items, token = [], None
    while True:
        resp = service.pages().list(
            blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
            fetchBodies=True, pageToken=token
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


def fetch_all_posts():
    items, token = [], None
    while True:
        resp = service.posts().list(
            blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
            fetchBodies=True, pageToken=token, status='LIVE'
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


print('Fetching pages...')
pages = fetch_all_pages()
pages_updated = 0
for page in pages:
    content = page.get('content', '')
    new_content = remove_duplicate_breadcrumbs(content)
    if new_content == content:
        continue
    service.pages().update(
        blogId=BLOG_ID,
        pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ page: {page["title"][:70]}')
    pages_updated += 1
    time.sleep(0.4)

print(f'Pages: {pages_updated} updated\n')

print('Fetching posts...')
posts = fetch_all_posts()
posts_updated = 0
for post in posts:
    content = post.get('content', '')
    new_content = remove_duplicate_breadcrumbs(content)
    if new_content == content:
        continue
    service.posts().update(
        blogId=BLOG_ID,
        postId=post['id'],
        body={'title': post['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ post: {post["title"][:70]}')
    posts_updated += 1
    time.sleep(0.4)

print(f'Posts: {posts_updated} updated')
print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts deduplicated.')
