"""
Add alt="" to all <img> tags missing an alt attribute.
Decorative images (icons, avatars, dividers) get alt="".
Safe: always includes title + content in update body.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

IMG_RE = re.compile(r'<img\b([^>]*)>', re.IGNORECASE)

def fix_img_alts(content):
    changes = 0
    def add_alt(m):
        nonlocal changes
        attrs = m.group(1)
        if re.search(r'\balt\s*=', attrs, re.IGNORECASE):
            return m.group(0)  # already has alt
        changes += 1
        # Insert alt="" before the closing >
        return f'<img{attrs} alt="">'
    new_content = IMG_RE.sub(add_alt, content)
    return new_content, changes

all_items = []
for method, kind in [(service.pages(), 'page'), (service.posts(), 'post')]:
    token = None
    while True:
        resp = method.list(blogId=BLOG_ID, pageToken=token, maxResults=50,
                           fields='items(id,title,content,url),nextPageToken').execute()
        for p in resp.get('items', []):
            content = p.get('content', '')
            imgs = re.findall(r'<img\b[^>]*>', content, re.IGNORECASE)
            no_alt = [img for img in imgs if not re.search(r'\balt\s*=', img, re.IGNORECASE)]
            if no_alt:
                all_items.append((kind, p['id'], p.get('title', ''), content, len(no_alt)))
        token = resp.get('nextPageToken')
        if not token:
            break

print(f'Found {len(all_items)} items with images missing alt\n')

updated = 0
for kind, id_, title, content, count in all_items:
    new_content, changes = fix_img_alts(content)
    if changes == 0:
        continue
    try:
        body = {'title': title, 'content': new_content}
        if kind == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=id_, body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=id_, body=body).execute()
        print(f'  ✅ {changes}x alt="" added [{kind}]: {title[:60]}')
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ Error [{kind}] {title[:60]}: {e}')

print(f'\nDone. Fixed {updated} items.')
