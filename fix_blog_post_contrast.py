"""
Fix accessibility issues across all blog posts:
1. Remove broken sf-certifications-og.png img (404 → console error → Best Practices -4)
2. Replace #94a3b8 text color (contrast 2.5:1) with #64748b (4.75:1)
3. Replace #16a34a text color (contrast 3.2:1) with #166534 (6.2:1)
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Fetch all blog posts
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

# Regex to remove the broken img tag
BROKEN_IMG_RE = re.compile(
    r'<img\s[^>]*src=["\']https://salesforcesamples\.blogspot\.com/images/sf-certifications-og\.png["\'][^>]*/?>',
    re.IGNORECASE
)

updated = 0
for post in all_posts:
    content = post.get('content', '')
    new_content = content

    # 1. Remove broken banner image
    new_content = BROKEN_IMG_RE.sub('', new_content)

    # 2. Fix low-contrast gray: #94a3b8 → #64748b
    new_content = new_content.replace('#94a3b8', '#64748b')

    # 3. Fix low-contrast green: #16a34a → #166534
    new_content = new_content.replace('#16a34a', '#166534')

    if new_content == content:
        continue  # Nothing changed

    service.posts().update(
        blogId=BLOG_ID,
        postId=post['id'],
        body={'title': post['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ Fixed: {post["title"][:70]}')
    updated += 1
    time.sleep(0.4)

print(f'\n✅ Done. {updated} posts updated.')
