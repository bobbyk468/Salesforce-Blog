"""
Round 5 contrast fix — Tailwind CSS 500-level and Material UI failing colors.

All replacements verified >= 4.5:1 on white AND #f8f9fa:
  #06b6d4 -> #0e7490  (cyan-500 -> cyan-700:    2.43 -> 5.36:1)
  #0ea5e9 -> #0369a1  (sky-500 -> sky-700:      2.77 -> 5.93:1)
  #10b981 -> #047857  (emerald-500 -> em-700:   2.54 -> 5.48:1)
  #3b82f6 -> #1d4ed8  (blue-500 -> blue-700:    3.68 -> 6.70:1)
  #6366f1 -> #4338ca  (indigo-500 -> ind-700:   4.47 -> 7.90:1)
  #8b5cf6 -> #6d28d9  (violet-500 -> vio-700:   4.23 -> 7.10:1)
  #ec4899 -> #be185d  (pink-500 -> pink-700:    3.53 -> 6.04:1)
  #ef4444 -> #b91c1c  (red-500 -> red-700:      3.76 -> 6.47:1)
  #d97706 -> #b45309  (amber-600 -> amb-700:    3.19 -> 5.02:1)
  #f59e0b -> #975f00  (amber-400 -> dark amber: 2.15 -> 5.31:1)
  #2196f3 -> #1565c0  (Material blue -> 800:    3.12 -> 5.75:1)
  #1976d2 -> #1565c0  (Material blue-700 -> 800:4.60 -> 5.75:1)
  #f57c00 -> #bf360c  (Material orange-800:     2.70 -> 5.60:1)
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

REPLACEMENTS = [
    # Tailwind cyan-500 -> cyan-700
    ('#06B6D4', '#0e7490'), ('#06b6d4', '#0e7490'),
    # Tailwind sky-500 -> sky-700
    ('#0EA5E9', '#0369a1'), ('#0ea5e9', '#0369a1'),
    # Tailwind emerald-500 -> emerald-700
    ('#10B981', '#047857'), ('#10b981', '#047857'),
    # Tailwind blue-500 -> blue-700
    ('#3B82F6', '#1d4ed8'), ('#3b82f6', '#1d4ed8'),
    # Tailwind indigo-500 -> indigo-700
    ('#6366F1', '#4338ca'), ('#6366f1', '#4338ca'),
    # Tailwind violet-500 -> violet-700
    ('#8B5CF6', '#6d28d9'), ('#8b5cf6', '#6d28d9'),
    # Tailwind pink-500 -> pink-700
    ('#EC4899', '#be185d'), ('#ec4899', '#be185d'),
    # Tailwind red-500 -> red-700
    ('#EF4444', '#b91c1c'), ('#ef4444', '#b91c1c'),
    # Tailwind amber-600 -> amber-700
    ('#D97706', '#b45309'), ('#d97706', '#b45309'),
    # Tailwind amber-400 -> dark accessible amber
    ('#F59E0B', '#975f00'), ('#f59e0b', '#975f00'),
    # Material blue -> blue-800
    ('#2196F3', '#1565c0'), ('#2196f3', '#1565c0'),
    ('#1976D2', '#1565c0'), ('#1976d2', '#1565c0'),
    # Material orange-800 -> deep orange
    ('#F57C00', '#bf360c'), ('#f57c00', '#bf360c'),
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
