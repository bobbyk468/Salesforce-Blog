"""
Fix 7 low-uniqueness pages by injecting cert-specific content:
- Exam domain breakdown (unique per cert)
- Prerequisites / recommended experience
- Career / salary context
- Cert-specific FAQ answers
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

# Cert-specific data: domains, prereqs, salary, FAQ
CERT_DATA = {
    'salesforce-certified-application.html': {
        'name': 'Application Architect',
        'prereqs': 'Salesforce Administrator + Platform Developer I (both active)',
        'domains': [
            ('Salesforce Fundamentals', '8%'),
            ('Data Management', '12%'),
            ('Business Logic and Process Automation', '30%'),
            ('User Interface Design', '15%'),
            ('App Lifecycle Management', '15%'),
            ('Integration', '10%'),
            ('Security', '10%'),
        ],
        'questions': 60, 'time': '120 min', 'pass_score': '63%',
        'salary': '$145,000–$180,000',
        'difficulty': 'Advanced — requires passing both Platform App Builder and Platform Developer I first.',
        'study_weeks': '8–12',
        'faq': [
            ('What prerequisites are required for Application Architect?',
             'You must first pass Salesforce Administrator, Platform App Builder, and Platform Developer I. The Application Architect is a role-based credential that validates you have architect-level mastery.'),
            ('How is Application Architect different from System Architect?',
             'Application Architect focuses on building and designing Salesforce applications (data model, business logic, UI). System Architect focuses on system integration, identity, and lifecycle. Together they earn you the prestigious Certified Technical Architect (CTA) designation.'),
            ('What is the passing score for Application Architect?',
             'The passing score is 63%. The exam has 60 questions and a 120-minute time limit.'),
            ('How long should I study for Application Architect?',
             'Expect 8–12 weeks of focused study. You need hands-on experience with complex multi-object data models, Apex triggers, LWC, and deployment pipelines before attempting this exam.'),
        ],
        'related': [
            ('System Architect', f'{BASE}/p/salesforce-certified-system-architect.html'),
            ('Platform Developer I', f'{BASE}/p/salesforce-platform-developer-exam.html'),
            ('Platform App Builder', f'{BASE}/p/salesforce-platform-app-builder-exam.html'),
            ('Integration Architect', f'{BASE}/p/salesforce-integration-architect-exam.html'),
        ],
    },
    'salesforce-certified-system-architect.html': {
        'name': 'System Architect',
        'prereqs': 'Salesforce Administrator + Platform Developer I (both active)',
        'domains': [
            ('Governance and Lifecycle Management', '23%'),
            ('Identity and Access Management', '27%'),
            ('Integration', '27%'),
            ('Mobile', '8%'),
            ('Platform', '15%'),
        ],
        'questions': 60, 'time': '120 min', 'pass_score': '63%',
        'salary': '$150,000–$185,000',
        'difficulty': 'Advanced — focuses on org strategy, integration patterns, and identity. Expect deep SSO and OAuth knowledge.',
        'study_weeks': '8–12',
        'faq': [
            ('What does the System Architect exam test?',
             'System Architect tests integration patterns (REST/SOAP/Platform Events/CDC), identity and SSO (OAuth, SAML, Named Credentials), Salesforce DX and release management, and mobile strategy.'),
            ('What prerequisites are needed for System Architect?',
             'No formal prerequisites, but in practice you need Salesforce Administrator and Platform Developer I active. Most candidates also hold App Builder before attempting System Architect.'),
            ('What is the passing score for System Architect?',
             'The passing score is 63% — slightly lower than most Salesforce exams at 65%, reflecting the exam difficulty.'),
            ('How is System Architect different from Integration Architect?',
             'System Architect is broader — it covers integration, identity, and platform governance. Integration Architect goes deeper specifically into integration patterns, middleware, and API design. System Architect is required as part of the CTA path; Integration Architect is an optional add-on.'),
        ],
        'related': [
            ('Application Architect', f'{BASE}/p/salesforce-certified-application.html'),
            ('Integration Architect', f'{BASE}/p/salesforce-integration-architect-exam.html'),
            ('Identity & Access Management Architect', f'{BASE}/p/salesforce-identity-access-management.html'),
            ('Development Lifecycle & Deployment Architect', f'{BASE}/p/salesforce-development-lifecycle.html'),
        ],
    },
    'salesforce-certified-tableau-architect.html': {
        'name': 'Tableau Architect',
        'prereqs': 'Tableau Desktop Specialist + Tableau Certified Data Analyst (both active)',
        'domains': [
            ('Solution Design', '30%'),
            ('Data Connectivity and Data Preparation', '16%'),
            ('Performance Optimization', '20%'),
            ('Security and User Management', '14%'),
            ('Deployment and Administration', '20%'),
        ],
        'questions': 60, 'time': '120 min', 'pass_score': '65%',
        'salary': '$155,000–$190,000',
        'difficulty': 'Advanced — the highest Tableau credential. Requires deep knowledge of extract/live connections, performance tuning, and enterprise Tableau Server/Cloud governance.',
        'study_weeks': '10–14',
        'faq': [
            ('What prerequisites are required for Tableau Architect?',
             'You must hold both Tableau Desktop Specialist and Tableau Certified Data Analyst credentials. Tableau Architect is the capstone of the Tableau certification track.'),
            ('What topics does Tableau Architect exam cover?',
             'Solution design for enterprise analytics, performance optimization (extract strategies, caching, query optimisation), data connectivity (live vs extract, data blending), Tableau Server/Cloud governance, and security implementation.'),
            ('How hard is the Tableau Architect exam?',
             'Very hard — pass rates are lower than most Salesforce exams. You need extensive hands-on Tableau Server administration experience, not just analyst skills. Most candidates with 2+ years of enterprise Tableau admin pass comfortably.'),
            ('What is the salary for a Tableau Architect?',
             'Tableau Architects typically earn $155,000–$190,000 in the US, with the highest salaries in financial services and consulting firms deploying enterprise analytics platforms.'),
        ],
        'related': [
            ('Tableau Consultant', f'{BASE}/p/salesforce-certified-tableau-consultant.html'),
            ('Tableau Data Analyst', f'{BASE}/p/salesforce-certified-tableau-data.html'),
            ('Tableau Desktop Foundations', f'{BASE}/p/salesforce-certified-tableau-desktop.html'),
            ('Tableau Server Administrator', f'{BASE}/p/salesforce-certified-tableau-server.html'),
        ],
    },
    'salesforce-certified-mulesoft-platform.html': {
        'name': 'MuleSoft Platform Architect I',
        'prereqs': 'MuleSoft Developer I (active)',
        'domains': [
            ('Architect Integration Solutions', '35%'),
            ('Runtime Manager and CloudHub', '16%'),
            ('Identify Anypoint Platform Components', '13%'),
            ('Design APIs', '17%'),
            ('Manage APIs', '19%'),
        ],
        'questions': 60, 'time': '120 min', 'pass_score': '70%',
        'salary': '$150,000–$185,000',
        'difficulty': 'Advanced — 70% passing score (higher than most Salesforce exams). Focuses on API-led connectivity, RAML design, and CloudHub architecture.',
        'study_weeks': '10–14',
        'faq': [
            ('What is API-led connectivity and why is it on the MuleSoft Platform Architect exam?',
             'API-led connectivity is MuleSoft\'s architectural approach: Experience APIs (consumer-facing), Process APIs (orchestration), and System APIs (back-end integration). It\'s the core design pattern tested throughout the exam.'),
            ('What is the passing score for MuleSoft Platform Architect I?',
             'The passing score is 70% — higher than the standard 65% for most Salesforce exams, reflecting the advanced nature of the credential.'),
            ('Do I need MuleSoft Developer I before attempting Platform Architect I?',
             'Yes — MuleSoft Developer I is a prerequisite. You should also have significant hands-on experience designing integration architectures before sitting this exam.'),
            ('What is the difference between MuleSoft Platform Architect I and Platform Integration Architect?',
             'Platform Architect I focuses on designing and implementing the Anypoint Platform architecture. Platform Integration Architect (the more advanced credential) focuses on evaluating and selecting integration solutions at an enterprise scale across multiple systems and vendors.'),
        ],
        'related': [
            ('MuleSoft Developer I', f'{BASE}/p/salesforce-mulesoft-developer-exam.html'),
            ('MuleSoft Developer II', f'{BASE}/p/salesforce-mulesoft-developer-ii-exam.html'),
            ('MuleSoft Platform Integration Architect', f'{BASE}/p/salesforce-certified-mulesoft-platform_01448473433.html'),
            ('Integration Architect', f'{BASE}/p/salesforce-integration-architect-exam.html'),
        ],
    },
    'salesforce-certified-mulesoft-platform_01448473433.html': {
        'name': 'MuleSoft Platform Integration Architect',
        'prereqs': 'MuleSoft Platform Architect I (active)',
        'domains': [
            ('Evaluate and Select Integration Technology', '22%'),
            ('Design Integration Solutions', '38%'),
            ('Implement Integration Solutions', '22%'),
            ('Govern and Monitor Integration Solutions', '18%'),
        ],
        'questions': 60, 'time': '120 min', 'pass_score': '68%',
        'salary': '$165,000–$200,000',
        'difficulty': 'Expert — the most advanced MuleSoft credential. Requires enterprise-level integration architecture experience across multiple platforms and vendors.',
        'study_weeks': '12–16',
        'faq': [
            ('What is the MuleSoft Platform Integration Architect certification?',
             'The Platform Integration Architect is MuleSoft\'s highest-level credential, validating ability to design and govern enterprise-wide integration strategies, evaluate middleware platforms, and lead integration CoEs (Centres of Excellence).'),
            ('What prerequisites are required for MuleSoft Platform Integration Architect?',
             'MuleSoft Platform Architect I must be active before attempting this exam. Most successful candidates also hold MuleSoft Developer II.'),
            ('How is Platform Integration Architect different from Platform Architect I?',
             'Platform Architect I focuses on Anypoint Platform technical implementation. Platform Integration Architect tests broader skills: vendor evaluation, enterprise integration governance, multi-platform strategy, and leading integration teams.'),
            ('What salary can a MuleSoft Platform Integration Architect expect?',
             'This is among the highest-paid Salesforce credentials. Professionals typically earn $165,000–$200,000+ in the US, with the highest compensation in investment banking, insurance, and large enterprise consulting.'),
        ],
        'related': [
            ('MuleSoft Platform Architect I', f'{BASE}/p/salesforce-certified-mulesoft-platform.html'),
            ('MuleSoft Developer II', f'{BASE}/p/salesforce-mulesoft-developer-ii-exam.html'),
            ('MuleSoft Integration Foundations', f'{BASE}/p/salesforce-certified-mulesoft.html'),
            ('Integration Architect', f'{BASE}/p/salesforce-integration-architect-exam.html'),
        ],
    },
    'salesforce-certified-mulesoft.html': {
        'name': 'MuleSoft Integration Foundations (Accredited)',
        'prereqs': 'None — entry-level MuleSoft credential',
        'domains': [
            ('API-led Connectivity and Anypoint Platform', '30%'),
            ('Designing APIs with RAML', '25%'),
            ('Building Integrations with Anypoint Studio', '25%'),
            ('Deploying and Managing APIs', '20%'),
        ],
        'questions': 45, 'time': '60 min', 'pass_score': '65%',
        'salary': '$115,000–$145,000',
        'difficulty': 'Beginner — the entry point for MuleSoft credentials. Ideal for Salesforce professionals who work with integration projects.',
        'study_weeks': '3–5',
        'faq': [
            ('Is MuleSoft Integration Foundations a good starting point?',
             'Yes — it\'s the ideal first MuleSoft credential for Salesforce administrators, developers, and consultants who encounter integration requirements. It validates foundational knowledge without requiring hands-on Anypoint Studio experience.'),
            ('What is the difference between MuleSoft Integration Foundations and MuleSoft Developer I?',
             'Integration Foundations is a shorter, conceptual Accredited Professional credential (45 questions, 60 min). MuleSoft Developer I is a full Salesforce certification requiring hands-on Anypoint Studio and Mule 4 development skills.'),
            ('What topics are tested in MuleSoft Integration Foundations?',
             'API-led connectivity concepts, Anypoint Platform components, basic RAML API design, integration building blocks, and deployment concepts on CloudHub.'),
            ('Can I go directly to MuleSoft Developer I without Integration Foundations?',
             'Yes — there are no formal prerequisites for MuleSoft Developer I. However, completing Integration Foundations first gives you a solid conceptual foundation that makes the Developer I path much easier.'),
        ],
        'related': [
            ('MuleSoft Developer I', f'{BASE}/p/salesforce-mulesoft-developer-exam.html'),
            ('MuleSoft Catalyst Consultant', f'{BASE}/p/salesforce-certified-mulesoft-catalyst.html'),
            ('MuleSoft Platform Architect I', f'{BASE}/p/salesforce-certified-mulesoft-platform.html'),
            ('Integration Architect', f'{BASE}/p/salesforce-integration-architect-exam.html'),
        ],
    },
    'salesforce-certified-mulesoft-catalyst.html': {
        'name': 'MuleSoft Catalyst Consultant',
        'prereqs': 'None — but Salesforce consulting experience recommended',
        'domains': [
            ('Accelerate Adoption', '28%'),
            ('Establish Integration Best Practices', '25%'),
            ('Enable Integration Outcomes', '22%'),
            ('Govern Integration Strategy', '25%'),
        ],
        'questions': 60, 'time': '105 min', 'pass_score': '65%',
        'salary': '$130,000–$165,000',
        'difficulty': 'Intermediate — focuses on MuleSoft Catalyst methodology and integration CoE governance rather than hands-on technical development.',
        'study_weeks': '4–6',
        'faq': [
            ('What is the MuleSoft Catalyst methodology?',
             'Catalyst is MuleSoft\'s framework for accelerating API-led connectivity adoption within enterprises. It defines how to establish integration Centres of Excellence (CoEs), run playbooks, and measure integration ROI — all tested on this exam.'),
            ('Is MuleSoft Catalyst Consultant technical or business-focused?',
             'Primarily business/methodology-focused. It tests how to run integration programmes, work with stakeholders, measure outcomes, and govern API portfolios — not how to write Mule flows. Consultants and programme managers are the primary audience.'),
            ('What is the difference between MuleSoft Catalyst Consultant and MuleSoft Developer I?',
             'Catalyst Consultant is a methodology/governance credential. Developer I is a hands-on technical credential requiring Anypoint Studio skills. They complement each other — technical teams get Developer I, programme leads get Catalyst.'),
            ('How long should I study for MuleSoft Catalyst Consultant?',
             'Most candidates with consulting experience spend 4–6 weeks. Study the official Catalyst Methodology Trailmix, the MuleSoft Catalyst book, and review the CoE playbooks available on Trailhead.'),
        ],
        'related': [
            ('MuleSoft Integration Foundations', f'{BASE}/p/salesforce-certified-mulesoft.html'),
            ('MuleSoft Developer I', f'{BASE}/p/salesforce-mulesoft-developer-exam.html'),
            ('MuleSoft Platform Architect I', f'{BASE}/p/salesforce-certified-mulesoft-platform.html'),
            ('Salesforce Consultant Track', f'{BASE}/p/salesforce-consultant-certifications.html'),
        ],
    },
    'salesforce-certified-tableau-consultant.html': {
        'name': 'Tableau Consultant',
        'prereqs': 'Tableau Desktop Certified Associate (or equivalent experience)',
        'domains': [
            ('Designing End-to-End Solutions', '25%'),
            ('Connecting to and Preparing Data', '15%'),
            ('Data Analysis and Creating Charts', '20%'),
            ('Troubleshooting', '15%'),
            ('Building Effective Dashboards', '25%'),
        ],
        'questions': 60, 'time': '120 min', 'pass_score': '65%',
        'salary': '$125,000–$160,000',
        'difficulty': 'Intermediate to Advanced — tests practical Tableau skills in a consulting context, including requirements gathering, data preparation, and dashboard design for clients.',
        'study_weeks': '6–8',
        'faq': [
            ('What does the Tableau Consultant exam test?',
             'End-to-end analytics solution design, data source connectivity (live vs extract), calculated fields and LOD expressions, dashboard design best practices, troubleshooting performance issues, and working with clients to translate business requirements into Tableau dashboards.'),
            ('Is Tableau Consultant harder than Tableau Data Analyst?',
             'Yes — Tableau Consultant is more advanced and requires consulting experience. Data Analyst focuses on individual analysis skills; Consultant adds solution design, requirements translation, and enterprise deployment considerations.'),
            ('What Tableau Consultant skills are most important to study?',
             'LOD (Level of Detail) expressions, table calculations, data blending vs joins, dashboard performance optimisation, Tableau Server/Cloud publishing, and row-level security. These topics have the highest exam weighting.'),
            ('What is the career path after Tableau Consultant?',
             'The natural progression is Tableau Architect — the highest Tableau credential. Many Tableau Consultants also pursue Salesforce CRM Analytics & Einstein Discovery Consultant to expand their analytics portfolio.'),
        ],
        'related': [
            ('Tableau Architect', f'{BASE}/p/salesforce-certified-tableau-architect.html'),
            ('Tableau Data Analyst', f'{BASE}/p/salesforce-certified-tableau-data.html'),
            ('Tableau Server Administrator', f'{BASE}/p/salesforce-certified-tableau-server.html'),
            ('CRM Analytics & Einstein Discovery Consultant', f'{BASE}/p/salesforce-certified-crm-analytics-and.html'),
        ],
    },
}

def make_unique_block(data):
    domains_rows = ''.join(
        f'<tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">{d}</td>'
        f'<td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;font-weight:700;text-align:center;">{w}</td></tr>'
        for d, w in data['domains']
    )
    related_links = ' · '.join(
        f'<a href="{url}" style="color:#1e4db7;">{name}</a>'
        for name, url in data['related']
    )
    faq_html = ''
    faq_schema_items = []
    for q, a in data['faq']:
        faq_html += f'''
  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">{q}</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">{a}</p>
  </div>'''
        faq_schema_items.append(f'''    {{"@type":"Question","name":"{q}","acceptedAnswer":{{"@type":"Answer","text":"{a}"}}}}''')

    return f'''
<div style="margin:24px 0;padding:20px 24px;background:#eff6ff;border-radius:12px;border:1px solid #bfdbfe;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;margin:0 0 10px;">Exam Quick Facts — {data["name"]}</h2>
  <div style="display:flex;flex-wrap:wrap;gap:10px;font-size:0.85rem;">
    <span style="background:#fff;border:1px solid #bfdbfe;border-radius:6px;padding:5px 12px;color:#1e3a8a;"><strong>Questions:</strong> {data["questions"]}</span>
    <span style="background:#fff;border:1px solid #bfdbfe;border-radius:6px;padding:5px 12px;color:#1e3a8a;"><strong>Duration:</strong> {data["time"]}</span>
    <span style="background:#fff;border:1px solid #bfdbfe;border-radius:6px;padding:5px 12px;color:#1e3a8a;"><strong>Passing Score:</strong> {data["pass_score"]}</span>
    <span style="background:#fff;border:1px solid #bfdbfe;border-radius:6px;padding:5px 12px;color:#1e3a8a;"><strong>Study Time:</strong> {data["study_weeks"]} weeks</span>
    <span style="background:#fff;border:1px solid #bfdbfe;border-radius:6px;padding:5px 12px;color:#1e3a8a;"><strong>Salary Range:</strong> {data["salary"]}</span>
  </div>
  <p style="font-size:0.85rem;color:#475569;margin:10px 0 0;"><strong>Prerequisites:</strong> {data["prereqs"]}</p>
  <p style="font-size:0.85rem;color:#475569;margin:6px 0 0;"><strong>Difficulty:</strong> {data["difficulty"]}</p>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 12px;">Exam Domain Breakdown</h2>
  <div style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
      <tr>
        <th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:left;">Domain</th>
        <th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:center;">Weight</th>
      </tr>
      {domains_rows}
    </table>
  </div>
</div>

<div style="margin:28px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 16px;">Frequently Asked Questions — {data["name"]}</h2>
  {faq_html}
</div>

<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
{chr(10).join(faq_schema_items)}
]}}
</script>

<div style="margin-top:20px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;font-size:0.82rem;">
  <strong style="color:#1e3a8a;">Related Certifications:</strong> {related_links}
</div>
'''

# Fetch page index
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

for slug, data in CERT_DATA.items():
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}'); continue

    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']
    title   = full['title']
    print(f'\n── {data["name"]} ({slug}) ──')
    print(f'   Current size: {len(content):,} chars')

    # Remove old generic FAQ block (to replace with cert-specific one)
    old_faq_pat = re.compile(
        r'\n?<div[^>]*margin:28px[^>]*>.*?<h2[^>]*>Frequently Asked Questions</h2>.*?</script>',
        re.DOTALL
    )
    content_clean = old_faq_pat.sub('', content)

    # Remove old generic internal links block if present
    old_il_pat = re.compile(
        r'\n?<div[^>]*>.*?<strong[^>]*>Related (Cert|Salesforce)[^<]*</strong>.*?</div>',
        re.DOTALL
    )
    content_clean = old_il_pat.sub('', content_clean)

    # Append new cert-specific content block
    unique_block = make_unique_block(data)
    content_new = content_clean.rstrip() + '\n' + unique_block

    print(f'   New size: {len(content_new):,} chars  (+{len(content_new)-len(content):,})')

    service.pages().update(
        blogId=BLOG_ID, pageId=pg['id'],
        body={'title': title, 'content': content_new}
    ).execute()
    print(f'   ✅ Pushed')

print('\nUnique content fix complete.')
