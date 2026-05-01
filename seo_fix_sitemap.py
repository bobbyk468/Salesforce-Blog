"""
SEO Fix #2 — Rebuild the sitemap page with a proper Google-readable HTML sitemap
showing all 110 live pages organized by track, with lastmod dates.
Also outputs an XML sitemap string to paste into Google Search Console.
"""
import time
from datetime import date
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID  = '2970751047681084253'
BASE     = 'https://salesforcesamples.blogspot.com'
SITEMAP_PAGE_ID = '1279805790911491032'
ALL_CERTS = f'{BASE}/p/salesforce-certifications-guide-all.html'
TODAY    = date.today().isoformat()   # 2026-03-14

# ── Track ordering and label map ─────────────────────────────────────────────
TRACK_ORDER = [
    'Administrator', 'Developer', 'Architect', 'Consultant',
    'Marketer', 'Designer', 'AI & Data', 'Accredited Professional',
    'Foundations', 'Resources'
]

# slug → (track, display label)
SLUG_TRACK = {
    # Administrator
    'salesforce-administrator.html':             ('Administrator', 'Administrator Track Hub'),
    'salesforce-administrator-certification.html':('Administrator', 'Salesforce Administrator'),
    'salesforce-advanced-administrator.html':    ('Administrator', 'Advanced Administrator'),
    'salesforce-platform-app-builder-exam.html': ('Administrator', 'Platform App Builder'),
    'salesforce-certified-platform.html':        ('Administrator', 'Platform Foundations'),
    'salesforce-slack-administrator.html':       ('Administrator', 'Slack Administrator'),
    'salesforce-marketing-cloud.html':           ('Administrator', 'Marketing Cloud Administrator'),
    'salesforce-marketing-cloud-engagement.html':('Administrator', 'Marketing Cloud Engagement Administrator'),

    # Developer
    'salesforce-developer-certifications.html':        ('Developer', 'Developer Track Hub'),
    'salesforce-platform-developer-exam.html':          ('Developer', 'Platform Developer I'),
    'salesforce-platform-developer-ii-pdii.html':       ('Developer', 'Platform Developer II'),
    'salesforce-javascript-developer-i-exam.html':      ('Developer', 'JavaScript Developer I'),
    'salesforce-omnistudio-developer-exam.html':         ('Developer', 'OmniStudio Developer'),
    'salesforce-b2c-commerce-cloud-developer.html':     ('Developer', 'B2C Commerce Cloud Developer'),
    'salesforce-b2b-commerce-developer-exam.html':      ('Developer', 'B2B Commerce Developer'),
    'salesforce-certified-industries-cpq.html':         ('Developer', 'Industries CPQ Developer'),
    'salesforce-certified-slack-developer.html':        ('Developer', 'Slack Developer'),
    'salesforce-mulesoft-developer-exam.html':           ('Developer', 'MuleSoft Developer I'),
    'salesforce-mulesoft-developer-ii-exam.html':        ('Developer', 'MuleSoft Developer II'),
    'salesforce-mulesoft-hyperautomation.html':          ('Developer', 'MuleSoft Hyperautomation Developer'),
    'salesforce-certified-mulesoft.html':                ('Developer', 'MuleSoft Integration Foundations'),
    'salesforce-certified-platform-data.html':           ('Developer', 'Platform Data Architect'),
    'salesforce-marketing-cloud-developer.html':         ('Developer', 'Marketing Cloud Developer'),
    'salesforce-marketing-cloud-engagement_97.html':     ('Developer', 'Marketing Cloud Engagement Developer'),

    # Architect
    'salesforce-architect-certifications.html':              ('Architect', 'Architect Track Hub'),
    'salesforce-certified-application.html':                 ('Architect', 'Application Architect'),
    'salesforce-certified-system-architect.html':            ('Architect', 'System Architect'),
    'salesforce-certified-technical.html':                   ('Architect', 'Technical Architect – Evaluation'),
    'salesforce-certified-technical_01637671919.html':       ('Architect', 'Technical Architect – Review Board'),
    'salesforce-cta-certification-path-how.html':            ('Architect', 'CTA Certification Path Guide'),
    'salesforce-b2b-solution-architect-exam.html':           ('Architect', 'B2B Solution Architect'),
    'salesforce-b2c-commerce-architect-exam.html':           ('Architect', 'B2C Commerce Architect'),
    'salesforce-b2c-solution-architect-exam.html':           ('Architect', 'B2C Solution Architect'),
    'salesforce-development-lifecycle.html':                 ('Architect', 'Development Lifecycle & Deployment Architect'),
    'salesforce-heroku-architect-exam-guide.html':           ('Architect', 'Heroku Architect'),
    'salesforce-identity-access-management.html':            ('Architect', 'Identity & Access Management Architect'),
    'salesforce-integration-architect-exam.html':            ('Architect', 'Integration Architect'),
    'salesforce-sharing-visibility-architect.html':          ('Architect', 'Sharing & Visibility Architect'),
    'salesforce-certified-mulesoft-platform.html':           ('Architect', 'MuleSoft Platform Architect I'),
    'salesforce-certified-mulesoft-platform_01448473433.html':('Architect', 'MuleSoft Platform Integration Architect'),
    'salesforce-certified-tableau-architect.html':           ('Architect', 'Tableau Architect'),

    # Consultant
    'salesforce-consultant-certifications.html':      ('Consultant', 'Consultant Track Hub'),
    'salesforce-sales-cloud-consultant.html':         ('Consultant', 'Sales Cloud Consultant'),
    'salesforce-service-cloud-consultant.html':       ('Consultant', 'Service Cloud Consultant'),
    'salesforce-certified-account-engagement.html':   ('Consultant', 'Account Engagement (Pardot) Consultant'),
    'salesforce-certified-crm-analytics-and.html':    ('Consultant', 'CRM Analytics & Einstein Discovery Consultant'),
    'salesforce-certified-data-cloud.html':           ('Consultant', 'Data Cloud Consultant'),
    'salesforce-certified-education-cloud.html':      ('Consultant', 'Education Cloud Consultant'),
    'salesforce-certified-experience-cloud.html':     ('Consultant', 'Experience Cloud Consultant'),
    'salesforce-certified-field-service.html':        ('Consultant', 'Field Service Consultant'),
    'salesforce-certified-marketing-cloud.html':      ('Consultant', 'Marketing Cloud Engagement Consultant'),
    'salesforce-certified-nonprofit-cloud.html':      ('Consultant', 'Nonprofit Cloud Consultant'),
    'salesforce-certified-nonprofit-success.html':    ('Consultant', 'Nonprofit Success Pack Consultant'),
    'salesforce-certified-omnistudio.html':           ('Consultant', 'OmniStudio Consultant'),
    'salesforce-certified-revenue-cloud.html':        ('Consultant', 'Revenue Cloud Consultant'),
    'salesforce-certified-slack-consultant.html':     ('Consultant', 'Slack Consultant'),
    'salesforce-business-analyst.html':               ('Consultant', 'Business Analyst'),
    'salesforce-certified-business-analyst.html':     ('Consultant', 'Business Analyst (Winter \'26 Guide)'),
    'salesforce-cpq-specialist-certification.html':   ('Consultant', 'CPQ Specialist'),
    'salesforce-marketing-cloud-account.html':        ('Consultant', 'Marketing Cloud Account Engagement Consultant'),
    'salesforce-marketing-cloud-account_22.html':     ('Consultant', 'Marketing Cloud Account Engagement Specialist'),
    'salesforce-marketing-cloud-email.html':          ('Consultant', 'Marketing Cloud Email Specialist'),
    'salesforce-marketing-cloud-engagement_22.html':  ('Consultant', 'Marketing Cloud Engagement Consultant'),
    'salesforce-certified-mulesoft-catalyst.html':    ('Consultant', 'MuleSoft Catalyst Consultant'),
    'salesforce-certified-tableau-consultant.html':   ('Consultant', 'Tableau Consultant'),

    # Marketer
    'salesforce-marketer-certifications.html':        ('Marketer', 'Marketer Track Hub'),
    'salesforce-agentforce-specialist-exam.html':     ('Marketer', 'Agentforce Specialist'),
    'salesforce-ai-specialist-certification.html':    ('Marketer', 'AI Specialist'),
    'salesforce-sales-professional.html':             ('Marketer', 'Sales Professional Credential'),
    'sales-professional-certifications.html':         ('Marketer', 'Sales Professional Certifications Guide'),

    # Designer
    'salesforce-designer-certifications.html':       ('Designer', 'Designer Track Hub'),
    'salesforce-platform-strategy-designer.html':    ('Designer', 'Platform Strategy Designer'),
    'salesforce-ux-designer-exam-guide.html':        ('Designer', 'UX Designer'),

    # AI & Data
    'salesforce-certified-tableau-consultant.html':  ('AI & Data', 'Tableau Consultant'),
    'salesforce-certified-tableau-server.html':      ('AI & Data', 'Tableau Server Administrator'),
    'salesforce-certified-tableau-data.html':        ('AI & Data', 'Tableau Data Analyst'),
    'salesforce-certified-tableau-desktop.html':     ('AI & Data', 'Tableau Desktop Foundations'),

    # Foundations / Entry Level
    'salesforce-certified-sales-foundations.html':           ('Foundations', 'Sales Foundations'),
    'salesforce-certified-marketing-cloud_01694014658.html': ('Foundations', 'Marketing Cloud Engagement Foundations'),

    # Accredited Professional
    'salesforce-accredited-professional.html':               ('Accredited Professional', 'AP Track Hub'),
    'advanced-field-service-accredited.html':                ('Accredited Professional', 'Advanced Field Service AP'),
    'b2b-commerce-for-administrators.html':                  ('Accredited Professional', 'B2B Commerce for Administrators AP'),
    'b2b-commerce-for-developers-accredited.html':           ('Accredited Professional', 'B2B Commerce for Developers AP'),
    'cpq-and-billing-consultant-accredited.html':            ('Accredited Professional', 'CPQ and Billing Consultant AP'),
    'energy-and-utilities-cloud-accredited.html':            ('Accredited Professional', 'Energy and Utilities Cloud AP'),
    'financial-services-cloud-accredited.html':              ('Accredited Professional', 'Financial Services Cloud AP'),
    'marketing-cloud-advanced-cross-channel.html':           ('Accredited Professional', 'Marketing Cloud Advanced Cross-Channel AP'),
    'marketing-cloud-intelligence-accredited.html':          ('Accredited Professional', 'Marketing Cloud Intelligence AP'),
    'marketing-cloud-personalization.html':                  ('Accredited Professional', 'Marketing Cloud Personalization AP'),
    'media-cloud-accredited-professional.html':              ('Accredited Professional', 'Media Cloud AP'),
    'net-zero-cloud-accredited-professional.html':           ('Accredited Professional', 'Net Zero Cloud AP'),
    'order-management-administrator.html':                   ('Accredited Professional', 'Order Management Administrator AP'),
    'order-management-developer-accredited.html':            ('Accredited Professional', 'Order Management Developer AP'),
    'process-automation-accredited.html':                    ('Accredited Professional', 'Process Automation AP'),
    'public-sector-solutions-accredited.html':               ('Accredited Professional', 'Public Sector Solutions AP'),
    'salesforce-communications-cloud.html':                  ('Accredited Professional', 'Communications Cloud AP'),
    'salesforce-consumer-goods-cloud.html':                  ('Accredited Professional', 'Consumer Goods Cloud AP'),
    'salesforce-consumer-goods-cloud-trade.html':            ('Accredited Professional', 'Consumer Goods Cloud TPM AP'),
    'salesforce-contact-center-accredited.html':             ('Accredited Professional', 'Contact Center AP'),
    'salesforce-health-cloud-accredited.html':               ('Accredited Professional', 'Health Cloud AP'),
    'salesforce-heroku-developer-accredited.html':           ('Accredited Professional', 'Heroku Developer AP'),
    'salesforce-loyalty-management.html':                    ('Accredited Professional', 'Loyalty Management AP'),
    'salesforce-manufacturing-cloud.html':                   ('Accredited Professional', 'Manufacturing Cloud AP'),

    # Resources
    'salesforce-certifications-guide-all.html':      ('Resources', 'All Certifications Guide'),
    'salesforce-certification-salary-guide.html':    ('Resources', 'Certification Salary Guide 2026'),
    'salesforce-certification-glossary-2025.html':   ('Resources', 'Certification Glossary 2026'),
    'salesforce-certification-sitemap-all.html':     ('Resources', 'Full Sitemap'),
    'salesforce-certification-failed-retake.html':   ('Resources', 'Failed Exam? Retake Guide'),
    'how-long-does-it-take-to-get-salesforce.html':  ('Resources', 'How Long to Study Guide'),
    'which-salesforce-certification-should-i.html':  ('Resources', 'Which Cert First? Beginner Guide'),
    'about-krishnamohan-salesforce.html':            ('Resources', 'About KrishnaMohan'),
}

# ── Fetch all live pages ──────────────────────────────────────────────────────
all_pages, token = [], None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID, maxResults=500, status='LIVE',
        fields='items(id,title,url)', pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

slug_to_page = {p['url'].split('/p/')[-1]: p for p in all_pages}

# ── Build track buckets ───────────────────────────────────────────────────────
from collections import defaultdict
tracks = defaultdict(list)
for slug, (track, label) in SLUG_TRACK.items():
    page = slug_to_page.get(slug)
    if page:
        tracks[track].append({'label': label, 'url': page['url']})

# Also collect any pages not in SLUG_TRACK under "Other"
mapped_slugs = set(SLUG_TRACK.keys())
for page in all_pages:
    slug = page['url'].split('/p/')[-1]
    if slug not in mapped_slugs:
        tracks['Other'].append({'label': page['title'], 'url': page['url']})

# ── Build HTML section for each track ────────────────────────────────────────
TRACK_COLORS = {
    'Administrator':         '#0369a1',
    'Developer':             '#7c3aed',
    'Architect':             '#1e4db7',
    'Consultant':            '#0f766e',
    'Marketer':              '#db2777',
    'Designer':              '#9333ea',
    'AI & Data':             '#0891b2',
    'Accredited Professional':'#6d28d9',
    'Foundations':           '#16a34a',
    'Resources':             '#475569',
    'Other':                 '#64748b',
}

def track_section(track_name, pages):
    color = TRACK_COLORS.get(track_name, '#475569')
    rows = ''
    for p in pages:
        rows += f'<li style="margin:0;padding:5px 0;border-bottom:1px solid #f1f5f9;"><a href="{p["url"]}" style="color:#1e4db7;text-decoration:none;font-size:0.9rem;" onmouseover="this.style.color=\'#7c3aed\'" onmouseout="this.style.color=\'#1e4db7\'">{p["label"]}</a></li>\n'
    return f'''
<div style="margin-bottom:28px;">
  <h2 style="font-size:1.05rem;font-weight:700;color:{color};border-left:4px solid {color};padding-left:12px;margin:0 0 10px;">{track_name} ({len(pages)})</h2>
  <ul style="list-style:none;margin:0;padding:0;">
{rows}  </ul>
</div>'''

sections = ''
for track in TRACK_ORDER:
    if tracks.get(track):
        sections += track_section(track, tracks[track])
if tracks.get('Other'):
    sections += track_section('Other', tracks['Other'])

total = len(all_pages)
content = f'''<nav style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;font-weight:600;">Full Sitemap</span>
</nav>
<div style="background:linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0891b2 100%);border-radius:16px;padding:36px 32px;margin-bottom:32px;color:#fff;position:relative;overflow:hidden;">
  <div style="position:absolute;top:-30px;right:-30px;width:180px;height:180px;background:rgba(255,255,255,.05);border-radius:50%;"></div>
  <div style="position:relative;z-index:1;">
    <span style="background:rgba(255,255,255,.18);padding:5px 14px;border-radius:20px;font-size:0.8rem;font-weight:700;letter-spacing:.5px;margin-bottom:14px;display:inline-block;">🗺️ Complete Index</span>
    <h1 style="font-size:2rem;font-weight:800;margin:0 0 10px;line-height:1.2;">Salesforce Certification Sitemap 2026</h1>
    <p style="font-size:1rem;opacity:.88;margin:0;">{total} Pages &bull; All Exam Guides, Hubs &amp; Resources &bull; Updated March 2026</p>
  </div>
</div>
<div style="max-width:960px;margin:0 auto;">
  <p style="font-size:0.9rem;color:#475569;margin-bottom:24px;">
    Complete index of all <strong>{total} pages</strong> on Salesforce Certifications Guide — organized by certification track.
    Each page includes domain breakdowns, scenario-based practice questions, and Winter &#39;26 syllabus updates.
  </p>
  <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:24px;">
{sections}
  </div>
  <div style="margin-top:32px;padding:20px;background:#f8fafc;border-radius:12px;border:1px solid #e2e8f0;">
    <p style="margin:0;font-size:0.85rem;color:#475569;">
      <strong style="color:#1e3a8a;">Last updated:</strong> {TODAY} &bull;
      <strong style="color:#1e3a8a;">Total pages:</strong> {total} &bull;
      <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">← Back to All Certifications</a>
    </p>
  </div>
</div>'''

# ── Also generate XML sitemap for GSC ────────────────────────────────────────
xml_urls = '\n'.join(
    f'  <url>\n    <loc>{p["url"]}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>'
    for p in sorted(all_pages, key=lambda x: x['url'])
)
xml_sitemap = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{xml_urls}
</urlset>'''

with open('sitemap.xml', 'w') as f:
    f.write(xml_sitemap)
print(f"✓ sitemap.xml written ({total} URLs) — submit this to Google Search Console")

# ── Push HTML sitemap to Blogger ──────────────────────────────────────────────
print("\nUpdating sitemap page on Blogger...")
service.pages().update(
    blogId=BLOG_ID, pageId=SITEMAP_PAGE_ID,
    body={
        'title': 'Salesforce Certification Sitemap 2026 – All 110+ Exam Guides Index',
        'content': content
    }
).execute()
print(f"  ✓ Sitemap page updated ({total} pages indexed)")
