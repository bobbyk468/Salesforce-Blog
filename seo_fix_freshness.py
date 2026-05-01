"""
SEO Fix #3 — Add/update "Last Updated: March 2026" freshness badge on all cert pages.
Google uses visible last-updated dates as a freshness signal.
Also updates dateModified in any existing Article schema on the page.
Skips hub pages and resource guide pages (those are updated manually).
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Pages to skip (hubs, resource guides — already have their own date handling)
SKIP_SLUGS = {
    'salesforce-administrator.html', 'salesforce-architect-certifications.html',
    'salesforce-consultant-certifications.html', 'salesforce-designer-certifications.html',
    'salesforce-developer-certifications.html', 'salesforce-marketer-certifications.html',
    'salesforce-accredited-professional.html', 'salesforce-certifications-guide-all.html',
    'salesforce-certification-sitemap-all.html', 'salesforce-certification-salary-guide.html',
    'salesforce-certification-glossary-2025.html', 'salesforce-certification-failed-retake.html',
    'how-long-does-it-take-to-get-salesforce.html', 'which-salesforce-certification-should-i.html',
    'about-krishnamohan-salesforce.html', 'salesforce-cta-certification-path-how.html',
    'sales-professional-certifications.html',
}

BADGE = (
    '<div style="display:inline-flex;align-items:center;gap:6px;'
    'background:#f0fdf4;border:1px solid #bbf7d0;border-radius:20px;'
    'padding:4px 12px;font-size:0.78rem;color:#166534;font-weight:600;margin-bottom:16px;">'
    '✅ Updated: March 2026 — Winter \'26 Syllabus'
    '</div>'
)

# Patterns that match existing freshness badges we may have already inserted
BADGE_PAT = re.compile(
    r'<div[^>]*>[\s✅]*Updated:.*?Winter.*?</div>',
    re.DOTALL | re.I
)
# Pattern that matches old "Winter '26" text badges inserted previously
OLD_BADGE_PAT = re.compile(
    r'<span[^>]*>[\s✅]*(?:Updated|Last updated)[^<]*Winter[^<]*</span>',
    re.DOTALL | re.I
)
# dateModified in JSON-LD schema
DATE_PAT = re.compile(r'"dateModified"\s*:\s*"[^"]*"')

# ── Fetch all pages ───────────────────────────────────────────────────────────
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

print(f"=== SEO Freshness Signal — {len(all_pages)} pages ===\n")
updated = skipped = already = 0

for page_meta in all_pages:
    slug = page_meta['url'].split('/p/')[-1]
    if slug in SKIP_SLUGS:
        skipped += 1
        continue

    pg = service.pages().get(
        blogId=BLOG_ID, pageId=page_meta['id'],
        fields='id,title,content'
    ).execute()
    content = pg.get('content', '')
    title   = pg.get('title', '')

    # Already has the exact badge → skip
    if 'Updated: March 2026' in content:
        print(f"  ✓ Already: {slug}")
        already += 1
        time.sleep(0.2)
        continue

    new_c = content

    # Replace old badge variants if present
    if BADGE_PAT.search(new_c):
        new_c = BADGE_PAT.sub(BADGE, new_c, count=1)
    elif OLD_BADGE_PAT.search(new_c):
        new_c = OLD_BADGE_PAT.sub(BADGE, new_c, count=1)
    else:
        # Insert badge right after first <div or <p or <nav opening tag at top
        # Strategy: prepend before first <h1 or after first </nav>
        insert_pat = re.compile(r'(</nav>|<h1[\s>])', re.I)
        m = insert_pat.search(new_c)
        if m:
            pos = m.start()
            new_c = new_c[:pos] + '\n' + BADGE + '\n' + new_c[pos:]
        else:
            new_c = BADGE + '\n' + new_c

    # Also update dateModified in JSON-LD if present
    new_c = DATE_PAT.sub('"dateModified": "2026-03-14"', new_c)

    service.pages().update(
        blogId=BLOG_ID, pageId=page_meta['id'],
        body={'title': title, 'content': new_c}
    ).execute()
    print(f"  ↑ Updated: {slug}")
    updated += 1
    time.sleep(0.5)

print(f"\n=== Done. {updated} updated, {already} already current, {skipped} skipped (hubs/guides) ===")
