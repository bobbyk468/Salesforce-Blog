"""
Fix hub/track pages (Pages 2-9):
1. Add breadcrumb nav where missing
2. Add author bio where missing
3. Expand Designer track page (thin content)
"""
import re
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

ALL_CERTS_URL = f'{BASE}/p/salesforce-certifications-guide-all.html'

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

def make_breadcrumb(track_label):
    return f'''<nav aria-label="Breadcrumb" style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a>
  <span style="margin:0 6px;">›</span>
  <a href="{ALL_CERTS_URL}" style="color:#1e4db7;text-decoration:none;">All Certifications</a>
  <span style="margin:0 6px;">›</span>
  <span style="color:#334155;">{track_label}</span>
</nav>'''

def add_breadcrumb(content, track_label):
    if 'Breadcrumb' in content or 'breadcrumb' in content.lower():
        return content, False
    bc = make_breadcrumb(track_label)
    m = re.search(r'(<div\s)', content, re.I)
    if m:
        return content[:m.start()] + bc + '\n' + content[m.start():], True
    return bc + '\n' + content, True

def add_author_bio(content):
    if 'KrishnaMohan' in content:
        return content, False
    return content.rstrip() + '\n' + AUTHOR_BIO, True

# Hub pages config: (label for breadcrumb, slug)
HUB_PAGES = [
    ('Administrator Track', 'salesforce-administrator.html'),
    ('Developer Track',     'salesforce-developer-certifications.html'),
    ('Architect Track',     'salesforce-architect-certifications.html'),
    ('Consultant Track',    'salesforce-consultant-certifications.html'),
    ('Marketer Track',      'salesforce-marketer-certifications.html'),
    ('Designer Track',      'salesforce-designer-certifications.html'),
    ('Accredited Professional', 'salesforce-accredited-professional.html'),
    ('Sales Professional',  'salesforce-sales-professional.html'),
]

# Fetch page index
all_pages = service.pages().list(
    blogId=BLOG_ID, maxResults=500, status='LIVE',
    fields='items(id,title,url)'
).execute().get('items', [])
page_by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

# ── Designer Track expanded content ─────────────────────────
DESIGNER_EXTRA = '''
<div style="background:#eff6ff;border-radius:12px;padding:20px 24px;margin:24px 0;border:1px solid #bfdbfe;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;margin:0 0 12px;">Why Pursue a Salesforce Designer Certification?</h2>
  <p style="font-size:0.88rem;color:#475569;margin:0 0 10px;line-height:1.6;">
    The Designer track is Salesforce's newest credential family, launched in 2022. These certifications validate your ability to
    create intuitive, human-centred Salesforce experiences — skills increasingly demanded as organisations move away from clunky
    out-of-the-box UIs toward purpose-built applications.
  </p>
  <p style="font-size:0.88rem;color:#475569;margin:0;line-height:1.6;">
    Both certifications (Platform Strategy Designer and UX Designer) complement any Salesforce role. Administrators and consultants
    who add a Designer credential report higher project win rates and faster user adoption on their implementations.
  </p>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Certification Comparison</h2>
  <div style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
      <tr>
        <th style="padding:10px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:left;">Credential</th>
        <th style="padding:10px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;">Questions</th>
        <th style="padding:10px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;">Time</th>
        <th style="padding:10px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;">Pass Score</th>
        <th style="padding:10px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;">Best For</th>
      </tr>
      <tr>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#334155;font-weight:600;">UX Designer</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;text-align:center;">60</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;text-align:center;">105 min</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;text-align:center;">65%</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;">Admins &amp; devs who design Lightning apps</td>
      </tr>
      <tr>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#334155;font-weight:600;">Platform Strategy Designer</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;text-align:center;">60</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;text-align:center;">105 min</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;text-align:center;">65%</td>
        <td style="padding:10px 14px;border:1px solid #e2e8f0;color:#475569;">Architects &amp; consultants setting platform strategy</td>
      </tr>
    </table>
  </div>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Exam Domain Breakdown</h2>

  <h3 style="font-size:0.95rem;font-weight:700;color:#1e4db7;margin:16px 0 8px;">UX Designer (65 questions · 65% pass)</h3>
  <ul style="margin:4px 0 14px 20px;padding:0;font-size:0.88rem;color:#475569;line-height:1.7;">
    <li>Discovery &amp; Research Methods — 17%</li>
    <li>UX Fundamentals — 17%</li>
    <li>Declarative Design with Lightning App Builder — 25%</li>
    <li>Testing &amp; Feedback — 12%</li>
    <li>Conceptual Design (User Stories, Personas) — 17%</li>
    <li>Prototyping — 12%</li>
  </ul>

  <h3 style="font-size:0.95rem;font-weight:700;color:#1e4db7;margin:16px 0 8px;">Platform Strategy Designer (60 questions · 65% pass)</h3>
  <ul style="margin:4px 0 14px 20px;padding:0;font-size:0.88rem;color:#475569;line-height:1.7;">
    <li>Strategy &amp; Vision — 23%</li>
    <li>Business Acumen — 20%</li>
    <li>Stakeholder Management — 17%</li>
    <li>Solution Design — 20%</li>
    <li>Outcome Measurement — 20%</li>
  </ul>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Frequently Asked Questions</h2>

  <div style="margin-bottom:14px;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 4px;">Which Designer certification should I take first?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.55;">
      Start with UX Designer if you work hands-on in Salesforce (admin, developer). Choose Platform Strategy Designer if you
      work at the solution or architecture level and need to justify platform decisions to stakeholders.
    </p>
  </div>
  <div style="margin-bottom:14px;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 4px;">Do I need a prerequisite to sit the Designer exams?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.55;">
      No prerequisites are required for either Designer certification. However, practical experience using Lightning App Builder
      and Salesforce Flow is strongly recommended before attempting UX Designer.
    </p>
  </div>
  <div style="margin-bottom:14px;">
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 4px;">How long should I study for a Salesforce Designer exam?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.55;">
      Most candidates spend 4–6 weeks studying. Complete the Trailhead Trailmix for each exam, review the official exam guide,
      and practise with Lightning App Builder in a Developer Edition org.
    </p>
  </div>
  <div>
    <p style="font-weight:700;color:#1e3a8a;font-size:0.9rem;margin:0 0 4px;">What salary uplift does a Designer cert offer?</p>
    <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.55;">
      Salesforce UX Designer and Platform Strategy Designer credentials are niche — which makes them valuable. Professionals
      who add a Designer credential to an existing Admin or Developer cert typically report 10–15% salary increases as they
      move into higher-value UX/strategy consulting roles.
    </p>
  </div>
</div>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Which Salesforce Designer certification should I take first?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Start with UX Designer if you work hands-on in Salesforce. Choose Platform Strategy Designer if you work at solution or architecture level."
      }
    },
    {
      "@type": "Question",
      "name": "Do I need a prerequisite for Salesforce Designer certifications?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "No prerequisites required. Practical Lightning App Builder experience is recommended."
      }
    },
    {
      "@type": "Question",
      "name": "How long to study for a Salesforce Designer exam?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Most candidates spend 4–6 weeks. Complete the Trailhead Trailmix and practise in a Developer Edition org."
      }
    }
  ]
}
</script>

<div style="margin-top:20px;padding:14px 18px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;font-size:0.82rem;color:#64748b;">
  <strong style="color:#1e3a8a;">Related Salesforce Certifications:</strong>
  <a href="{BASE}/p/salesforce-administrator-certification.html" style="color:#1e4db7;margin:0 8px;">Administrator</a> ·
  <a href="{BASE}/p/salesforce-platform-developer-exam.html" style="color:#1e4db7;margin:0 8px;">Platform Developer I</a> ·
  <a href="{BASE}/p/salesforce-platform-app-builder-exam.html" style="color:#1e4db7;margin:0 8px;">App Builder</a> ·
  <a href="{BASE}/p/salesforce-certified-application.html" style="color:#1e4db7;margin:0 8px;">Application Architect</a>
</div>
'''.replace('{BASE}', BASE)

# ── Process each hub page ─────────────────────────────────
for track_label, slug in HUB_PAGES:
    print(f"\n── {track_label} ({slug}) ──")
    pg_meta = page_by_slug.get(slug)
    if not pg_meta:
        pg_meta = next((p for p in all_pages if slug in p['url']), None)
    if not pg_meta:
        print(f'  ✗ NOT FOUND')
        continue

    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg_meta['id'], fields='id,title,content').execute()
    content = full['content']
    title = full['title']
    changed = False

    # Breadcrumb
    content, bc_added = add_breadcrumb(content, track_label)
    if bc_added:
        print(f'  ✓ Breadcrumb added')
        changed = True
    else:
        print(f'  — Breadcrumb already present')

    # Author bio
    content, auth_added = add_author_bio(content)
    if auth_added:
        print(f'  ✓ Author bio added')
        changed = True
    else:
        print(f'  — Author bio already present')

    # Designer: expand thin content
    if slug == 'salesforce-designer-certifications.html' and len(content) < 8000:
        print(f'  ✓ Expanding Designer page (was {len(content)} chars)')
        content = content.rstrip() + '\n' + DESIGNER_EXTRA
        print(f'    Now {len(content)} chars')
        changed = True

    if changed:
        service.pages().update(
            blogId=BLOG_ID, pageId=pg_meta['id'],
            body={'title': title, 'content': content}
        ).execute()
        print(f'  ✓ Pushed to Blogger')
    else:
        print(f'  (No changes needed)')

print('\n=== Hub page fixes complete ===')
