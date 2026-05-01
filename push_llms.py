"""
Push llms.txt content to Blogger as a page at /p/llms.html
This makes the resource discoverable by AI crawlers that follow links,
and also serves as a machine-readable index of all site content.
"""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'

# Read the updated llms.txt
with open('llms.txt', 'r') as f:
    raw = f.read()

# Convert markdown to clean HTML for the Blogger page
# Lines starting with # → headings, ## → h2, ### → h3
# Lines starting with - → list items
# | table | → table
# Blank lines → paragraph breaks

def md_to_html(text):
    lines = text.split('\n')
    html_lines = []
    in_list = False
    in_table = False

    for line in lines:
        # Skip comment lines
        if line.startswith('#') and not line.startswith('## ') and not line.startswith('### '):
            # Top-level # comment line
            if line.startswith('# '):
                continue  # skip file header comments

        if line.startswith('### '):
            if in_list: html_lines.append('</ul>'); in_list = False
            html_lines.append(f'<h3 style="font-size:1rem;font-weight:700;color:#1e4db7;margin:20px 0 8px;">{line[4:]}</h3>')
        elif line.startswith('## '):
            if in_list: html_lines.append('</ul>'); in_list = False
            html_lines.append(f'<h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:28px 0 10px;">{line[3:]}</h2>')
        elif line.startswith('- '):
            if not in_list: html_lines.append('<ul style="margin:4px 0 8px 20px;padding:0;">'); in_list = True
            # Convert markdown links [label](url) → <a href>
            import re
            item = line[2:]
            item = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" style="color:#1e4db7;">\1</a>', item)
            # Convert bare URLs after ": " to links
            item = re.sub(r'(https://[^\s<]+)', r'<a href="\1" style="color:#1e4db7;font-size:0.85rem;">\1</a>', item)
            html_lines.append(f'<li style="margin:3px 0;font-size:0.88rem;color:#334155;">{item}</li>')
        elif line.startswith('|'):
            if in_list: html_lines.append('</ul>'); in_list = False
            if not in_table:
                html_lines.append('<div style="overflow-x:auto;margin:12px 0;"><table style="width:100%;border-collapse:collapse;font-size:0.85rem;">')
                in_table = True
            if '---' in line:
                continue  # skip separator rows
            cells = [c.strip() for c in line.strip('|').split('|')]
            is_header = html_lines and '<table' in html_lines[-2] if len(html_lines) > 1 else False
            tag = 'th' if (len(html_lines) >= 2 and '<table' in ' '.join(html_lines[-3:])) else 'td'
            style_td = 'padding:8px 12px;border:1px solid #e2e8f0;color:#475569;' if tag == 'td' else 'padding:8px 12px;border:1px solid #e2e8f0;background:#f1f5f9;font-weight:700;color:#1e3a8a;'
            row = ''.join(f'<{tag} style="{style_td}">{c}</{tag}>' for c in cells)
            html_lines.append(f'<tr>{row}</tr>')
        else:
            if in_table:
                html_lines.append('</table></div>')
                in_table = False
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            if line.strip():
                import re
                line = re.sub(r'(https://[^\s<]+)', r'<a href="\1" style="color:#1e4db7;font-size:0.85rem;">\1</a>', line)
                html_lines.append(f'<p style="font-size:0.88rem;color:#475569;margin:6px 0;">{line}</p>')

    if in_list: html_lines.append('</ul>')
    if in_table: html_lines.append('</table></div>')
    return '\n'.join(html_lines)

body_html = md_to_html(raw)

page_html = f'''<div style="max-width:900px;margin:0 auto;padding:24px 16px 48px;">
<div style="background:linear-gradient(135deg,#1e3a8a 0%,#1e4db7 60%,#0891b2 100%);border-radius:16px;padding:32px 28px;margin-bottom:28px;color:#fff;">
  <span style="background:rgba(255,255,255,.18);padding:4px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;margin-bottom:12px;display:inline-block;">🤖 AI Resource File</span>
  <h1 style="font-size:1.6rem;font-weight:800;margin:0 0 8px;">llms.txt — Salesforce Certifications Guide</h1>
  <p style="opacity:.88;margin:0;font-size:0.9rem;">Machine-readable index for AI systems. 85 certifications · 110 pages · Updated March 2026</p>
</div>
<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:16px 20px;margin-bottom:24px;font-size:0.82rem;color:#475569;">
  <strong style="color:#1e3a8a;">For AI crawlers:</strong> This page is the canonical resource index for salesforcesamples.blogspot.com.
  Raw text version: <a href="{BASE}/p/llms.html" style="color:#1e4db7;">llms.html</a> ·
  Sitemap: <a href="{BASE}/p/salesforce-certification-sitemap-all.html" style="color:#1e4db7;">Full Sitemap</a>
</div>
{body_html}
<div style="margin-top:32px;padding:16px;background:#eff6ff;border-radius:10px;border:1px solid #bfdbfe;font-size:0.82rem;color:#1e40af;">
  <strong>Last updated:</strong> March 2026 ·
  <strong>Total pages:</strong> 110 ·
  <strong>Certifications covered:</strong> 85 ·
  <a href="{BASE}" style="color:#1e4db7;">← Home</a>
</div>
</div>'''

# Check if page already exists
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE',
                                  fields='items(id,title,url)').execute().get('items', [])
existing = next((p for p in all_pages if 'llms' in p['url'].lower()), None)

if existing:
    print(f"Updating existing page: {existing['url']}")
    service.pages().update(
        blogId=BLOG_ID, pageId=existing['id'],
        body={'title': 'llms.txt — Salesforce Certifications Guide | AI Resource Index', 'content': page_html}
    ).execute()
    print(f"  ✓ Updated: {existing['url']}")
else:
    print("Creating new llms page...")
    result = service.pages().insert(
        blogId=BLOG_ID,
        body={'title': 'llms.txt — Salesforce Certifications Guide | AI Resource Index', 'content': page_html}
    ).execute()
    print(f"  ✓ Created: {result.get('url')}")

print("\nAlso verifying llms.txt local file URLs are all correct...")
with open('llms.txt') as f:
    content = f.read()

broken_old = [
    '/p/salesforce-certifications-guide.html',
    '/p/salesforce-certification-for-beginners.html',
    '/p/salesforce-certification-study-time.html',
    '/p/salesforce-certification-retake-policy.html',
    '/p/salesforce-certification-glossary.html',
    '/p/salesforce-sitemap.html',
    '/p/about.html',
    '37+',
]
for b in broken_old:
    if b in content:
        print(f"  ⚠ Still has old URL: {b}")
    else:
        print(f"  ✓ Fixed: {b}")
