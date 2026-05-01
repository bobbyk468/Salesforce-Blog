"""
Fix duplicate breadcrumb: some pages have TWO nav elements back-to-back
where the first is an unlabelled nav and the second has aria-label="Breadcrumb".

Pattern found:
  </nav> <nav aria-label="Breadcrumb" ...>

Fix: remove the first (unlabelled) nav that immediately precedes the aria-label one.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Match a <nav> (without aria-label="Breadcrumb") that is followed immediately
# (optional whitespace) by a <nav aria-label="Breadcrumb">
DUPE_RE = re.compile(
    r'(<nav(?![^>]*aria-label=["\']Breadcrumb["\'])[^>]*>.*?</nav>)'  # first nav (no aria-label)
    r'(\s*)'                                                            # optional whitespace
    r'(?=<nav[^>]*aria-label=["\']Breadcrumb["\'])',                   # followed by aria-label nav
    re.IGNORECASE | re.DOTALL
)


def fix_content(content):
    # Remove the first (duplicate) nav + trailing whitespace before the proper breadcrumb
    return DUPE_RE.sub(r'\2', content)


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


# ── Static pages ──────────────────────────────────────────────────────────────
print('Fetching pages...')
pages = fetch_all_pages()
print(f'  {len(pages)} pages')

pages_updated = 0
for page in pages:
    content = page.get('content', '')
    new_content = fix_content(content)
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

# ── Blog posts ────────────────────────────────────────────────────────────────
print('Fetching posts...')
posts = fetch_all_posts()
print(f'  {len(posts)} posts')

posts_updated = 0
for post in posts:
    content = post.get('content', '')
    new_content = fix_content(content)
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
print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts fixed.')
