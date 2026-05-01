"""
Fix developer certifications hub and back buttons.
- Rebuilds /2026/03/salesforce-developer-certifications.html with clean layout (15 certs)
- Rebuilds /p/salesforce-developer-certifications.html (same content)
- Fixes back buttons on all 15 developer cert pages → /p/salesforce-developer-certifications.html
"""
import re
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

HUB_POST_ID  = '1031008190782592350'   # /2026/03/salesforce-developer-certifications.html
HUB_PAGE_ID  = '5876743255321493096'   # /p/salesforce-developer-certifications.html
BACK_URL     = f'{BASE}/p/salesforce-developer-certifications.html'
ALL_CERTS_URL = f'{BASE}/p/salesforce-certifications-guide-all.html'

# ── 15 Developer certifications ────────────────────────────────────────────────
CERTS = [
    {
        "title": "B2B Commerce for Developers Accredited Professional",
        "badge": "Accredited Professional",
        "badge_color": "#7c3aed",
        "desc": "Configure and customize B2B Commerce in the context of sample apps and real-world implementations.",
        "url": f"{BASE}/p/b2b-commerce-for-developers-accredited.html",
    },
    {
        "title": "Heroku Developer Accredited Professional",
        "badge": "Accredited Professional",
        "badge_color": "#7c3aed",
        "desc": "Design, configure, build, and implement on Salesforce Heroku.",
        "url": f"{BASE}/p/salesforce-heroku-developer-accredited.html",
    },
    {
        "title": "Marketing Cloud Intelligence Accredited Professional",
        "badge": "Accredited Professional",
        "badge_color": "#7c3aed",
        "desc": "Technical implementation to effectively deliver Marketing Cloud Intelligence projects.",
        "url": f"{BASE}/p/marketing-cloud-intelligence-accredited.html",
    },
    {
        "title": "Order Management Developer Accredited Professional",
        "badge": "Accredited Professional",
        "badge_color": "#7c3aed",
        "desc": "Configure and customize Salesforce Order Management.",
        "url": f"{BASE}/p/order-management-developer-accredited.html",
    },
    {
        "title": "Salesforce Certified B2C Commerce Cloud Developer",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Full-stack developer experience for Salesforce B2C Commerce Digital.",
        "url": f"{BASE}/p/salesforce-b2c-commerce-cloud-developer.html",
    },
    {
        "title": "Salesforce Certified Industries CPQ Developer",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Develop Industries CPQ applications for Communications, Media, and Energy & Utilities Clouds.",
        "url": f"{BASE}/p/salesforce-certified-industries-cpq.html",
    },
    {
        "title": "Salesforce Certified JavaScript Developer I",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Develop front-end and/or back-end JavaScript applications for the web stack, including Lightning Web Components.",
        "url": f"{BASE}/p/salesforce-javascript-developer-i-exam.html",
    },
    {
        "title": "Salesforce Certified Marketing Cloud Engagement Developer",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Develop across the full platform — create personalized messages and landing pages using Marketing Cloud scripting languages.",
        "url": f"{BASE}/p/salesforce-marketing-cloud-engagement_97.html",
    },
    {
        "title": "Salesforce Certified MuleSoft Developer I",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Design, build, test, debug, deploy, and manage basic APIs and integrations.",
        "url": f"{BASE}/p/salesforce-mulesoft-developer-exam.html",
    },
    {
        "title": "Salesforce Certified MuleSoft Developer II",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Seasoned developers who work independently on production-ready Mule applications in a DevOps environment.",
        "url": f"{BASE}/p/salesforce-mulesoft-developer-ii-exam.html",
        "prereq": True,
    },
    {
        "title": "Salesforce Certified MuleSoft Hyperautomation Developer",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Develop hyperautomation solutions across Salesforce and MuleSoft products.",
        "url": f"{BASE}/p/salesforce-mulesoft-hyperautomation.html",
    },
    {
        "title": "Salesforce Certified OmniStudio Developer",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Design and configure cloud applications using OmniStudio declarative development tools.",
        "url": f"{BASE}/p/salesforce-omnistudio-developer-exam.html",
    },
    {
        "title": "Salesforce Certified Platform Developer I",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Develop and deploy custom business logic and interfaces using Apex and Visualforce on the Lightning Platform.",
        "url": f"{BASE}/p/salesforce-platform-developer-exam.html",
    },
    {
        "title": "Salesforce Certified Platform Developer II",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Expert-level advanced programmatic capabilities, complex data modeling, business logic and interfaces.",
        "url": f"{BASE}/p/salesforce-platform-developer-ii-pdii.html",
        "prereq": True,
    },
    {
        "title": "Salesforce Certified Slack Developer",
        "badge": "Certified",
        "badge_color": "#0891b2",
        "desc": "Deep knowledge of the Slack platform and APIs to design and build custom applications.",
        "url": f"{BASE}/p/salesforce-certified-slack-developer.html",
    },
]

def cert_card(c):
    prereq_html = ''
    if c.get('prereq'):
        prereq_html = '<span style="font-size:0.72rem;background:#fef3c7;color:#92400e;padding:2px 7px;border-radius:4px;font-weight:600;">Prereq Required</span>'
    return f'''<a href="{c['url']}" style="display:block;text-decoration:none;background:#ffffff;border:1.5px solid #e2e8f0;border-radius:12px;padding:20px 22px;transition:box-shadow .18s,transform .18s;color:inherit;" onmouseover="this.style.boxShadow='0 6px 24px rgba(30,77,183,.13)';this.style.transform='translateY(-2px)'" onmouseout="this.style.boxShadow='none';this.style.transform='translateY(0)'">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
    <span style="font-size:0.73rem;background:{c['badge_color']}22;color:{c['badge_color']};padding:3px 9px;border-radius:20px;font-weight:700;letter-spacing:.3px;">{c['badge']}</span>
    {prereq_html}
  </div>
  <div style="font-size:1rem;font-weight:700;color:#1e3a8a;margin-bottom:6px;line-height:1.35;">{c['title']}</div>
  <div style="font-size:0.84rem;color:#475569;line-height:1.5;">{c['desc']}</div>
</a>'''

def build_hub():
    cards_html = '\n'.join(cert_card(c) for c in CERTS)
    return f'''<style>
@media(max-width:640px){{.dev-grid{{grid-template-columns:1fr !important;}}}}
</style>
<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS_URL}" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;font-weight:600;">Developer Track</span>
</nav>

<div style="background:linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0e7490 100%);border-radius:16px;padding:40px 36px;margin-bottom:32px;color:#fff;position:relative;overflow:hidden;">
  <div style="position:absolute;top:-30px;right:-30px;width:180px;height:180px;background:rgba(255,255,255,.05);border-radius:50%;"></div>
  <div style="position:absolute;bottom:-50px;left:60px;width:240px;height:240px;background:rgba(255,255,255,.04);border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:20px;font-size:0.8rem;font-weight:700;letter-spacing:.5px;margin-bottom:14px;display:inline-block;">💻 Developer Track</span>
    <h1 style="font-size:2rem;font-weight:800;margin:0 0 10px;line-height:1.2;">Salesforce Developer Certifications</h1>
    <p style="font-size:1rem;opacity:.88;margin:0;">15 Certifications &bull; Updated Winter &#39;26</p>
  </div>
</div>

<div style="max-width:1100px;margin:0 auto;padding:0 4px;">
  <div class="dev-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-bottom:32px;">
{cards_html}
  </div>
  <div style="text-align:center;padding:12px 0 8px;">
    <a href="{ALL_CERTS_URL}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 20px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← View All Salesforce Certifications</a>
  </div>
</div>'''

hub_content = build_hub()

# ── 1. Update hub POST ─────────────────────────────────────────────────────────
print("Updating hub POST...")
post_body = {
    'title': 'Salesforce Developer Certifications 2026 | All 15 Developer Credentials',
    'content': hub_content,
}
service.posts().update(blogId=BLOG_ID, postId=HUB_POST_ID, body=post_body).execute()
print("  ✓ Hub post updated")

# ── 2. Update hub static PAGE ──────────────────────────────────────────────────
print("Updating hub static PAGE...")
page_body = {
    'title': 'Salesforce Developer Certifications',
    'content': hub_content,
}
service.pages().update(blogId=BLOG_ID, pageId=HUB_PAGE_ID, body=page_body).execute()
print("  ✓ Hub page updated")

# ── 3. Fix back buttons on all 15 developer cert pages ────────────────────────
DEV_PAGE_SLUGS = [
    'b2b-commerce-for-developers-accredited.html',
    'salesforce-heroku-developer-accredited.html',
    'marketing-cloud-intelligence-accredited.html',
    'order-management-developer-accredited.html',
    'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-certified-industries-cpq.html',
    'salesforce-javascript-developer-i-exam.html',
    'salesforce-marketing-cloud-engagement_97.html',
    'salesforce-mulesoft-developer-exam.html',
    'salesforce-mulesoft-developer-ii-exam.html',
    'salesforce-mulesoft-hyperautomation.html',
    'salesforce-omnistudio-developer-exam.html',
    'salesforce-platform-developer-exam.html',
    'salesforce-platform-developer-ii-pdii.html',
    'salesforce-certified-slack-developer.html',
]

NEW_BACK_BTN = (
    f'<a href="{BACK_URL}" style="display:inline-flex;align-items:center;gap:6px;'
    f'padding:9px 18px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;'
    f'color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" '
    f'onmouseover="this.style.background=\'#dbeafe\'" '
    f'onmouseout="this.style.background=\'#f1f5f9\'">← Back to Developer Certifications</a>'
)

# Patterns to match any existing back button
BACK_PATTERNS = [
    re.compile(r'<a\s[^>]*href=["\']https?://salesforcesamples\.blogspot\.com/p/[^"\']*["\'][^>]*>.*?←.*?</a>', re.DOTALL | re.IGNORECASE),
    re.compile(r'<a\s[^>]*href=["\'][^"\']*salesforce-developer[^"\']*["\'][^>]*>.*?←.*?Back.*?</a>', re.DOTALL | re.IGNORECASE),
]

# Fetch all pages to get IDs for the slugs
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, fields='items(id,url)', status='LIVE').execute().get('items', [])
slug_to_id = {p['url'].split('/p/')[-1]: p['id'] for p in all_pages}

updated = 0
skipped = 0

for slug in DEV_PAGE_SLUGS:
    page_id = slug_to_id.get(slug)
    if not page_id:
        print(f"  ✗ Page not found: {slug}")
        continue

    page = service.pages().get(blogId=BLOG_ID, pageId=page_id, fields='id,title,content').execute()
    content = page.get('content', '')
    title   = page.get('title', '')

    # Check if correct back button already there
    if BACK_URL in content and '← Back to Developer Certifications' in content:
        print(f"  ✓ Already correct: {slug}")
        skipped += 1
        continue

    new_content = content

    # Try replacing existing back button patterns
    replaced = False
    for pat in BACK_PATTERNS:
        if pat.search(new_content):
            new_content = pat.sub(NEW_BACK_BTN, new_content, count=1)
            replaced = True
            break

    # If no pattern found, append before </div> at end or just append
    if not replaced:
        # Try to find any ← link
        simple = re.compile(r'<a[^>]*>[^<]*←[^<]*</a>', re.IGNORECASE)
        if simple.search(new_content):
            new_content = simple.sub(NEW_BACK_BTN, new_content, count=1)
            replaced = True

    if not replaced:
        # Append to end
        new_content += f'\n<div style="margin-top:24px;text-align:center;">{NEW_BACK_BTN}</div>'

    service.pages().update(blogId=BLOG_ID, pageId=page_id, body={'title': title, 'content': new_content}).execute()
    print(f"  ✓ Back button fixed: {slug}")
    updated += 1

print(f"\nDone. Back buttons: {updated} updated, {skipped} already correct.")
