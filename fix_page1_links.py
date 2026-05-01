"""
Fix all broken/wrong links on Page 1 (All Certification Tracks post).
POST ID: 7890447600419356653

Issues:
1. JavaScript Developer I  → salesforce-javascript-developer-i-js.html  (404)
                           → salesforce-javascript-developer-i-exam.html
2. Sales Cloud Consultant  → salesforce-consultant-certifications.html  (wrong: goes to hub)
                           → salesforce-sales-cloud-consultant.html
3. MC Email Specialist     → salesforce-ai-specialist-certification.html (wrong cert!)
                           → salesforce-marketing-cloud-email.html
4. Tableau Desktop         → salesforce-ai-specialist-certification.html (wrong cert!)
   (also fix label: "Tableau Desktop Specialist" → "Tableau Desktop Foundations")
                           → salesforce-certified-tableau-desktop.html
5. Business Analyst        → salesforce-ai-specialist-certification.html (wrong cert!)
                           → salesforce-business-analyst.html
6. Footer "All Cert Guides"→ /p/salesforce-certifications-guide.html    (404)
                           → /p/salesforce-certifications-guide-all.html
7. Footer KrishnaMohan +   → /p/about.html                              (404)
   About links             → /p/about-krishnamohan-salesforce.html
"""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID  = '2970751047681084253'
POST_ID  = '7890447600419356653'
BASE     = 'https://salesforcesamples.blogspot.com'

post = service.posts().get(blogId=BLOG_ID, postId=POST_ID, fields='id,title,content').execute()
content = post['content']
title   = post['title']
original_len = len(content)

fixes = [
    # (old_string, new_string, description)
    (
        f'{BASE}/p/salesforce-javascript-developer-i-js.html',
        f'{BASE}/p/salesforce-javascript-developer-i-exam.html',
        'JavaScript Developer I → correct slug'
    ),
    (
        f'{BASE}/p/salesforce-consultant-certifications.html" style="display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:8px;border:1.5px solid #e2e8f0;text-decoration:none;color:#1e293b;background:#fff;font-size:0.85rem;font-weight:500;min-height:44px;transition:all 0.15s;" onmouseover="this.style.borderColor=\'#2563eb\';this.style.boxShadow=\'0 4px 12px rgba(0,0,0,0.08)\'" onmouseout="this.style.borderColor=\'#e2e8f0\';this.style.boxShadow=\'none\'">',
        f'{BASE}/p/salesforce-sales-cloud-consultant.html" style="display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:8px;border:1.5px solid #e2e8f0;text-decoration:none;color:#1e293b;background:#fff;font-size:0.85rem;font-weight:500;min-height:44px;transition:all 0.15s;" onmouseover="this.style.borderColor=\'#2563eb\';this.style.boxShadow=\'0 4px 12px rgba(0,0,0,0.08)\'" onmouseout="this.style.borderColor=\'#e2e8f0\';this.style.boxShadow=\'none\'">',
        'Sales Cloud Consultant → correct individual page'
    ),
    (
        '/p/salesforce-certifications-guide.html',
        '/p/salesforce-certifications-guide-all.html',
        'Footer "All Certification Guides" → correct slug'
    ),
    (
        '/p/about.html',
        '/p/about-krishnamohan-salesforce.html',
        'Footer KrishnaMohan / About → correct slug'
    ),
    (
        'Tableau Desktop Specialist',
        'Tableau Desktop Foundations',
        'Rename label: Tableau Desktop Specialist → Foundations (correct cert name)'
    ),
]

# The two remaining ai-specialist misrouted links are trickier since both point to the same wrong URL.
# We need to fix them in order of appearance:
# 1st occurrence = Marketing Cloud Email Specialist
# 2nd occurrence = Business Analyst  (but context shows it's Business Analyst label then ai-specialist href)
# 3rd occurrence = Tableau Desktop (handled separately below)
# Let's count and replace them individually using index-based replacement

def replace_nth(s, old, new, n):
    """Replace the n-th occurrence (0-indexed) of old with new."""
    idx = -1
    for i in range(n + 1):
        idx = s.find(old, idx + 1)
        if idx == -1:
            return s, False
    return s[:idx] + new + s[idx + len(old):], True

WRONG_AI_URL = f'{BASE}/p/salesforce-ai-specialist-certification.html'

# occurrence 0 → Business Analyst card (comes first in DOM)
content, ok = replace_nth(content, WRONG_AI_URL,
    f'{BASE}/p/salesforce-business-analyst.html', 0)
print(f"  {'✓' if ok else '✗'} Business Analyst → salesforce-business-analyst.html")

# occurrence 0 now → Marketing Cloud Email Specialist (was occurrence 1)
content, ok = replace_nth(content, WRONG_AI_URL,
    f'{BASE}/p/salesforce-marketing-cloud-email.html', 0)
print(f"  {'✓' if ok else '✗'} MC Email Specialist → salesforce-marketing-cloud-email.html")

# occurrence 0 now → Tableau Desktop (was occurrence 2)
content, ok = replace_nth(content, WRONG_AI_URL,
    f'{BASE}/p/salesforce-certified-tableau-desktop.html', 0)
print(f"  {'✓' if ok else '✗'} Tableau Desktop → salesforce-certified-tableau-desktop.html")

# Apply simple string replacements
for old, new, desc in fixes:
    if old in content:
        content = content.replace(old, new)
        print(f"  ✓ {desc}")
    else:
        print(f"  ✗ NOT FOUND: {desc}")

print(f"\nContent length: {original_len} → {len(content)}")

# Verify no remaining broken links
remaining = [
    'salesforce-javascript-developer-i-js',
    '/p/salesforce-certifications-guide.html"',
    '/p/about.html"',
]
for r in remaining:
    if r in content:
        print(f"  ⚠ Still present: {r}")
    else:
        print(f"  ✓ Cleared: {r}")

print("\nPushing update to Blogger...")
service.posts().update(
    blogId=BLOG_ID, postId=POST_ID,
    body={'title': title, 'content': content}
).execute()
print("  ✓ Post updated successfully")
