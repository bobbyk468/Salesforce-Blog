"""Fix the 3 remaining wrong card links by matching the card's label text."""
import re
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
POST_ID = '7890447600419356653'

post = service.posts().get(blogId=BLOG_ID, postId=POST_ID, fields='id,title,content').execute()
content = post['content']
title = post['title']

BASE = 'https://salesforcesamples.blogspot.com'

def fix_card_url(content, label_text, correct_url, desc):
    """
    Find the <a href="..."> tag whose content includes label_text,
    and replace its href with correct_url.
    Pattern: <a href="URL" style="...flex...">...<span>...label...</span>...
    """
    # Match <a href="..."> that contains the label in its inner spans
    pat = re.compile(
        r'(<a\s+href=")([^"]+)("(?:[^>]*)>'
        r'(?:\s*<span[^>]*>[^<]*</span>\s*)*'
        r'\s*<span[^>]*>[^<]*' + re.escape(label_text) + r'[^<]*</span>)',
        re.DOTALL | re.I
    )
    m = pat.search(content)
    if not m:
        print(f'  ✗ NOT FOUND: {desc}')
        return content
    old_href = m.group(2)
    new_content = content[:m.start()] + m.group(1) + correct_url + m.group(3) + content[m.end():]
    print(f'  ✓ {desc}')
    print(f'    OLD: {old_href}')
    print(f'    NEW: {correct_url}')
    return new_content

# Fix 1: Business Analyst card
content = fix_card_url(
    content,
    'Business Analyst',
    f'{BASE}/p/salesforce-business-analyst.html',
    'Business Analyst → salesforce-business-analyst.html'
)

# Fix 2: Marketing Cloud Email Specialist card
content = fix_card_url(
    content,
    'Marketing Cloud Email Specialist',
    f'{BASE}/p/salesforce-marketing-cloud-email.html',
    'MC Email Specialist → salesforce-marketing-cloud-email.html'
)

# Fix 3: Tableau Desktop Foundations card
content = fix_card_url(
    content,
    'Tableau Desktop Foundations',
    f'{BASE}/p/salesforce-certified-tableau-desktop.html',
    'Tableau Desktop Foundations → salesforce-certified-tableau-desktop.html'
)

print('\nPushing update...')
service.posts().update(
    blogId=BLOG_ID, postId=POST_ID,
    body={'title': title, 'content': content}
).execute()

# Verify
post2 = service.posts().get(blogId=BLOG_ID, postId=POST_ID, fields='content').execute()
c2 = post2['content']
cards = re.findall(
    r'href=\"(https://salesforcesamples[^\"]+)\"\s[^>]+>\s+<span[^>]+>[^<]+</span>\s+<span[^>]+>([^<]+)</span>',
    c2
)
print('\n=== Final card link check ===')
for url, label in cards:
    slug = url.split('/p/')[-1] if '/p/' in url else url.split('blogspot.com')[-1]
    flag = ''
    if 'ai-specialist' in url and label.strip() != 'AI Specialist':
        flag = '  ❌ STILL WRONG'
    if 'certifications-guide-all' in url and 'View All' not in label and 'Business Analyst' in label:
        flag = '  ❌ STILL WRONG'
    print(f'  {label.strip():45s} → {slug}{flag}')
