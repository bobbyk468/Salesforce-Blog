"""
Inspect salesforce-consultant-certifications page for contrast-failing colors.
Dumps all style= attributes containing color/background info.
"""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

all_pages = []
token = None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID,
        fields='items(id,title,url,content),nextPageToken',
        fetchBodies=True,
        pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

target = next((p for p in all_pages if 'consultant-certifications' in p.get('url','')), None)
if not target:
    print('Page not found')
    exit(1)

content = target['content']
print(f'Page: {target["title"]}')
print(f'Content length: {len(content)} chars\n')

# All inline style= attributes with color/background
style_re = re.compile(r'style=["\']([^"\']{0,500})["\']', re.IGNORECASE)
matches = style_re.findall(content)
print(f'Total style= attributes: {len(matches)}\n')
print('── Color-bearing styles ──')
for i, s in enumerate(matches):
    if any(kw in s.lower() for kw in ['color', 'background', 'border', 'gradient']):
        print(f'[{i}] {s}')

# Also search for any <style> blocks
style_blocks = re.findall(r'<style[^>]*>(.*?)</style>', content, re.DOTALL | re.IGNORECASE)
if style_blocks:
    print(f'\n── <style> blocks ({len(style_blocks)}) ──')
    for i, b in enumerate(style_blocks):
        print(f'[block {i}]\n{b[:3000]}')
