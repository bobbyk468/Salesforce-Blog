"""Fix Slack Administrator page title — add 2026."""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
pg = next((p for p in all_pages if 'slack-administrator' in p['url']), None)
if pg:
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    old_title = full['title']
    if '2026' not in old_title:
        # Add 2026 to title
        new_title = old_title.rstrip(' |').rstrip() + ' Exam Guide 2026'
        service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': new_title, 'content': full['content']}).execute()
        print(f'✅ Title updated:\n   OLD: {old_title}\n   NEW: {new_title}')
    else:
        print(f'— 2026 already in title: {old_title}')
