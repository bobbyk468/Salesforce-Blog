"""
Apply contrast fixes to ALL static pages AND blog posts.

New colors being fixed (not covered by previous scripts):
  #667eea / #667EEA       → #4f46e5   (3.64 → 6.29:1)  purple text
  #06A59A / #06a59a       → #0a6b64   (3.05 → 5.99:1)  teal (uppercase hex variant)
  rgb(6, 165, 154)        → rgb(10, 107, 100)            teal (rgb variant)
  #1B9CFC / #1b9cfc       → #0052CC   (2.92 → 6.65:1)  blue text + badge bg
  #00B894 / #00b894       → #007A5E   (2.33 → 5.24:1)  green text + badge bg
  #E17055 / #e17055       → #B5451B   (3.17 → 5.50:1)  orange text + badge bg
  color: #777             → #666666   (4.15 → 5.74:1)  small gray text
  color: #888             → #666666   (3.54 → 5.74:1)  small gray text

Safe to replace everywhere: darker shades maintain same hue, pass 4.5:1 on white
AND pass white-on-color for badge backgrounds.
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

REPLACEMENTS = [
    # Purple
    ('#667eea',              '#4f46e5'),
    ('#667EEA',              '#4f46e5'),
    ('rgb(102, 126, 234)',   'rgb(79, 70, 229)'),
    ('rgb(102,126,234)',     'rgb(79, 70, 229)'),

    # Teal (both case variants + rgb)
    ('#06A59A',              '#0a6b64'),
    ('#06a59a',              '#0a6b64'),
    ('rgb(6, 165, 154)',     'rgb(10, 107, 100)'),
    ('rgb(6,165,154)',       'rgb(10, 107, 100)'),

    # Blue
    ('#1B9CFC',              '#0052CC'),
    ('#1b9cfc',              '#0052CC'),
    ('rgb(27, 156, 252)',    'rgb(0, 82, 204)'),
    ('rgb(27,156,252)',      'rgb(0, 82, 204)'),

    # Green
    ('#00B894',              '#007A5E'),
    ('#00b894',              '#007A5E'),
    ('rgb(0, 184, 148)',     'rgb(0, 122, 94)'),
    ('rgb(0,184,148)',       'rgb(0, 122, 94)'),

    # Orange
    ('#E17055',              '#B5451B'),
    ('#e17055',              '#B5451B'),
    ('rgb(225, 112, 85)',    'rgb(181, 69, 27)'),
    ('rgb(225,112,85)',      'rgb(181, 69, 27)'),

    # Gray (only as color property to avoid replacing in unrelated contexts)
    ('color: #777;',         'color: #666666;'),
    ("color: #777'",         "color: #666666'"),
    ('color: #777 ',         'color: #666666 '),
    ('color:#777;',          'color: #666666;'),
    ('color: #888;',         'color: #666666;'),
    ("color: #888'",         "color: #666666'"),
    ('color: #888 ',         'color: #666666 '),
    ('color:#888;',          'color: #666666;'),
]


def apply_fixes(content):
    new = content
    for old, new_val in REPLACEMENTS:
        new = new.replace(old, new_val)
    return new


def fetch_all(list_fn, **kwargs):
    items, token = [], None
    while True:
        resp = list_fn(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                       fetchBodies=True, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


# ── Static pages ──────────────────────────────────────────────────────────────
print('Fetching static pages...')
pages = fetch_all(service.pages().list)
print(f'  {len(pages)} pages fetched')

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
posts = fetch_all(service.posts().list, status='LIVE')
print(f'  {len(posts)} posts fetched')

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
