"""
Round 8 contrast fix — remaining failing text colors found by scan_contrast_r8.py

Replacements (all verified >= 4.5:1 on white):
  #7fc6e8 -> #0369a1  (light sky blue 1.88 -> sky-700 5.93:1)   66x
  #ef6c00 -> #bf360c  (Material orange-700 3.08 -> deep-orange 5.60:1)  13x
  #43a047 -> #2e7d32  (Material green-600 3.30 -> green-700 5.13:1)  5x
  #f57f17 -> #bf360c  (Material amber-700 2.65 -> deep-orange 5.60:1)   3x
  #e53935 -> #b91c1c  (Material red-600 4.23 -> red-700 6.47:1)   2x
  #f9a825 -> #975f00  (Material amber-A400 1.97 -> dark amber 5.31:1)   2x
  #607d8b -> #37474f  (Blue Gray-500 4.37 -> Blue Gray-800 8.35:1)   2x
  #8bc34a -> #33691e  (Light Green-400 2.10 -> Light Green-900 6.03:1)   2x
  #2980b9 -> #1565c0  (custom blue 4.30 -> blue-800 5.75:1)   1x
  #16a34a -> #166534  (Tailwind green-600 3.30 -> green-800 7.13:1)   1x
  #26a69a -> #00574f  (Material Teal-400 3.00 -> teal dark 8.48:1)   1x
  #f06595 -> #be185d  (Material Pink-A200 3.00 -> pink-700 6.04:1)   1x
  #039be5 -> #0369a1  (Material Light Blue-500 3.08 -> sky-700 5.93:1)   1x
  #2eb67d -> #047857  (Slack Green 2.59 -> emerald-700 5.48:1)   1x
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

REPLACEMENTS = [
    # Light sky blue -> accessible blue (66x)
    ('#7FC6E8', '#0369a1'), ('#7fc6e8', '#0369a1'),
    # Material orange-700 -> deep-orange (13x)
    ('#EF6C00', '#bf360c'), ('#ef6c00', '#bf360c'),
    # Material green-600 -> green-700 (5x)
    ('#43A047', '#2e7d32'), ('#43a047', '#2e7d32'),
    # Material amber-700 -> deep-orange (3x)
    ('#F57F17', '#bf360c'), ('#f57f17', '#bf360c'),
    # Material red-600 -> red-700 (2x)
    ('#E53935', '#b91c1c'), ('#e53935', '#b91c1c'),
    # Material amber-A400 -> dark amber (2x)
    ('#F9A825', '#975f00'), ('#f9a825', '#975f00'),
    # Blue Gray-500 -> Blue Gray-800 (2x)
    ('#607D8B', '#37474f'), ('#607d8b', '#37474f'),
    # Light Green-400 -> Light Green-900 (2x)
    ('#8BC34A', '#33691e'), ('#8bc34a', '#33691e'),
    # Custom blue -> blue-800 (1x)
    ('#2980B9', '#1565c0'), ('#2980b9', '#1565c0'),
    # Tailwind green-600 -> green-800 (1x)
    ('#16A34A', '#166534'), ('#16a34a', '#166534'),
    # Material Teal-400 -> teal dark (1x)
    ('#26A69A', '#00574f'), ('#26a69a', '#00574f'),
    # Material Pink-A200 -> pink-700 (1x)
    ('#F06595', '#be185d'), ('#f06595', '#be185d'),
    # Material Light Blue-500 -> sky-700 (1x)
    ('#039BE5', '#0369a1'), ('#039be5', '#0369a1'),
    # Slack Green -> emerald-700 (1x)
    ('#2EB67D', '#047857'), ('#2eb67d', '#047857'),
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
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\nFetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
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
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
