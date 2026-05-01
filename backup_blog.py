"""
Backup all Blogger pages and posts to a local JSON file.
Run anytime to snapshot the current live state.
"""
import json, time
from datetime import datetime
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(
            blogId=BLOG_ID,
            fields='items(id,title,url,content,published,updated),nextPageToken',
            maxResults=50, pageToken=token, **kwargs
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


print('Fetching pages...')
pages = fetch_all(service.pages())
print(f'  {len(pages)} pages')

print('Fetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
print(f'  {len(posts)} posts')

backup = {
    'timestamp': datetime.now().isoformat(),
    'blog_id': BLOG_ID,
    'pages': pages,
    'posts': posts,
}

filename = f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
with open(filename, 'w', encoding='utf-8') as f:
    json.dump(backup, f, ensure_ascii=False, indent=2)

total = len(pages) + len(posts)
print(f'\n✅ Backup saved: {filename}  ({total} items, {len(json.dumps(backup))//1024} KB)')
