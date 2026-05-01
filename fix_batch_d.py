"""
Batch D: One-off fixes
1. salesforce-slack-administrator.html — meta description still says 2025
2. sales-professional-certifications.html — missing internal links section
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

# ── Fix 1: Slack Administrator meta 2025 → 2026 ─────────────
slug1 = 'salesforce-slack-administrator.html'
pg1 = by_slug.get(slug1)
if pg1:
    full1 = service.pages().get(blogId=BLOG_ID, pageId=pg1['id'], fields='id,title,content').execute()
    c1 = full1['content']
    t1 = full1['title']
    # Replace 2025 in meta description content only
    new_c1 = re.sub(
        r'(name=["\']description["\'][^>]*content="|content="[^"]*"[^>]*name=["\']description["\'])',
        lambda m: m.group(0),
        c1
    )
    # Simpler: replace 2025 inside any meta tag
    new_c1 = re.sub(
        r'(<meta[^>]*description[^>]*content=")([^"]*)(2025)([^"]*")',
        lambda m: m.group(1) + m.group(2) + '2026' + m.group(4),
        c1, flags=re.I
    )
    if new_c1 == c1:
        # Try other meta format
        new_c1 = re.sub(
            r'(<meta[^>]*content=")([^"]*)(2025)([^"]*"[^>]*description)',
            lambda m: m.group(1) + m.group(2) + '2026' + m.group(4),
            c1, flags=re.I
        )
    if new_c1 != c1:
        service.pages().update(blogId=BLOG_ID, pageId=pg1['id'], body={'title': t1, 'content': new_c1}).execute()
        print(f'✅ Fixed meta 2025→2026: {slug1}')
    else:
        print(f'⚠️  Could not find 2025 in meta tag for {slug1}')
        # Show all meta tags
        for m in re.finditer(r'<meta[^>]*>', c1, re.I):
            if 'description' in m.group(0).lower() or '2025' in m.group(0):
                print(f'   {m.group(0)[:200]}')
else:
    print(f'NOT FOUND: {slug1}')

time.sleep(0.3)

# ── Fix 2: Sales Professional — add internal links ───────────
slug2 = 'sales-professional-certifications.html'
pg2 = by_slug.get(slug2)
if not pg2:
    pg2 = next((p for p in all_pages if 'sales-professional' in p['url']), None)
if pg2:
    full2 = service.pages().get(blogId=BLOG_ID, pageId=pg2['id'], fields='id,title,content').execute()
    c2 = full2['content']
    t2 = full2['title']
    if 'Related Cert' not in c2 and 'related-cert' not in c2.lower() and 'Related Salesforce' not in c2:
        internal_links = f'''
<div style="margin-top:20px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;font-size:0.82rem;color:#64748b;">
  <strong style="color:#1e3a8a;">Related Salesforce Certifications:</strong>
  <a href="{BASE}/p/salesforce-administrator-certification.html" style="color:#1e4db7;margin:0 8px;">Administrator</a> ·
  <a href="{BASE}/p/salesforce-sales-cloud-consultant.html" style="color:#1e4db7;margin:0 8px;">Sales Cloud Consultant</a> ·
  <a href="{BASE}/p/salesforce-certified-account-engagement.html" style="color:#1e4db7;margin:0 8px;">Account Engagement</a> ·
  <a href="{BASE}/p/salesforce-cpq-specialist-certification.html" style="color:#1e4db7;margin:0 8px;">CPQ Specialist</a> ·
  <a href="{BASE}/p/salesforce-ai-specialist-certification.html" style="color:#1e4db7;margin:0 8px;">AI Specialist</a>
</div>'''
        c2 = c2.rstrip() + '\n' + internal_links
        service.pages().update(blogId=BLOG_ID, pageId=pg2['id'], body={'title': t2, 'content': c2}).execute()
        print(f'✅ Added internal links: {slug2}')
    else:
        print(f'— Internal links already present: {slug2}')
else:
    print(f'NOT FOUND: {slug2}')

print('\nBatch D complete.')
