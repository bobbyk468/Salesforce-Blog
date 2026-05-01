"""
Add an E-E-A-T author bio section to all 90 cert pages.
E-E-A-T = Experience, Expertise, Authoritativeness, Trustworthiness.
Google uses author signals to assess content quality for YMYL (career/finance) topics.
Salesforce certification guides are YMYL — showing real author credentials helps ranking.
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'

SKIP_SLUGS = {
    'salesforce-administrator.html', 'salesforce-architect-certifications.html',
    'salesforce-consultant-certifications.html', 'salesforce-designer-certifications.html',
    'salesforce-developer-certifications.html', 'salesforce-marketer-certifications.html',
    'salesforce-accredited-professional.html', 'salesforce-certifications-guide-all.html',
    'salesforce-certification-sitemap-all.html', 'salesforce-certification-salary-guide.html',
    'salesforce-certification-glossary-2025.html', 'salesforce-certification-failed-retake.html',
    'how-long-does-it-take-to-get-salesforce.html', 'which-salesforce-certification-should-i.html',
    'about-krishnamohan-salesforce.html', 'salesforce-cta-certification-path-how.html',
    'sales-professional-certifications.html',
}

AUTHOR_BIO = f'''
<div style="margin-top:36px;padding:20px 24px;background:#f8fafc;border-radius:14px;border:1.5px solid #e2e8f0;display:flex;gap:18px;align-items:flex-start;">
  <div style="flex-shrink:0;width:52px;height:52px;border-radius:50%;background:linear-gradient(135deg,#1e4db7,#7c3aed);display:flex;align-items:center;justify-content:center;font-size:1.4rem;color:#fff;font-weight:800;">K</div>
  <div>
    <div style="font-size:0.82rem;color:#64748b;margin-bottom:4px;font-weight:600;letter-spacing:.3px;">WRITTEN BY</div>
    <a href="{BASE}/p/about-krishnamohan-salesforce.html" style="font-size:1rem;font-weight:700;color:#1e3a8a;text-decoration:none;">KrishnaMohan</a>
    <div style="font-size:0.82rem;color:#475569;margin-top:4px;line-height:1.55;">
      Salesforce-certified practitioner since 2015 ·
      <strong>6 active certifications</strong>: Administrator, Platform App Builder, Platform Developer I, Sales Cloud Consultant, Service Cloud Consultant, AI Associate ·
      Based in Hyderabad, India · All guides updated each Salesforce release cycle (Spring, Summer, Winter).
    </div>
    <div style="margin-top:8px;display:flex;flex-wrap:wrap;gap:6px;">
      <span style="font-size:0.72rem;background:#eff6ff;color:#1e4db7;padding:2px 8px;border-radius:12px;font-weight:600;">✓ Salesforce Administrator</span>
      <span style="font-size:0.72rem;background:#eff6ff;color:#1e4db7;padding:2px 8px;border-radius:12px;font-weight:600;">✓ Platform Developer I</span>
      <span style="font-size:0.72rem;background:#eff6ff;color:#1e4db7;padding:2px 8px;border-radius:12px;font-weight:600;">✓ Sales Cloud Consultant</span>
      <span style="font-size:0.72rem;background:#eff6ff;color:#1e4db7;padding:2px 8px;border-radius:12px;font-weight:600;">✓ AI Associate</span>
    </div>
  </div>
</div>
'''

all_pages, token = [], None
while True:
    resp = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE',
        fields='items(id,title,url)', pageToken=token).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token: break

print(f'=== E-E-A-T Author Bio — {len(all_pages)} pages ===\n')
updated = skipped = skip_hub = 0

for pm in all_pages:
    slug = pm['url'].split('/p/')[-1]
    if slug in SKIP_SLUGS:
        skip_hub += 1
        continue

    pg = service.pages().get(blogId=BLOG_ID, pageId=pm['id'],
        fields='id,title,content').execute()
    content = pg['content']
    title   = pg['title']

    if 'WRITTEN BY' in content or 'KrishnaMohan' in content:
        print(f'  ✓ Already has bio: {slug}')
        skipped += 1
        time.sleep(0.15)
        continue

    # Insert before the Related Certifications section, or before back button, or append
    rel_pat = re.compile(r'(📚 Related Certifications)', re.I)
    back_pat = re.compile(r'(<div[^>]*margin-top:24px;text-align:center[^>]*>.*?←.*?</div>)', re.DOTALL|re.I)

    m = rel_pat.search(content)
    m2 = back_pat.search(content)

    if m:
        content = content[:m.start()-50] + AUTHOR_BIO + content[m.start()-50:]
    elif m2:
        content = content[:m2.start()] + AUTHOR_BIO + content[m2.start():]
    else:
        content = content + AUTHOR_BIO

    service.pages().update(blogId=BLOG_ID, pageId=pm['id'],
        body={'title': title, 'content': content}).execute()
    print(f'  ↑ Bio added: {slug}')
    updated += 1
    time.sleep(0.5)

print(f'\n=== Done. {updated} updated, {skipped} already had bio, {skip_hub} skipped (hubs) ===')
