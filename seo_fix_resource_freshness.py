"""Add March 2026 freshness badge to resource guide pages and fix 2025 → 2026 references."""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

BADGE = (
    '<div style="display:inline-flex;align-items:center;gap:6px;'
    'background:#f0fdf4;border:1px solid #bbf7d0;border-radius:20px;'
    'padding:4px 12px;font-size:0.78rem;color:#166534;font-weight:600;margin-bottom:16px;">'
    '✅ Updated: March 2026 — Winter \'26 Syllabus'
    '</div>'
)

# Resource pages that need freshness badge (were skipped earlier)
RESOURCE_SLUGS = [
    'salesforce-certification-salary-guide.html',
    'salesforce-certification-glossary-2025.html',
    'salesforce-certification-failed-retake.html',
    'how-long-does-it-take-to-get-salesforce.html',
    'which-salesforce-certification-should-i.html',
    'about-krishnamohan-salesforce.html',
]

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE',
    fields='items(id,title,url)').execute().get('items', [])
slug_map = {p['url'].split('/p/')[-1]: p for p in all_pages}

print('=== Resource Page Freshness Fix ===\n')
for slug in RESOURCE_SLUGS:
    pm = slug_map.get(slug)
    if not pm:
        print(f'  ✗ Not found: {slug}')
        continue
    pg = service.pages().get(blogId=BLOG_ID, pageId=pm['id'],
        fields='id,title,content').execute()
    content = pg['content']
    title = pg['title']

    changed = False

    # Add badge if missing
    if 'March 2026' not in content:
        insert_pat = re.compile(r'(</nav>|<h1[\s>])', re.I)
        m = insert_pat.search(content)
        if m:
            content = content[:m.start()] + '\n' + BADGE + '\n' + content[m.start():]
        else:
            content = BADGE + '\n' + content
        changed = True

    # Fix "2025 Data" → "2026 Data" in study time guide
    content_new = re.sub(r'\(2025 Data\)', '(2026 Data)', content)
    # Fix "2025 Beginner Guide" → "2026 Beginner Guide"
    content_new = re.sub(r'\(2025 Beginner Guide\)', '(2026 Beginner Guide)', content_new)
    # Fix "Glossary 2025" in headings → "Glossary 2026"
    content_new = re.sub(r'Glossary 2025', 'Glossary 2026', content_new)
    # Fix "Retake Policy.*2025" → 2026
    content_new = re.sub(r'Recovery Plan \(2025\)', 'Recovery Plan (2026)', content_new)
    # Fix salary data year references in content
    content_new = re.sub(r'Salary Guide 2025', 'Salary Guide 2026', content_new)

    if content_new != content:
        content = content_new
        changed = True

    if changed:
        service.pages().update(blogId=BLOG_ID, pageId=pm['id'],
            body={'title': title, 'content': content}).execute()
        print(f'  ↑ Updated: {slug}')
        time.sleep(0.5)
    else:
        print(f'  ✓ Already current: {slug}')

print('\n=== Done ===')
