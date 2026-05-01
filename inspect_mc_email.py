"""Fetch Marketing Cloud Email Specialist page and show objective-weight spans."""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

pages = service.pages().list(
    blogId=BLOG_ID,
    fields='items(id,title,content)',
    maxResults=50
).execute().get('items', [])

for p in pages:
    if 'Email Specialist' in p.get('title', ''):
        content = p['content']
        print(f'PAGE: {p["title"]}')
        # Find objective-weight elements
        matches = re.findall(r'<[^>]*objective-weight[^>]*>', content)
        print(f'\nAll objective-weight elements ({len(matches)}):')
        for m in matches[:20]:
            print(f'  {m}')

        # Find the style block defining objective-weight
        style_blocks = re.findall(r'<style[^>]*>(.*?)</style>', content, re.DOTALL | re.IGNORECASE)
        for block in style_blocks:
            if 'objective-weight' in block:
                print(f'\nCSS with objective-weight:\n{block[:800]}')
        break
