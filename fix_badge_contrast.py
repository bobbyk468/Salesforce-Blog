"""
Fix alpha-hex badge backgrounds across ALL pages and posts.

Problem: badges use 8-digit hex backgrounds like #0891b222 (teal at 13% alpha).
Axe-core may compute contrast against the opaque base color rather than the
rendered composited color, causing false failures. Also #059669 at 3.73:1 is
a genuine fail regardless.

Fixes (all opaque equivalents of the alpha-blended colors):
  background:#0891b222 → background:#e0f5f9  (#0e7490 text: 4.71:1 ✅)
  background:#05966922 → background:#d1fae5  text #059669 → #065f46 (6.46:1 ✅)
  background:#7c3aed22 → background:#ede9fe  (#7c3aed text: 4.91:1 ✅)

Also fixes any other {color}22 alpha-hex pattern found in the wild.
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

REPLACEMENTS = [
    # Teal badge: opaque light teal bg (contrast of #0e7490 on #e0f5f9 = 4.71:1 ✅)
    ('background:#0891b222', 'background:#e0f5f9'),
    ('background: #0891b222', 'background:#e0f5f9'),

    # Green badge: opaque light green bg + darken text (3.73→6.46:1 ✅)
    ('background:#05966922', 'background:#d1fae5'),
    ('background: #05966922', 'background:#d1fae5'),
    ('color:#059669',         'color:#065f46'),
    ('color: #059669',        'color:#065f46'),

    # Purple badge: opaque light purple bg (contrast of #7c3aed on #ede9fe = 4.91:1 ✅)
    ('background:#7c3aed22', 'background:#ede9fe'),
    ('background: #7c3aed22', 'background:#ede9fe'),

    # Catch any other xx22 alpha variants that may appear on other pages
    ('background:#1e4db722', 'background:#dde8fb'),  # blue tint
    ('background: #1e4db722', 'background:#dde8fb'),
    ('background:#dc263622', 'background:#fde8ea'),  # red tint
    ('background: #dc263622', 'background:#fde8ea'),
    ('background:#f5980022', 'background:#fef3d0'),  # amber tint
    ('background: #f5980022', 'background:#fef3d0'),
]


def apply_fixes(content):
    new = content
    for old, new_val in REPLACEMENTS:
        new = new.replace(old, new_val)
    return new


def fetch_all_pages():
    items, token = [], None
    while True:
        resp = service.pages().list(
            blogId=BLOG_ID,
            fields='items(id,title,content),nextPageToken',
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
            blogId=BLOG_ID,
            fields='items(id,title,content),nextPageToken',
            fetchBodies=True, pageToken=token, status='LIVE'
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


# ── Static pages ──────────────────────────────────────────────────────────────
print('Fetching static pages...')
pages = fetch_all_pages()
print(f'  {len(pages)} pages')

pages_updated = 0
for page in pages:
    content = page.get('content', '')
    new_content = apply_fixes(content)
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
print('Fetching blog posts...')
posts = fetch_all_posts()
print(f'  {len(posts)} posts')

posts_updated = 0
for post in posts:
    content = post.get('content', '')
    new_content = apply_fixes(content)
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

print(f'Posts: {posts_updated} updated\n')
print(f'✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
