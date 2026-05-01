"""Fetch pages with objective-weight spans and show their context."""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token: break
    return items

pages = fetch_all(service.pages())
posts = fetch_all(service.posts(), status='LIVE')

for item in pages + posts:
    title = item.get('title', '')
    content = item.get('content', '')
    if 'objective-weight' not in content:
        continue

    print(f'\nPAGE: {title}')

    # Find objective-weight elements with their context
    matches = re.findall(r'<[^>]*objective-weight[^>]*>[^<]*</[^>]+>', content)
    for m in matches[:5]:
        print(f'  ELEM: {m[:200]}')

    # Also check inline styles on objective-weight elements
    styled = re.findall(r'<span[^>]*objective-weight[^>]*style\s*=\s*["\']([^"\']*)["\'][^>]*>', content, re.IGNORECASE)
    for s in styled[:5]:
        print(f'  STYLE: {s}')

    # Show CSS class definition
    style_blocks = re.findall(r'<style[^>]*>(.*?)</style>', content, re.DOTALL | re.IGNORECASE)
    for block in style_blocks:
        if 'objective-weight' in block:
            # Extract just the relevant rule
            rule = re.search(r'\.objective-weight\s*\{[^}]+\}', block)
            if rule:
                print(f'  CSS: {rule.group()}')
