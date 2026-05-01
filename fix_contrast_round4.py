"""
Round 4 comprehensive contrast fix.
Replaces all remaining color values that fail WCAG AA 4.5:1 on light backgrounds.

Verified replacements (all pass >= 4.5:1 on white AND on #f8f9fa):
  #E91E63 -> #B71C5B   (Material pink: 4.35 -> 6.31:1)
  #e91e63 -> #B71C5B   (lowercase variant)
  #E85063 -> #B71C2F   (MC red-pink: 3.65 -> 6.52:1)
  #e85063 -> #B71C2F
  #FF9800 -> #BF360C   (Orange: 2.16 -> 5.60:1)
  #ff9800 -> #BF360C
  #4CAF50 -> #2E7D32   (Green: 2.78 -> 5.13:1) - if not already that value
  #4caf50 -> #2E7D32
  #FF6B35 -> #C0440E   (Orange: 2.84 -> 5.15:1)
  #ff6b35 -> #C0440E
  #1589EE -> #0052CC   (Blue: 3.59 -> 6.82:1)
  #1589ee -> #0052CC
  #F4B400 -> #975F00   (Gold/amber text: 1.85 -> 5.31:1)
  #f4b400 -> #975F00
  #00A1E0 -> #005EB3   (SF light blue bg: 2.93 -> 6.46:1)
  #00a1e0 -> #005EB3

Note: #0070d2 on white = 4.94:1 (PASSES) - not replaced here.
Note: #F59E0B is border-only, not text - not replaced.
Note: #BF360C is also used as replacement, no further changes needed.
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

# Order matters: do longer/uppercase first to avoid double-replacement
REPLACEMENTS = [
    ('#E91E63', '#B71C5B'),
    ('#e91e63', '#B71C5B'),
    ('rgb(233, 30, 99)',  'rgb(183, 28, 91)'),
    ('rgb(233,30,99)',    'rgb(183, 28, 91)'),

    ('#E85063', '#B71C2F'),
    ('#e85063', '#B71C2F'),

    ('#FF9800', '#BF360C'),
    ('#ff9800', '#BF360C'),
    ('rgb(255, 152, 0)',  'rgb(191, 54, 12)'),
    ('rgb(255,152,0)',    'rgb(191, 54, 12)'),

    ('#4CAF50', '#2E7D32'),
    ('#4caf50', '#2E7D32'),
    ('rgb(76, 175, 80)',  'rgb(46, 125, 50)'),
    ('rgb(76,175,80)',    'rgb(46, 125, 50)'),

    ('#FF6B35', '#C0440E'),
    ('#ff6b35', '#C0440E'),
    ('rgb(255, 107, 53)', 'rgb(192, 68, 14)'),
    ('rgb(255,107,53)',   'rgb(192, 68, 14)'),

    ('#1589EE', '#0052CC'),
    ('#1589ee', '#0052CC'),
    ('#1589Ee', '#0052CC'),
    ('rgb(21, 137, 238)', 'rgb(0, 82, 204)'),
    ('rgb(21,137,238)',   'rgb(0, 82, 204)'),

    ('#F4B400', '#975F00'),
    ('#f4b400', '#975F00'),
    ('rgb(244, 180, 0)',  'rgb(151, 95, 0)'),
    ('rgb(244,180,0)',    'rgb(151, 95, 0)'),

    ('#00A1E0', '#005EB3'),
    ('#00a1e0', '#005EB3'),
    ('rgb(0, 161, 224)',  'rgb(0, 94, 179)'),
    ('rgb(0,161,224)',    'rgb(0, 94, 179)'),
]


def apply_fixes(content):
    new = content
    for old, replacement in REPLACEMENTS:
        new = new.replace(old, replacement)
    return new


def fetch_all_pages():
    items, token = [], None
    while True:
        resp = service.pages().list(
            blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
            maxResults=50, pageToken=token).execute()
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
            status='LIVE', maxResults=50, pageToken=token).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


print('Fetching pages...')
pages = fetch_all_pages()
print(f'  {len(pages)} pages')

pages_updated = 0
for p in pages:
    content = p.get('content', '')
    new_content = apply_fixes(content)
    if new_content == content:
        continue
    try:
        service.pages().update(
            blogId=BLOG_ID, pageId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ page: {p["title"][:70]}')
        pages_updated += 1
        time.sleep(0.4)
    except Exception as e:
        print(f'  ❌ page error [{p["title"][:50]}]: {e}')

print(f'\nFetching posts...')
posts = fetch_all_posts()
print(f'  {len(posts)} posts')

posts_updated = 0
for p in posts:
    content = p.get('content', '')
    new_content = apply_fixes(content)
    if new_content == content:
        continue
    try:
        service.posts().update(
            blogId=BLOG_ID, postId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ post: {p["title"][:70]}')
        posts_updated += 1
        time.sleep(0.4)
    except Exception as e:
        print(f'  ❌ post error [{p["title"][:50]}]: {e}')

print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
