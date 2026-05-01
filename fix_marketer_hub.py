"""Rebuild Marketer hub post + page, fix back buttons on 7 marketer cert pages."""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'

HUB_POST_ID = '5176418793631865204'
HUB_PAGE_ID = '3405513068230684580'
BACK_URL    = f'{BASE}/p/salesforce-marketer-certifications.html'
ALL_CERTS   = f'{BASE}/p/salesforce-certifications-guide-all.html'

CERTS = [
    {"title": "Salesforce Certified Marketing Cloud Engagement Foundations",
     "badge": "Foundations", "badge_color": "#059669",
     "desc": "Foundational skills in email marketing, data management, and Marketing Cloud navigation for new learners.",
     "url": f"{BASE}/p/salesforce-certified-marketing-cloud_01694014658.html"},
    {"title": "Salesforce Certified Marketing Cloud Account Engagement Specialist",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design, build, and implement marketing workflows through the Account Engagement platform.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-account_22.html"},
    {"title": "Salesforce Certified Marketing Cloud Email Specialist",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Expert knowledge in email marketing best practices, message design, subscriber management, and inbox delivery.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-email.html"},
    {"title": "Salesforce Certified Marketing Cloud Engagement Administrator",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Hands-on experience configuring Marketing Cloud products using industry best practices and data management.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-engagement.html"},
    {"title": "Salesforce Certified Marketing Cloud Engagement Developer",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Develop across the full platform — create personalized messages and landing pages using Marketing Cloud scripting languages.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-engagement_97.html"},
    {"title": "Salesforce Certified Marketing Cloud Engagement Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Create solutions for multi-channel campaigns using Marketing Cloud tools with broad Salesforce knowledge.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-engagement_22.html"},
    {"title": "Salesforce Certified Marketing Cloud Account Engagement Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and implement Account Engagement solutions that meet customer business requirements.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-account.html"},
]

def cert_card(c):
    prereq = '<span style="font-size:0.72rem;background:#fef3c7;color:#92400e;padding:2px 7px;border-radius:4px;font-weight:600;">Prereq Required</span>' if c.get('prereq') else ''
    return f'''<a href="{c['url']}" style="display:block;text-decoration:none;background:#fff;border:1.5px solid #e2e8f0;border-radius:12px;padding:20px 22px;color:inherit;" onmouseover="this.style.boxShadow='0 6px 24px rgba(30,77,183,.13)';this.style.transform='translateY(-2px)'" onmouseout="this.style.boxShadow='none';this.style.transform='translateY(0)'">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
    <span style="font-size:0.73rem;background:{c['badge_color']}22;color:{c['badge_color']};padding:3px 9px;border-radius:20px;font-weight:700;">{c['badge']}</span>{prereq}
  </div>
  <div style="font-size:1rem;font-weight:700;color:#1e3a8a;margin-bottom:6px;line-height:1.35;">{c['title']}</div>
  <div style="font-size:0.84rem;color:#475569;line-height:1.5;">{c['desc']}</div>
</a>'''

cards = '\n'.join(cert_card(c) for c in CERTS)
hub = f'''<style>@media(max-width:640px){{.mkt-grid{{grid-template-columns:1fr !important;}}}}</style>
<nav style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a> <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a> <span style="margin:0 6px;">›</span>
  <span style="color:#334155;font-weight:600;">Marketer Track</span>
</nav>
<div style="background:linear-gradient(135deg,#1e3a8a 0%,#7c3aed 60%,#db2777 100%);border-radius:16px;padding:40px 36px;margin-bottom:32px;color:#fff;position:relative;overflow:hidden;">
  <div style="position:absolute;top:-30px;right:-30px;width:180px;height:180px;background:rgba(255,255,255,.05);border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:20px;font-size:0.8rem;font-weight:700;letter-spacing:.5px;margin-bottom:14px;display:inline-block;">📣 Marketer Track</span>
    <h1 style="font-size:2rem;font-weight:800;margin:0 0 10px;line-height:1.2;">Salesforce Marketer Certifications</h1>
    <p style="font-size:1rem;opacity:.88;margin:0;">7 Certifications &bull; Updated Winter &#39;26</p>
  </div>
</div>
<div style="max-width:1100px;margin:0 auto;padding:0 4px;">
  <div class="mkt-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-bottom:32px;">
{cards}
  </div>
  <div style="text-align:center;padding:12px 0 8px;">
    <a href="{ALL_CERTS}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 20px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← View All Salesforce Certifications</a>
  </div>
</div>'''

print("Updating Marketer hub POST...")
service.posts().update(blogId=BLOG_ID, postId=HUB_POST_ID, body={'title':'Salesforce Marketer Certifications 2026 | All 7 Marketing Credentials','content':hub}).execute()
print("  ✓ Post updated")
time.sleep(1)
print("Updating Marketer hub PAGE...")
service.pages().update(blogId=BLOG_ID, pageId=HUB_PAGE_ID, body={'title':'Salesforce Marketer Certifications','content':hub}).execute()
print("  ✓ Page updated")
time.sleep(1)

# Fix back buttons
NEW_BTN = (f'<a href="{BACK_URL}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 18px;border-radius:8px;'
           f'background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" '
           f'onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← Back to Marketer Certifications</a>')
PATS = [re.compile(r'<a\s[^>]*href=["\']https?://salesforcesamples\.blogspot\.com/p/[^"\']*["\'][^>]*>\s*←.*?</a>', re.DOTALL|re.I),
        re.compile(r'<a\s[^>]*>[^<]*←[^<]*Back[^<]*</a>', re.DOTALL|re.I)]
SLUGS = [c['url'].split('/p/')[-1] for c in CERTS]
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, fields='items(id,url)', status='LIVE').execute().get('items', [])
slug_to_id = {p['url'].split('/p/')[-1]: p['id'] for p in all_pages}
print("\nFixing back buttons...")
updated = skipped = 0
for slug in SLUGS:
    pid = slug_to_id.get(slug)
    if not pid: print(f"  ✗ Not found: {slug}"); continue
    pg = service.pages().get(blogId=BLOG_ID, pageId=pid, fields='id,title,content').execute()
    content, title = pg.get('content',''), pg.get('title','')
    if BACK_URL in content and '← Back to Marketer' in content: print(f"  ✓ Already correct: {slug}"); skipped+=1; continue
    new_c = content; replaced = False
    for pat in PATS:
        if pat.search(new_c): new_c = pat.sub(NEW_BTN, new_c, count=1); replaced = True; break
    if not replaced: new_c += f'\n<div style="margin-top:24px;text-align:center;">{NEW_BTN}</div>'
    service.pages().update(blogId=BLOG_ID, pageId=pid, body={'title':title,'content':new_c}).execute()
    print(f"  ✓ Fixed: {slug}"); updated+=1; time.sleep(0.5)
print(f"\nMarketer done. {updated} updated, {skipped} already correct.")
