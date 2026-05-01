"""
Fix two accessibility issues across all pages and posts:

1. Links rely on color to be distinguishable (WCAG 1.4.1)
   - Breadcrumb links have style="color:#1e4db7;text-decoration:none;"
   - Fix: add text-decoration:underline so links are distinguishable without color

2. Heading order skip h1→h3 (axe: heading-order)
   - salesforce-administrator.html has h1 hero → h3 cert cards (skips h2)
   - Fix: change those cert card <h3> tags to <h2>
   - Only applies to that specific page (others have h2 before their h3 cards)
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# ── Replacements applied to ALL pages and posts ───────────────────────────────
# Only the short breadcrumb style attribute is targeted — button links have
# many more properties and won't match these exact short strings.
GLOBAL_REPLACEMENTS = [
    # Double-quote variants
    ('style="color:#1e4db7;text-decoration:none;"',
     'style="color:#1e4db7;text-decoration:underline;"'),
    # Single-quote variants
    ("style='color:#1e4db7;text-decoration:none;'",
     "style='color:#1e4db7;text-decoration:underline;'"),
    # Without trailing semicolon
    ('style="color:#1e4db7;text-decoration:none"',
     'style="color:#1e4db7;text-decoration:underline"'),
    ("style='color:#1e4db7;text-decoration:none'",
     "style='color:#1e4db7;text-decoration:underline'"),
]

# ── Replacement applied ONLY to salesforce-administrator.html ─────────────────
ADMIN_PAGE_URL = 'salesforce-administrator.html'
# The cert cards use h3 directly under h1 (skips h2).
# Change h3 cert cards to h2. The specific style identifies these cards.
ADMIN_REPLACEMENTS = [
    ('<h3 style="font-size:0.95rem;margin:8px 0 4px">',
     '<h2 style="font-size:0.95rem;margin:8px 0 4px">'),
    ('<h3 style="font-size:0.95rem;margin:8px 0 4px" >',
     '<h2 style="font-size:0.95rem;margin:8px 0 4px">'),
]
# Closing tags: only replace </h3> that follow the pattern above
# We'll do a targeted replace in the admin page content


def apply_global(content):
    for old, new in GLOBAL_REPLACEMENTS:
        content = content.replace(old, new)
    return content


def apply_admin_heading_fix(content):
    """Replace cert card h3→h2 on the admin certifications page."""
    for old, new in ADMIN_REPLACEMENTS:
        if old in content:
            # Replace opening tag
            content = content.replace(old, new)
    # Replace corresponding closing tags — but only those after our h2 openings.
    # Since the cert card h3/h2 are short single-line elements, a simple replace
    # of </h3> after each <h2 style="font-size:0.95rem is safe here.
    # Use regex to replace </h3> only when preceded by an h2 with that style.
    content = re.sub(
        r'(<h2 style="font-size:0\.95rem;margin:8px 0 4px">)(.*?)(</h3>)',
        r'\1\2</h2>',
        content,
        flags=re.DOTALL
    )
    return content


def fetch_all_pages():
    items, token = [], None
    while True:
        resp = service.pages().list(
            blogId=BLOG_ID, fields='items(id,title,url,content),nextPageToken',
            fetchBodies=True, pageToken=token
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


def fetch_all_posts():
    items, token = [], None
    while True:
        resp = service.posts().list(
            blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
            fetchBodies=True, pageToken=token, status='LIVE'
        ).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


# ── Static pages ──────────────────────────────────────────────────────────────
print('Fetching static pages...')
pages = fetch_all_pages()
print(f'  {len(pages)} pages')

pages_updated = 0
for page in pages:
    content = page.get('content', '')
    url = page.get('url', '')
    new_content = apply_global(content)

    # Extra fix for the admin certifications page only
    if ADMIN_PAGE_URL in url:
        print(f'  → Applying heading fix to: {page.get("title","")[:60]}')
        new_content = apply_admin_heading_fix(new_content)

    if new_content == content:
        continue

    service.pages().update(
        blogId=BLOG_ID,
        pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ page: {page["title"][:70]}')
    pages_updated += 1
    time.sleep(0.4)

print(f'Pages: {pages_updated} updated\n')

# ── Blog posts ────────────────────────────────────────────────────────────────
print('Fetching blog posts...')
posts = fetch_all_posts()
print(f'  {len(posts)} posts')

posts_updated = 0
for post in posts:
    content = post.get('content', '')
    new_content = apply_global(content)
    if new_content == content:
        continue
    service.posts().update(
        blogId=BLOG_ID,
        postId=post['id'],
        body={'title': post['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ post: {post["title"][:70]}')
    posts_updated += 1
    time.sleep(0.4)

print(f'Posts: {posts_updated} updated\n')
print(f'✅ Done. {pages_updated} pages + {posts_updated} posts updated.')
