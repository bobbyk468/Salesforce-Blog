"""
Round 7 contrast fix — remaining Material UI, Google colors, and misc.
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

REPLACEMENTS = [
    ('#1E88E5', '#1565c0'), ('#1e88e5', '#1565c0'),  # Material Blue-400
    ('#0F9D58', '#047857'), ('#0f9d58', '#047857'),  # Google Green
    ('#00BCD4', '#0e7490'), ('#00bcd4', '#0e7490'),  # Material Cyan
    ('#36C5F0', '#0369a1'), ('#36c5f0', '#0369a1'),  # Slack Blue
    ('#03A9F4', '#0369a1'), ('#03a9f4', '#0369a1'),  # Material Light Blue
    ('#0288D1', '#01579b'), ('#0288d1', '#01579b'),  # Material LB-700
    ('#0891B2', '#0369a1'), ('#0891b2', '#0369a1'),  # sky-600
    ('#CA8A04', '#975f00'), ('#ca8a04', '#975f00'),  # amber variant
    ('#B28704', '#975f00'), ('#b28704', '#975f00'),  # amber variant
    ('#AEB6FF', '#4338ca'), ('#aeb6ff', '#4338ca'),  # light indigo
    ('#B9770E', '#975f00'), ('#b9770e', '#975f00'),  # amber-800
    ('#1E8449', '#166534'), ('#1e8449', '#166534'),  # dark green
    ('#22C55E', '#166534'), ('#22c55e', '#166534'),  # green-500
    ('#00838F', '#005f69'), ('#00838f', '#005f69'),  # teal-700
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
