"""
Round 9 contrast fix — gradient color stops that make white text fail WCAG AA.

The failing stops (light colors used in gradient backgrounds with overlaid white text):
  #F7931E -> #c0440e  (orange 2.30 -> 5.15:1)  4 gradients, 9 pages
  #F97316 -> #c0440e  (Tw orange-500 2.80 -> 5.15:1)  3 pages
  #FFB74D -> #c0440e  (amber-light 1.73 -> 5.15:1)  1 page
  #FB923C -> #bf360c  (Tw orange-400 2.26 -> 5.60:1)  3 pages
  #FACC15 -> #975f00  (Tw yellow-400 1.53 -> 5.31:1)  3 pages
  #EA580C -> #bf360c  (Tw orange-600 3.56 -> 5.60:1)  1 page
  #00B8D9 -> #0e7490  (Atlassian cyan 2.37 -> 5.36:1)  5 gradients, 1 page
  #00CEC9 -> #0e7490  (cyan 1.97 -> 5.36:1)  2 gradients, 1 page
  #00C9A7 -> #047857  (teal 2.12 -> 5.48:1)  1 page
  #009688 -> #00574f  (Material teal 3.67 -> 8.48:1)  1 page
  #0097A7 -> #0e7490  (cyan-700 3.51 -> 5.36:1)  1 page
  #14B8A6 -> #0e7490  (Tw teal-400 2.49 -> 5.36:1)  1 page
  #0F8BFF -> #0052cc  (Salesforce blue 3.41 -> 6.82:1)  2 gradients, 1 page
  #0984E3 -> #0052cc  (blue 3.87 -> 6.82:1)  1 page
  #0F7AE5 -> #0052cc  (blue 4.25 -> 6.82:1)  1 page
  #42A5F5 -> #1565c0  (Tw blue-400 2.65 -> 5.75:1)  1 page
  #60A5FA -> #1d4ed8  (Tw blue-400 2.54 -> 6.70:1)  1 page
  #8F94FB -> #4338ca  (light indigo 2.69 -> 7.90:1)  1 page
  #845ef7 -> #6d28d9  (violet 4.26 -> 7.10:1)  3 gradients, 1 page
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

REPLACEMENTS = [
    # Orange/amber gradient stops
    ('#F7931E', '#c0440e'), ('#f7931e', '#c0440e'),
    ('#F97316', '#c0440e'), ('#f97316', '#c0440e'),
    ('#FFB74D', '#c0440e'), ('#ffb74d', '#c0440e'),
    ('#FB923C', '#bf360c'), ('#fb923c', '#bf360c'),
    ('#FACC15', '#975f00'), ('#facc15', '#975f00'),
    ('#EA580C', '#bf360c'), ('#ea580c', '#bf360c'),
    # Cyan/teal gradient stops
    ('#00B8D9', '#0e7490'), ('#00b8d9', '#0e7490'),
    ('#00CEC9', '#0e7490'), ('#00cec9', '#0e7490'),
    ('#00C9A7', '#047857'), ('#00c9a7', '#047857'),
    ('#009688', '#00574f'), ('#009688', '#00574f'),  # already lower-case only
    ('#0097A7', '#0e7490'), ('#0097a7', '#0e7490'),
    ('#14B8A6', '#0e7490'), ('#14b8a6', '#0e7490'),
    # Blue gradient stops
    ('#0F8BFF', '#0052cc'), ('#0f8bff', '#0052cc'),
    ('#0984E3', '#0052cc'), ('#0984e3', '#0052cc'),
    ('#0F7AE5', '#0052cc'), ('#0f7ae5', '#0052cc'),
    ('#42A5F5', '#1565c0'), ('#42a5f5', '#1565c0'),
    ('#60A5FA', '#1d4ed8'), ('#60a5fa', '#1d4ed8'),
    # Indigo/violet gradient stops
    ('#8F94FB', '#4338ca'), ('#8f94fb', '#4338ca'),
    ('#845ef7', '#6d28d9'), ('#845EF7', '#6d28d9'),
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
