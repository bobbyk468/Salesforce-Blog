"""
Batch B: 5 pages missing breadcrumb only (already have FAQ)
- salesforce-mulesoft-hyperautomation.html
- salesforce-mulesoft-developer-ii-exam.html
- salesforce-agentforce-specialist-exam.html
- salesforce-mulesoft-developer-exam.html
- salesforce-cta-certification-path-how.html (also missing author bio)
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'
ALL_CERTS = f'{BASE}/p/salesforce-certifications-guide-all.html'

SLUGS = [
    'salesforce-mulesoft-hyperautomation.html',
    'salesforce-mulesoft-developer-ii-exam.html',
    'salesforce-agentforce-specialist-exam.html',
    'salesforce-mulesoft-developer-exam.html',
    'salesforce-cta-certification-path-how.html',
]

AUTHOR_BIO = '''<div style="margin-top:36px;padding:20px 24px;background:#f0f9ff;border-radius:12px;border:1px solid #bae6fd;display:flex;gap:16px;align-items:flex-start;">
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

def make_breadcrumb(cert_label):
    return f'''<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;">{cert_label}</span>
</nav>'''

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

for slug in SLUGS:
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}')
        continue
    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']
    title   = full['title']
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()
    print(f'\n── {cert_name} ({slug}) ──')
    changed = False

    # Breadcrumb
    if 'Breadcrumb' not in content and 'breadcrumb' not in content.lower():
        bc = make_breadcrumb(cert_name)
        m = re.search(r'(<div\s)', content, re.I)
        pos = m.start() if m else 0
        content = content[:pos] + bc + '\n' + content[pos:]
        print(f'  ✓ Breadcrumb added')
        changed = True
    else:
        print(f'  — Breadcrumb already present')

    # Author bio (only CTA page is missing it)
    if 'KrishnaMohan' not in content:
        content = content.rstrip() + '\n' + AUTHOR_BIO
        print(f'  ✓ Author bio added')
        changed = True

    if changed:
        service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
        print(f'  ✓ Pushed')
    else:
        print(f'  (no changes needed)')

print('\nBatch B complete.')
