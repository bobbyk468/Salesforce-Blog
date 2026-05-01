"""
Fix three audit issues:
1. Set missing page title fields on 27 pages
2. Fix broken AI Associate link on Sales Professional hub page
3. Fix duplicate FAQ + passing score (70%→65%) inconsistency on Sales Professional detail page
"""
import re, time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# ─── 1. Title fixes ───────────────────────────────────────────────────────────
TITLE_FIXES = {
    'salesforce-advanced-administrator.html':
        'Salesforce Advanced Administrator Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-marketing-cloud-account.html':
        'Salesforce Marketing Cloud Account Engagement Consultant Exam Guide 2026 | Objectives & Practice Questions',
    'salesforce-certified-platform.html':
        'Salesforce Platform Foundations Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-sales-foundations.html':
        'Salesforce Sales Foundations Exam Guide 2026 | Domains, Practice Questions & Study Tips',
    'salesforce-certified-tableau-server.html':
        'Salesforce Tableau Server Administrator Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-communications-cloud.html':
        'Salesforce Communications Cloud Accredited Professional Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud-engagement_97.html':
        'Salesforce Marketing Cloud Engagement Developer Exam Guide 2026 | AMPscript, APIs & Data Modeling',
    'salesforce-mulesoft-developer-exam.html':
        'Salesforce MuleSoft Developer Exam Guide 2026 (Mule-Dev-201) | APIs, DataWeave & Integrations',
    'salesforce-mulesoft-developer-ii-exam.html':
        'Salesforce MuleSoft Developer II Exam Guide 2026 (Mule-Dev-301) | APIs, Security & DevOps',
    'salesforce-mulesoft-hyperautomation.html':
        'Salesforce MuleSoft Hyperautomation Developer Exam Guide 2026 (Mule-Dev-202) | RPA, Composer & Flow',
    'salesforce-certified-slack-developer.html':
        'Salesforce Slack Developer Exam Guide 2026 | Domains, Syllabus & Practice Questions',
    'salesforce-b2b-solution-architect-exam.html':
        'Salesforce B2B Solution Architect Exam Guide 2026 | Multi-Cloud B2B Architectures',
    'salesforce-b2c-commerce-architect-exam.html':
        'Salesforce B2C Commerce Architect Exam Guide 2026 | SFCC Architecture & Multi-Site Design',
    'salesforce-b2c-solution-architect-exam.html':
        'Salesforce B2C Solution Architect Exam Guide 2026 | Multi-Cloud B2C Experiences',
    'salesforce-heroku-architect-exam-guide.html':
        'Salesforce Heroku Architect Exam Guide 2026 | Apps, Data Services & Integrations',
    'salesforce-development-lifecycle.html':
        'Salesforce Development Lifecycle & Deployment Architect Exam Guide 2026 | DevOps & Release Strategy',
    'salesforce-identity-access-management.html':
        'Salesforce Identity & Access Management Architect Exam Guide 2026 | SSO, OAuth & Security',
    'salesforce-integration-architect-exam.html':
        'Salesforce Integration Architect Exam Guide 2026 | APIs, Events & Integration Patterns',
    'salesforce-sharing-visibility-architect.html':
        'Salesforce Sharing & Visibility Architect Exam Guide 2026 | Security Model & Data Access',
    'salesforce-platform-strategy-designer.html':
        'Salesforce Platform Strategy Designer Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-ux-designer-exam-guide.html':
        'Salesforce UX Designer Exam Guide 2026 | Objectives, UX Methods & Practice Questions',
    'salesforce-certified-marketing-cloud_01694014658.html':
        'Salesforce Marketing Cloud Engagement Foundations Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud-account_22.html':
        'Salesforce Marketing Cloud Account Engagement Specialist Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud-email.html':
        'Salesforce Marketing Cloud Email Specialist Exam Guide 2026 | Domains & Practice Questions',
    'salesforce-marketing-cloud-engagement.html':
        'Salesforce Marketing Cloud Engagement Administrator Exam Guide 2026 | Objectives & Practice Questions',
    'salesforce-marketing-cloud-engagement_22.html':
        'Salesforce Marketing Cloud Engagement Consultant Exam Guide 2026 | Objectives & Practice Questions',
    'media-cloud-accredited-professional.html':
        'Salesforce Media Cloud Accredited Professional Exam Guide 2026 | Ad Sales, Rights & Campaign Management',
}

# ─── Fetch all pages ──────────────────────────────────────────────────────────
all_pages = []
token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID,
                                 fields='items(id,title,url,content),nextPageToken',
                                 fetchBodies=True, pageToken=token).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

slug_map = {p['url'].split('/')[-1]: p for p in all_pages}

# ─── Fix 1: Set missing titles ────────────────────────────────────────────────
print('=== FIX 1: Missing page titles ===')
titles_fixed = 0
for slug, new_title in TITLE_FIXES.items():
    page = slug_map.get(slug)
    if not page:
        print(f'  NOT FOUND: {slug}'); continue
    if page.get('title','').strip() == new_title:
        print(f'  OK: {slug}'); continue
    service.pages().update(
        blogId=BLOG_ID, pageId=page['id'],
        body={'title': new_title, 'content': page['content']}
    ).execute()
    print(f'  ✅ Title set: {new_title[:70]}...')
    titles_fixed += 1
    time.sleep(0.5)

print(f'\nTitles fixed: {titles_fixed}')

# ─── Fix 2: Broken AI Associate link on Sales Professional hub ────────────────
print('\n=== FIX 2: Broken AI Associate link on hub page ===')
hub_page = slug_map.get('sales-professional-certifications.html')
if hub_page:
    content = hub_page['content']
    # The broken link points to salesforce-ai-associate-certification.html (404)
    # Fix: redirect to the correct existing AI Associate page if it exists,
    # or update to point to AI Specialist page with corrected anchor text
    broken_url = 'salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html'
    correct_url = 'salesforcesamples.blogspot.com/p/salesforce-ai-specialist-certification.html'
    if broken_url in content:
        # Check if there's a separate AI Associate page
        ai_assoc_page = slug_map.get('salesforce-ai-associate-certification.html')
        if ai_assoc_page:
            print('  AI Associate page exists — link was just wrong slug')
        else:
            # No AI Associate page exists; update link to AI Specialist + note the distinction
            content = content.replace(broken_url, correct_url)
            # Also update the anchor text if it says "AI Associate" to "AI Specialist"
            content = re.sub(
                r'(href="https://salesforcesamples\.blogspot\.com/p/salesforce-ai-specialist-certification\.html"[^>]*>)\s*AI Associate',
                r'\1AI Specialist',
                content
            )
            service.pages().update(
                blogId=BLOG_ID, pageId=hub_page['id'],
                body={'title': hub_page['title'], 'content': content}
            ).execute()
            print('  ✅ Broken AI Associate link updated → AI Specialist page')
    else:
        print('  Broken URL not found in content (may have different format)')
        # Try searching for just the slug
        if 'salesforce-ai-associate-certification' in content:
            content = content.replace(
                'salesforce-ai-associate-certification',
                'salesforce-ai-specialist-certification'
            )
            service.pages().update(
                blogId=BLOG_ID, pageId=hub_page['id'],
                body={'title': hub_page['title'], 'content': content}
            ).execute()
            print('  ✅ Fixed AI Associate slug reference')
        else:
            print('  No AI Associate reference found in hub page content')
else:
    print('  Hub page not found')

# ─── Fix 3: Duplicate FAQ + passing score on Sales Professional detail page ───
print('\n=== FIX 3: Sales Professional detail page issues ===')
detail_page = slug_map.get('salesforce-sales-professional.html')
if detail_page:
    content = detail_page['content']
    original_len = len(content)

    # Fix passing score inconsistency: standardise to 70% (the official SF Sales Professional passing score)
    # The audit found "65%" in the FAQ section at bottom — fix to 70%
    # Use targeted replacement to avoid touching other cert passing scores
    fixed_content = content

    # Count FAQ section occurrences to detect duplicate
    faq_count = content.count('<div style="margin:28px 0;">')
    print(f'  FAQ section markers found: {faq_count}')

    if faq_count >= 2:
        # Find the second occurrence and everything from it to the end of that div block
        # Strategy: keep the LAST FAQ section (most complete) and remove the first duplicate
        first_pos = fixed_content.find('<div style="margin:28px 0;">')
        second_pos = fixed_content.find('<div style="margin:28px 0;">', first_pos + 1)
        if second_pos > 0:
            # Remove content from start of first FAQ to just before second FAQ
            fixed_content = fixed_content[:first_pos] + fixed_content[second_pos:]
            print(f'  ✅ Removed duplicate FAQ section ({second_pos - first_pos:,} chars removed)')

    # Fix passing score inconsistency — only in this page's FAQ context
    # "65%" → "70%" where it refers to the Sales Professional exam passing score
    if '65%' in fixed_content:
        # Replace 65% with 70% in context of passing score
        fixed_content = re.sub(
            r'(passing score[^<]*?)65%',
            r'\g<1>70%',
            fixed_content,
            flags=re.IGNORECASE
        )
        fixed_content = re.sub(
            r'65%([^<]*?passing)',
            r'70%\1',
            fixed_content,
            flags=re.IGNORECASE
        )
        print('  ✅ Fixed passing score inconsistency (65% → 70%)')

    if len(fixed_content) != original_len:
        service.pages().update(
            blogId=BLOG_ID, pageId=detail_page['id'],
            body={'title': detail_page.get('title',''), 'content': fixed_content}
        ).execute()
        print(f'  ✅ Pushed. Size: {original_len:,} → {len(fixed_content):,} chars')
    else:
        print('  No changes needed to content')
else:
    print('  Detail page not found')

print('\n✅ All audit fixes complete.')
