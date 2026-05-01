"""
Round 11 — three categories of remaining contrast failures:

A) Footer links: color:#0369a1 inside footer with background:#032d60 → 2.01:1 FAIL
   Fix: change footer link color to #bfdbfe (light blue, high contrast on dark bg)
   Pattern: inside <footer style="background:#032d60;..."> change color:#0369a1 links

B) Dark-text-on-dark-bg regression: spans where our earlier bg darkening left dark text
   e.g. background:#0369a1;color:#0F172A → change text to #fff
        background:#166534;color:#052E16 → change text to #fff
        background:#c0440e;color:#111827 → change text to #fff

C) objective-weight spans: need color:white added
   <span class="objective-weight" style="background:#COLOR;"> → add color:white
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)


def fix_footer_links(content):
    """In footer with dark background, change link colors to light blue."""
    def replace_footer(m):
        footer_html = m.group(0)
        # Change color:#0369a1 links inside this footer to #bfdbfe
        footer_html = footer_html.replace('color:#0369a1;font-weight:600', 'color:#bfdbfe;font-weight:600')
        footer_html = footer_html.replace('color:#0369a1', 'color:#bfdbfe')
        footer_html = footer_html.replace('color: #0369a1', 'color: #bfdbfe')
        return footer_html

    # Match <footer ...background:#032d60...>...</footer>
    return re.sub(
        r'<footer[^>]*background\s*:\s*#032d60[^>]*>.*?</footer>',
        replace_footer,
        content,
        flags=re.DOTALL | re.IGNORECASE
    )


def fix_dark_text_on_dark_bg(content):
    """Fix spans where dark replacement backgrounds have dark text (add color:white)."""
    # List of (old_pattern, new_pattern) for known dark-on-dark combos
    # Pattern A: no spaces between properties
    fixes = [
        # #0369a1 bg with various dark texts
        ('background:#0369a1;color:#0F172A;', 'background:#0369a1;color:#fff;'),
        ('background:#0369a1;color:#0f172a;', 'background:#0369a1;color:#fff;'),
        ('background:#0369a1;color:#111827;', 'background:#0369a1;color:#fff;'),
        ('background:#0369a1;color:#1e293b;', 'background:#0369a1;color:#fff;'),
        ('background:#0369a1;color:#374151;', 'background:#0369a1;color:#fff;'),
        # #166534 bg with dark texts
        ('background:#166534;color:#052E16;', 'background:#166534;color:#fff;'),
        ('background:#166534;color:#052e16;', 'background:#166534;color:#fff;'),
        ('background:#166534;color:#064e3b;', 'background:#166534;color:#fff;'),
        ('background:#166534;color:#065f46;', 'background:#166534;color:#fff;'),
        ('background:#166534;color:#111827;', 'background:#166534;color:#fff;'),
        # #c0440e bg with dark texts
        ('background:#c0440e;color:#111827;', 'background:#c0440e;color:#fff;'),
        ('background:#c0440e;color:#1e293b;', 'background:#c0440e;color:#fff;'),
        ('background:#c0440e;color:#374151;', 'background:#c0440e;color:#fff;'),
        ('background:#c0440e;color:#0f172a;', 'background:#c0440e;color:#fff;'),
        # #bf360c bg with dark texts
        ('background:#bf360c;color:#111827;', 'background:#bf360c;color:#fff;'),
        ('background:#bf360c;color:#1e293b;', 'background:#bf360c;color:#fff;'),
        ('background:#bf360c;color:#0f172a;', 'background:#bf360c;color:#fff;'),
        # #2e7d32 bg with dark texts
        ('background:#2e7d32;color:#052e16;', 'background:#2e7d32;color:#fff;'),
        ('background:#2e7d32;color:#064e3b;', 'background:#2e7d32;color:#fff;'),
        ('background:#2e7d32;color:#111827;', 'background:#2e7d32;color:#fff;'),
        # #047857 bg with dark texts
        ('background:#047857;color:#052e16;', 'background:#047857;color:#fff;'),
        ('background:#047857;color:#064e3b;', 'background:#047857;color:#fff;'),
        ('background:#047857;color:#111827;', 'background:#047857;color:#fff;'),
        # #1565c0 bg with dark texts
        ('background:#1565c0;color:#0f172a;', 'background:#1565c0;color:#fff;'),
        ('background:#1565c0;color:#111827;', 'background:#1565c0;color:#fff;'),
        ('background:#1565c0;color:#1e293b;', 'background:#1565c0;color:#fff;'),
        # Pattern with spaces
        ('background: #0369a1; color: #0f172a;', 'background: #0369a1; color: #fff;'),
        ('background: #0369a1; color: #0F172A;', 'background: #0369a1; color: #fff;'),
        ('background: #166534; color: #064e3b;', 'background: #166534; color: #fff;'),
        ('background: #166534; color: #052e16;', 'background: #166534; color: #fff;'),
        ('background: #c0440e; color: #111827;', 'background: #c0440e; color: #fff;'),
        ('background: #bf360c; color: #111827;', 'background: #bf360c; color: #fff;'),
        ('background: #1565c0; color: #0f172a;', 'background: #1565c0; color: #fff;'),
        ('background: #2e7d32; color: #064e3b;', 'background: #2e7d32; color: #fff;'),
        ('background: #047857; color: #064e3b;', 'background: #047857; color: #fff;'),
    ]
    new = content
    for old, repl in fixes:
        new = new.replace(old, repl)
    return new


def fix_objective_weight_spans(content):
    """Add color:white to objective-weight spans that have a background but no text color."""
    def add_white_text(m):
        style = m.group(1)
        # Only add if not already has a color set
        if re.search(r'(?<![a-z-])color\s*:', style, re.IGNORECASE):
            return m.group(0)  # already has text color
        # Add color:white before closing quote
        new_style = style.rstrip(';') + ';color:white;'
        return m.group(0).replace(style, new_style)

    return re.sub(
        r'class="objective-weight"\s+style="(background:[^"]+)"',
        add_white_text,
        content,
        flags=re.IGNORECASE
    )


def apply_fixes(content):
    content = fix_footer_links(content)
    content = fix_dark_text_on_dark_bg(content)
    content = fix_objective_weight_spans(content)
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
