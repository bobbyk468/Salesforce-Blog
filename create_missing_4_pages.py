"""
Create 4 missing cert pages:
1. Salesforce Certified Marketing Cloud Engagement Foundations
2. Salesforce Certified Sales Foundations
3. Salesforce Certified Tableau Data Analyst
4. Salesforce Certified Tableau Desktop Foundations
"""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'
ALL_CERTS = f'{BASE}/p/salesforce-certifications-guide-all.html'

def page(title, track_label, track_url, back_label, emoji, exam_code, intro, domains, prereq_note='', badge_color='#0891b2'):
    prereq_html = f'<p style="background:#fef3c7;border-left:4px solid #f59e0b;padding:10px 14px;border-radius:6px;font-size:0.9rem;margin:16px 0;"><strong>Prerequisites Required:</strong> {prereq_note}</p>' if prereq_note else ''
    domain_rows = ''.join(
        f'<tr><td style="padding:8px 12px;border-bottom:1px solid #f1f5f9;">{d[0]}</td>'
        f'<td style="padding:8px 12px;border-bottom:1px solid #f1f5f9;text-align:right;font-weight:600;">{d[1]}%</td></tr>'
        for d in domains
    )
    back_btn = (
        f'<a href="{track_url}" style="display:inline-flex;align-items:center;gap:6px;'
        f'padding:9px 18px;border-radius:8px;background:#f1f5f9;border:1.5px solid #e2e8f0;'
        f'color:#1e4db7;text-decoration:none;font-size:0.88rem;font-weight:600;" '
        f'onmouseover="this.style.background=\'#dbeafe\'" '
        f'onmouseout="this.style.background=\'#f1f5f9\'">← {back_label}</a>'
    )
    return f'''<div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:860px;margin:0 auto;">
<nav style="font-size:0.82rem;color:#64748b;margin-bottom:18px;">
  <a href="{BASE}" style="color:#1e4db7;text-decoration:none;">Home</a> ›
  <a href="{ALL_CERTS}" style="color:#1e4db7;text-decoration:none;">All Certifications</a> ›
  <a href="{track_url}" style="color:#1e4db7;text-decoration:none;">{track_label}</a> ›
  <span style="color:#334155;">{title}</span>
</nav>

<div style="background:linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0891b2 100%);border-radius:14px;padding:34px 30px;color:#fff;margin-bottom:28px;">
  <span style="background:rgba(255,255,255,.18);padding:4px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;display:inline-block;margin-bottom:12px;">{emoji} {track_label}</span>
  <h1 style="font-size:1.7rem;font-weight:800;margin:0 0 8px;">{title}</h1>
  <p style="opacity:.88;margin:0;font-size:0.95rem;">Exam Code: {exam_code} &bull; Updated Winter &#39;26</p>
</div>

{prereq_html}

<h2 style="font-size:1.15rem;font-weight:700;color:#1e3a8a;margin:24px 0 10px;">About This Certification</h2>
<p style="color:#334155;line-height:1.7;">{intro}</p>

<h2 style="font-size:1.15rem;font-weight:700;color:#1e3a8a;margin:24px 0 10px;">Exam Domains</h2>
<table style="width:100%;border-collapse:collapse;background:#fff;border:1.5px solid #e2e8f0;border-radius:10px;overflow:hidden;font-size:0.9rem;">
  <thead><tr style="background:#1e3a8a;color:#fff;">
    <th style="padding:10px 12px;text-align:left;">Domain</th>
    <th style="padding:10px 12px;text-align:right;width:80px;">Weight</th>
  </tr></thead>
  <tbody>{domain_rows}</tbody>
</table>

<div style="margin-top:32px;text-align:center;">{back_btn}</div>
</div>'''


PAGES = [
    {
        "title": "Salesforce Certified Marketing Cloud Engagement Foundations",
        "content": page(
            title="Salesforce Certified Marketing Cloud Engagement Foundations",
            track_label="Marketer Track",
            track_url=f"{BASE}/p/salesforce-marketer-certifications.html",
            back_label="Back to Marketer Certifications",
            emoji="📣",
            exam_code="MC-101",
            intro="The Salesforce Certified Marketing Cloud Engagement Foundations certification is designed for individuals who have a foundational understanding of the Salesforce platform and up to six months of experience with Salesforce Marketing Cloud Engagement. It validates basic skills in email marketing, data management, and Marketing Cloud navigation.",
            domains=[
                ("Marketing Cloud Basics", 32),
                ("Email Studio", 28),
                ("Data Management and Subscribers", 22),
                ("Analytics and Reporting", 18),
            ],
        ),
    },
    {
        "title": "Salesforce Certified Sales Foundations",
        "content": page(
            title="Salesforce Certified Sales Foundations",
            track_label="Administrator Track",
            track_url=f"{BASE}/p/salesforce-administrator.html",
            back_label="Back to Administrator Certifications",
            emoji="🛡️",
            exam_code="SALES-FOUND",
            intro="Salesforce Certified Sales Foundations holders exemplify sales excellence using a customer-centric methodology. This certification validates foundational knowledge of Salesforce sales tools, pipeline management, opportunity tracking, and how to drive sales productivity on the Salesforce Platform.",
            domains=[
                ("Sales Process and Methodology", 30),
                ("Salesforce Sales Cloud Basics", 28),
                ("Pipeline and Opportunity Management", 24),
                ("Reporting and Dashboards for Sales", 18),
            ],
        ),
    },
    {
        "title": "Salesforce Certified Tableau Data Analyst",
        "content": page(
            title="Salesforce Certified Tableau Data Analyst",
            track_label="Consultant Track",
            track_url=f"{BASE}/p/salesforce-consultant-certifications.html",
            back_label="Back to Consultant Certifications",
            emoji="🤝",
            exam_code="TABLEAU-DA",
            intro="Salesforce Certified Tableau Data Analysts enable stakeholders to make business decisions by understanding the business problem, identifying data to explore for analysis, and delivering actionable insights. They have proven skills in connecting to data, creating visualisations, building dashboards, and sharing insights using Tableau.",
            domains=[
                ("Connect and Transform Data", 25),
                ("Explore and Analyse Data", 30),
                ("Create Charts and Visualisations", 25),
                ("Build Dashboards and Stories", 20),
            ],
        ),
    },
    {
        "title": "Salesforce Certified Tableau Desktop Foundations",
        "content": page(
            title="Salesforce Certified Tableau Desktop Foundations",
            track_label="Consultant Track",
            track_url=f"{BASE}/p/salesforce-consultant-certifications.html",
            back_label="Back to Consultant Certifications",
            emoji="🤝",
            exam_code="TABLEAU-FOUND",
            intro="The Salesforce Certified Tableau Desktop Foundations certification is designed for individuals who have foundational skills and understanding of Tableau Desktop and at least 3 months of applying this understanding in the product. It validates the ability to connect to data sources, create basic visualisations, and share insights.",
            domains=[
                ("Connecting to Data", 20),
                ("Simplifying and Sorting Data", 15),
                ("Organising Data into Groups", 15),
                ("Creating Basic Charts", 25),
                ("Saving and Publishing Workbooks", 25),
            ],
        ),
    },
]

print("=== Creating 4 missing cert pages ===\n")
created = []
for p_data in PAGES:
    resp = service.pages().insert(blogId=BLOG_ID, body={
        'title': p_data['title'],
        'content': p_data['content'],
    }).execute()
    slug = resp['url'].split('/p/')[-1]
    pid  = resp['id']
    url  = resp['url']
    print(f"  ✓ {p_data['title']}")
    print(f"    slug={slug}  id={pid}")
    created.append({'title': p_data['title'], 'slug': slug, 'id': pid, 'url': url})
    time.sleep(2)

print(f"\n=== All 4 pages created ===")
for c in created:
    print(f"  {c['url']}")
