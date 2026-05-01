"""
Continuation: create remaining 2 pages, update hub, fix all back buttons.
Already created:
  salesforce-certified-application.html          → Application Architect
  salesforce-certified-mulesoft-platform.html    → MuleSoft Platform Architect I
  salesforce-certified-mulesoft-platform_01448473433.html → MuleSoft Platform Integration Architect
  salesforce-certified-system-architect.html     → System Architect
  salesforce-certified-tableau-architect.html    → Tableau Architect
Still need:
  Technical Architect Evaluation
  Technical Architect Review Board Exam
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID   = '2970751047681084253'
BASE      = 'https://salesforcesamples.blogspot.com'

HUB_POST_ID = '2078267977269186477'
HUB_PAGE_ID = '5074654948167742871'
BACK_URL    = f'{BASE}/p/salesforce-architect-certifications.html'
ALL_CERTS   = f'{BASE}/p/salesforce-certifications-guide-all.html'

def exam_page(title, intro, badge, domains, exam_code, prereq_note=''):
    prereq_html = f'<p style="background:#fef3c7;border-left:4px solid #f59e0b;padding:10px 14px;border-radius:6px;font-size:0.9rem;margin:16px 0;"><strong>Prerequisites Required:</strong> {prereq_note}</p>' if prereq_note else ''
    domain_rows = ''.join(f'<tr><td style="padding:8px 12px;border-bottom:1px solid #f1f5f9;">{d[0]}</td><td style="padding:8px 12px;border-bottom:1px solid #f1f5f9;text-align:right;font-weight:600;">{d[1]}%</td></tr>' for d in domains)
    back_btn = f'<a href="{BACK_URL}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 18px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← Back to Architect Certifications</a>'
    return f'''<div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:860px;margin:0 auto;">
<nav style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a> ›
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a> ›
  <a href="{BACK_URL}" style="color:#1e4db7;text-decoration:none;">Architect Track</a> ›
  <span style="color:#334155;">{title}</span>
</nav>
<div style="background:linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0e7490 100%);border-radius:14px;padding:34px 30px;color:#fff;margin-bottom:28px;">
  <span style="background:rgba(255,255,255,.18);padding:4px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;display:inline-block;margin-bottom:12px;">🏛️ {badge}</span>
  <h1 style="font-size:1.7rem;font-weight:800;margin:0 0 8px;">{title}</h1>
  <p style="opacity:.88;margin:0;font-size:0.95rem;">Exam Code: {exam_code} &bull; Updated Winter &#39;26</p>
</div>
{prereq_html}
<h2 style="font-size:1.15rem;font-weight:700;color:#1e3a8a;margin:24px 0 10px;">About This Certification</h2>
<p style="color:#334155;line-height:1.7;">{intro}</p>
<h2 style="font-size:1.15rem;font-weight:700;color:#1e3a8a;margin:24px 0 10px;">Exam Domains</h2>
<table style="width:100%;border-collapse:collapse;background:#fff;border:1.5px solid #e2e8f0;border-radius:10px;overflow:hidden;font-size:0.9rem;">
  <thead><tr style="background:#1e3a8a;color:#fff;"><th style="padding:10px 12px;text-align:left;">Domain</th><th style="padding:10px 12px;text-align:right;width:80px;">Weight</th></tr></thead>
  <tbody>{domain_rows}</tbody>
</table>
<div style="margin-top:32px;text-align:center;">{back_btn}</div>
</div>'''

# ── Create remaining 2 pages ───────────────────────────────────────────────────
print("=== Creating remaining pages ===")

cta_eval_content = exam_page(
    title="Salesforce Certified Technical Architect – Architect Evaluation",
    intro="During this evaluation, you'll work 1:1 with a Certified Technical Architect (CTA) to assess your architectural knowledge. This is a fundamental step to identify potential areas of improvement and to validate your exam preparedness before attempting the CTA Review Board Exam.",
    badge="Architect Track",
    exam_code="CTA-EVAL",
    prereq_note="Multiple Salesforce certifications required including Application Architect and System Architect.",
    domains=[
        ("Solution Architecture", 30),
        ("Integration Architecture", 25),
        ("Identity and Access Management", 20),
        ("Data Architecture", 15),
        ("Deployment Architecture", 10),
    ],
)

resp1 = service.pages().insert(blogId=BLOG_ID, body={
    'title': 'Salesforce Certified Technical Architect – Architect Evaluation',
    'content': cta_eval_content,
}).execute()
cta_eval_slug = resp1['url'].split('/p/')[-1]
cta_eval_url  = resp1['url']
cta_eval_id   = resp1['id']
print(f"  ✓ CTA Evaluation: {cta_eval_slug}  (id={cta_eval_id})")

time.sleep(2)

cta_board_content = exam_page(
    title="Salesforce Certified Technical Architect – Review Board Exam",
    intro="Salesforce Certified Technical Architects have experience in designing and implementing secure, high-performance, integrated technical solutions using the Lightning platform within the context of a client's architectural landscape. The Review Board is a scenario-based exam conducted live before a panel of CTAs.",
    badge="Architect Track",
    exam_code="CTA-BOARD",
    prereq_note="Architect Evaluation must be completed. Application Architect and System Architect credentials required.",
    domains=[
        ("Scenario Presentation and Defense", 40),
        ("Solution Architecture Justification", 30),
        ("Technical Deep Dive Q&A", 30),
    ],
)

resp2 = service.pages().insert(blogId=BLOG_ID, body={
    'title': 'Salesforce Certified Technical Architect – Review Board Exam',
    'content': cta_board_content,
}).execute()
cta_board_slug = resp2['url'].split('/p/')[-1]
cta_board_url  = resp2['url']
cta_board_id   = resp2['id']
print(f"  ✓ CTA Review Board: {cta_board_slug}  (id={cta_board_id})")

time.sleep(2)

# ── Known URLs for all 16 certs ────────────────────────────────────────────────
CERTS = [
    {"title": "Salesforce Certified Application Architect",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and build applications applying data modelling, sharing, visibility, and programmatic development on the Salesforce platform.",
     "url": f"{BASE}/p/salesforce-certified-application.html"},
    {"title": "Salesforce Certified B2B Solution Architect",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and build multi-cloud B2B solutions that deliver business value across Salesforce products.",
     "url": f"{BASE}/p/salesforce-b2b-solution-architect-exam.html"},
    {"title": "Salesforce Certified B2C Commerce Architect",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design global sites supporting multiple brands and channels using standard B2C Commerce design patterns.",
     "url": f"{BASE}/p/salesforce-b2c-commerce-architect-exam.html"},
    {"title": "Salesforce Certified B2C Solution Architect",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Architect and drive multi-cloud B2C solutions that deliver business value for customers.",
     "url": f"{BASE}/p/salesforce-b2c-solution-architect-exam.html"},
    {"title": "Salesforce Certified Heroku Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Architect scalable solutions, deploy and manage apps, and manage teams on Heroku.",
     "url": f"{BASE}/p/salesforce-heroku-architect-exam-guide.html"},
    {"title": "Salesforce Certified MuleSoft Platform Architect I",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Define and be responsible for an organisation's Anypoint Platform strategy.",
     "url": f"{BASE}/p/salesforce-certified-mulesoft-platform.html"},
    {"title": "Salesforce Certified MuleSoft Platform Integration Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Translate functional and non-functional requirements into integration interfaces and implementations.",
     "url": f"{BASE}/p/salesforce-certified-mulesoft-platform_01448473433.html"},
    {"title": "Salesforce Certified Platform Data Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design scalable, high-performing solutions for enterprise data management on the Salesforce Platform.",
     "url": f"{BASE}/p/salesforce-certified-platform-data.html"},
    {"title": "Salesforce Certified Platform Development Lifecycle and Deployment Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Implement management solutions across the Salesforce Platform development lifecycle and deployment.",
     "url": f"{BASE}/p/salesforce-development-lifecycle.html"},
    {"title": "Salesforce Certified Platform Identity and Access Management Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design sound, high-performing SSO and identity solutions on the Salesforce Platform.",
     "url": f"{BASE}/p/salesforce-identity-access-management.html"},
    {"title": "Salesforce Certified Platform Integration Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design scalable technical solutions that meet end-to-end integration requirements on Salesforce.",
     "url": f"{BASE}/p/salesforce-integration-architect-exam.html"},
    {"title": "Salesforce Certified Platform Sharing and Visibility Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design scalable, high-performing solutions meeting sharing and visibility security requirements.",
     "url": f"{BASE}/p/salesforce-sharing-visibility-architect.html"},
    {"title": "Salesforce Certified System Architect",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Focus on off-platform systems, integration, securing access, governance, and deployment management.",
     "url": f"{BASE}/p/salesforce-certified-system-architect.html"},
    {"title": "Salesforce Certified Tableau Architect",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design, deploy, monitor, and maintain a scalable Tableau platform following best practices.",
     "url": f"{BASE}/p/salesforce-certified-tableau-architect.html"},
    {"title": "Salesforce Certified Technical Architect – Architect Evaluation",
     "badge": "Certified", "badge_color": "#1e3a8a", "prereq": True,
     "desc": "1:1 assessment with a CTA to identify improvement areas and validate exam preparedness.",
     "url": cta_eval_url},
    {"title": "Salesforce Certified Technical Architect – Review Board Exam",
     "badge": "Certified", "badge_color": "#1e3a8a", "prereq": True,
     "desc": "Design and implement secure, high-performance integrated solutions – assessed live before a CTA panel.",
     "url": cta_board_url},
]

def cert_card(c):
    prereq_html = '<span style="font-size:0.72rem;background:#fef3c7;color:#92400e;padding:2px 7px;border-radius:4px;font-weight:600;">Prereq Required</span>' if c.get('prereq') else ''
    return f'''<a href="{c['url']}" style="display:block;text-decoration:none;background:#ffffff;border:1.5px solid #e2e8f0;border-radius:12px;padding:20px 22px;transition:box-shadow .18s,transform .18s;color:inherit;" onmouseover="this.style.boxShadow='0 6px 24px rgba(30,77,183,.13)';this.style.transform='translateY(-2px)'" onmouseout="this.style.boxShadow='none';this.style.transform='translateY(0)'">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
    <span style="font-size:0.73rem;background:{c['badge_color']}22;color:{c['badge_color']};padding:3px 9px;border-radius:20px;font-weight:700;">{c['badge']}</span>
    {prereq_html}
  </div>
  <div style="font-size:1rem;font-weight:700;color:#1e3a8a;margin-bottom:6px;line-height:1.35;">{c['title']}</div>
  <div style="font-size:0.84rem;color:#475569;line-height:1.5;">{c['desc']}</div>
</a>'''

cards_html = '\n'.join(cert_card(c) for c in CERTS)

hub_content = f'''<style>
@media(max-width:640px){{.arch-grid{{grid-template-columns:1fr !important;}}}}
</style>
<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;font-weight:600;">Architect Track</span>
</nav>

<div style="background:linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0e7490 100%);border-radius:16px;padding:40px 36px;margin-bottom:32px;color:#fff;position:relative;overflow:hidden;">
  <div style="position:absolute;top:-30px;right:-30px;width:180px;height:180px;background:rgba(255,255,255,.05);border-radius:50%;"></div>
  <div style="position:absolute;bottom:-50px;left:60px;width:240px;height:240px;background:rgba(255,255,255,.04);border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:20px;font-size:0.8rem;font-weight:700;letter-spacing:.5px;margin-bottom:14px;display:inline-block;">🏛️ Architect Track</span>
    <h1 style="font-size:2rem;font-weight:800;margin:0 0 10px;line-height:1.2;">Salesforce Architect Certifications</h1>
    <p style="font-size:1rem;opacity:.88;margin:0;">16 Certifications &bull; Updated Winter &#39;26</p>
  </div>
</div>

<div style="max-width:1100px;margin:0 auto;padding:0 4px;">
  <div class="arch-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-bottom:32px;">
{cards_html}
  </div>
  <div style="text-align:center;padding:12px 0 8px;">
    <a href="{ALL_CERTS}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 20px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← View All Salesforce Certifications</a>
  </div>
</div>'''

# ── Update hub POST ────────────────────────────────────────────────────────────
print("\n=== Updating hub post ===")
service.posts().update(blogId=BLOG_ID, postId=HUB_POST_ID, body={
    'title': 'Salesforce Architect Certifications 2026 | All 16 Architect Credentials',
    'content': hub_content,
}).execute()
print("  ✓ Hub post updated")

time.sleep(1)

# ── Update hub static PAGE ─────────────────────────────────────────────────────
print("=== Updating hub static page ===")
service.pages().update(blogId=BLOG_ID, pageId=HUB_PAGE_ID, body={
    'title': 'Salesforce Architect Certifications',
    'content': hub_content,
}).execute()
print("  ✓ Hub static page updated")

time.sleep(1)

# ── Fix back buttons on all 16 pages ──────────────────────────────────────────
print("\n=== Fixing back buttons ===")

ALL_SLUGS = [
    'salesforce-certified-application.html',
    'salesforce-b2b-solution-architect-exam.html',
    'salesforce-b2c-commerce-architect-exam.html',
    'salesforce-b2c-solution-architect-exam.html',
    'salesforce-heroku-architect-exam-guide.html',
    'salesforce-certified-mulesoft-platform.html',
    'salesforce-certified-mulesoft-platform_01448473433.html',
    'salesforce-certified-platform-data.html',
    'salesforce-development-lifecycle.html',
    'salesforce-identity-access-management.html',
    'salesforce-integration-architect-exam.html',
    'salesforce-sharing-visibility-architect.html',
    'salesforce-certified-system-architect.html',
    'salesforce-certified-tableau-architect.html',
    cta_eval_slug,
    cta_board_slug,
]

NEW_BACK_BTN = (
    f'<a href="{BACK_URL}" style="display:inline-flex;align-items:center;gap:6px;'
    f'padding:9px 18px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;'
    f'color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" '
    f'onmouseover="this.style.background=\'#dbeafe\'" '
    f'onmouseout="this.style.background=\'#f1f5f9\'">← Back to Architect Certifications</a>'
)

BACK_PATTERNS = [
    re.compile(r'<a\s[^>]*href=["\']https?://salesforcesamples\.blogspot\.com/p/[^"\']*["\'][^>]*>\s*←.*?</a>', re.DOTALL | re.IGNORECASE),
    re.compile(r'<a\s[^>]*>[^<]*←[^<]*Back[^<]*</a>', re.DOTALL | re.IGNORECASE),
]

all_pages_list = service.pages().list(blogId=BLOG_ID, maxResults=500, fields='items(id,url)', status='LIVE').execute().get('items', [])
slug_to_id = {p['url'].split('/p/')[-1]: p['id'] for p in all_pages_list}

updated = skipped = errors = 0
for slug in ALL_SLUGS:
    page_id = slug_to_id.get(slug)
    if not page_id:
        print(f"  ✗ Not found: {slug}")
        errors += 1
        continue

    page = service.pages().get(blogId=BLOG_ID, pageId=page_id, fields='id,title,content').execute()
    content = page.get('content', '')
    title   = page.get('title', '')

    if BACK_URL in content and '← Back to Architect Certifications' in content:
        print(f"  ✓ Already correct: {slug}")
        skipped += 1
        continue

    new_content = content
    replaced = False
    for pat in BACK_PATTERNS:
        if pat.search(new_content):
            new_content = pat.sub(NEW_BACK_BTN, new_content, count=1)
            replaced = True
            break

    if not replaced:
        new_content += f'\n<div style="margin-top:24px;text-align:center;">{NEW_BACK_BTN}</div>'

    service.pages().update(blogId=BLOG_ID, pageId=page_id, body={'title': title, 'content': new_content}).execute()
    print(f"  ✓ Back button fixed: {slug}")
    updated += 1
    time.sleep(0.5)

print(f"\nDone!")
print(f"  Created: 7 new pages")
print(f"  Back buttons: {updated} updated, {skipped} already correct, {errors} errors")
print(f"\nNew page URLs:")
print(f"  Application Architect:              {BASE}/p/salesforce-certified-application.html")
print(f"  MuleSoft Platform Architect I:      {BASE}/p/salesforce-certified-mulesoft-platform.html")
print(f"  MuleSoft Platform Integration Arch: {BASE}/p/salesforce-certified-mulesoft-platform_01448473433.html")
print(f"  System Architect:                   {BASE}/p/salesforce-certified-system-architect.html")
print(f"  Tableau Architect:                  {BASE}/p/salesforce-certified-tableau-architect.html")
print(f"  CTA Evaluation:                     {cta_eval_url}")
print(f"  CTA Review Board:                   {cta_board_url}")
