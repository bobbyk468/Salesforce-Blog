"""
Batch A: 12 pages missing breadcrumb + FAQ schema + meta description
(Tableau, MuleSoft Platform Architect, System Architect, Application Architect, etc.)
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'
ALL_CERTS = f'{BASE}/p/salesforce-certifications-guide-all.html'

SLUGS = [
    'salesforce-certified-tableau-desktop.html',
    'salesforce-certified-tableau-data.html',
    'salesforce-certified-technical_01637671919.html',
    'salesforce-certified-technical.html',
    'salesforce-certified-tableau-architect.html',
    'salesforce-certified-system-architect.html',
    'salesforce-certified-mulesoft-platform_01448473433.html',
    'salesforce-certified-mulesoft-platform.html',
    'salesforce-certified-application.html',
    'salesforce-certified-tableau-consultant.html',
    'salesforce-certified-mulesoft.html',
    'salesforce-certified-mulesoft-catalyst.html',
]

AUTHOR_BIO = '''<div style="margin-top:36px;padding:20px 24px;background:#f0f9ff;border-radius:12px;border:1px solid #bae6fd;display:flex;gap:16px;align-items:flex-start;">
  <div style="flex-shrink:0;width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,#1e3a8a,#0891b2);display:flex;align-items:center;justify-content:center;color:#fff;font-size:1.4rem;font-weight:700;">K</div>
  <div>
    <div style="font-weight:700;color:#1e3a8a;font-size:0.95rem;">KrishnaMohan</div>
    <div style="font-size:0.8rem;color:#0891b2;margin-bottom:6px;">Salesforce Certified Professional · Since 2015</div>
    <p style="font-size:0.83rem;color:#475569;margin:0;line-height:1.55;">
      6× Salesforce certified (Administrator, App Builder, Platform Developer I, Sales Cloud, Service Cloud, AI Associate).
      Based in Hyderabad, India. Maintained this free study resource since 2015, updated every Salesforce release cycle.
    </p>
  </div>
</div>'''

def make_breadcrumb(cert_label):
    return f'''<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;">{cert_label}</span>
</nav>'''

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
        "text": "The {cert_name} exam is intermediate to advanced. Candidates with hands-on Salesforce experience typically pass within the first or second attempt."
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

def make_meta(cert_name):
    return f'<meta name="description" content="{cert_name} Exam Guide 2026 — Exam domains, practice questions, and passing score tips. Free study guide by KrishnaMohan. Updated Winter \'26." />'

# Fetch page index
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
    # Extract cert name from title (remove "Exam Guide 2026 | ..." suffix)
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()
    print(f'\n── {cert_name} ({slug}) ──')
    changed = False

    # 1. Meta description (prepend if missing)
    if 'name="description"' not in content and "name='description'" not in content:
        meta_tag = make_meta(cert_name)
        content = meta_tag + '\n' + content
        print(f'  ✓ Meta description added')
        changed = True

    # 2. Breadcrumb
    if 'Breadcrumb' not in content and 'breadcrumb' not in content.lower():
        bc = make_breadcrumb(cert_name)
        m = re.search(r'(<div\s)', content, re.I)
        pos = m.start() if m else 0
        content = content[:pos] + bc + '\n' + content[pos:]
        print(f'  ✓ Breadcrumb added')
        changed = True

    # 3. FAQ schema
    if 'FAQPage' not in content:
        content = content.rstrip() + '\n' + make_faq(cert_name)
        print(f'  ✓ FAQ schema added')
        changed = True

    # 4. Author bio
    if 'KrishnaMohan' not in content:
        content = content.rstrip() + '\n' + AUTHOR_BIO
        print(f'  ✓ Author bio added')
        changed = True

    if changed:
        service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
        print(f'  ✓ Pushed')
    else:
        print(f'  (no changes needed)')

print('\nBatch A complete.')
