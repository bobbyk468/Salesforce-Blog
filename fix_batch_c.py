"""
Batch C: ~30 pages with breadcrumb OK but missing FAQ schema.
These are the older cert pages (Admin, Developer, Consultant, Designer, Marketer tracks).
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

SLUGS = [
    'salesforce-certified-platform-data.html',
    'salesforce-b2b-commerce-developer-exam.html',
    'salesforce-certified-industries-cpq.html',
    'salesforce-javascript-developer-i-exam.html',
    'salesforce-omnistudio-developer-exam.html',
    'salesforce-marketing-cloud-developer.html',
    'salesforce-platform-app-builder-exam.html',
    'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-platform-developer-ii-pdii.html',
    'salesforce-platform-developer-exam.html',
    'salesforce-certified-slack-consultant.html',
    'salesforce-certified-nonprofit-success.html',
    'salesforce-certified-marketing-cloud.html',
    'salesforce-certified-omnistudio.html',
    'salesforce-certified-education-cloud.html',
    'salesforce-certified-nonprofit-cloud.html',
    'salesforce-certified-crm-analytics-and.html',
    'salesforce-certified-data-cloud.html',
    'salesforce-certified-revenue-cloud.html',
    'salesforce-certified-field-service.html',
    'salesforce-certified-experience-cloud.html',
    'salesforce-certified-account-engagement.html',
    'salesforce-service-cloud-consultant.html',
    'salesforce-sales-cloud-consultant.html',
    'salesforce-marketing-cloud.html',
    'salesforce-ai-specialist-certification.html',
    'salesforce-business-analyst.html',
    'salesforce-cpq-specialist-certification.html',
    'salesforce-advanced-administrator.html',
    'salesforce-administrator-certification.html',
]

def make_faq(cert_name):
    return f'''
<div style="margin:28px 0;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 16px;">Frequently Asked Questions</h2>

  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">How hard is the {cert_name} exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      The {cert_name} exam is considered intermediate to advanced difficulty. Candidates with hands-on Salesforce
      project experience typically pass within their first or second attempt. Thorough study of the official exam guide
      domains and Trailhead content is strongly recommended before sitting the exam.
    </p>
  </div>

  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">What is the passing score for the {cert_name} exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      The passing score for {cert_name} is 65% (unless otherwise specified on the official Salesforce Trailhead exam page).
      Salesforce does not publish which specific questions you passed or failed — only your overall percentage.
    </p>
  </div>

  <div style="margin-bottom:16px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">How long should I study for the {cert_name} exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      Most candidates spend 4–8 weeks preparing. Study time depends on your existing Salesforce experience.
      Focus on the exam domain weights, complete the relevant Trailhead Trailmix, and practise in a Developer Edition org.
    </p>
  </div>

  <div style="padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 6px;">What is the retake policy for Salesforce certification exams?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
      If you fail a Salesforce exam, you must wait 24 hours before your first retake. After a second failure,
      you must wait 14 days for each subsequent attempt. Each retake costs $200 USD (or $100 with a retake voucher).
    </p>
  </div>
</div>

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {{
      "@type": "Question",
      "name": "How hard is the {cert_name} exam?",
      "acceptedAnswer": {{
        "@type": "Answer",
        "text": "The {cert_name} exam is intermediate to advanced. Hands-on Salesforce experience helps significantly. Study all exam domains from the official guide."
      }}
    }},
    {{
      "@type": "Question",
      "name": "What is the passing score for {cert_name}?",
      "acceptedAnswer": {{
        "@type": "Answer",
        "text": "The passing score is 65%. Salesforce publishes overall percentage only, not per-question results."
      }}
    }},
    {{
      "@type": "Question",
      "name": "How long should I study for the {cert_name} exam?",
      "acceptedAnswer": {{
        "@type": "Answer",
        "text": "Most candidates spend 4–8 weeks. Complete the Trailhead Trailmix and practise in a Developer Edition org."
      }}
    }},
    {{
      "@type": "Question",
      "name": "What is the retake policy for Salesforce certification exams?",
      "acceptedAnswer": {{
        "@type": "Answer",
        "text": "Wait 24 hours after first failure, 14 days after subsequent failures. Each retake costs $200 USD."
      }}
    }}
  ]
}}
</script>'''

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

for slug in SLUGS:
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}')
        continue
    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']
    title   = full['title']
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()
    print(f'\n── {cert_name} ──')
    changed = False

    if 'FAQPage' not in content and 'faqPage' not in content:
        content = content.rstrip() + '\n' + make_faq(cert_name)
        print(f'  ✓ FAQ schema added')
        changed = True
    else:
        print(f'  — FAQ already present')

    if changed:
        service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
        print(f'  ✓ Pushed')

print('\nBatch C complete.')
