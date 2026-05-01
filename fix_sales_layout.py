"""
Fix the sales-professional-certifications page layout:
1. article#sales-professional-track is missing closing } — rogue CSS is nested inside it
2. Rogue CSS overrides body max-width, content-outer, content-inner with 1100px/100% !important
3. <body style="margin: 0 auto !important; max-width: 100% !important;"> overrides Blogger body
4. <!-- Centering fix for Blogger theme --> comment

All of these cause the page to render full-width instead of the 997px contained Blogger layout.
"""
import re
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

items, token = [], None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID, fields='items(id,title,url,content),nextPageToken',
        fetchBodies=True, pageToken=token
    ).execute()
    items.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

page = next((p for p in items if 'sales-professional-certifications' in p.get('url', '')), None)
print(f"Page: {page['title']}")
print(f"ID: {page['id']}")

content = page['content']
original = content

# ── Fix 1: article#sales-professional-track is unclosed, with rogue CSS nested inside.
# Replace from "/* === Custom: make blog header..." all the way to "    </style>"
# with just "}    </style>" (properly closing the article rule)
rogue_css_pattern = re.compile(
    r'/\* === Custom: make blog header readable[^<]*?</style>',
    re.DOTALL | re.IGNORECASE
)
m = rogue_css_pattern.search(content)
if m:
    print(f"✅ Found rogue CSS block at pos {m.start()}-{m.end()} ({m.end()-m.start()} chars)")
    content = content[:m.start()] + '}\n    </style>' + content[m.end():]
else:
    print("❌ Rogue CSS block not found — checking alternate pattern")
    # Try matching from "Force background image"
    m2 = re.search(r'/\* Force background image[^<]*?</style>', content, re.DOTALL)
    if m2:
        # Need to also close the article rule before it
        # Find the } that should close article#sales-professional-track
        pre = content[:m2.start()]
        # The article rule ends with gradient line; the rogue starts right after
        content = pre + '}\n    </style>' + content[m2.end():]
        print(f"✅ Fixed via alternate pattern")
    else:
        print("❌ Could not find rogue CSS — skipping style fix")

# ── Fix 2: Remove <body style="margin: 0 auto !important; max-width: 100% !important;">
# Replace with plain <body>
body_style_re = re.compile(
    r'<body\s+style=["\']margin:\s*0\s*auto\s*!important;\s*max-width:\s*100%\s*!important;["\']>',
    re.IGNORECASE
)
m = body_style_re.search(content)
if m:
    print(f"✅ Found <body style> at pos {m.start()}")
    content = content[:m.start()] + '<body>' + content[m.end():]
else:
    print("❌ <body style> not found")

# ── Fix 3: Remove <!-- Centering fix for Blogger theme --> comment
centering_comment = '<!-- Centering fix for Blogger theme -->'
if centering_comment in content:
    content = content.replace(centering_comment, '')
    print(f"✅ Removed centering comment")
else:
    print("❌ Centering comment not found")

# Verify changes
if content == original:
    print("\n⚠️  No changes made — content unchanged")
else:
    changed = sum(1 for a, b in zip(content, original) if a != b)
    print(f"\nContent changed: original={len(original)}, new={len(content)}, delta={len(content)-len(original)}")

    # Push update
    service.pages().update(
        blogId=BLOG_ID,
        pageId=page['id'],
        body={'title': page['title'], 'content': content}
    ).execute()
    print("✅ Page updated successfully!")
