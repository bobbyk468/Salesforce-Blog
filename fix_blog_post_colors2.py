"""
Fix remaining contrast issues in all blog posts:
- Twitter rgb(29,161,242) / #1da1f2 → #0c6fb3 (contrast 4.88:1 ✅)
- Reddit/badge rgb(255,69,0) / #ff4500 → #c13200 (contrast 5.25:1 ✅)
- View All / teal rgb(8,145,178) / #0891b2 → #0e7490 (contrast 4.86:1 ✅)
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

all_posts = []
token = None
while True:
    resp = service.posts().list(
        blogId=BLOG_ID,
        fields='items(id,title,content),nextPageToken',
        fetchBodies=True,
        pageToken=token
    ).execute()
    all_posts.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f'Fetched {len(all_posts)} blog posts')

REPLACEMENTS = [
    # Twitter blue (rgb and hex)
    ('rgb(29, 161, 242)',    'rgb(12, 111, 179)'),
    ('rgb(29,161,242)',      'rgb(12, 111, 179)'),
    ('#1da1f2',              '#0c6fb3'),
    ('#1DA1F2',              '#0c6fb3'),
    # Reddit / UPDATED badge (rgb and hex)
    ('rgb(255, 69, 0)',      'rgb(193, 50, 0)'),
    ('rgb(255,69,0)',        'rgb(193, 50, 0)'),
    ('#ff4500',              '#c13200'),
    ('#FF4500',              '#c13200'),
    # Teal / View All (rgb and hex) — only in color/background properties
    ("color='#0891b2'",      "color='#0e7490'"),
    ("color='#0891b2'",      "color='#0e7490'"),
    ("style=\"color: rgb(8, 145, 178)",  "style=\"color: rgb(14, 116, 144)"),
    ("style=\"color:rgb(8,145,178)",     "style=\"color:rgb(14,116,144)"),
    # onmouseover/onmouseout inline JS with these colors
    ("background='#0891b2'", "background='#0e7490'"),
    ("background='#0891b2'", "background='#0e7490'"),
    ("this.style.color='#0891b2'",        "this.style.color='#0e7490'"),
    ("this.style.background='#0891b2'",   "this.style.background='#0e7490'"),
]

updated = 0
for post in all_posts:
    content = post.get('content', '')
    new_content = content
    for old, new in REPLACEMENTS:
        new_content = new_content.replace(old, new)

    if new_content == content:
        continue

    service.posts().update(
        blogId=BLOG_ID,
        postId=post['id'],
        body={'title': post['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ {post["title"][:70]}')
    updated += 1
    time.sleep(0.4)

print(f'\n✅ Done. {updated} posts updated.')
