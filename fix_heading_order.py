"""
Fix heading hierarchy skips across all pages and posts.
Algorithm: iterate headings sequentially; if level jumps by 2+, reduce to prev+1.
Example: h2 -> h4 becomes h2 -> h3.
Safe: always includes title + content in update body.
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

def normalize_headings(content):
    """
    Walk through headings in document order.
    If a heading level jumps by more than 1, reduce it to prev_level + 1.
    Returns (new_content, changes_made).
    """
    # Find all heading open/close positions
    # We process open and close tags together for each heading
    HEADING_RE = re.compile(r'<(h[1-6])(\s[^>]*)?>.*?</h[1-6]>', re.IGNORECASE | re.DOTALL)

    result = content
    offset = 0
    prev_level = 1  # blog title is H1, content starts at H2+
    changes = 0

    for m in HEADING_RE.finditer(content):
        tag = m.group(1).lower()
        current_level = int(tag[1])

        # Should this heading be at a lower level?
        max_allowed = prev_level + 1
        new_level = current_level

        if current_level > max_allowed:
            new_level = max_allowed

        if new_level != current_level:
            # Replace all h{current_level} open/close tags in this match with h{new_level}
            old_match = m.group(0)
            new_match = re.sub(
                r'<(/?)(h)' + str(current_level) + r'(\s[^>]*)?>',
                lambda x: f'<{x.group(1)}h{new_level}{x.group(3) or ""}>',
                old_match,
                flags=re.IGNORECASE
            )
            # Apply substitution at the correct position in result
            start = m.start() + offset
            end = m.end() + offset
            result = result[:start] + new_match + result[end:]
            offset += len(new_match) - len(old_match)
            changes += 1

        prev_level = new_level  # update to the (possibly adjusted) level

    return result, changes


def scan_skips(content):
    headings = re.findall(r'<(h[1-6])[^>]*>', content, re.IGNORECASE)
    levels = [int(t[1]) for t in headings]
    skips = 0
    for i in range(1, len(levels)):
        if levels[i] > levels[i-1] + 1:
            skips += 1
    return skips


all_items = []

for method, kind in [(service.pages(), 'page'), (service.posts(), 'post')]:
    token = None
    while True:
        resp = method.list(blogId=BLOG_ID, pageToken=token, maxResults=50,
                           fields='items(id,title,content,url),nextPageToken').execute()
        for p in resp.get('items', []):
            content = p.get('content', '')
            if scan_skips(content) > 0:
                all_items.append((kind, p['id'], p.get('title', ''), content))
        token = resp.get('nextPageToken')
        if not token:
            break

print(f'Found {len(all_items)} items with heading skips\n')

updated = 0
for kind, id_, title, content in all_items:
    new_content, changes = normalize_headings(content)
    if changes == 0 or new_content == content:
        print(f'  SKIP (no change): {title[:60]}')
        continue
    try:
        body = {'title': title, 'content': new_content}
        if kind == 'page':
            service.pages().update(blogId=BLOG_ID, pageId=id_, body=body).execute()
        else:
            service.posts().update(blogId=BLOG_ID, postId=id_, body=body).execute()
        remaining = scan_skips(new_content)
        print(f'  ✅ {changes}x fixed [{kind}]: {title[:60]} (skips remaining: {remaining})')
        updated += 1
        time.sleep(0.5)
    except Exception as e:
        print(f'  ❌ Error [{kind}] {title[:60]}: {e}')

print(f'\nDone. Fixed {updated}/{len(all_items)} items.')
