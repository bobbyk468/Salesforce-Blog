"""Audit all Blogger page titles and print them."""
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

all_pages = []
token = None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID, maxResults=500, status='LIVE',
        fields='items(id,title,url),nextPageToken',
        pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f"Total pages: {len(all_pages)}\n")
for p in sorted(all_pages, key=lambda x: x['url']):
    slug = p['url'].split('/p/')[-1]
    print(f"{slug}\n  TITLE: {p['title']}\n  ID: {p['id']}\n")
