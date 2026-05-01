"""
Add Quick Navigation (TOC) to 13 cert pages that have multiple H2 sections
but no existing navigation. Also adds id anchors to H2 headings.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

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


def slugify(text):
    text = re.sub(r'<[^>]+>', '', text).strip().lower()
    text = re.sub(r'[^\w\s-]', '', text)
    return re.sub(r'[\s_]+', '-', text)[:50].strip('-')


def build_toc(sections):
    """Build the Quick Navigation HTML box."""
    items = ''.join(
        f'<li style="margin:4px 0"><a href="#{sid}" style="color:#005fb2;text-decoration:none;font-size:0.93rem">'
        f'{label}</a></li>'
        for sid, label in sections
    )
    return (
        '<div id="quick-nav" style="background:#f0f7ff;border:1px solid #cce0ff;border-radius:10px;'
        'padding:16px 20px;margin:20px 0 28px">'
        '<h2 style="font-size:1rem;font-weight:700;color:#003d7a;margin:0 0 10px">📋 Quick Navigation</h2>'
        f'<ul style="margin:0;padding:0 0 0 20px;list-style:disc">{items}</ul>'
        '</div>\n'
    )


def add_toc_to_page(content):
    """
    1. Find all H2 headings.
    2. Add id="..." to each H2 if missing.
    3. Insert TOC after the first <h1> (or before first <h2>).
    Returns new content or None if nothing to do.
    """
    # Skip if already has Quick Navigation
    if 'Quick Navigation' in content or 'quick-nav' in content:
        return None

    # Find all H2 tags
    h2_pattern = re.compile(r'<h2([^>]*)>(.*?)</h2>', re.DOTALL | re.IGNORECASE)
    h2_matches = list(h2_pattern.finditer(content))

    # Need at least 4 H2s to be worth a TOC
    if len(h2_matches) < 4:
        return None

    # Build section list and add ids to H2s
    sections = []
    new_content = content

    # Process in reverse order so positions stay valid
    offset = 0
    replacements = []
    for m in h2_matches:
        attrs = m.group(1)
        inner = m.group(2)
        label = re.sub(r'<[^>]+>', '', inner).strip()
        # Remove emoji prefix for label display if it's too long
        display_label = label[:60]

        # Check if already has id
        existing_id = re.search(r'id=["\']([^"\']+)["\']', attrs)
        if existing_id:
            sid = existing_id.group(1)
        else:
            sid = slugify(label)
            if not sid:
                sid = f'section-{len(sections)+1}'

        sections.append((sid, display_label))
        if not existing_id:
            new_attrs = attrs + f' id="{sid}"'
            replacements.append((m.start(), m.end(), f'<h2{new_attrs}>{inner}</h2>'))

    # Apply replacements in reverse
    for start, end, replacement in reversed(replacements):
        new_content = new_content[:start] + replacement + new_content[end:]

    # Build TOC html
    toc_html = build_toc(sections)

    # Insert after first <h1>...</h1>, before the first H2
    h1_match = re.search(r'</h1>', new_content, re.IGNORECASE)
    h2_match = re.search(r'<h2', new_content, re.IGNORECASE)

    if h1_match and h2_match and h1_match.end() < h2_match.start():
        insert_pos = h1_match.end()
    elif h2_match:
        insert_pos = h2_match.start()
    else:
        return None

    new_content = new_content[:insert_pos] + '\n' + toc_html + new_content[insert_pos:]
    return new_content


# Target cert pages without TOC
target_slugs = [
    'salesforce-certified-tableau-desktop.html',
    'salesforce-certified-tableau-data.html',
    'salesforce-certified-technical_01637671919.html',
    'salesforce-certified-technical.html',
    'salesforce-certified-tableau-architect.html',
    'salesforce-certified-system-architect.html',
    'salesforce-certified-mulesoft-platform_01448473433.html',
    'salesforce-certified-mulesoft-platform.html',
    'salesforce-certified-application.html',
    'salesforce-certified-tableau-server.html',
    'salesforce-certified-platform.html',
    'salesforce-certified-sales-foundations.html',
    'salesforce-certified-marketing-cloud_01694014658.html',
]

print('=== Adding Quick Navigation TOC ===')
updated = 0
for slug in target_slugs:
    page = slug_map.get(slug)
    if not page:
        print(f'  NOT FOUND: {slug}'); continue

    new_content = add_toc_to_page(page['content'])
    if new_content is None:
        print(f'  SKIP (already has TOC or <4 H2s): {slug}')
        continue

    service.pages().update(
        blogId=BLOG_ID, pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    h2_count = len(re.findall(r'<h2', page['content'], re.IGNORECASE))
    print(f'  ✅ TOC added ({h2_count} sections): {slug}')
    updated += 1
    time.sleep(0.5)

print(f'\n✅ Done. {updated} pages updated.')
