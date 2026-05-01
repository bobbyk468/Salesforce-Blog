"""
SEO Fix #1 — Optimize all 110 Blogger page titles for 2026 keyword targeting.
Goals:
  - Every cert page: "[Cert Name] Exam Guide 2026 | Domains, Practice Questions & Study Tips"
  - Hub pages: "Salesforce [Track] Certifications 2026 | Complete [Track] Exam Guide"
  - Fix all "2025" → "2026" in titles
  - Fix inconsistent capitalization
  - Add "Exam Guide" and year to bare titles
"""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# slug → optimized title
TITLE_MAP = {
    # ── Guide / Resource pages ────────────────────────────────────────────────
    'about-krishnamohan-salesforce.html':
        'About KrishnaMohan – Salesforce Certifications Guide | Since 2015',
    'how-long-does-it-take-to-get-salesforce.html':
        'How Long Does It Take to Get a Salesforce Certification? (2026 Data)',
    'salesforce-certification-failed-retake.html':
        'Failed Your Salesforce Exam? Retake Policy, Waiting Period & Recovery Plan (2026)',
    'salesforce-certification-glossary-2025.html':
        'Salesforce Certification Glossary 2026: 60+ Key Terms Defined',
    'salesforce-certification-salary-guide.html':
        'Salesforce Certification Salary Guide 2026 | ROI & Pay Bump by Cert',
    'salesforce-certification-sitemap-all.html':
        'Salesforce Certification Sitemap 2026 – All 110+ Exam Guides Index',
    'salesforce-certifications-guide-all.html':
        'All Salesforce Certifications 2026 | Complete Guide to All 85 Certs by Track',
    'which-salesforce-certification-should-i.html':
        'Which Salesforce Certification Should I Get First? (2026 Beginner Guide)',
    'sales-professional-certifications.html':
        'Salesforce Sales Professional Certifications 2026 | Exam Guide & Career Path',

    # ── Track Hub pages ───────────────────────────────────────────────────────
    'salesforce-administrator.html':
        'Salesforce Administrator Certifications 2026 | All Admin Exam Guides',
    'salesforce-architect-certifications.html':
        'Salesforce Architect Certifications 2026 | All Architect Exam Guides',
    'salesforce-consultant-certifications.html':
        'Salesforce Consultant Certifications 2026 | All Consultant Exam Guides',
    'salesforce-designer-certifications.html':
        'Salesforce Designer Certifications 2026 | Strategy & UX Designer Exam Guides',
    'salesforce-developer-certifications.html':
        'Salesforce Developer Certifications 2026 | All Developer Exam Guides',
    'salesforce-marketer-certifications.html':
        'Salesforce Marketer Certifications 2026 | All Marketing Cloud Exam Guides',
    'salesforce-accredited-professional.html':
        'Salesforce Accredited Professional Credentials 2026 | All 23 AP Exam Guides',
    'salesforce-cta-certification-path-how.html':
        'Salesforce CTA Certification Path 2026 | How to Become a Technical Architect',

    # ── Administrator Track ───────────────────────────────────────────────────
    'salesforce-administrator-certification.html':
        'Salesforce Administrator Certification Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-advanced-administrator.html':
        'Salesforce Advanced Administrator Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-platform.html':
        'Salesforce Platform Foundations Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-platform-app-builder-exam.html':
        'Salesforce Platform App Builder Exam Guide 2026 (CRT-402) | Domains, Practice Questions & Study Tips',

    # ── Developer Track ───────────────────────────────────────────────────────
    'salesforce-platform-developer-exam.html':
        'Salesforce Platform Developer I Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-platform-developer-ii-pdii.html':
        'Salesforce Platform Developer II Exam Guide 2026 (PDII) | Domains, Practice Questions & Study Tips',
    'salesforce-javascript-developer-i-exam.html':
        'Salesforce JavaScript Developer I Exam Guide 2026 | Domains, JS Topics & Practice Questions',
    'salesforce-omnistudio-developer-exam.html':
        'Salesforce OmniStudio Developer Exam Guide 2026 (Plat-Dev-210) | Domains & Practice Questions',
    'salesforce-b2c-commerce-cloud-developer.html':
        'Salesforce B2C Commerce Cloud Developer Exam Guide 2026 (CCD-101) | Domains & Practice Questions',
    'salesforce-b2b-commerce-developer-exam.html':
        'Salesforce B2B Commerce Developer Exam Guide 2026 | Architecture, APIs & Customization',
    'salesforce-certified-industries-cpq.html':
        'Salesforce Industries CPQ Developer Exam Guide 2026 | Domains, Syllabus & Practice Questions',
    'salesforce-certified-slack-developer.html':
        'Salesforce Slack Developer Exam Guide 2026 | Domains, Syllabus & Practice Questions',
    'salesforce-mulesoft-developer-exam.html':
        'Salesforce MuleSoft Developer Exam Guide 2026 (Mule-Dev-201) | APIs, DataWeave & Integrations',
    'salesforce-mulesoft-developer-ii-exam.html':
        'Salesforce MuleSoft Developer II Exam Guide 2026 (Mule-Dev-301) | APIs, Security & DevOps',
    'salesforce-mulesoft-hyperautomation.html':
        'Salesforce MuleSoft Hyperautomation Developer Exam Guide 2026 (Mule-Dev-202) | RPA, Composer & Flow',
    'salesforce-certified-mulesoft.html':
        'Salesforce MuleSoft Integration Foundations Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-platform-data.html':
        'Salesforce Platform Data Architect Exam Guide 2026 | Domains, Study Plan & Practice Questions',

    # ── Consultant Track ──────────────────────────────────────────────────────
    'salesforce-sales-cloud-consultant.html':
        'Salesforce Sales Cloud Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-service-cloud-consultant.html':
        'Salesforce Service Cloud Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-account-engagement.html':
        'Salesforce Account Engagement (Pardot) Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-crm-analytics-and.html':
        'Salesforce CRM Analytics & Einstein Discovery Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-data-cloud.html':
        'Salesforce Data Cloud Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-education-cloud.html':
        'Salesforce Education Cloud Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-experience-cloud.html':
        'Salesforce Experience Cloud Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-field-service.html':
        'Salesforce Field Service Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-marketing-cloud.html':
        'Salesforce Marketing Cloud Engagement Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-nonprofit-cloud.html':
        'Salesforce Nonprofit Cloud Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-nonprofit-success.html':
        'Salesforce Nonprofit Success Pack Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-omnistudio.html':
        'Salesforce OmniStudio Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-revenue-cloud.html':
        'Salesforce Revenue Cloud Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-slack-consultant.html':
        'Salesforce Slack Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-business-analyst.html':
        'Salesforce Business Analyst Certification Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-business-analyst.html':
        'Salesforce Business Analyst Exam Guide 2026 – Winter \'26 | Domains & Practice Questions',
    'salesforce-cpq-specialist-certification.html':
        'Salesforce CPQ Specialist Certification Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-marketing-cloud-account.html':
        'Salesforce Marketing Cloud Account Engagement Consultant Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud-account_22.html':
        'Salesforce Marketing Cloud Account Engagement Specialist Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud-email.html':
        'Salesforce Marketing Cloud Email Specialist Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud.html':
        'Salesforce Marketing Cloud Administrator Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-marketing-cloud-engagement.html':
        'Salesforce Marketing Cloud Engagement Administrator Exam Guide 2026 | Objectives & Practice Questions',
    'salesforce-marketing-cloud-engagement_22.html':
        'Salesforce Marketing Cloud Engagement Consultant Exam Guide 2026 | Objectives & Practice Questions',
    'salesforce-sales-professional.html':
        'Salesforce Sales Professional Credential Exam Guide 2026 | Skills, Objectives & Practice Questions',

    # ── Architect Track ───────────────────────────────────────────────────────
    'salesforce-certified-application.html':
        'Salesforce Application Architect Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-system-architect.html':
        'Salesforce System Architect Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-mulesoft-platform.html':
        'Salesforce MuleSoft Platform Architect I Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-mulesoft-platform_01448473433.html':
        'Salesforce MuleSoft Platform Integration Architect Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-tableau-architect.html':
        'Salesforce Tableau Architect Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-technical.html':
        'Salesforce Technical Architect Evaluation Exam Guide 2026 | CTA Architect Evaluation',
    'salesforce-certified-technical_01637671919.html':
        'Salesforce Technical Architect Review Board Guide 2026 | CTA Review Board Process',
    'salesforce-b2b-solution-architect-exam.html':
        'Salesforce B2B Solution Architect Exam Guide 2026 | Multi-Cloud B2B Architectures',
    'salesforce-b2c-commerce-architect-exam.html':
        'Salesforce B2C Commerce Architect Exam Guide 2026 | SFCC Architecture & Multi-Site Design',
    'salesforce-b2c-solution-architect-exam.html':
        'Salesforce B2C Solution Architect Exam Guide 2026 | Multi-Cloud B2C Experiences',
    'salesforce-development-lifecycle.html':
        'Salesforce Development Lifecycle & Deployment Architect Exam Guide 2026 | DevOps & Release Strategy',
    'salesforce-heroku-architect-exam-guide.html':
        'Salesforce Heroku Architect Exam Guide 2026 | Apps, Data Services & Integrations',
    'salesforce-identity-access-management.html':
        'Salesforce Identity & Access Management Architect Exam Guide 2026 | SSO, OAuth & Security',
    'salesforce-integration-architect-exam.html':
        'Salesforce Integration Architect Exam Guide 2026 | APIs, Events & Integration Patterns',
    'salesforce-sharing-visibility-architect.html':
        'Salesforce Sharing & Visibility Architect Exam Guide 2026 | Security Model & Data Access',

    # ── Marketer Track ────────────────────────────────────────────────────────
    'salesforce-ai-specialist-certification.html':
        'Salesforce AI Specialist Certification Exam Guide 2026 | Einstein AI, Domains & Practice Questions',
    'salesforce-agentforce-specialist-exam.html':
        'Salesforce Agentforce Specialist Exam Guide 2026 | AI Agents, Prompt Builder & Data Cloud',
    'salesforce-marketing-cloud-developer.html':
        'Salesforce Marketing Cloud Developer Exam Guide 2026 (MCE-Dev-201) | AMPscript & APIs',
    'salesforce-marketing-cloud-engagement_97.html':
        'Salesforce Marketing Cloud Engagement Developer Exam Guide 2026 | AMPscript, APIs & Data Modeling',

    # ── Designer Track ────────────────────────────────────────────────────────
    'salesforce-platform-strategy-designer.html':
        'Salesforce Platform Strategy Designer Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-ux-designer-exam-guide.html':
        'Salesforce UX Designer Exam Guide 2026 | Objectives, UX Methods & Practice Questions',

    # ── Tableau / Data / AI Track ─────────────────────────────────────────────
    'salesforce-certified-tableau-consultant.html':
        'Salesforce Tableau Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-tableau-server.html':
        'Salesforce Tableau Server Administrator Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-tableau-data.html':
        'Salesforce Tableau Data Analyst Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-tableau-desktop.html':
        'Salesforce Tableau Desktop Foundations Exam Guide 2026 | Domains & Practice Questions',

    # ── Foundations / Entry Level ─────────────────────────────────────────────
    'salesforce-certified-sales-foundations.html':
        'Salesforce Sales Foundations Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-marketing-cloud_01694014658.html':
        'Salesforce Marketing Cloud Engagement Foundations Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-certified-mulesoft-catalyst.html':
        'Salesforce MuleSoft Catalyst Consultant Exam Guide 2026 | Domains & Practice Questions',

    # ── Accredited Professional Track ─────────────────────────────────────────
    'advanced-field-service-accredited.html':
        'Advanced Field Service Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'b2b-commerce-for-administrators.html':
        'B2B Commerce for Administrators Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'b2b-commerce-for-developers-accredited.html':
        'B2B Commerce for Developers Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'cpq-and-billing-consultant-accredited.html':
        'CPQ and Billing Consultant Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'energy-and-utilities-cloud-accredited.html':
        'Energy and Utilities Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'financial-services-cloud-accredited.html':
        'Financial Services Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'marketing-cloud-advanced-cross-channel.html':
        'Marketing Cloud Advanced Cross-Channel Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'marketing-cloud-intelligence-accredited.html':
        'Marketing Cloud Intelligence Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'marketing-cloud-personalization.html':
        'Marketing Cloud Personalization Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'media-cloud-accredited-professional.html':
        'Media Cloud Accredited Professional Exam Guide 2026 | Ad Sales, Rights & Campaign Management',
    'net-zero-cloud-accredited-professional.html':
        'Net Zero Cloud Accredited Professional Exam Guide 2026 | Emissions, Data & Reporting',
    'order-management-administrator.html':
        'Order Management Administrator Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'order-management-developer-accredited.html':
        'Order Management Developer Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'process-automation-accredited.html':
        'Process Automation Accredited Professional Exam Guide 2026 | Flow, Orchestration & Integration',
    'public-sector-solutions-accredited.html':
        'Public Sector Solutions Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-communications-cloud.html':
        'Salesforce Communications Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-consumer-goods-cloud.html':
        'Salesforce Consumer Goods Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-consumer-goods-cloud-trade.html':
        'Salesforce Consumer Goods Cloud TPM Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-contact-center-accredited.html':
        'Salesforce Contact Center Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-health-cloud-accredited.html':
        'Salesforce Health Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-heroku-developer-accredited.html':
        'Salesforce Heroku Developer Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-loyalty-management.html':
        'Salesforce Loyalty Management Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-manufacturing-cloud.html':
        'Salesforce Manufacturing Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
}

# ── Fetch all pages ──────────────────────────────────────────────────────────
all_pages = []
token = None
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

# ── Update titles ────────────────────────────────────────────────────────────
updated = skipped = not_found = 0
print(f"=== SEO Title Optimization (110 pages) ===\n")

for slug, new_title in TITLE_MAP.items():
    page = slug_to_page.get(slug)
    if not page:
        print(f"  ✗ Not found: {slug}")
        not_found += 1
        continue
    if page['title'] == new_title:
        print(f"  ✓ Already: {slug}")
        skipped += 1
        continue
    try:
        service.pages().patch(
            blogId=BLOG_ID, pageId=page['id'],
            body={'title': new_title}
        ).execute()
        print(f"  ↑ Updated: {slug}\n    OLD: {page['title']}\n    NEW: {new_title}\n")
        updated += 1
        time.sleep(0.4)
    except Exception as e:
        print(f"  ✗ Error on {slug}: {e}")
        time.sleep(2)

print(f"\n=== Done. {updated} updated, {skipped} already correct, {not_found} not found ===")
