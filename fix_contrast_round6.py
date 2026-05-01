"""
Round 6 contrast fix — Material UI 600-level and misc failing colors.

Replacements:
  #e65100 -> #bf360c  (Material deep-orange-800: 3.79 -> 5.60:1)
  #E65100 -> #bf360c
  #00897b -> #00574f  (Material teal-600: 4.32 -> 8.48:1)
  #00897B -> #00574f
  #388e3c -> #2e7d32  (Material green-700: 4.12 -> 5.13:1)
  #388E3C -> #2e7d32
  #ff6b6b -> #b91c1c  (light coral red: 2.78 -> 6.47:1)
  #FF6B6B -> #b91c1c
  #00acc1 -> #0e7490  (Material cyan-600: 2.74 -> 5.36:1)
  #00ACC1 -> #0e7490
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

REPLACEMENTS = [
    ('#E65100', '#bf360c'), ('#e65100', '#bf360c'),
    ('#00897B', '#00574f'), ('#00897b', '#00574f'),
    ('#388E3C', '#2e7d32'), ('#388e3c', '#2e7d32'),
    ('#FF6B6B', '#b91c1c'), ('#ff6b6b', '#b91c1c'),
    ('#00ACC1', '#0e7490'), ('#00acc1', '#0e7490'),
]


def apply_fixes(content):
    new = content
    for old, replacement in REPLACEMENTS:
        new = new.replace(old, replacement)
    return new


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
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\nFetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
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
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
