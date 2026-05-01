"""
Final verification audit across all 9 navigation pages.
Checks: card links, breadcrumbs, author bio, meta description year, FAQ schema, internal links.
"""
import re
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

# The 9 nav pages: (label, type, id)
NAV_PAGES = [
    # Posts (use posts API)
    ('Page 1 – All Certifications Index', 'post', '7890447600419356653'),
    # Static pages (use pages API)
    ('Page 2 – Administrator Track',    'page', None),
    ('Page 3 – Developer Track',        'page', None),
    ('Page 4 – Architect Track',        'page', None),
    ('Page 5 – Consultant Track',       'page', None),
    ('Page 6 – Marketer Track',         'page', None),
    ('Page 7 – Designer Track',         'page', None),
    ('Page 8 – Accredited Professional','page', None),
    ('Page 9 – Sales Professional',     'page', None),
]

# Slug patterns to find the right static page
PAGE_SLUGS = {
    'Page 2 – Administrator Track':     'salesforce-administrator.html',
    'Page 3 – Developer Track':         'salesforce-developer-certifications.html',
    'Page 4 – Architect Track':         'salesforce-architect-certifications.html',
    'Page 5 – Consultant Track':        'salesforce-consultant-certifications.html',
    'Page 6 – Marketer Track':          'salesforce-marketer-certifications.html',
    'Page 7 – Designer Track':          'salesforce-designer-certifications.html',
    'Page 8 – Accredited Professional': 'salesforce-accredited-professional.html',
    'Page 9 – Sales Professional':      'salesforce-sales-professional.html',
}

# Known-good destinations for Page 1 certification cards (spot-check key ones)
EXPECTED_CARD_URLS = {
    'Salesforce Administrator': f'{BASE}/p/salesforce-administrator-certification.html',
    'Application Architect':    f'{BASE}/p/salesforce-certified-application.html',
    'AI Specialist':            f'{BASE}/p/salesforce-ai-specialist-certification.html',
    'Platform Developer I':     f'{BASE}/p/salesforce-platform-developer-exam.html',
    'Sales Cloud Consultant':   f'{BASE}/p/salesforce-sales-cloud-consultant.html',
}

# Fetch all static pages index once
print("Fetching static pages index...")
all_pages = service.pages().list(
    blogId=BLOG_ID, maxResults=500, status='LIVE',
    fields='items(id,title,url)'
).execute().get('items', [])
page_by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

issues = []
results = []

def check_page(label, content, url):
    page_issues = []
    checks = {}

    # 1. Breadcrumb
    has_bc = 'Breadcrumb' in content or 'breadcrumb' in content.lower()
    checks['breadcrumb'] = '✅' if has_bc else '❌'
    if not has_bc:
        page_issues.append('Missing breadcrumb')

    # 2. Author bio / KrishnaMohan
    has_author = 'KrishnaMohan' in content
    checks['author_bio'] = '✅' if has_author else '❌'
    if not has_author:
        page_issues.append('Missing author bio')

    # 3. Meta description year
    meta_match = re.search(r'meta[^>]*description[^>]*content="([^"]*)"', content, re.I)
    if not meta_match:
        meta_match = re.search(r'content="([^"]*)"[^>]*name="description"', content, re.I)
    if meta_match:
        meta_val = meta_match.group(1)
        has_2025 = '2025' in meta_val
        has_2026 = '2026' in meta_val
        if has_2025:
            checks['meta_year'] = '❌ (2025)'
            page_issues.append('Meta description still says 2025')
        elif has_2026:
            checks['meta_year'] = '✅ (2026)'
        else:
            checks['meta_year'] = '⚠️ (no year)'
    else:
        checks['meta_year'] = '⚠️ (no meta desc)'

    # 4. FAQ schema (hub pages should have it)
    has_faq = 'FAQPage' in content or 'faqPage' in content
    checks['faq_schema'] = '✅' if has_faq else '—'

    # 5. Internal links section
    has_internal = 'Related Cert' in content or 'related-cert' in content.lower()
    checks['internal_links'] = '✅' if has_internal else '—'

    # 6. Content length (chars)
    checks['chars'] = len(content)
    if len(content) < 5000:
        page_issues.append(f'Thin content ({len(content)} chars)')

    return checks, page_issues

# ── Page 1 (post) ──────────────────────────────────────────
print("\n── Page 1: All Certifications Index (post) ──")
post = service.posts().get(blogId=BLOG_ID, postId='7890447600419356653', fields='id,title,content,url').execute()
p1_content = post['content']
p1_url = post.get('url', 'post')

checks, page_issues = check_page('Page 1', p1_content, p1_url)

# Card link spot-check
print("  Card link spot-check:")
card_pat = re.compile(
    r'<a\s+href="([^"]+)"[^>]*>(?:\s*<span[^>]*>[^<]*</span>\s*)*\s*<span[^>]*>([^<]+)</span>',
    re.DOTALL | re.I
)
card_map = {}
for m in card_pat.finditer(p1_content):
    label = m.group(2).strip()
    url = m.group(1)
    card_map[label] = url

card_ok = True
for cert_label, expected_url in EXPECTED_CARD_URLS.items():
    actual = card_map.get(cert_label, 'NOT FOUND')
    ok = actual == expected_url
    flag = '✅' if ok else '❌'
    if not ok:
        card_ok = False
        page_issues.append(f'Card "{cert_label}" → {actual} (expected {expected_url})')
    print(f'    {flag} {cert_label:40s} → {actual.split("/p/")[-1] if "/p/" in actual else actual[-50:]}')

checks['card_links'] = '✅ all correct' if card_ok else '❌ see issues'

results.append(('Page 1 – All Certifications Index', p1_url, checks, page_issues))
issues.extend([(f'Page 1', i) for i in page_issues])

# ── Static pages 2-9 ───────────────────────────────────────
for label, pg_type, pg_id in NAV_PAGES[1:]:
    slug = PAGE_SLUGS[label]
    pg_meta = page_by_slug.get(slug)
    if not pg_meta:
        # Try partial match
        pg_meta = next((p for p in all_pages if slug in p['url']), None)
    if not pg_meta:
        print(f"\n── {label} ── NOT FOUND (slug: {slug})")
        results.append((label, 'NOT FOUND', {}, ['Page not found']))
        issues.append((label, 'Page not found in API'))
        continue

    time.sleep(0.2)
    print(f"\n── {label} ──")
    full = service.pages().get(blogId=BLOG_ID, pageId=pg_meta['id'], fields='id,title,content,url').execute()
    pg_content = full['content']
    pg_url = full.get('url', slug)

    checks, page_issues = check_page(label, pg_content, pg_url)
    results.append((label, pg_url, checks, page_issues))
    issues.extend([(label, i) for i in page_issues])
    print(f"  URL: {pg_url}")
    print(f"  Chars: {checks['chars']:,}  |  Breadcrumb: {checks['breadcrumb']}  |  Author: {checks['author_bio']}  |  Meta year: {checks['meta_year']}  |  FAQ: {checks['faq_schema']}")

# ── Summary ────────────────────────────────────────────────
print("\n" + "="*70)
print("FINAL AUDIT SUMMARY")
print("="*70)
print(f"{'Page':<40} {'BC':^5} {'Auth':^5} {'Meta':^12} {'FAQ':^5} {'Chars':>8}  Issues")
print("-"*70)
for label, url, checks, page_issues in results:
    short = label[:38]
    bc   = checks.get('breadcrumb', '?')
    auth = checks.get('author_bio', '?')
    meta = checks.get('meta_year', '?')
    faq  = checks.get('faq_schema', '?')
    chars= f"{checks.get('chars',0):,}" if checks.get('chars') else '-'
    iss  = len(page_issues)
    flag = '🔴' if iss else '🟢'
    print(f"{flag} {short:<38} {bc:^5} {auth:^5} {meta:^12} {faq:^5} {chars:>8}  {'⚠ '+str(iss)+' issue(s)' if iss else 'OK'}")

print("\n" + "="*70)
if issues:
    print(f"ISSUES FOUND ({len(issues)} total):")
    for pg, iss in issues:
        print(f"  [{pg}] {iss}")
else:
    print("✅ No issues found across all 9 pages!")
print("="*70)
