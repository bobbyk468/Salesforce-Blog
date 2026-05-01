"""
Fix remaining issues from re-test audit:
1. Page 1 (post 7890447600419356653) — fix 2 misleading card links:
   - Salesforce Administrator card: .../2025/11/complete-... → /p/salesforce-administrator-certification.html
   - Application Architect card: /p/salesforce-architect-certifications.html → /p/salesforce-certified-application.html
2. Page 2 Sales Professional static page (ID: 4400028549215049303) — add breadcrumb + author bio
3. Meta descriptions: update 2025 → 2026 where found in static pages
"""
import re
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

# ─────────────────────────────────────────────────────────────
# FIX 1 & 2 — Page 1 post card links
# ─────────────────────────────────────────────────────────────
PAGE1_POST_ID = '7890447600419356653'

print("=== Fetching Page 1 post ===")
post = service.posts().get(blogId=BLOG_ID, postId=PAGE1_POST_ID, fields='id,title,content').execute()
content = post['content']
title = post['title']

def fix_card_url_by_label(content, label_text, correct_url, desc):
    """Find <a href="..."> whose nested span contains label_text and replace its href."""
    pat = re.compile(
        r'(<a\s+href=\")([^\"]+)(\"(?:[^>]*)>'
        r'(?:\s*<span[^>]*>[^<]*</span>\s*)*'
        r'\s*<span[^>]*>[^<]*' + re.escape(label_text) + r'[^<]*</span>)',
        re.DOTALL | re.I
    )
    m = pat.search(content)
    if not m:
        print(f'  ✗ NOT FOUND: {desc}')
        return content, False
    old_href = m.group(2)
    if old_href == correct_url:
        print(f'  ✓ Already correct: {desc}')
        return content, False
    new_content = content[:m.start()] + m.group(1) + correct_url + m.group(3) + content[m.end():]
    print(f'  ✓ Fixed: {desc}')
    print(f'    OLD: {old_href}')
    print(f'    NEW: {correct_url}')
    return new_content, True

changed = False

# Fix 1: Salesforce Administrator card
content, c1 = fix_card_url_by_label(
    content,
    'Salesforce Administrator',
    f'{BASE}/p/salesforce-administrator-certification.html',
    'Salesforce Administrator card → /p/salesforce-administrator-certification.html'
)
changed = changed or c1

# Fix 2: Application Architect card
content, c2 = fix_card_url_by_label(
    content,
    'Application Architect',
    f'{BASE}/p/salesforce-certified-application.html',
    'Application Architect card → /p/salesforce-certified-application.html'
)
changed = changed or c2

if changed:
    print('\nPushing Page 1 post update...')
    service.posts().update(
        blogId=BLOG_ID, postId=PAGE1_POST_ID,
        body={'title': title, 'content': content}
    ).execute()
    print('  ✓ Page 1 post updated.')
else:
    print('  (No changes needed for Page 1 post)')

# ─────────────────────────────────────────────────────────────
# FIX 3 — Sales Professional page: add breadcrumb + author bio
# ─────────────────────────────────────────────────────────────
SALES_PROF_PAGE_ID = '4400028549215049303'

print('\n=== Fetching Sales Professional page ===')
sp_page = service.pages().get(blogId=BLOG_ID, pageId=SALES_PROF_PAGE_ID, fields='id,title,content').execute()
sp_content = sp_page['content']
sp_title = sp_page['title']

BREADCRUMB_HTML = '''<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="https://salesforcesamples.blogspot.com" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;">Sales Professional</span>
</nav>'''

AUTHOR_BIO_HTML = '''<div style="margin-top:36px;padding:20px 24px;background:#f0f9ff;border-radius:12px;border:1px solid #bae6fd;display:flex;gap:16px;align-items:flex-start;">
  <div style="flex-shrink:0;width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,#1e3a8a,#0891b2);display:flex;align-items:center;justify-content:center;color:#fff;font-size:1.4rem;font-weight:700;">K</div>
  <div>
    <div style="font-weight:700;color:#1e3a8a;font-size:0.95rem;">KrishnaMohan</div>
    <div style="font-size:0.8rem;color:#0891b2;margin-bottom:6px;">Salesforce Certified Professional · Since 2015</div>
    <p style="font-size:0.83rem;color:#475569;margin:0;line-height:1.55;">
      6× Salesforce certified (Administrator, App Builder, Platform Developer I, Sales Cloud, Service Cloud, AI Associate).
      Based in Hyderabad, India. Maintained this free study resource since 2015, updated every Salesforce release cycle.
    </p>
  </div>
</div>'''

sp_changed = False

# Add breadcrumb near the top if not present
if 'Breadcrumb' not in sp_content and 'breadcrumb' not in sp_content.lower():
    # Insert before the first <div or <h1 in the content
    insert_pat = re.compile(r'(<div\s)', re.I)
    m = insert_pat.search(sp_content)
    if m:
        sp_content = sp_content[:m.start()] + BREADCRUMB_HTML + '\n' + sp_content[m.start():]
        print('  ✓ Breadcrumb added to Sales Professional page')
        sp_changed = True
    else:
        sp_content = BREADCRUMB_HTML + '\n' + sp_content
        print('  ✓ Breadcrumb prepended to Sales Professional page')
        sp_changed = True
else:
    print('  (Breadcrumb already present on Sales Professional page)')

# Add author bio at the end if not present
if 'KrishnaMohan' not in sp_content or 'author' not in sp_content.lower():
    sp_content = sp_content.rstrip() + '\n' + AUTHOR_BIO_HTML
    print('  ✓ Author bio added to Sales Professional page')
    sp_changed = True
else:
    print('  (Author bio already present on Sales Professional page)')

if sp_changed:
    print('\nPushing Sales Professional page update...')
    service.pages().update(
        blogId=BLOG_ID, pageId=SALES_PROF_PAGE_ID,
        body={'title': sp_title, 'content': sp_content}
    ).execute()
    print('  ✓ Sales Professional page updated.')

# ─────────────────────────────────────────────────────────────
# FIX 4 — Update meta description 2025 → 2026 in all static pages
# ─────────────────────────────────────────────────────────────
print('\n=== Scanning static pages for meta description 2025 references ===')

all_pages = service.pages().list(
    blogId=BLOG_ID, maxResults=500, status='LIVE',
    fields='items(id,title,url)'
).execute().get('items', [])

print(f'Found {len(all_pages)} static pages')

meta_pat = re.compile(r'(content="[^"]*)(2025)([^"]*")', re.I)
updated_meta = 0

for i, pg in enumerate(all_pages):
    time.sleep(0.15)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    c = full['content']
    t = full['title']

    # Only update if 2025 appears inside a meta description tag
    if 'meta' in c.lower() and '2025' in c:
        # Replace 2025 in meta description content attributes
        new_c = meta_pat.sub(lambda m: m.group(1) + '2026' + m.group(3), c)
        if new_c != c:
            service.pages().update(
                blogId=BLOG_ID, pageId=pg['id'],
                body={'title': t, 'content': new_c}
            ).execute()
            updated_meta += 1
            print(f'  ✓ Updated meta description year: {pg["url"]}')

print(f'\nMeta description updates: {updated_meta} pages updated')

print('\n=== All fixes complete ===')
print(f'  Page 1 card links fixed: {"yes" if (c1 or c2) else "already correct"}')
print(f'  Sales Professional breadcrumb + author bio: {"yes" if sp_changed else "already present"}')
print(f'  Meta descriptions updated: {updated_meta}')
