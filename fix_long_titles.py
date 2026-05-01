"""
Fix titles that are too long (>60 chars). Matches by URL slug.
Always includes content in update to avoid content wipe.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

# URL slug -> new title (≤60 chars)
TITLE_MAP = {
    'salesforce-marketing-cloud-engagement_22':
        'MC Engagement Consultant Exam Guide 2026',
    'order-management-administrator':
        'Order Management Administrator AP Exam Guide 2026',
    'energy-and-utilities-cloud-accredited':
        'Energy & Utilities Cloud AP Exam Guide 2026',
    'complete-salesforce-administrator':
        'Salesforce Certification Guide 2025',
    'cpq-and-billing-consultant-accredited':
        'CPQ and Billing Consultant AP Exam Guide 2026',
    'marketing-cloud-administrator':
        'Salesforce MC Admin Certification Exam Guide 2026',
    'salesforce-consumer-goods-cloud-trade':
        'Consumer Goods Cloud TPM AP Exam Guide 2026',
    'salesforce-loyalty-management':
        'Salesforce Loyalty Management AP Exam Guide 2026',
    'salesforce-certified-account-engagement':
        'Salesforce Account Engagement Consultant Exam 2026',
    'salesforce-heroku-developer-accredited':
        'Salesforce Heroku Developer AP Exam Guide 2026',
    'salesforce-marketing-cloud-engagement_97':
        'Salesforce MC Engagement Developer Exam Guide 2026',
    'salesforce-marketing-cloud-account':
        'Salesforce MC Account Engagement Consultant 2026',
    'which-salesforce-certification-should-i':
        'Which Salesforce Certification to Get First? 2026',
    'salesforce-marketing-cloud-engagement':
        'MC Engagement Administrator Exam Guide 2026',
    'salesforce-certification-failed-retake':
        'Salesforce Exam Retake Policy & Recovery Plan 2026',
    'media-cloud-accredited-professional':
        'Salesforce Media Cloud AP Exam Guide 2026',
    'order-management-developer-accredited':
        'Order Management Developer AP Exam Guide 2026',
    'salesforce-certified-crm-analytics-and':
        'Salesforce CRM Analytics & Einstein Consultant 2026',
    'financial-services-cloud-accredited':
        'Financial Services Cloud AP Exam Guide 2026',
    'salesforce-contact-center-accredited':
        'Salesforce Contact Center AP Exam Guide 2026',
    'salesforce-marketing-cloud-developer':
        'Salesforce MC Developer Exam Guide 2026 (MCE-Dev-201)',
    'b2b-commerce-for-developers-accredited':
        'B2B Commerce for Developers AP Exam Guide 2026',
    'b2b-commerce-for-administrators':
        'B2B Commerce for Administrators AP Exam Guide 2026',
    'salesforce-communications-cloud':
        'Salesforce Communications Cloud AP Exam Guide 2026',
    'salesforce-marketing-cloud-account_22':
        'Salesforce MC Account Engagement Specialist 2026',
    'salesforce-identity-access-management':
        'Salesforce Identity & Access Management Architect 2026',
    'salesforce-industry-data-cloud':
        'Salesforce Industry & Data Cloud Certifications 2025',
    'marketing-cloud-personalization':
        'Marketing Cloud Personalization AP Exam Guide 2026',
    'salesforce-manufacturing-cloud':
        'Salesforce Manufacturing Cloud AP Exam Guide 2026',
    'salesforce-consumer-goods-cloud':
        'Salesforce Consumer Goods Cloud AP Exam Guide 2026',
    'marketing-cloud-intelligence-accredited':
        'Marketing Cloud Intelligence AP Exam Guide 2026',
    'salesforce-mulesoft-developer-ii-exam':
        'Salesforce MuleSoft Developer II Exam Guide 2026',
    'salesforce-omnistudio-developer-exam':
        'Salesforce OmniStudio Developer Exam Guide 2026',
    'salesforce-mulesoft-hyperautomation':
        'MuleSoft Hyperautomation Developer Exam Guide 2026',
    'salesforce-b2c-commerce-cloud-developer':
        'Salesforce B2C Commerce Cloud Developer Exam 2026',
    'salesforce-development-lifecycle':
        'Salesforce Development Lifecycle Architect Exam 2026',
    'advanced-field-service-accredited':
        'Advanced Field Service AP Exam Guide 2026',
    'marketing-cloud-advanced-cross-channel':
        'MC Advanced Cross-Channel AP Exam Guide 2026',
    'salesforce-health-cloud-accredited':
        'Salesforce Health Cloud AP Exam Guide 2026',
    'salesforce-certified-marketing-cloud_01694014658':
        'Salesforce MC Engagement Foundations Exam Guide 2026',
    'salesforce-certified-mulesoft-platform_01448473433':
        'MuleSoft Platform Integration Architect Exam 2026',
    'public-sector-solutions-accredited':
        'Public Sector Solutions AP Exam Guide 2026',
    'salesforce-certified-marketing-cloud':
        'Salesforce MC Engagement Consultant Exam Guide 2026',
    'salesforce-marketing-cloud-cpq':
        'Salesforce MC & CPQ Certifications 2025 Study Guide',
}

# Verify all new titles are ≤60 chars
for slug, title in TITLE_MAP.items():
    if len(title) > 60:
        print(f"WARNING: Title still too long ({len(title)}): {title}")

# Build URL->item map from pages and posts
items = {}  # slug -> {'kind', 'id', 'title', 'content', 'url'}

def extract_slug(url):
    # Extract the last path segment (without .html)
    m = re.search(r'/([^/]+?)(?:\.html)?$', url)
    return m.group(1) if m else None

token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content,url),nextPageToken').execute()
    for p in resp.get('items', []):
        slug = extract_slug(p.get('url', ''))
        if slug:
            items[slug] = {'kind': 'page', 'id': p['id'],
                           'title': p['title'], 'content': p.get('content', ''),
                           'url': p.get('url', '')}
    token = resp.get('nextPageToken')
    if not token:
        break

token = None
while True:
    resp = service.posts().list(blogId=BLOG_ID, pageToken=token,
                                 fields='items(id,title,content,url),nextPageToken').execute()
    for p in resp.get('items', []):
        slug = extract_slug(p.get('url', ''))
        if slug:
            items[slug] = {'kind': 'post', 'id': p['id'],
                           'title': p['title'], 'content': p.get('content', ''),
                           'url': p.get('url', '')}
    token = resp.get('nextPageToken')
    if not token:
        break

print(f"Loaded {len(items)} pages/posts\n")

updated = 0
not_found = []
for slug, new_title in TITLE_MAP.items():
    item = items.get(slug)
    if not item:
        not_found.append(slug)
        print(f"  ⚠️  Not found: {slug}")
        continue

    if item['title'] == new_title:
        print(f"  SKIP (already correct): {new_title}")
        continue

    try:
        body = {'title': new_title, 'content': item['content']}
        if item['kind'] == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=item['id'], body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=item['id'], body=body).execute()
        print(f"  ✅ [{item['kind']}] {item['title'][:55]} → {new_title}")
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f"  ❌ Error: {slug}: {e}")

print(f"\nDone. Updated {updated} titles.")
if not_found:
    print(f"Not found ({len(not_found)}): {not_found}")
