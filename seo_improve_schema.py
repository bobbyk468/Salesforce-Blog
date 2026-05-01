"""
Add missing schema markup to 16 pages:
- 6 hub pages  → CollectionPage + ItemList + BreadcrumbList
- 4 resource pages → Article + FAQPage + BreadcrumbList
- 2 cert pages missing schema → Article + FAQPage + BreadcrumbList
- 4 remaining non-schema pages (sitemap, llms, about, certifications-guide-all)
"""
import re, json, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

all_pages = []
token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID, fields='items(id,title,url,content),nextPageToken',
                                fetchBodies=True, pageToken=token).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

slug_map = {p['url'].split('/')[-1]: p for p in all_pages}


def extract_cert_links(content):
    """Extract (url, name) pairs from /p/ links in hub page content."""
    links = re.findall(
        r'<a\s[^>]*href="(https?://salesforcesamples\.blogspot\.com/p/[^"]+)"[^>]*>(.*?)</a>',
        content, re.DOTALL)
    seen, result = set(), []
    for href, text in links:
        name = re.sub(r'<[^>]+>', ' ', text)
        name = re.sub(r'\s+', ' ', name).strip()
        # Pull just the cert title portion (remove badge labels)
        for prefix in ['Certified', 'Accredited Professional', 'Foundations', 'CertifiedPrereq Required',
                       'Prereq Required', 'Certified\n', 'Accredited Professional\n']:
            name = name.replace(prefix, '').strip()
        name = re.sub(r'\s+', ' ', name).strip()
        if href not in seen and len(name) > 5 and 'All Certifications' not in name:
            seen.add(href)
            result.append({'@type': 'ListItem', 'position': len(result)+1,
                           'name': name[:80], 'url': href})
    return result


def extract_faqs(content):
    """Extract FAQ Q&A pairs from existing FAQ sections."""
    faqs = []
    # Match <details><summary>Q</summary>A</details> pattern
    detail_blocks = re.findall(
        r'<details[^>]*>.*?<summary[^>]*>(.*?)</summary>(.*?)</details>',
        content, re.DOTALL | re.IGNORECASE)
    for q, a in detail_blocks[:8]:
        q_clean = re.sub(r'<[^>]+>', '', q).strip()
        a_clean = re.sub(r'<[^>]+>', ' ', a).strip()
        a_clean = re.sub(r'\s+', ' ', a_clean)[:500]
        if q_clean and a_clean:
            faqs.append({'@type': 'Question',
                         'name': q_clean,
                         'acceptedAnswer': {'@type': 'Answer', 'text': a_clean}})
    # Fallback: <dt>/<dd> pattern
    if not faqs:
        pairs = re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>', content, re.DOTALL)
        for q, a in pairs[:8]:
            q_clean = re.sub(r'<[^>]+>', '', q).strip()
            a_clean = re.sub(r'<[^>]+>', ' ', a).strip()
            a_clean = re.sub(r'\s+', ' ', a_clean)[:500]
            if q_clean:
                faqs.append({'@type': 'Question',
                             'name': q_clean,
                             'acceptedAnswer': {'@type': 'Answer', 'text': a_clean}})
    return faqs


def make_schema_block(schemas):
    parts = []
    for s in schemas:
        parts.append(f'<script type="application/ld+json">\n{json.dumps(s, indent=2, ensure_ascii=False)}\n</script>')
    return '\n'.join(parts) + '\n'


def insert_schema(content, schema_html):
    """Insert schema before </head> or at very start if no head."""
    if '</head>' in content:
        return content.replace('</head>', schema_html + '</head>', 1)
    return schema_html + content


updated = 0

# ─── HUB PAGES ────────────────────────────────────────────────────────────────
HUB_CONFIGS = {
    'salesforce-administrator.html': {
        'name': 'Salesforce Administrator Certifications',
        'desc': 'All Salesforce Administrator certifications: Admin, Advanced Admin, Platform App Builder, and Agentforce Specialist. Exam guides, domains, and practice questions.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Administrator Track', None)],
    },
    'salesforce-developer-certifications.html': {
        'name': 'Salesforce Developer Certifications',
        'desc': 'All Salesforce Developer certifications: Platform Developer I & II, JavaScript Developer I, and developer-track Accredited Professionals. Exam guides and practice questions.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Developer Track', None)],
    },
    'salesforce-architect-certifications.html': {
        'name': 'Salesforce Architect Certifications',
        'desc': 'All Salesforce Architect certifications: Application Architect, System Architect, CTA, and domain architects. Exam guides, prerequisites, and study tips.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Architect Track', None)],
    },
    'salesforce-consultant-certifications.html': {
        'name': 'Salesforce Consultant Certifications',
        'desc': 'All Salesforce Consultant certifications: Sales Cloud, Service Cloud, Experience Cloud, Field Service, Marketing Cloud, and more. Exam guides and practice questions.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Consultant Track', None)],
    },
    'salesforce-marketer-certifications.html': {
        'name': 'Salesforce Marketer Certifications',
        'desc': 'All Salesforce Marketing Cloud certifications: Email Specialist, Marketing Cloud Admin, Account Engagement Specialist, Consultant, and more.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Marketer Track', None)],
    },
    'salesforce-accredited-professional.html': {
        'name': 'Salesforce Accredited Professional Certifications',
        'desc': 'All Salesforce Accredited Professional credentials covering industry clouds, platform tools, and specialty products. Exam guides and practice questions.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Accredited Professional', None)],
    },
}

print('=== Adding schema to hub pages ===')
for slug, cfg in HUB_CONFIGS.items():
    page = slug_map.get(slug)
    if not page:
        print(f'  NOT FOUND: {slug}'); continue
    if 'application/ld+json' in page['content']:
        print(f'  SKIP (already has schema): {slug}'); continue

    page_url = page['url']
    cert_items = extract_cert_links(page['content'])

    breadcrumb_items = []
    for i, (name, url) in enumerate(cfg['breadcrumb']):
        item = {'@type': 'ListItem', 'position': i+1, 'name': name}
        if url:
            item['item'] = BASE + url if not url.startswith('http') else url
        breadcrumb_items.append(item)

    schemas = [
        {
            '@context': 'https://schema.org',
            '@type': 'CollectionPage',
            'name': cfg['name'],
            'description': cfg['desc'],
            'url': page_url,
            'inLanguage': 'en-US',
            'publisher': {
                '@type': 'Organization',
                'name': 'Salesforce Cert Guide',
                'url': BASE
            }
        },
        {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': breadcrumb_items
        }
    ]
    if cert_items:
        schemas.append({
            '@context': 'https://schema.org',
            '@type': 'ItemList',
            'name': cfg['name'],
            'description': cfg['desc'],
            'url': page_url,
            'numberOfItems': len(cert_items),
            'itemListElement': cert_items
        })

    schema_html = make_schema_block(schemas)
    new_content = insert_schema(page['content'], schema_html)

    service.pages().update(
        blogId=BLOG_ID, pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ {slug} — CollectionPage + ItemList({len(cert_items)}) + BreadcrumbList')
    updated += 1
    time.sleep(0.5)

# ─── RESOURCE PAGES ───────────────────────────────────────────────────────────
RESOURCE_CONFIGS = {
    'salesforce-certification-salary-guide.html': {
        'headline': 'Salesforce Certification Salary Guide 2026',
        'desc': 'Salesforce certification salary by role: Administrator, Developer, Architect, and Consultant. How much each certification adds to your earning potential.',
        'breadcrumb': [('Home', '/'), ('Resources', None), ('Certification Salary Guide', None)],
    },
    'salesforce-certification-failed-retake.html': {
        'headline': 'Salesforce Exam Retake Policy & Fail Recovery Guide 2026',
        'desc': 'What to do after failing a Salesforce certification exam: retake policy, waiting periods, domain score analysis, and a 4-week recovery study plan.',
        'breadcrumb': [('Home', '/'), ('Resources', None), ('Exam Retake Guide', None)],
    },
    'how-long-does-it-take-to-get-salesforce.html': {
        'headline': 'How Long Does It Take to Get Salesforce Certified? (2026)',
        'desc': 'Realistic study time estimates for each Salesforce certification tier. Average preparation time by cert type and experience level.',
        'breadcrumb': [('Home', '/'), ('Resources', None), ('Study Time Guide', None)],
    },
    'which-salesforce-certification-should-i.html': {
        'headline': 'Which Salesforce Certification Should I Get First? (2026)',
        'desc': 'Decision guide for choosing your first Salesforce certification based on role, experience, and career goals. Admin vs AI Associate vs Developer I comparison.',
        'breadcrumb': [('Home', '/'), ('Resources', None), ('Which Cert First', None)],
    },
    'salesforce-certified-sales-foundations.html': {
        'headline': 'Salesforce Sales Foundations Certification Exam Guide 2026',
        'desc': 'Salesforce Sales Foundations exam guide 2026: domains, objectives, practice questions, and study tips for the entry-level Sales Foundations certification.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('Sales Foundations', None)],
    },
    'salesforce-certified-marketing-cloud_01694014658.html': {
        'headline': 'Salesforce Marketing Cloud Engagement Foundations Exam Guide 2026',
        'desc': 'Marketing Cloud Engagement Foundations exam guide 2026: objectives, domains, practice questions, and study strategy.',
        'breadcrumb': [('Home', '/'), ('Certifications', '/p/salesforce-certifications-guide-all.html'), ('MC Engagement Foundations', None)],
    },
}

print('\n=== Adding schema to resource & missing-schema cert pages ===')
for slug, cfg in RESOURCE_CONFIGS.items():
    page = slug_map.get(slug)
    if not page:
        print(f'  NOT FOUND: {slug}'); continue
    if 'application/ld+json' in page['content']:
        print(f'  SKIP: {slug}'); continue

    page_url = page['url']
    faqs = extract_faqs(page['content'])

    breadcrumb_items = []
    for i, (name, url) in enumerate(cfg['breadcrumb']):
        item = {'@type': 'ListItem', 'position': i+1, 'name': name}
        if url:
            item['item'] = BASE + url if not url.startswith('http') else url
        breadcrumb_items.append(item)

    schemas = [
        {
            '@context': 'https://schema.org',
            '@type': 'Article',
            'headline': cfg['headline'],
            'description': cfg['desc'],
            'url': page_url,
            'inLanguage': 'en-US',
            'datePublished': '2026-01-01',
            'dateModified': '2026-03-14',
            'author': {
                '@type': 'Person',
                'name': 'KrishnaMohan Katragadda',
                'url': f'{BASE}/p/about-krishnamohan-salesforce.html'
            },
            'publisher': {
                '@type': 'Organization',
                'name': 'Salesforce Cert Guide',
                'url': BASE
            }
        },
        {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': breadcrumb_items
        }
    ]
    if faqs:
        schemas.append({
            '@context': 'https://schema.org',
            '@type': 'FAQPage',
            'mainEntity': faqs
        })

    schema_html = make_schema_block(schemas)
    new_content = insert_schema(page['content'], schema_html)

    service.pages().update(
        blogId=BLOG_ID, pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    faq_note = f' + FAQPage({len(faqs)})' if faqs else ''
    print(f'  ✅ {slug} — Article + BreadcrumbList{faq_note}')
    updated += 1
    time.sleep(0.5)

print(f'\n✅ Done. {updated} pages updated.')
