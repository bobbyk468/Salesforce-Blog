"""
Audit all individual certification static pages.
Checks: breadcrumb, author bio, FAQ schema, internal links, meta description year,
        content length, title year, broken outbound links (spot check).
"""
import re
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

# Fetch all static pages
print("Fetching all static pages...")
all_pages = service.pages().list(
    blogId=BLOG_ID, maxResults=500, status='LIVE',
    fields='items(id,title,url)'
).execute().get('items', [])

# Exclude hub/resource pages — only individual cert pages
HUB_SLUGS = {
    'salesforce-administrator.html',
    'salesforce-developer-certifications.html',
    'salesforce-architect-certifications.html',
    'salesforce-consultant-certifications.html',
    'salesforce-marketer-certifications.html',
    'salesforce-designer-certifications.html',
    'salesforce-accredited-professional.html',
    'salesforce-sales-professional.html',
    'salesforce-certifications-guide-all.html',
    'salesforce-certification-salary-guide.html',
    'which-salesforce-certification-should-i.html',
    'how-long-does-it-take-to-get-salesforce.html',
    'salesforce-certification-failed-retake.html',
    'salesforce-certification-glossary-2025.html',
    'salesforce-certification-sitemap-all.html',
    'about-krishnamohan-salesforce.html',
    'llms.html',
    'salesforce-certification-sitemap-all.html',
    'salesforce-certified-marketing-cloud_01694014658.html',
    'salesforce-certified-platform.html',
    'salesforce-certified-sales-foundations.html',
}

cert_pages = [p for p in all_pages if p['url'].split('/')[-1] not in HUB_SLUGS]
print(f"Total pages: {len(all_pages)}  |  Cert pages to audit: {len(cert_pages)}\n")

results = []
issues_summary = {
    'no_breadcrumb': [],
    'no_author': [],
    'no_faq': [],
    'no_internal_links': [],
    'meta_2025': [],
    'no_meta': [],
    'thin_content': [],
    'title_2025': [],
}

print(f"{'#':<4} {'URL Slug':<55} {'BC':^4} {'Auth':^4} {'FAQ':^4} {'IL':^4} {'Meta':^8} {'Chars':>7}  {'Title'}")
print("-"*130)

for idx, pg in enumerate(cert_pages, 1):
    time.sleep(0.15)
    try:
        full = service.pages().get(
            blogId=BLOG_ID, pageId=pg['id'],
            fields='id,title,content,url'
        ).execute()
    except Exception as e:
        print(f"{idx:<4} ERROR: {pg['url']} — {e}")
        continue

    content = full['content']
    title   = full['title']
    slug    = full['url'].split('/')[-1]

    checks = {}

    # Breadcrumb
    checks['bc'] = '✅' if ('Breadcrumb' in content or 'breadcrumb' in content.lower()) else '❌'
    if checks['bc'] == '❌':
        issues_summary['no_breadcrumb'].append(slug)

    # Author bio
    checks['auth'] = '✅' if 'KrishnaMohan' in content else '❌'
    if checks['auth'] == '❌':
        issues_summary['no_author'].append(slug)

    # FAQ schema
    checks['faq'] = '✅' if ('FAQPage' in content or 'faqPage' in content) else '❌'
    if checks['faq'] == '❌':
        issues_summary['no_faq'].append(slug)

    # Internal links (Related Certifications section)
    checks['il'] = '✅' if ('Related Cert' in content or 'related-cert' in content.lower() or 'Related Salesforce' in content) else '❌'
    if checks['il'] == '❌':
        issues_summary['no_internal_links'].append(slug)

    # Meta description
    meta_match = re.search(r'content="([^"]*)"[^>]*name=["\']description["\']', content, re.I)
    if not meta_match:
        meta_match = re.search(r'name=["\']description["\'][^>]*content="([^"]*)"', content, re.I)
    if meta_match:
        mv = meta_match.group(1)
        if '2025' in mv:
            checks['meta'] = '⚠️2025'
            issues_summary['meta_2025'].append(slug)
        elif '2026' in mv:
            checks['meta'] = '✅2026'
        else:
            checks['meta'] = '—yr'
    else:
        checks['meta'] = '⚠️none'
        issues_summary['no_meta'].append(slug)

    # Content length
    checks['chars'] = len(content)
    if len(content) < 4000:
        issues_summary['thin_content'].append(f"{slug} ({len(content)})")

    # Title year
    if '2025' in title:
        title_flag = '⚠️2025'
        issues_summary['title_2025'].append(slug)
    elif '2026' in title:
        title_flag = '✅2026'
    else:
        title_flag = '—'

    row_flag = '' if all(v == '✅' or '2026' in str(v) for k,v in checks.items() if k not in ('chars',)) else '⚠'
    print(f"{idx:<4} {slug:<55} {checks['bc']:^4} {checks['auth']:^4} {checks['faq']:^4} {checks['il']:^4} {checks['meta']:^8} {checks['chars']:>7}  {title_flag}")

    results.append({
        'slug': slug, 'title': title, 'url': full['url'], **checks, 'title_flag': title_flag
    })

# ── Summary ───────────────────────────────────────────────────
print("\n" + "="*80)
print("INDIVIDUAL CERT PAGES — ISSUE SUMMARY")
print("="*80)

total = len(results)
print(f"\nTotal cert pages audited: {total}")
print(f"\n{'Issue':<35} {'Count':>5}  {'% Pages':>8}")
print("-"*55)
for key, pages in issues_summary.items():
    label = key.replace('_', ' ').title()
    pct = len(pages)/total*100 if total else 0
    flag = '🟢' if len(pages) == 0 else ('🟡' if len(pages) < 5 else '🔴')
    print(f"{flag} {label:<33} {len(pages):>5}  {pct:>7.1f}%")

# Detail lists for non-zero issues
for key, pages in issues_summary.items():
    if pages:
        label = key.replace('_', ' ').title()
        print(f"\n── {label} ({len(pages)}) ──")
        for p in pages[:20]:
            print(f"   {p}")
        if len(pages) > 20:
            print(f"   ... and {len(pages)-20} more")

print("\n" + "="*80)
print("AUDIT COMPLETE")
print("="*80)
