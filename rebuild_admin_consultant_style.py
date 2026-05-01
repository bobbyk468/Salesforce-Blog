"""
Rebuild Admin and Consultant hub posts + static pages with the consistent
new card-style hero (border-radius:16px) matching Developer/Architect/Marketer/Designer/AP hubs.
Also fixes broken link: salesforce-platform-app-builder.html → salesforce-platform-app-builder-exam.html
"""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'
ALL_CERTS = f'{BASE}/p/salesforce-certifications-guide-all.html'

# ── IDs ────────────────────────────────────────────────────────────────────────
ADMIN_POST_ID = '2524027714493229216'
ADMIN_PAGE_ID = None  # will fetch below
CONS_POST_ID  = '3547217661636263393'
CONS_PAGE_ID  = None

pages = service.pages().list(blogId=BLOG_ID, maxResults=500, fields='items(id,url)', status='LIVE').execute().get('items', [])
for p in pages:
    if p['url'].endswith('/p/salesforce-administrator.html'):
        ADMIN_PAGE_ID = p['id']
    if p['url'].endswith('/p/salesforce-consultant-certifications.html'):
        CONS_PAGE_ID = p['id']
print(f"Admin page id: {ADMIN_PAGE_ID}")
print(f"Consultant page id: {CONS_PAGE_ID}")

# ── Shared card builder ────────────────────────────────────────────────────────
def cert_card(c):
    prereq = '<span style="font-size:0.72rem;background:#fef3c7;color:#92400e;padding:2px 7px;border-radius:4px;font-weight:600;">Prereq Required</span>' if c.get('prereq') else ''
    return (f'<a href="{c["url"]}" style="display:block;text-decoration:none;background:#fff;border:1.5px solid #e2e8f0;'
            f'border-radius:12px;padding:20px 22px;color:inherit;transition:box-shadow .18s,transform .18s;" '
            f'onmouseover="this.style.boxShadow=\'0 6px 24px rgba(30,77,183,.13)\';this.style.transform=\'translateY(-2px)\'" '
            f'onmouseout="this.style.boxShadow=\'none\';this.style.transform=\'translateY(0)\'">'
            f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">'
            f'<span style="font-size:0.73rem;background:{c["badge_color"]}22;color:{c["badge_color"]};padding:3px 9px;border-radius:20px;font-weight:700;">{c["badge"]}</span>{prereq}</div>'
            f'<div style="font-size:1rem;font-weight:700;color:#1e3a8a;margin-bottom:6px;line-height:1.35;">{c["title"]}</div>'
            f'<div style="font-size:0.84rem;color:#475569;line-height:1.5;">{c["desc"]}</div></a>')

def build_hub(css_class, emoji, track_label, title, count, cards_html, back_url, gradient):
    return f'''<style>@media(max-width:640px){{.{css_class}{{grid-template-columns:1fr !important;}}}}</style>
<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;font-weight:600;">{track_label}</span>
</nav>
<div style="background:{gradient};border-radius:16px;padding:40px 36px;margin-bottom:32px;color:#fff;position:relative;overflow:hidden;">
  <div style="position:absolute;top:-30px;right:-30px;width:180px;height:180px;background:rgba(255,255,255,.05);border-radius:50%;"></div>
  <div style="position:absolute;bottom:-50px;left:60px;width:240px;height:240px;background:rgba(255,255,255,.04);border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:20px;font-size:0.8rem;font-weight:700;letter-spacing:.5px;margin-bottom:14px;display:inline-block;">{emoji} {track_label}</span>
    <h1 style="font-size:2rem;font-weight:800;margin:0 0 10px;line-height:1.2;">{title}</h1>
    <p style="font-size:1rem;opacity:.88;margin:0;">{count} Certifications &bull; Updated Winter &#39;26</p>
  </div>
</div>
<div style="max-width:1100px;margin:0 auto;padding:0 4px;">
  <div class="{css_class}" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-bottom:32px;">
{cards_html}
  </div>
  <div style="text-align:center;padding:12px 0 8px;">
    <a href="{ALL_CERTS}" style="display:inline-flex;align-items:center;gap:6px;padding:9px 20px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" onmouseover="this.style.background=\'#dbeafe\'" onmouseout="this.style.background=\'#f1f5f9\'">← View All Salesforce Certifications</a>
  </div>
</div>'''

# ══════════════════════════════════════════════════════════════════════════════
# ADMIN HUB  (11 certs — fix broken platform-app-builder link)
# ══════════════════════════════════════════════════════════════════════════════
ADMIN_CERTS = [
    {"title": "Salesforce Certified Platform Administrator",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Build and manage trusted solutions on the Salesforce Platform — users, data, apps, and agents.",
     "url": f"{BASE}/p/salesforce-administrator-certification.html"},
    {"title": "Salesforce Certified Platform Administrator II",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Seasoned admins who harness advanced features and functionality to solve complex business problems.",
     "url": f"{BASE}/p/salesforce-advanced-administrator.html"},
    {"title": "Salesforce Certified Platform App Builder",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design, build, and implement custom applications using declarative customization on the Salesforce Platform.",
     "url": f"{BASE}/p/salesforce-platform-app-builder-exam.html"},   # Fixed link
    {"title": "Salesforce Certified Agentforce Specialist",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Manage and optimize Agentforce with deep understanding of Salesforce platform configuration and AI capabilities.",
     "url": f"{BASE}/p/salesforce-agentforce-specialist-exam.html"},
    {"title": "Salesforce Certified CPQ Administrator",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Implement Salesforce CPQ and expertly design, build, and implement quoting flows.",
     "url": f"{BASE}/p/salesforce-cpq-specialist-certification.html"},
    {"title": "Salesforce Certified Slack Administrator",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Implement, configure, and manage Slack — recommending policies and features to enhance team productivity.",
     "url": f"{BASE}/p/salesforce-slack-administrator.html"},
    {"title": "Salesforce Certified Platform Foundations",
     "badge": "Foundations", "badge_color": "#059669",
     "desc": "Foundational awareness of how an integrated CRM platform connects departments and customer data.",
     "url": f"{BASE}/p/salesforce-certified-platform.html"},
    {"title": "Salesforce Certified Sales Foundations",
     "badge": "Foundations", "badge_color": "#059669",
     "desc": "Sales excellence using a customer-centric methodology — pipeline, opportunity management, and Salesforce tools.",
     "url": f"{BASE}/p/salesforce-certified-sales-foundations.html"},
    {"title": "B2B Commerce for Administrators Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Broad knowledge of the B2B Commerce discipline and Salesforce platform capabilities.",
     "url": f"{BASE}/p/b2b-commerce-for-administrators.html"},
    {"title": "Order Management Administrator Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Implement and consult on Order Management projects in a customer-facing role.",
     "url": f"{BASE}/p/order-management-administrator.html"},
    {"title": "Salesforce Certified Tableau Server Administrator",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Comprehensive understanding of Tableau Server functionality with approximately 6 months of experience.",
     "url": f"{BASE}/p/salesforce-certified-tableau-server.html"},
]

admin_cards = '\n'.join(cert_card(c) for c in ADMIN_CERTS)
admin_hub = build_hub(
    css_class='admin-grid', emoji='⚙️', track_label='Administrator Track',
    title='Salesforce Administrator Certifications', count=11,
    cards_html=admin_cards,
    back_url=f'{BASE}/p/salesforce-administrator.html',
    gradient='linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0891b2 100%)',
)

# ══════════════════════════════════════════════════════════════════════════════
# CONSULTANT HUB  (33 certs)
# ══════════════════════════════════════════════════════════════════════════════
CONS_CERTS = [
    # Certified
    {"title": "Salesforce Certified Sales Cloud Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and implement Sales Cloud solutions that are sustainable, scalable, and contribute to long-term success.",
     "url": f"{BASE}/p/salesforce-sales-cloud-consultant.html"},
    {"title": "Salesforce Certified Service Cloud Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and implement Service Cloud solutions that meet customer requirements and contribute to long-term success.",
     "url": f"{BASE}/p/salesforce-service-cloud-consultant.html"},
    {"title": "Salesforce Certified Experience Cloud Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Implement and consult on Experience Cloud — expert in leveraging platform features in Experience Cloud sites.",
     "url": f"{BASE}/p/salesforce-certified-experience-cloud.html"},
    {"title": "Salesforce Certified Field Service Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Proven expertise in administration, configuration, and depth of understanding of field service processes.",
     "url": f"{BASE}/p/salesforce-certified-field-service.html"},
    {"title": "Salesforce Certified CRM Analytics and Einstein Discovery Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design and implement on CRM Analytics and Einstein Discovery platforms in a customer-facing or architect role.",
     "url": f"{BASE}/p/salesforce-certified-crm-analytics-and.html"},
    {"title": "Salesforce Certified Data Cloud Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Implement and consult on enterprise data platforms in a customer-facing role.",
     "url": f"{BASE}/p/salesforce-certified-data-cloud.html"},
    {"title": "Salesforce Certified Education Cloud Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Implement Salesforce Education Cloud solutions in a customer-facing role.",
     "url": f"{BASE}/p/salesforce-certified-education-cloud.html"},
    {"title": "Salesforce Certified Marketing Cloud Account Engagement Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and implement Account Engagement solutions meeting business requirements and long-term success.",
     "url": f"{BASE}/p/salesforce-marketing-cloud-account.html"},
    {"title": "Salesforce Certified Marketing Cloud Engagement Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Create solutions for multi-channel campaigns using Marketing Cloud tools with broad Salesforce knowledge.",
     "url": f"{BASE}/p/salesforce-certified-marketing-cloud.html"},
    {"title": "Salesforce Certified Nonprofit Cloud Consultant (NPC)",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and implement the Salesforce Nonprofit Cloud Industry solution for nonprofit organisations.",
     "url": f"{BASE}/p/salesforce-certified-nonprofit-cloud.html"},
    {"title": "Salesforce Certified Nonprofit Success Pack Consultant",
     "badge": "Certified", "badge_color": "#0891b2", "prereq": True,
     "desc": "Design and implement nonprofit managed package solutions in a customer-facing role.",
     "url": f"{BASE}/p/salesforce-certified-nonprofit-success.html"},
    {"title": "Salesforce Certified OmniStudio Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design and implement OmniStudio solutions that are sustainable, scalable, and meet business requirements.",
     "url": f"{BASE}/p/salesforce-certified-omnistudio.html"},
    {"title": "Salesforce Certified Revenue Cloud Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Design and implement Revenue Cloud on core with extensive knowledge of the Product-to-Cash lifecycle.",
     "url": f"{BASE}/p/salesforce-certified-revenue-cloud.html"},
    {"title": "Salesforce Certified Slack Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Help clients maximize Slack potential through solution design, change management, and user adoption.",
     "url": f"{BASE}/p/salesforce-certified-slack-consultant.html"},
    {"title": "Salesforce Certified Tableau Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Help customers understand data and realize business value through visual design, performance, and governance.",
     "url": f"{BASE}/p/salesforce-certified-tableau-consultant.html"},
    {"title": "Salesforce Certified Tableau Data Analyst",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Enable stakeholders to make business decisions by delivering actionable insights using Tableau.",
     "url": f"{BASE}/p/salesforce-certified-tableau-data.html"},
    {"title": "Salesforce Certified Tableau Desktop Foundations",
     "badge": "Foundations", "badge_color": "#059669",
     "desc": "Foundational skills in Tableau Desktop — connect to data, create basic visualisations, and share insights.",
     "url": f"{BASE}/p/salesforce-certified-tableau-desktop.html"},
    {"title": "Salesforce Certified MuleSoft Catalyst Consultant",
     "badge": "Certified", "badge_color": "#0891b2",
     "desc": "Use MuleSoft Catalyst principles in delivery engagements to achieve business outcomes.",
     "url": f"{BASE}/p/salesforce-certified-mulesoft-catalyst.html"},
    {"title": "Salesforce Certified MuleSoft Integration Foundations",
     "badge": "Foundations", "badge_color": "#059669",
     "desc": "Foundational knowledge of core integration and API-led connectivity terminology for MuleSoft project teams.",
     "url": f"{BASE}/p/salesforce-certified-mulesoft.html"},
    # Accredited Professionals in Consultant track
    {"title": "Advanced Field Service Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Design, configure, build, and implement Advanced Field Service solutions.",
     "url": f"{BASE}/p/advanced-field-service-accredited.html"},
    {"title": "Communications Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Discover, design, plan, and deliver business value through Communications Cloud.",
     "url": f"{BASE}/p/salesforce-communications-cloud.html"},
    {"title": "Consumer Goods Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Design, build, and deploy solutions for Consumer Goods outlets.",
     "url": f"{BASE}/p/salesforce-consumer-goods-cloud.html"},
    {"title": "Consumer Goods Cloud: Trade Promotion Management Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Discover, design, plan, and deliver product value with Consumer Goods Cloud TPM.",
     "url": f"{BASE}/p/salesforce-consumer-goods-cloud-trade.html"},
    {"title": "CPQ and Billing Consultant Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Scope, design, build, and deploy Salesforce CPQ and Billing solutions.",
     "url": f"{BASE}/p/cpq-and-billing-consultant-accredited.html"},
    {"title": "Energy and Utilities Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Deliver business value through Energy and Utilities Cloud.",
     "url": f"{BASE}/p/energy-and-utilities-cloud-accredited.html"},
    {"title": "Financial Services Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Implement the Salesforce Financial Services Cloud.",
     "url": f"{BASE}/p/financial-services-cloud-accredited.html"},
    {"title": "Health Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Implement Salesforce Health Cloud with industry-specific data models.",
     "url": f"{BASE}/p/salesforce-health-cloud-accredited.html"},
    {"title": "Loyalty Management Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Design and lead implementation of Loyalty Management solutions.",
     "url": f"{BASE}/p/salesforce-loyalty-management.html"},
    {"title": "Manufacturing Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Design, build, and deploy solutions across Manufacturing Cloud products.",
     "url": f"{BASE}/p/salesforce-manufacturing-cloud.html"},
    {"title": "Marketing Cloud Advanced Cross-Channel Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Demonstrated knowledge, skills, and experience with Marketing Cloud Cross-Channel topics.",
     "url": f"{BASE}/p/marketing-cloud-advanced-cross-channel.html"},
    {"title": "Marketing Cloud Personalization Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Design, configure, build, and implement Marketing Cloud Personalization.",
     "url": f"{BASE}/p/marketing-cloud-personalization.html"},
    {"title": "Media Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Plan, design, and implement business value through Media Cloud.",
     "url": f"{BASE}/p/media-cloud-accredited-professional.html"},
    {"title": "Net Zero Cloud Accredited Professional",
     "badge": "Accredited Professional", "badge_color": "#7c3aed",
     "desc": "Manage and collect key sustainability data using Net Zero Cloud.",
     "url": f"{BASE}/p/net-zero-cloud-accredited-professional.html"},
]

cons_cards = '\n'.join(cert_card(c) for c in CONS_CERTS)
cons_hub = build_hub(
    css_class='con-grid', emoji='🤝', track_label='Consultant Track',
    title='Salesforce Consultant Certifications', count=33,
    cards_html=cons_cards,
    back_url=f'{BASE}/p/salesforce-consultant-certifications.html',
    gradient='linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0891b2 100%)',
)

# ── Push Admin ─────────────────────────────────────────────────────────────────
print("Updating Admin hub POST...")
service.posts().update(blogId=BLOG_ID, postId=ADMIN_POST_ID, body={
    'title': 'Salesforce Administrator Certifications 2026 | All 11 Admin Credentials',
    'content': admin_hub,
}).execute()
print("  ✓ Admin post updated")
time.sleep(1)

print("Updating Admin hub PAGE...")
service.pages().update(blogId=BLOG_ID, pageId=ADMIN_PAGE_ID, body={
    'title': 'Salesforce Administrator Certifications',
    'content': admin_hub,
}).execute()
print("  ✓ Admin page updated")
time.sleep(1)

# ── Push Consultant ────────────────────────────────────────────────────────────
print("Updating Consultant hub POST...")
service.posts().update(blogId=BLOG_ID, postId=CONS_POST_ID, body={
    'title': 'Salesforce Consultant Certifications 2026 | All 33 Consultant Credentials',
    'content': cons_hub,
}).execute()
print("  ✓ Consultant post updated")
time.sleep(1)

print("Updating Consultant hub PAGE...")
service.pages().update(blogId=BLOG_ID, pageId=CONS_PAGE_ID, body={
    'title': 'Salesforce Consultant Certifications',
    'content': cons_hub,
}).execute()
print("  ✓ Consultant page updated")

print("\nDone! Both Admin and Consultant hubs now use the consistent card-style layout.")
