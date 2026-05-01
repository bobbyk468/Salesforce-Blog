"""
Fix 3 minor link issues on the Hub post (7890447600419356653):
1. "View All 87+" button → update /p/salesforce-certifications-guide-all.html
   to the canonical /2026/03/salesforce-certifications-guide-all.html
2. CPQ card → update 2025/11/cpq-specialist-certification-2025.html
   to /p/salesforce-cpq-specialist-certification.html
3. Marketing Cloud Admin card → update 2025/11/marketing-cloud-administrator.html
   to /p/salesforce-marketing-cloud-engagement.html
"""
import re
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
POST_ID  = '7890447600419356653'
BASE     = 'https://salesforcesamples.blogspot.com'

post = service.posts().get(blogId=BLOG_ID, postId=POST_ID, fields='id,title,content').execute()
content = post['content']
title   = post['title']
original = content

FIXES = [
    (
        f'{BASE}/p/salesforce-certifications-guide-all.html',
        f'{BASE}/2026/03/salesforce-certifications-guide-all.html',
        '"View All" button → canonical /2026/03/ URL',
    ),
    (
        f'{BASE}/2025/11/cpq-specialist-certification-2025.html',
        f'{BASE}/p/salesforce-cpq-specialist-certification.html',
        'CPQ card → /p/salesforce-cpq-specialist-certification.html',
    ),
    (
        f'{BASE}/2025/11/marketing-cloud-administrator.html',
        f'{BASE}/p/salesforce-marketing-cloud-engagement.html',
        'MC Admin card → /p/salesforce-marketing-cloud-engagement.html',
    ),
]

for old_url, new_url, desc in FIXES:
    count = content.count(old_url)
    if count:
        content = content.replace(old_url, new_url)
        print(f'  ✅ Fixed ({count}x): {desc}')
        print(f'     OLD: {old_url}')
        print(f'     NEW: {new_url}')
    else:
        print(f'  ⚠️  Not found (already fixed?): {desc}')
        print(f'     Looking for: {old_url}')

if content != original:
    service.posts().update(
        blogId=BLOG_ID, postId=POST_ID,
        body={'title': title, 'content': content}
    ).execute()
    print('\n✅ Hub post updated and pushed to Blogger.')
else:
    print('\n(No changes needed.)')
