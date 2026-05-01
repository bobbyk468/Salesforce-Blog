"""
Round 13b — fix remaining All Salesforce Certifications 2026 contrast issue:
  color:#b45309" (no trailing semicolon, end of style attr) → color:#92400e"
  Affects: track-count span on rgba(217,119,6,0.12) bg (4.47:1 fails)
           and h2 with color:#b45309 on white (5.02:1 passes, but fix for consistency)
  Only replace text color, NOT CSS custom properties like --track-color:#b45309
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def apply_fixes(content):
    # Replace color:#b45309 at END of style attribute (no trailing semicolon)
    # Use regex to match color:#b45309 followed by " (closing quote)
    content = re.sub(r'(?<!-)color:#b45309"', 'color:#92400e"', content, flags=re.IGNORECASE)
    content = re.sub(r'(?<!-)color: #b45309"', 'color: #92400e"', content, flags=re.IGNORECASE)
    # Also catch if semicolon is present but was missed (belt-and-suspenders)
    content = content.replace('color:#b45309;', 'color:#92400e;')
    content = content.replace('color: #b45309;', 'color: #92400e;')
    return content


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
    if 'All Salesforce Certifications 2026' not in p.get('title', ''):
        continue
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

print(f'\n✅ Done. {pages_updated} pages updated.')
