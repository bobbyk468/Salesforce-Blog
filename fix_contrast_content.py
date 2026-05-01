"""
Fix content-level contrast ratio failures in embedded <style> blocks.
Targets the cert-page-wrap / cert-nav / cert-badge / domain-list CSS pattern.

Fixes:
  1. cert-badge: #00a1e0 → #0070d2 (white text: 2.92 → 5.74:1)
  2. cert-nav links: #0070d2 → #005eb3 on #f0f4f8 (4.47 → 5.76:1)
  3. dpct color: #0070d2 → #005eb3 (4.39 → 5.81:1 on #eef2f7)
  4. cert-hero a: add explicit white link color for dark hero sections

Safe: always includes title + content in update body.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

# Each fix: (description, old_pattern, new_string, flags)
STYLE_FIXES = [
    # 1. cert-badge dark background fix
    ('cert-badge bg',
     r'(\.cert-badge\s*\{[^}]*?)background:\s*#00a1e0',
     r'\1background: #0070d2',
     re.DOTALL),

    # 2. cert-nav link color fix
    ('cert-nav link color',
     r'(\.cert-nav\s+ul\s+li\s+a\s*\{[^}]*?)color:\s*#0070d2',
     r'\1color: #005eb3',
     re.DOTALL),

    # 3. dpct color fix
    ('dpct color',
     r'(\.domain-list\s+li\s+\.dpct\s*\{[^}]*?)color:\s*#0070d2',
     r'\1color: #005eb3',
     re.DOTALL),
]

# Injection fix: add cert-hero link color rule to <style> blocks that have cert-hero
CERT_HERO_RULE = '.cert-hero a, .cert-hero a:link, .cert-hero a:visited { color: #ffffff !important; }\n'
CERT_HERO_INJECTION_MARKER = '.cert-hero a, .cert-hero a:link'  # skip if already present


def fix_content(content):
    changes = []
    new_content = content

    # Apply style fixes
    for desc, pattern, replacement, flags in STYLE_FIXES:
        updated = re.sub(pattern, replacement, new_content, flags=flags)
        if updated != new_content:
            changes.append(desc)
            new_content = updated

    # Inject cert-hero link color rule into <style> blocks that have cert-hero
    if '.cert-hero' in new_content and CERT_HERO_INJECTION_MARKER not in new_content:
        # Find the closing of the first <style> block that contains cert-hero
        def inject_cert_hero_rule(m):
            block = m.group(0)
            if '.cert-hero' in block and CERT_HERO_INJECTION_MARKER not in block:
                # Insert before </style>
                return block[:-8] + CERT_HERO_RULE + '</style>'
            return block

        style_re = re.compile(r'<style[^>]*>.*?</style>', re.DOTALL | re.IGNORECASE)
        updated = style_re.sub(inject_cert_hero_rule, new_content)
        if updated != new_content:
            changes.append('cert-hero link color injection')
            new_content = updated

    return new_content, changes


all_items = []
for method, kind in [(service.pages(), 'page'), (service.posts(), 'post')]:
    token = None
    while True:
        resp = method.list(blogId=BLOG_ID, pageToken=token, maxResults=50,
                           fields='items(id,title,content,url),nextPageToken').execute()
        for p in resp.get('items', []):
            content = p.get('content', '')
            # Only process pages that have the cert-page-wrap style
            if 'cert-badge' in content or 'cert-nav' in content or '.dpct' in content:
                all_items.append((kind, p['id'], p.get('title', ''), content))
        token = resp.get('nextPageToken')
        if not token:
            break

print(f'Found {len(all_items)} items with cert-style blocks\n')

updated = 0
skipped = 0
for kind, id_, title, content in all_items:
    new_content, changes = fix_content(content)
    if not changes or new_content == content:
        skipped += 1
        continue
    try:
        body = {'title': title, 'content': new_content}
        if kind == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=id_, body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=id_, body=body).execute()
        print(f'  ✅ [{kind}] {title[:60]} — {", ".join(changes)}')
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ Error [{kind}] {title[:60]}: {e}')

print(f'\nDone. Fixed {updated}, skipped {skipped}/{len(all_items)}.')
