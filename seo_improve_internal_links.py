"""
Add "Related Guides" internal link sections to 5 isolated pages with 0 internal links.
Also improve internal linking on resource pages (retake, how-long, which-cert).
"""
import re, time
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


def make_related_section(links):
    """Build a 'Related Guides' section with internal links."""
    items = ''.join(
        f'<li style="margin:6px 0"><a href="{url}" style="color:#005fb2;text-decoration:none;font-weight:500">'
        f'→ {label}</a></li>'
        for url, label in links
    )
    return (
        '<div style="background:#f8f9fa;border:1px solid #e0e6ed;border-radius:10px;'
        'padding:18px 22px;margin:32px 0">'
        '<h2 style="font-size:1.05rem;font-weight:700;color:#1a1a2e;margin:0 0 12px">📚 Related Guides</h2>'
        f'<ul style="margin:0;padding:0 0 0 4px;list-style:none">{items}</ul>'
        '</div>\n'
    )


def insert_before_faq_or_end(content, section_html):
    """Insert the related section before the FAQ div or at end of body."""
    # Try before FAQ section
    faq_pos = content.find('<div style="margin:28px 0;">')
    if faq_pos == -1:
        faq_pos = content.lower().find('<h2')
        # Find last H2 as a fallback insertion point
        for m in re.finditer(r'<h2', content, re.IGNORECASE):
            faq_pos = m.start()
    if faq_pos > 0:
        return content[:faq_pos] + section_html + content[faq_pos:]
    return content + section_html


# ─── Page-specific related links ──────────────────────────────────────────────
RELATED_LINKS = {
    'salesforce-certification-failed-retake.html': [
        (f'{BASE}/p/salesforce-administrator-certification.html',
         'Salesforce Administrator Exam Guide 2026 — domains, topics & practice questions'),
        (f'{BASE}/p/how-long-does-it-take-to-get-salesforce.html',
         'How long does it take to get Salesforce certified? — study time by tier'),
        (f'{BASE}/p/which-salesforce-certification-should-i.html',
         'Which Salesforce certification should I get first?'),
        (f'{BASE}/p/salesforce-administrator.html',
         'All Salesforce Administrator certifications — complete track overview'),
        (f'{BASE}/p/salesforce-certifications-guide-all.html',
         'Complete Salesforce certification guide — all 40+ exams'),
    ],
    'how-long-does-it-take-to-get-salesforce.html': [
        (f'{BASE}/p/salesforce-administrator-certification.html',
         'Salesforce Administrator Exam Guide 2026 — what to study'),
        (f'{BASE}/p/salesforce-certification-failed-retake.html',
         'Failed your Salesforce exam? Retake policy & recovery plan'),
        (f'{BASE}/p/which-salesforce-certification-should-i.html',
         'Which Salesforce certification should I get first?'),
        (f'{BASE}/p/salesforce-certification-salary-guide.html',
         'Salesforce certification salary guide — how much each cert is worth'),
        (f'{BASE}/p/salesforce-certifications-guide-all.html',
         'All Salesforce certifications — complete guide'),
    ],
    'which-salesforce-certification-should-i.html': [
        (f'{BASE}/p/salesforce-administrator-certification.html',
         'Salesforce Administrator Exam Guide 2026 — start here'),
        (f'{BASE}/p/salesforce-ai-associate-certification.html',
         'Salesforce AI Associate Exam Guide 2026 — easiest entry-level cert'),
        (f'{BASE}/p/salesforce-platform-developer-exam.html',
         'Salesforce Platform Developer I Exam Guide 2026'),
        (f'{BASE}/p/how-long-does-it-take-to-get-salesforce.html',
         'How long does Salesforce certification take? — realistic study timelines'),
        (f'{BASE}/p/salesforce-certification-salary-guide.html',
         'Salesforce certification salary guide — career ROI by cert'),
        (f'{BASE}/p/salesforce-certifications-guide-all.html',
         'Complete list of all Salesforce certifications'),
    ],
    'about-krishnamohan-salesforce.html': [
        (f'{BASE}/p/salesforce-certifications-guide-all.html',
         'All Salesforce Certifications — complete guide'),
        (f'{BASE}/p/salesforce-administrator-certification.html',
         'Salesforce Administrator Exam Guide 2026'),
        (f'{BASE}/p/salesforce-certification-salary-guide.html',
         'Salesforce Certification Salary Guide 2026'),
        (f'{BASE}/p/which-salesforce-certification-should-i.html',
         'Which Salesforce certification should I get first?'),
    ],
    'salesforce-certification-glossary-2025.html': [
        (f'{BASE}/p/salesforce-certifications-guide-all.html',
         'All Salesforce Certifications — complete guide'),
        (f'{BASE}/p/salesforce-administrator-certification.html',
         'Salesforce Administrator Exam Guide 2026'),
        (f'{BASE}/p/which-salesforce-certification-should-i.html',
         'Which Salesforce certification should I get first?'),
        (f'{BASE}/p/how-long-does-it-take-to-get-salesforce.html',
         'How long does Salesforce certification take?'),
    ],
}

print('=== Adding internal links to isolated pages ===')
updated = 0
for slug, links in RELATED_LINKS.items():
    page = slug_map.get(slug)
    if not page:
        print(f'  NOT FOUND: {slug}'); continue

    content = page['content']

    # Skip if already has the related section
    if 'Related Guides' in content:
        print(f'  SKIP (already has Related Guides): {slug}'); continue

    # Verify target URLs exist in slug_map before adding
    valid_links = []
    for url, label in links:
        target_slug = url.split('/')[-1]
        if slug_map.get(target_slug):
            valid_links.append((url, label))
        else:
            print(f'    WARN: target not found: {target_slug}')

    if not valid_links:
        print(f'  SKIP (no valid targets): {slug}'); continue

    related_html = make_related_section(valid_links)
    new_content = insert_before_faq_or_end(content, related_html)

    service.pages().update(
        blogId=BLOG_ID, pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ {slug} — added {len(valid_links)} internal links')
    updated += 1
    time.sleep(0.5)

print(f'\n✅ Done. {updated} pages updated.')
