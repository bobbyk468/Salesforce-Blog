"""
Apply all color contrast fixes to all static pages (previously only applied to blog posts).
Fixes:
  #94a3b8 → #64748b  (gray, contrast 2.5→4.75:1)
  #16a34a → #166534  (green, contrast 3.2→6.2:1)
  rgb(29, 161, 242)  → rgb(12, 111, 179)   (Twitter blue)
  rgb(29,161,242)    → rgb(12, 111, 179)
  rgb(255, 69, 0)    → rgb(193, 50, 0)      (Reddit/badge orange)
  rgb(255,69,0)      → rgb(193, 50, 0)
  rgb(8, 145, 178)   → rgb(14, 116, 144)   (teal, inline rgb)
  rgb(8,145,178)     → rgb(14, 116, 144)
  color:#0891b2      → color:#0e7490        (teal, inline CSS)
  #0891b2;           → #0e7490;             (teal in border/bg uses)
  this.style.color='#0891b2'   → #0e7490
  this.style.background='#0891b2' → #0e7490
  color='#0891b2'    → color='#0e7490'      (JS attr)
  #1da1f2 / #1DA1F2  → #0c6fb3             (Twitter hex)
  #ff4500 / #FF4500  → #c13200             (Reddit hex)
  Broken sf-certifications-og.png img removed
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Fetch all static pages
all_pages = []
token = None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID,
        fields='items(id,title,content),nextPageToken',
        fetchBodies=True,
        pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

print(f'Fetched {len(all_pages)} static pages')

BROKEN_IMG_RE = re.compile(
    r'<img\s[^>]*src=["\']https://salesforcesamples\.blogspot\.com/images/sf-certifications-og\.png["\'][^>]*/?>',
    re.IGNORECASE
)

REPLACEMENTS = [
    # Low-contrast grays
    ('#94a3b8',                         '#64748b'),
    # Low-contrast green
    ('#16a34a',                         '#166534'),
    # Twitter blue (rgb and hex)
    ('rgb(29, 161, 242)',               'rgb(12, 111, 179)'),
    ('rgb(29,161,242)',                 'rgb(12, 111, 179)'),
    ('#1da1f2',                         '#0c6fb3'),
    ('#1DA1F2',                         '#0c6fb3'),
    # Reddit / badge orange (rgb and hex)
    ('rgb(255, 69, 0)',                 'rgb(193, 50, 0)'),
    ('rgb(255,69,0)',                   'rgb(193, 50, 0)'),
    ('#ff4500',                         '#c13200'),
    ('#FF4500',                         '#c13200'),
    # Teal (rgb inline)
    ('rgb(8, 145, 178)',                'rgb(14, 116, 144)'),
    ('rgb(8,145,178)',                  'rgb(14, 116, 144)'),
    # Teal (hex inline CSS)
    ('color:#0891b2',                   'color:#0e7490'),
    ('color: #0891b2',                  'color:#0e7490'),
    ('#0891b2;',                        '#0e7490;'),
    # Teal in JS event handlers
    ("this.style.color='#0891b2'",      "this.style.color='#0e7490'"),
    ("this.style.background='#0891b2'", "this.style.background='#0e7490'"),
    ("color='#0891b2'",                 "color='#0e7490'"),
    ("background='#0891b2'",            "background='#0e7490'"),
]

updated = 0
skipped = 0
for page in all_pages:
    content = page.get('content', '')
    new_content = content

    # Remove broken banner image
    new_content = BROKEN_IMG_RE.sub('', new_content)

    # Apply all color replacements
    for old, new in REPLACEMENTS:
        new_content = new_content.replace(old, new)

    if new_content == content:
        skipped += 1
        continue

    service.pages().update(
        blogId=BLOG_ID,
        pageId=page['id'],
        body={'title': page['title'], 'content': new_content}
    ).execute()
    print(f'  ✅ {page["title"][:70]}')
    updated += 1
    time.sleep(0.4)

print(f'\n✅ Done. {updated} pages updated, {skipped} already clean.')
