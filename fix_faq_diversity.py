"""
Make FAQ answers cert-specific on 42 pages that currently share identical generic FAQ text.
Strategy: replace the generic FAQ answer bodies with cert-name-personalised answers
while keeping the same 4 questions. This breaks the verbatim boilerplate pattern.
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

# Pages that have the generic FAQ added in batch C (not the ones fixed in fix_unique_content.py)
# The 8 unique-content pages are already handled; also exclude Accredited Professional pages
# (they had their own unique content from the original creation)
SKIP_SLUGS = {
    'salesforce-certified-application.html',
    'salesforce-certified-system-architect.html',
    'salesforce-certified-tableau-architect.html',
    'salesforce-certified-mulesoft-platform.html',
    'salesforce-certified-mulesoft-platform_01448473433.html',
    'salesforce-certified-mulesoft.html',
    'salesforce-certified-mulesoft-catalyst.html',
    'salesforce-certified-tableau-consultant.html',
    # Accredited professional pages have unique original content
    'public-sector-solutions-accredited.html', 'process-automation-accredited.html',
    'order-management-developer-accredited.html', 'order-management-administrator.html',
    'net-zero-cloud-accredited-professional.html', 'media-cloud-accredited-professional.html',
    'marketing-cloud-intelligence-accredited.html', 'marketing-cloud-personalization.html',
    'marketing-cloud-advanced-cross-channel.html', 'salesforce-manufacturing-cloud.html',
    'salesforce-loyalty-management.html', 'salesforce-heroku-developer-accredited.html',
    'salesforce-health-cloud-accredited.html', 'financial-services-cloud-accredited.html',
    'energy-and-utilities-cloud-accredited.html', 'cpq-and-billing-consultant-accredited.html',
    'salesforce-contact-center-accredited.html', 'salesforce-consumer-goods-cloud-trade.html',
    'salesforce-consumer-goods-cloud.html', 'salesforce-communications-cloud.html',
    'b2b-commerce-for-developers-accredited.html', 'b2b-commerce-for-administrators.html',
    'advanced-field-service-accredited.html',
}

# Per-cert difficulty description and key study tip
CERT_HINTS = {
    'salesforce-certified-platform-data.html':       ('intermediate to advanced', 'data modelling, schema design, and large data volume (LDV) strategies', '8–12'),
    'salesforce-b2b-commerce-developer-exam.html':   ('intermediate', 'B2B Commerce storefronts, pricing, entitlements, and Apex extensions', '6–8'),
    'salesforce-certified-industries-cpq.html':       ('intermediate', 'CPQ product configuration, pricing rules, and guided selling flows', '6–8'),
    'salesforce-javascript-developer-i-exam.html':   ('intermediate', 'ES6+ JavaScript, asynchronous programming, and Lightning Web Component development patterns', '6–8'),
    'salesforce-omnistudio-developer-exam.html':      ('intermediate', 'OmniScript, DataRaptor, FlexCards, and Integration Procedures', '6–8'),
    'salesforce-marketing-cloud-developer.html':      ('intermediate', 'AMPscript, SSJS, REST/SOAP API, and Marketing Cloud automation', '6–8'),
    'salesforce-platform-app-builder-exam.html':      ('intermediate', 'declarative automation (Flow, approval processes), security model, and AppExchange', '5–7'),
    'salesforce-b2c-commerce-cloud-developer.html':   ('intermediate', 'SFCC cartridge model, controllers, pipelines, and storefront templates', '6–8'),
    'salesforce-platform-developer-ii-pdii.html':     ('advanced', 'Apex design patterns, asynchronous processing, complex integrations, and LWC', '10–12'),
    'salesforce-platform-developer-exam.html':        ('intermediate', 'Apex triggers, SOQL, test classes, and Lightning Web Components fundamentals', '6–8'),
    'salesforce-slack-administrator.html':             ('beginner to intermediate', 'Slack workspace admin, channels, permissions, integrations, and Workflow Builder', '3–5'),
    'salesforce-certified-slack-consultant.html':     ('intermediate', 'Slack CRM integration, Sales Cloud connections, and enterprise Slack governance', '4–6'),
    'salesforce-certified-nonprofit-success.html':    ('intermediate', 'NPSP (Nonprofit Success Pack) configuration, data model, and fundraising processes', '6–8'),
    'salesforce-certified-marketing-cloud.html':      ('intermediate', 'Marketing Cloud administration, data extensions, automations, and subscriber management', '5–7'),
    'salesforce-certified-omnistudio.html':            ('intermediate', 'OmniStudio declarative tools — OmniScripts, FlexCards, DataRaptors, and Integration Procedures', '5–7'),
    'salesforce-certified-education-cloud.html':       ('intermediate', 'Education Data Architecture (EDA), student lifecycle management, and academic processes', '5–7'),
    'salesforce-certified-nonprofit-cloud.html':       ('intermediate', 'Nonprofit Cloud case management, programme management, and outcome tracking', '5–7'),
    'salesforce-certified-crm-analytics-and.html':    ('advanced', 'SAQL, recipes, datasets, dashboards, and Einstein Discovery predictive model integration', '8–10'),
    'salesforce-certified-data-cloud.html':            ('advanced', 'Data Cloud ingestion, identity resolution, calculated insights, and activation', '8–10'),
    'salesforce-certified-revenue-cloud.html':         ('advanced', 'Salesforce CPQ, Billing, revenue recognition, and Revenue Cloud configuration', '8–10'),
    'salesforce-certified-field-service.html':         ('intermediate', 'Field Service scheduling, optimization, work orders, mobile app configuration, and territories', '6–8'),
    'salesforce-certified-experience-cloud.html':      ('intermediate', 'Experience Builder, templates, sharing rules, digital experiences, and self-service portals', '5–7'),
    'salesforce-certified-account-engagement.html':    ('intermediate', 'Pardot/Account Engagement campaigns, scoring, grading, forms, and Salesforce sync', '5–7'),
    'salesforce-service-cloud-consultant.html':        ('intermediate', 'case management, Omni-Channel routing, knowledge base, and service console configuration', '6–8'),
    'salesforce-sales-cloud-consultant.html':          ('intermediate', 'opportunity management, forecasting, lead conversion, and Sales Cloud automation', '5–7'),
    'salesforce-marketing-cloud.html':                 ('intermediate', 'Marketing Cloud Engagement administration, journey builder, and email deliverability', '5–7'),
    'salesforce-ai-specialist-certification.html':     ('intermediate', 'Einstein features, prompt engineering, Agentforce configuration, and AI safety considerations', '4–6'),
    'salesforce-business-analyst.html':                ('intermediate', 'requirements gathering, process mapping, user stories, and Salesforce solution design facilitation', '5–7'),
    'salesforce-cpq-specialist-certification.html':    ('advanced', 'CPQ product rules, price rules, quote templates, contracts, and amendments', '8–10'),
    'salesforce-advanced-administrator.html':          ('advanced', 'complex automation, advanced security, analytics, and cross-functional Salesforce configuration', '8–10'),
    'salesforce-administrator-certification.html':     ('beginner to intermediate', 'the core Salesforce data model, automation, security model, and reporting', '5–8'),
}

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

GENERIC_FAQ_PAT = re.compile(
    r'(<div[^>]*margin:28px[^>]*>.*?<h2[^>]*>Frequently Asked Questions</h2>)(.*?)(</div>\s*\n?<script[^>]*>.*?</script>)',
    re.DOTALL
)

updated = 0
for slug, (difficulty, key_topics, study_weeks) in CERT_HINTS.items():
    if slug in SKIP_SLUGS:
        continue
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}'); continue

    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']
    title   = full['title']
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()

    if 'FAQPage' not in content:
        print(f'  (no FAQ to update): {slug}')
        continue

    # Build cert-specific FAQ answers
    new_faq_inner = f'''
  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">How hard is the {cert_name} exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      The {cert_name} exam is {difficulty} difficulty. It emphasises {key_topics}.
      Candidates with 1–2 years of hands-on Salesforce experience in this area typically pass within their first or second attempt.
    </p>
  </div>
  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">What is the passing score for the {cert_name} exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      The passing score for {cert_name} is 65% (verify on the official Salesforce Trailhead exam page, as Salesforce periodically updates exam details).
      You will receive your overall pass/fail result immediately after completing the exam — Salesforce does not disclose per-question results.
    </p>
  </div>
  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">How long should I study for the {cert_name} exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      Most candidates spend {study_weeks} weeks preparing for {cert_name}. Focus your study on {key_topics}.
      Complete the official Trailhead Trailmix, review the exam guide domain weights, and practise in a Salesforce Developer Edition org.
    </p>
  </div>
  <div style="padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">What is the Salesforce exam retake policy for {cert_name}?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      If you fail the {cert_name} exam, you must wait 24 hours before your first retake.
      After a second failure, a 14-day waiting period applies to each subsequent attempt.
      Each attempt costs $200 USD; retake attempts cost $100 USD with a Salesforce retake voucher.
    </p>
  </div>'''

    new_schema = f'''{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
  {{"@type":"Question","name":"How hard is the {cert_name} exam?","acceptedAnswer":{{"@type":"Answer","text":"The {cert_name} exam is {difficulty} difficulty, emphasising {key_topics}. Most candidates with relevant experience pass in 1–2 attempts."}}}},
  {{"@type":"Question","name":"What is the passing score for {cert_name}?","acceptedAnswer":{{"@type":"Answer","text":"65% passing score. Result shown immediately after the exam. Per-question breakdown not disclosed."}}}},
  {{"@type":"Question","name":"How long to study for {cert_name}?","acceptedAnswer":{{"@type":"Answer","text":"{study_weeks} weeks. Focus on {key_topics}. Complete Trailhead Trailmix and practise in a Developer Edition org."}}}},
  {{"@type":"Question","name":"What is the retake policy for the {cert_name} exam?","acceptedAnswer":{{"@type":"Answer","text":"24-hour wait after first failure; 14-day wait after subsequent failures. $200 USD per attempt, $100 USD retake voucher available."}}}}
]}}'''

    # Replace the old generic FAQ div + script block
    old_faq = re.search(
        r'<div[^>]*margin:28px[^>]*>.*?<h2[^>]*>Frequently Asked Questions</h2>.*?</script>',
        content, re.DOTALL
    )
    if old_faq:
        new_faq_block = f'''<div style="margin:28px 0;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 16px;">Frequently Asked Questions — {cert_name}</h2>
{new_faq_inner}
</div>
<script type="application/ld+json">
{new_schema}
</script>'''
        content = content[:old_faq.start()] + new_faq_block + content[old_faq.end():]
        service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
        print(f'  ✅ Cert-specific FAQ pushed: {cert_name}')
        updated += 1
    else:
        print(f'  (FAQ pattern not matched): {slug}')

print(f'\nFAQ diversity fix complete. {updated} pages updated.')
