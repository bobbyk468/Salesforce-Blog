#!/usr/bin/env python3
"""
Fix all SEO gaps across 109 posts:
  1. Domain Difficulty Scores table (auto-generated from domain weights)
  2. Author / E-E-A-T schema (Person schema + certifiedBy)
  3. BreadcrumbList schema (add where missing)
  4. Canonical link tag in content

Usage:
  python3 fix_all_gaps.py --limit 5    # test
  python3 fix_all_gaps.py              # run all
  python3 fix_all_gaps.py --resume     # skip already done
"""

import re, json, time, argparse
from pathlib import Path
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

TOKEN_FILE = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/blogger_token.json')
BLOG_ID    = '2970751047681084253'
BLOG_URL   = 'https://salesforcesamples.blogspot.com'
DONE_FILE  = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/fix_gaps_done.json')

AUTHOR = {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "KrishnaMohan",
    "url": f"{BLOG_URL}/2026/04/about-krishnamohan-salesforce.html",
    "jobTitle": "Salesforce Certified Professional",
    "knowsAbout": ["Salesforce Certifications", "CRM", "Salesforce Administration", "Salesforce Development"],
    "hasCredential": {
        "@type": "EducationalOccupationalCredential",
        "credentialCategory": "certification",
        "recognizedBy": {"@type": "Organization", "name": "Salesforce"}
    }
}

TRACK_MAP = {
    'administrator':  ('Administrator Certifications', '/2026/04/salesforce-administrator-certifications_0819872810.html'),
    'advanced-admin': ('Administrator Certifications', '/2026/04/salesforce-administrator-certifications_0819872810.html'),
    'app-builder':    ('Administrator Certifications', '/2026/04/salesforce-administrator-certifications_0819872810.html'),
    'developer':      ('Developer Certifications',     '/2026/04/salesforce-developer-certifications_01444985933.html'),
    'javascript':     ('Developer Certifications',     '/2026/04/salesforce-developer-certifications_01444985933.html'),
    'mulesoft':       ('Developer Certifications',     '/2026/04/salesforce-developer-certifications_01444985933.html'),
    'omnistudio-dev': ('Developer Certifications',     '/2026/04/salesforce-developer-certifications_01444985933.html'),
    'b2c-commerce-dev':('Developer Certifications',    '/2026/04/salesforce-developer-certifications_01444985933.html'),
    'consultant':     ('Consultant Certifications',    '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'service-cloud':  ('Consultant Certifications',    '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'sales-cloud':    ('Consultant Certifications',    '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'experience-cloud':('Consultant Certifications',  '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'field-service':  ('Consultant Certifications',   '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'revenue-cloud':  ('Consultant Certifications',   '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'nonprofit':      ('Consultant Certifications',   '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'education-cloud':('Consultant Certifications',   '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'data-cloud':     ('Consultant Certifications',   '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'cpq':            ('Consultant Certifications',   '/2026/04/salesforce-consultant-certifications_01080782964.html'),
    'architect':      ('Architect Certifications',    '/2026/04/salesforce-architect-certifications_0538886803.html'),
    'integration-arch':('Architect Certifications',  '/2026/04/salesforce-architect-certifications_0538886803.html'),
    'technical-arch': ('Architect Certifications',   '/2026/04/salesforce-architect-certifications_0538886803.html'),
    'b2c-solution':   ('Architect Certifications',   '/2026/04/salesforce-architect-certifications_0538886803.html'),
    'b2b-solution':   ('Architect Certifications',   '/2026/04/salesforce-architect-certifications_0538886803.html'),
    'marketing':      ('Marketer Certifications',    '/2026/04/salesforce-marketer-certifications-exam.html'),
    'email-specialist':('Marketer Certifications',   '/2026/04/salesforce-marketer-certifications-exam.html'),
    'designer':       ('Designer Certifications',    '/2026/04/salesforce-designer-certifications-exam.html'),
    'ux-designer':    ('Designer Certifications',    '/2026/04/salesforce-designer-certifications-exam.html'),
    'strategy-designer':('Designer Certifications', '/2026/04/salesforce-designer-certifications-exam.html'),
}

def get_track(slug):
    s = slug.lower()
    for key, val in TRACK_MAP.items():
        if key in s:
            return val
    return ('All Certifications', '/2026/03/salesforce-certifications-guide-all.html')


def extract_domains(content):
    """Extract domain name → weight% from spring '26 content block."""
    spring = re.search(r'data-release="spring-26"(.*?)(?:data-release="winter-26"|$)',
                       content, re.DOTALL)
    block = spring.group(1) if spring else content
    text  = re.sub(r'<[^>]+>', ' ', block)
    text  = re.sub(r'\s+', ' ', text)

    # Pattern: "Domain Name XX%"
    domains = re.findall(
        r'([A-Z][A-Za-z &,/\-]{4,55}?)\s{1,4}(\d{1,2})%',
        text
    )
    # Filter to likely domain names (not random sentences)
    result = []
    seen   = set()
    for name, weight in domains:
        name   = name.strip().rstrip('–-— ')
        weight = int(weight)
        if weight < 5 or weight > 40:        continue
        if name in seen:                     continue
        if any(x in name.lower() for x in ['question', 'pass', 'trip', 'attempt', 'mistake',
                                            'trailhead', 'exam', 'score', 'minute', 'hour']):
            continue
        seen.add(name)
        result.append((name, weight))

    # Sort by weight descending
    result.sort(key=lambda x: -x[1])
    return result[:8]   # max 8 domains


def difficulty_label(weight, name):
    name_l = name.lower()
    if weight >= 18:
        return ('🔴', 'High Priority', '#FEE2E2', '#991B1B', 'Highest exam weight — study this first')
    elif weight >= 13:
        return ('🟠', 'Medium-High', '#FFEDD5', '#9A3412', 'Significant weight — allocate good study time')
    elif weight >= 9:
        return ('🟡', 'Medium',       '#FEF9C3', '#92400E', 'Moderate — review key concepts')
    else:
        return ('🟢', 'Lower Weight', '#DCFCE7', '#166534', 'Lighter focus — understand basics')


def build_difficulty_table(domains):
    if not domains:
        return ''
    rows = ''
    for name, weight in domains:
        icon, label, bg, color, tip = difficulty_label(weight, name)
        rows += (
            f'<tr style="background:{bg};">'
            f'<td style="padding:8px 10px;font-weight:600;color:#1e293b;">{name}</td>'
            f'<td style="padding:8px 10px;text-align:center;font-weight:700;">{weight}%</td>'
            f'<td style="padding:8px 10px;text-align:center;color:{color};font-weight:700;">{icon} {label}</td>'
            f'<td style="padding:8px 10px;font-size:0.8rem;color:#475569;">{tip}</td>'
            f'</tr>\n'
        )
    return f"""
<div class="domain-difficulty" style="background:#FFFBEB;border:1.5px solid #FDE68A;border-radius:10px;padding:18px 22px;margin:24px 0;">
  <h4 style="margin:0 0 14px;color:#92400E;font-size:0.95rem;display:flex;align-items:center;gap:8px;">
    🎯 Domain Priority Guide — How to Allocate Your Study Time
  </h4>
  <div style="overflow-x:auto;">
  <table style="width:100%;border-collapse:collapse;font-size:0.83rem;min-width:420px;">
    <thead>
      <tr style="background:#FDE68A;">
        <th style="padding:8px 10px;text-align:left;color:#78350F;">Domain</th>
        <th style="padding:8px 10px;text-align:center;color:#78350F;">Exam Weight</th>
        <th style="padding:8px 10px;text-align:center;color:#78350F;">Priority</th>
        <th style="padding:8px 10px;text-align:left;color:#78350F;">Study Tip</th>
      </tr>
    </thead>
    <tbody>
{rows}    </tbody>
  </table>
  </div>
  <p style="margin:10px 0 0;font-size:0.76rem;color:#78716C;">
    🔴 High Priority (≥18%) &nbsp;·&nbsp; 🟠 Medium-High (13–17%) &nbsp;·&nbsp; 🟡 Medium (9–12%) &nbsp;·&nbsp; 🟢 Lower (&lt;9%)
  </p>
</div>
"""


def build_author_schema():
    return f'\n<script type="application/ld+json">{json.dumps(AUTHOR, separators=(",",":"))}</script>\n'


def build_breadcrumb_schema(title, url, track_name, track_url):
    bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home",
             "item": BLOG_URL},
            {"@type": "ListItem", "position": 2, "name": track_name,
             "item": BLOG_URL + track_url},
            {"@type": "ListItem", "position": 3, "name": title,
             "item": url},
        ]
    }
    return f'\n<script type="application/ld+json">{json.dumps(bc, separators=(",",":"))}</script>\n'


def build_breadcrumb_html(track_name, track_url, title):
    return (
        f'\n<nav aria-label="Breadcrumb" style="max-width:1140px;margin:0 auto;padding:8px 24px;'
        f'font-size:0.79rem;color:#64748b;">'
        f'<a href="{BLOG_URL}" style="color:#2563eb;text-decoration:none;">Home</a>'
        f' › <a href="{BLOG_URL}{track_url}" style="color:#2563eb;text-decoration:none;">{track_name}</a>'
        f' › <span style="color:#475569;">{title}</span>'
        f'</nav>\n'
    )


def enhance(content, title, url, slug):
    track_name, track_url = get_track(slug)
    changes = []

    # 1. Domain Difficulty table
    if 'domain-difficulty' not in content:
        domains = extract_domains(content)
        if domains:
            table  = build_difficulty_table(domains)
            # Insert after the first cert-tbl (exam overview table)
            insert = re.search(r'</table>', content)
            if insert:
                pos     = insert.end()
                content = content[:pos] + table + content[pos:]
                changes.append(f'difficulty({len(domains)} domains)')

    # 2. Author schema
    if '"Person"' not in content:
        content = build_author_schema() + content
        changes.append('author-schema')

    # 3. BreadcrumbList schema
    if 'BreadcrumbList' not in content:
        content = build_breadcrumb_schema(title, url, track_name, track_url) + content
        changes.append('breadcrumb-schema')

    # 4. Breadcrumb HTML nav (visible)
    if 'breadcrumb' not in content.lower():
        h1_match = re.search(r'<h1[^>]*>', content)
        if h1_match:
            pos     = h1_match.start()
            content = content[:pos] + build_breadcrumb_html(track_name, track_url, title) + content[pos:]
            changes.append('breadcrumb-html')

    return content, changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit',  type=int, default=0)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json())
    svc = build('blogger', 'v3', credentials=creds)

    done = set(json.loads(DONE_FILE.read_text())) if (args.resume and DONE_FILE.exists()) else set()

    all_posts, token = [], None
    while True:
        resp = svc.posts().list(blogId=BLOG_ID, status='LIVE', maxResults=50, pageToken=token).execute()
        all_posts.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token: break

    posts = [p for p in all_posts if p['id'] not in done]
    if args.limit:
        posts = posts[:args.limit]

    print(f"Processing {len(posts)} posts ({len(done)} already done)\n")

    ok = fail = 0
    for i, p in enumerate(posts, 1):
        post_id = p['id']
        url     = p.get('url', '')
        title   = p['title']
        slug    = url.split('/')[-1].replace('.html', '')
        content = p.get('content', '')

        new_content, changes = enhance(content, title, url, slug)

        label = ', '.join(changes) if changes else 'no changes'
        print(f"  [{i:03d}/{len(posts)}] {slug[:50]:<50} {label}", end=' ', flush=True)

        if not changes:
            print()
            done.add(post_id)
            ok += 1
            continue

        for attempt in range(3):
            try:
                svc.posts().patch(blogId=BLOG_ID, postId=post_id,
                                  body={'content': new_content}).execute()
                print('✅')
                done.add(post_id)
                ok += 1
                break
            except Exception as e:
                if attempt < 2:
                    time.sleep(3)
                else:
                    print(f'❌ {str(e)[:50]}')
                    fail += 1

        if i % 10 == 0:
            DONE_FILE.write_text(json.dumps(list(done)))
        time.sleep(0.8)

    DONE_FILE.write_text(json.dumps(list(done)))
    print(f"\n{'='*60}")
    print(f"✅ Done: {ok}   ❌ Failed: {fail}")


if __name__ == '__main__':
    main()
