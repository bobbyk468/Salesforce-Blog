"""Rebuild Accredited Professional hub post + page, fix back buttons on 23 AP pages."""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'

HUB_POST_ID = '1565563131655077306'
HUB_PAGE_ID = '8038398554107782256'
BACK_URL    = f'{BASE}/p/salesforce-accredited-professional.html'
ALL_CERTS   = f'{BASE}/p/salesforce-certifications-guide-all.html'

CERTS = [
    {"title": "Advanced Field Service Accredited Professional",
     "desc": "Design, configure, build, and implement Advanced Field Service solutions.",
     "url": f"{BASE}/p/advanced-field-service-accredited.html"},
    {"title": "B2B Commerce for Administrators Accredited Professional",
     "desc": "Broad knowledge of B2B Commerce and Salesforce platform capabilities to troubleshoot basic issues.",
     "url": f"{BASE}/p/b2b-commerce-for-administrators.html"},
    {"title": "B2B Commerce for Developers Accredited Professional",
     "desc": "Configure and customize B2B Commerce in the context of sample apps and real-world implementations.",
     "url": f"{BASE}/p/b2b-commerce-for-developers-accredited.html"},
    {"title": "Communications Cloud Accredited Professional",
     "desc": "Discover, design, plan, and deliver business value through Communications Cloud.",
     "url": f"{BASE}/p/salesforce-communications-cloud.html"},
    {"title": "Consumer Goods Cloud Accredited Professional",
     "desc": "Design, build, and deploy solutions for Consumer Goods outlets.",
     "url": f"{BASE}/p/salesforce-consumer-goods-cloud.html"},
    {"title": "Consumer Goods Cloud: Trade Promotion Management Accredited Professional",
     "desc": "Discover, design, plan, and deliver product value with Consumer Goods Cloud TPM.",
     "url": f"{BASE}/p/salesforce-consumer-goods-cloud-trade.html"},
    {"title": "Contact Center Accredited Professional",
     "desc": "Discover, design, plan, and deliver product value with Contact Center.",
     "url": f"{BASE}/p/salesforce-contact-center-accredited.html"},
    {"title": "CPQ and Billing Consultant Accredited Professional",
     "desc": "Scope, design, build, and deploy Salesforce CPQ and Billing solutions.",
     "url": f"{BASE}/p/cpq-and-billing-consultant-accredited.html"},
    {"title": "Energy and Utilities Cloud Accredited Professional",
     "desc": "Deliver business value through Energy and Utilities Cloud.",
     "url": f"{BASE}/p/energy-and-utilities-cloud-accredited.html"},
    {"title": "Financial Services Cloud Accredited Professional",
     "desc": "Implement the Salesforce Financial Services Cloud.",
     "url": f"{BASE}/p/financial-services-cloud-accredited.html"},
    {"title": "Health Cloud Accredited Professional",
     "desc": "Implement the Salesforce Health Cloud solution with industry-specific data models.",
     "url": f"{BASE}/p/salesforce-health-cloud-accredited.html"},
    {"title": "Heroku Developer Accredited Professional",
     "desc": "Design, configure, build, and implement on Salesforce Heroku.",
     "url": f"{BASE}/p/salesforce-heroku-developer-accredited.html"},
    {"title": "Loyalty Management Accredited Professional",
     "desc": "Design and lead implementation of Loyalty Management solutions within a customer organisation.",
     "url": f"{BASE}/p/salesforce-loyalty-management.html"},
    {"title": "Manufacturing Cloud Accredited Professional",
     "desc": "Design, build, and deploy solutions across several Manufacturing Cloud products.",
     "url": f"{BASE}/p/salesforce-manufacturing-cloud.html"},
    {"title": "Marketing Cloud Advanced Cross-Channel Accredited Professional",
     "desc": "Demonstrated knowledge, skills, and experience with key Marketing Cloud Cross-Channel topics.",
     "url": f"{BASE}/p/marketing-cloud-advanced-cross-channel.html"},
    {"title": "Marketing Cloud Intelligence Accredited Professional",
     "desc": "Technical implementation to effectively deliver Marketing Cloud Intelligence projects.",
     "url": f"{BASE}/p/marketing-cloud-intelligence-accredited.html"},
    {"title": "Marketing Cloud Personalization Accredited Professional",
     "desc": "Design, configure, build, and implement Marketing Cloud Personalization.",
     "url": f"{BASE}/p/marketing-cloud-personalization.html"},
    {"title": "Media Cloud Accredited Professional",
     "desc": "Plan, design, and implement business value through Media Cloud.",
     "url": f"{BASE}/p/media-cloud-accredited-professional.html"},
    {"title": "Net Zero Cloud Accredited Professional",
     "desc": "Manage and collect key sustainability data using Net Zero Cloud.",
     "url": f"{BASE}/p/net-zero-cloud-accredited-professional.html"},
    {"title": "Order Management Administrator Accredited Professional",
     "desc": "Implement and consult on Order Management projects in a customer-facing role.",
     "url": f"{BASE}/p/order-management-administrator.html"},
    {"title": "Order Management Developer Accredited Professional",
     "desc": "Configure and customize Salesforce Order Management.",
     "url": f"{BASE}/p/order-management-developer-accredited.html"},
    {"title": "Process Automation Accredited Professional",
     "desc": "Design, configure, build, and implement Process Automation solutions.",
     "url": f"{BASE}/p/process-automation-accredited.html"},
    {"title": "Public Sector Solutions Accredited Professional",
     "desc": "Leverage Public Sector solutions and best practices to align with business value goals.",
     "url": f"{BASE}/p/public-sector-solutions-accredited.html"},
]

def cert_card(c):
    return f'''<a href="{c['url']}" style="display:block;text-decoration:none;background:#fff;border:1.5px solid #e2e8f0;border-radius:12px;padding:20px 22px;color:inherit;" onmouseover="this.style.boxShadow='0 6px 24px rgba(30,77,183,.13)';this.style.transform='translateY(-2px)'" onmouseout="this.style.boxShadow='none';this.style.transform='translateY(0)'">
  <div style="margin-bottom:8px;"><span style="font-size:0.73rem;background:#7c3aed22;color:#7c3aed;padding:3px 9px;border-radius:20px;font-weight:700;">Accredited Professional</span></div>
  <div style="font-size:1rem;font-weight:700;color:#1e3a8a;margin-bottom:6px;line-height:1.35;">{c['title']}</div>
  <div style="font-size:0.84rem;color:#475569;line-height:1.5;">{c['desc']}</div>
</a>'''

cards = '\n'.join(cert_card(c) for c in CERTS)
hub = f'''<style>@media(max-width:640px){{.ap-grid{{grid-template-columns:1fr !important;}}}}</style>
<nav style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a> <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a> <span style="margin:0 6px;">›</span>
  <span style="color:#334155;font-weight:600;">Accredited Professional</span>
</nav>
<div style="background:linear-gradient(135deg,#4c1d95 0%,#7c3aed 60%,#6d28d9 100%);border-radius:16px;padding:40px 36px;margin-bottom:32px;color:#fff;position:relative;overflow:hidden;">
  <div style="position:absolute;top:-30px;right:-30px;width:180px;height:180px;background:rgba(255,255,255,.05);border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:20px;font-size:0.8rem;font-weight:700;letter-spacing:.5px;margin-bottom:14px;display:inline-block;">⭐ Accredited Professional</span>
    <h1 style="font-size:2rem;font-weight:800;margin:0 0 10px;line-height:1.2;">Salesforce Accredited Professional Credentials</h1>
    <p style="font-size:1rem;opacity:.88;margin:0;">23 Credentials &bull; Updated Winter &#39;26</p>
  </div>
</div>
<div style="max-width:1100px;margin:0 auto;padding:0 4px;">
  <div class="ap-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-bottom:32px;">
{cards}
  </div>
  <div style="text-align:center;padding:12px 0 8px;">
    <a href="{ALL_CERTS}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 20px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← View All Salesforce Certifications</a>
  </div>
</div>'''

print("Updating AP hub POST...")
service.posts().update(blogId=BLOG_ID, postId=HUB_POST_ID, body={'title':'Salesforce Accredited Professional Credentials 2026 | All 23 AP Credentials','content':hub}).execute()
print("  ✓ Post updated")
time.sleep(1)
print("Updating AP hub PAGE...")
service.pages().update(blogId=BLOG_ID, pageId=HUB_PAGE_ID, body={'title':'Salesforce Accredited Professional Credentials Guide | All AP Exams','content':hub}).execute()
print("  ✓ Page updated")
time.sleep(1)

NEW_BTN = (f'<a href="{BACK_URL}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 18px;border-radius:8px;'
           f'background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" '
           f'onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← Back to Accredited Professional Credentials</a>')
PATS = [re.compile(r'<a\s[^>]*href=["\']https?://salesforcesamples\.blogspot\.com/p/[^"\']*["\'][^>]*>\s*←.*?</a>', re.DOTALL|re.I),
        re.compile(r'<a\s[^>]*>[^<]*←[^<]*Back[^<]*</a>', re.DOTALL|re.I)]
SLUGS = [c['url'].split('/p/')[-1] for c in CERTS]
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, fields='items(id,url)', status='LIVE').execute().get('items', [])
slug_to_id = {p['url'].split('/p/')[-1]: p['id'] for p in all_pages}
print("\nFixing back buttons on 23 AP pages...")
updated = skipped = 0
for slug in SLUGS:
    pid = slug_to_id.get(slug)
    if not pid: print(f"  ✗ Not found: {slug}"); continue
    pg = service.pages().get(blogId=BLOG_ID, pageId=pid, fields='id,title,content').execute()
    content, title = pg.get('content',''), pg.get('title','')
    if BACK_URL in content and '← Back to Accredited' in content: print(f"  ✓ Already: {slug}"); skipped+=1; continue
    new_c = content; replaced = False
    for pat in PATS:
        if pat.search(new_c): new_c = pat.sub(NEW_BTN, new_c, count=1); replaced = True; break
    if not replaced: new_c += f'\n<div style="margin-top:24px;text-align:center;">{NEW_BTN}</div>'
    service.pages().update(blogId=BLOG_ID, pageId=pid, body={'title':title,'content':new_c}).execute()
    print(f"  ✓ Fixed: {slug}"); updated+=1; time.sleep(0.5)
print(f"\nAP done. {updated} updated, {skipped} already correct.")
