"""
Round 12 — fix remaining 11 pages with contrast failures.

Issues:
A) .back-btn CSS: color:#fff loses to theme a:link{color:#166534} (higher specificity).
   Fix: add !important to .back-btn color, AND add inline style to <a class="back-btn">

B) Summary element colors on tinted backgrounds:
   #DC2626 on #FEE2E2 = 3.83:1 FAIL → #b91c1c (9.91:1 on that bg)
   #D32F2F on #FFEBEE = 4.41:1 FAIL → #b91c1c
   #7E57C2 on #F3E5F5 = 4.32:1 FAIL → #6d28d9 (5.40:1)
   #C2410C on #FFEDD5 = 4.17:1 FAIL → #bf360c (4.56:1)
   #B45309 on #FFF7ED = 4.48:1 FAIL → #92400e (5.87:1)
   #A16207 anywhere = 4.03:1 FAIL even on white → #92400e

C) Dark text on dark backgrounds (space-delimited - missed in round 11):
   background: #c0440e; color: #0F172A → color: #fff
   background: #166534; color: #064E3B → color: #fff
   background: #975f00; color: #78350F → color: #fff
   background: #0369a1; color: #0F172A → color: #fff  (space variant)

D) #2563EB on possibly tinted backgrounds = 5.17:1 → use #1d4ed8 (6.70:1)

E) #DC2626 as text color (label/heading): 4.84:1 on white, fails on tinted → #b91c1c
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def fix_back_btn(content):
    """Fix .back-btn color specificity by adding !important and inline style."""
    # Add !important to the CSS color rule
    content = re.sub(
        r'(\.back-btn\s*\{[^}]*?)color\s*:\s*#fff\s*;',
        r'\1color: #fff !important;',
        content, flags=re.DOTALL
    )
    # Also add inline style to the <a> element to guarantee override
    content = re.sub(
        r'<a\s+class="back-btn"\s+href=',
        '<a class="back-btn" style="color:#fff !important;" href=',
        content
    )
    return content


def apply_replacements(content):
    """Simple string replacements for color values."""
    fixes = [
        # Summary / label text colors on tinted backgrounds
        ('color: #DC2626;', 'color: #b91c1c;'),
        ('color: #dc2626;', 'color: #b91c1c;'),
        ('color:#DC2626;', 'color:#b91c1c;'),
        ('color:#dc2626;', 'color:#b91c1c;'),
        ('color: #D32F2F;', 'color: #b91c1c;'),
        ('color: #d32f2f;', 'color: #b91c1c;'),
        ('color:#D32F2F;', 'color:#b91c1c;'),
        ('color:#d32f2f;', 'color:#b91c1c;'),
        ('color: #7E57C2;', 'color: #6d28d9;'),
        ('color: #7e57c2;', 'color: #6d28d9;'),
        ('color:#7E57C2;', 'color:#6d28d9;'),
        ('color:#7e57c2;', 'color:#6d28d9;'),
        ('color: #C2410C;', 'color: #bf360c;'),
        ('color: #c2410c;', 'color: #bf360c;'),
        ('color:#C2410C;', 'color:#bf360c;'),
        ('color:#c2410c;', 'color:#bf360c;'),
        ('color: #B45309;', 'color: #92400e;'),
        ('color: #b45309;', 'color: #92400e;'),
        ('color:#B45309;', 'color:#92400e;'),
        ('color:#b45309;', 'color:#92400e;'),  # CAREFUL: #b45309 was previously used as amber replacement
        ('color: #A16207;', 'color: #92400e;'),
        ('color: #a16207;', 'color: #92400e;'),
        ('color:#A16207;', 'color:#92400e;'),
        ('color:#a16207;', 'color:#92400e;'),
        # Dark text on dark backgrounds (space variants)
        ('background: #c0440e; color: #0F172A;', 'background: #c0440e; color: #fff;'),
        ('background: #c0440e; color: #0f172a;', 'background: #c0440e; color: #fff;'),
        ('background: #166534; color: #064E3B;', 'background: #166534; color: #fff;'),
        ('background: #166534; color: #064e3b;', 'background: #166534; color: #fff;'),
        ('background: #975f00; color: #78350F;', 'background: #975f00; color: #fff;'),
        ('background: #975f00; color: #78350f;', 'background: #975f00; color: #fff;'),
        ('background: #0369a1; color: #0F172A;', 'background: #0369a1; color: #fff;'),
        ('background: #0369a1; color: #0f172a;', 'background: #0369a1; color: #fff;'),
        # #2563EB might fail on tinted backgrounds → use #1d4ed8
        ('color:#2563EB;', 'color:#1d4ed8;'),
        ('color:#2563eb;', 'color:#1d4ed8;'),
        ('color: #2563EB;', 'color: #1d4ed8;'),
        ('color: #2563eb;', 'color: #1d4ed8;'),
    ]
    new = content
    for old, repl in fixes:
        new = new.replace(old, repl)
    return new


def apply_fixes(content):
    content = fix_back_btn(content)
    content = apply_replacements(content)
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
print(f'  {len(pages)} pages')
pages_updated = 0
for p in pages:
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

print(f'\nFetching posts...')
posts = fetch_all(service.posts(), status='LIVE')
print(f'  {len(posts)} posts')
posts_updated = 0
for p in posts:
    content = p.get('content', '')
    new_content = apply_fixes(content)
    if new_content == content:
        continue
    try:
        service.posts().update(
            blogId=BLOG_ID, postId=p['id'],
            body={'title': p['title'], 'content': new_content}
        ).execute()
        print(f'  ✅ post: {p["title"][:70]}')
        posts_updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ [{p["title"][:50]}]: {e}')

print(f'\n✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
