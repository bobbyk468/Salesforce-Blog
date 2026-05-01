"""Update all blog POST titles: fix 2025→2026, standardize format."""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# post_id → new title
TITLE_MAP = {
    '6613572262654180213': 'Salesforce OmniStudio Developer Exam Guide 2026 (Plat-Dev-210) | Domains & Practice Questions',
    '3815062721549249357': 'Salesforce MuleSoft Developer II Exam Guide 2026 (Mule-Dev-301) | APIs, Security & DevOps',
    '2415688183584858589': 'Salesforce CPQ Specialist Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    '8527114969170342380': 'Salesforce Certification Guide 2026 – Comprehensive Study Resources & Practice Exams',
    '7706651865309334691': 'Free Salesforce Certifications 2026 – Complete Guide to No-Cost Entry-Level Exams',
    '3606123443812901836': 'Salesforce Industry & Data Cloud Certifications 2026 – Complete Guide',
    '1069173791412779019': 'Salesforce AI Specialist Exam Guide 2026 | Einstein AI, Domains & Practice Questions',
    '5417988818367522189': 'Salesforce AI Associate Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    '2842258009455631144': 'Salesforce Sales Professional Exam Guide 2026 | Practice Questions & Study Tips',
    '2998983574854219095': 'Salesforce Platform App Builder Exam Guide 2026 (CRT-402) | Domains & Practice Questions',
    '4713659893781995136': 'Salesforce Marketing Cloud Email Specialist Exam Guide 2026 | Domains & Practice Questions',
    '1091984658019558390': 'Salesforce Slack Administrator Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    '6722881182262973472': 'Salesforce Platform Developer II Exam Guide 2026 (PDII) | Domains & Practice Questions',
    '1749231610973314774': 'Salesforce Platform Developer I Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    '5419842979846657540': 'Salesforce Platform Developer Exam Guide 2026 | Syllabus, Domains & Practice Questions',
    '2356368024738072700': 'Salesforce Platform App Builder Exam Guide 2026 | Syllabus & Practice Questions',
    '2076948721106767855': 'Salesforce Marketing Cloud Engagement Administrator Exam Guide 2026 | Objectives & Practice Questions',
    '4262143577650094717': 'Salesforce Marketing Cloud Administrator Exam Guide 2026 | Domains & Practice Questions',
    '248528944356608287': 'Salesforce Slack Consultant Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    '4958928701146343608': 'Salesforce Platform Foundations Exam Guide 2026 | Practice Questions & Study Tips',
    '5695919855068521985': 'Salesforce Marketing Cloud Engagement Consultant Exam Guide 2026 | Practice Questions',
    '4010297332420118645': 'Salesforce CPQ Specialist Exam Guide 2026 | Practice Questions & Study Tips',
    '3818129847085227027': 'Salesforce Administrator Exam Guide 2026 | Practice Questions & Study Tips',
    '603136176164512400': 'Salesforce Business Analyst Exam Guide 2026 | Practice Questions & Study Tips',
    '3600517472016601172': 'Salesforce AI Specialist Exam Guide 2026 | Practice Questions & Study Tips',
    '8535702752159892044': 'Complete Salesforce Certification Roadmap 2026 – Master Guide to All 85 Certifications',
    '6218542506880072652': 'Salesforce Specialized Cloud Certifications 2026 – Complete Guide',
    '2812898833000518334': 'Salesforce Education & Nonprofit Cloud Certifications 2026 | Exam Guide',
    '1590542092998334761': 'Salesforce JavaScript & Specialized Developer Certifications 2026 – Complete Guide',
    '7890447600419356653': 'All Salesforce Certifications 2026 | Complete Guide to All 85 Certs by Track',
    '317995390131749621':  'Salesforce Architect Certification Paths 2026 – Which Track to Pursue First',
    '1193365368754480374': 'Advanced Salesforce Certifications Guide 2026 – Winter \'26 Expert Track',
    '4234233293728808992': 'Sales Cloud vs Service Cloud Consultant Certification 2026 – Full Comparison',
    '752626189679170960':  'Salesforce Certification Prerequisites & Career Pathways 2026 – Complete Guide',
}

posts = service.posts().list(blogId=BLOG_ID, maxResults=200,
    fields='items(id,title)').execute().get('items', [])
id_to_title = {p['id']: p['title'] for p in posts}

print('=== POST TITLE FIXES ===\n')
updated = skipped = 0
for post_id, new_title in TITLE_MAP.items():
    old = id_to_title.get(post_id, '')
    if old == new_title:
        print(f'  ✓ Already: {post_id}')
        skipped += 1
        continue
    try:
        service.posts().patch(blogId=BLOG_ID, postId=post_id,
            body={'title': new_title}).execute()
        print(f'  ↑ {post_id[:8]}… OLD: {old[:60]}')
        print(f'           NEW: {new_title[:60]}')
        updated += 1
        time.sleep(0.4)
    except Exception as e:
        print(f'  ✗ Error {post_id}: {e}')
        time.sleep(1)

print(f'\n=== Done. {updated} updated, {skipped} already correct ===')
