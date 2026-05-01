"""
Add Article + BreadcrumbList JSON-LD schema to all 90 individual cert pages.
These give Google richer structured data signals beyond FAQPage.
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'
ABOUT   = f'{BASE}/p/about-krishnamohan-salesforce.html'
ALL_CERTS_URL = f'{BASE}/2026/03/salesforce-certifications-guide-all.html'
DATE    = '2026-03-14'

HUB_SLUGS = {
    'salesforce-administrator.html','salesforce-developer-certifications.html',
    'salesforce-architect-certifications.html','salesforce-consultant-certifications.html',
    'salesforce-marketer-certifications.html','salesforce-designer-certifications.html',
    'salesforce-accredited-professional.html','salesforce-sales-professional.html',
    'salesforce-certifications-guide-all.html','salesforce-certification-salary-guide.html',
    'which-salesforce-certification-should-i.html','how-long-does-it-take-to-get-salesforce.html',
    'salesforce-certification-failed-retake.html','salesforce-certification-glossary-2025.html',
    'salesforce-certification-sitemap-all.html','about-krishnamohan-salesforce.html',
    'llms.html','llmstxt-salesforce-certifications-guide.html',
    'salesforce-certified-marketing-cloud_01694014658.html',
    'salesforce-certified-platform.html','salesforce-certified-sales-foundations.html',
    'salesforce-cta-certification-path-how.html',
}

def make_schema(title, cert_name, page_url):
    return f'''<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "{title.replace('"', "'")}",
  "description": "{cert_name} exam guide 2026 — domains, practice questions, passing score, and study tips by a Salesforce-certified practitioner.",
  "author": {{
    "@type": "Person",
    "name": "KrishnaMohan",
    "url": "{ABOUT}"
  }},
  "publisher": {{
    "@type": "Organization",
    "name": "Salesforce Certifications Guide",
    "url": "{BASE}"
  }},
  "datePublished": "{DATE}",
  "dateModified": "{DATE}",
  "mainEntityOfPage": {{
    "@type": "WebPage",
    "@id": "{page_url}"
  }}
}}
</script>
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {{"@type": "ListItem", "position": 1, "name": "Home", "item": "{BASE}"}},
    {{"@type": "ListItem", "position": 2, "name": "All Certifications", "item": "{ALL_CERTS_URL}"}},
    {{"@type": "ListItem", "position": 3, "name": "{cert_name}", "item": "{page_url}"}}
  ]
}}
</script>'''

print("Fetching pages...")
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
cert_pages = [p for p in all_pages if p['url'].split('/')[-1] not in HUB_SLUGS]
print(f"Cert pages: {len(cert_pages)}")

updated = skipped = 0
for pg in cert_pages:
    time.sleep(0.18)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content,url').execute()
    content  = full['content']
    title    = full['title']
    page_url = full.get('url', '')
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()
    slug = page_url.split('/')[-1]

    # Skip if Article schema already present
    if '"@type": "Article"' in content or '"@type":"Article"' in content:
        print(f'  — Already has Article schema: {slug}')
        skipped += 1
        continue

    schema_block = make_schema(title, cert_name, page_url)
    # Prepend schema before first <div or at start
    m = re.search(r'(<meta[^>]*>|<div\s)', content, re.I)
    pos = m.start() if m else 0
    content = content[:pos] + schema_block + '\n' + content[pos:]

    service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
    print(f'  ✅ Schema added: {slug}')
    updated += 1

print(f'\nDone. Updated: {updated}  Skipped: {skipped}')
