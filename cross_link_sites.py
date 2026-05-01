#!/usr/bin/env python3
"""
Cross-link salesforcesamples.blogspot.com ↔ trailblazeprep.com
Adds a "Study Resources" footer section to every blogspot post
linking to the matching trailblazeprep.com page and vice versa.

Usage:
  python3 cross_link_sites.py --limit 5
  python3 cross_link_sites.py
  python3 cross_link_sites.py --resume
"""

import re, json, time, argparse
from pathlib import Path
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

TOKEN_FILE = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/blogger_token.json')
BLOG_ID    = '2970751047681084253'
BLOG_URL   = 'https://salesforcesamples.blogspot.com'
TBP_URL    = 'https://www.trailblazeprep.com'
DONE_FILE  = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/crosslink_done.json')

# Map: blogspot slug keyword → trailblazeprep.com /certifications/ slug
SLUG_MAP = {
    'salesforce-administrator-certif':     'administrator',
    'salesforce-advanced-administrator':   'advanced-administrator',
    'platform-app-builder':                'app-builder',
    'salesforce-platform-developer-i':     'developer-1',
    'salesforce-platform-developer-ii':    'developer-2',
    'salesforce-javascript-developer':     'javascript-developer-i',
    'salesforce-agentforce-specialist':    'agentforce-specialist',
    'salesforce-ai-associate':             'ai-associate',
    'ai-specialist-certification':         'ai-specialist',     # note: TBP has ai-specialist? check
    'salesforce-sales-cloud-consultant':   'sales-cloud',
    'salesforce-service-cloud-consultant': 'service-cloud',
    'salesforce-certified-experience':     'experience-cloud',
    'salesforce-certified-data-cloud':     'data-cloud-consultant',
    'salesforce-certified-crm-analytics':  'crm-analytics-einstein-discovery-consultant',
    'salesforce-marketing-cloud-account':  'email-specialist',
    'salesforce-certified-account-eng':    'email-specialist',
    'salesforce-omnistudio-developer':     'omnistudio-developer',
    'salesforce-certified-omnistudio':     'omnistudio-consultant',
    'salesforce-mulesoft-developer-ii':    'mulesoft-developer-ii',
    'salesforce-mulesoft-developer':       'mulesoft-developer-i',
    'salesforce-mulesoft-hyperauto':       'mulesoft-hyperautomation-developer',
    'mulesoft-integration-foundations':    'mulesoft-integration-foundations',
    'salesforce-certified-business-anal':  'business-analyst',
    'cpq-specialist':                      'cpq-administrator',
    'cpq-and-billing':                     'cpq-billing-ap',
    'salesforce-certified-field-service':  'field-service',
    'salesforce-certified-nonprofit-suc':  'nonprofit-success-pack-consultant',
    'salesforce-certified-nonprofit-clo':  'nonprofit-cloud',
    'salesforce-certified-revenue-cloud':  'revenue-cloud-consultant',
    'salesforce-b2c-commerce-developer':   'b2c-commerce-developer',
    'salesforce-b2c-commerce-architect':   'b2c-commerce-architect',
    'salesforce-b2b-solution-architect':   'b2b-solution-architect',
    'salesforce-b2c-solution-architect':   'b2c-solution-architect',
    'salesforce-integration-architect':    'integration-architect',
    'salesforce-development-lifecycle':    'dev-lifecycle-deployment-architect',
    'salesforce-sharing-visibility':       'sharing-visibility-architect',
    'salesforce-identity-access':          'identity-access-management-architect',
    'salesforce-certified-technical':      'technical-architect',
    'ux-designer':                         'ux-designer',
    'salesforce-platform-strategy-design': 'strategy-designer',
    'salesforce-slack-consultant':         'slack-consultant',
    'slack-administrator':                 'slack-administrator',
    'salesforce-certified-slack-dev':      'slack-developer',
    'salesforce-heroku-architect':         'heroku-architect',
    'salesforce-heroku-developer':         'heroku-developer-ap',
    'marketing-cloud-email-specialist':    'email-specialist',
    'marketing-cloud-administrator':       'marketing-cloud-engagement-admin',
    'marketing-cloud-engagement-consult':  'marketing-cloud-consultant',
    'marketing-cloud-engagement-found':    'marketing-cloud-engagement-foundations',
    'salesforce-certified-education':      'education-cloud-consultant',
    'salesforce-education-nonprofit':      'education-cloud-consultant',
    'salesforce-health-cloud':             'health-cloud-ap',
    'salesforce-contact-center':           'contact-center-ap',
    'salesforce-consumer-goods-cloud-t':   'consumer-goods-tpm-ap',
    'salesforce-consumer-goods-cloud':     'consumer-goods-cloud-ap',
    'energy-and-utilities':                'energy-utilities-ap',
    'financial-services-cloud':            'financial-services-cloud-ap',
    'salesforce-manufacturing-cloud':      'manufacturing-cloud-ap',
    'net-zero-cloud':                      'net-zero-cloud-ap',
    'salesforce-loyalty-management':       'loyalty-management-ap',
    'order-management-administrator':      'order-management-admin-ap',
    'order-management-developer':          'order-management-developer-ap',
    'process-automation':                  'process-automation-ap',
    'public-sector-solutions':             'public-sector-solutions-ap',
    'advanced-field-service':              'advanced-field-service-ap',
    'b2b-commerce-for-admin':              'b2b-commerce-admin-ap',
    'b2b-commerce-for-develop':            'b2b-commerce-developer-ap',
    'salesforce-certified-industries-cpq': 'industries-cpq-developer',
    'marketing-cloud-advanced-cross':      'marketing-cloud-advanced-cross-channel-ap',
    'marketing-cloud-intelligence':        'marketing-cloud-intelligence-ap',
    'marketing-cloud-personalization':     'marketing-cloud-personalization-ap',
    'salesforce-platform-foundations':     'platform-foundations',
    'salesforce-associate-foundations':    'ai-associate',
    'salesforce-certified-platform-data':  'data-architect',
    'salesforce-architect-certification':  'application-architect',
}


def find_tbp_slug(blogspot_slug):
    blogspot_slug_lower = blogspot_slug.lower()
    for key, tbp_slug in SLUG_MAP.items():
        if key in blogspot_slug_lower:
            return tbp_slug
    return None


def build_cross_link_section(tbp_slug, cert_name):
    tbp_url = f'{TBP_URL}/certifications/{tbp_slug}'
    study_url= f'{TBP_URL}/certifications/{tbp_slug}'
    tips_url  = f'{TBP_URL}/{tbp_slug.split("-")[0]}-exam-tips' if tbp_slug else TBP_URL

    return f"""
<div style="background:linear-gradient(135deg,#0F172A,#1E3A5F);border-radius:12px;padding:22px 26px;margin:32px 0;color:#fff;">
  <div style="font-size:0.72rem;letter-spacing:1px;color:#94A3B8;font-weight:600;text-transform:uppercase;margin-bottom:10px;">
    📚 More Study Resources
  </div>
  <div style="font-size:1.05rem;font-weight:700;margin-bottom:14px;">
    Preparing for {cert_name}? Get the complete study package:
  </div>
  <div style="display:flex;gap:10px;flex-wrap:wrap;">
    <a href="{tbp_url}" target="_blank" rel="noopener"
       style="background:rgba(255,255,255,0.15);color:#fff;padding:8px 16px;border-radius:6px;
              text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.3);">
      🎓 Full Study Guide →
    </a>
    <a href="{TBP_URL}/certifications" target="_blank" rel="noopener"
       style="background:rgba(255,255,255,0.1);color:#CBD5E1;padding:8px 16px;border-radius:6px;
              text-decoration:none;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.15);">
      📋 All Certifications
    </a>
    <a href="{TBP_URL}/salesforce-certification-cost" target="_blank" rel="noopener"
       style="background:rgba(255,255,255,0.1);color:#CBD5E1;padding:8px 16px;border-radius:6px;
              text-decoration:none;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.15);">
      💰 Exam Costs & Vouchers
    </a>
  </div>
  <p style="margin:12px 0 0;font-size:0.78rem;color:#64748B;">
    TrailblazePrep.com — Free Salesforce certification prep: study guides, practice questions &amp; exam tips.
  </p>
</div>
"""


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

    # Only canonical posts
    posts = [p for p in all_posts
             if len(p.get('content','')) > 5000 and p['id'] not in done]
    if args.limit: posts = posts[:args.limit]

    print(f"Adding cross-links to {len(posts)} posts ({len(done)} done)\n")
    ok = fail = no_match = 0

    for i, p in enumerate(posts, 1):
        post_id = p['id']
        content = p.get('content', '')
        slug    = p.get('url','').split('/')[-1].replace('.html','')
        title   = p.get('title','')

        # Skip if cross-link already exists
        if 'trailblazeprep.com' in content:
            print(f"  [{i:03d}] ⚪ already linked: {slug[:50]}")
            done.add(post_id)
            ok += 1
            continue

        tbp_slug = find_tbp_slug(slug)
        cert_name = re.sub(r'\s*Certification.*$', '', title).strip()
        cert_name = re.sub(r'\s*–.*$', '', cert_name).strip()

        print(f"  [{i:03d}/{len(posts)}] {slug[:48]:<48}", end=' ', flush=True)

        if tbp_slug:
            cross_link = build_cross_link_section(tbp_slug, cert_name)
        else:
            # Generic cross-link for posts without specific mapping
            cross_link = build_cross_link_section(None, cert_name).replace(
                f'{TBP_URL}/certifications/None', f'{TBP_URL}/certifications'
            )
            no_match += 1

        # Insert before last h2
        h2s = list(re.finditer(r'<h2[^>]*>', content))
        if h2s:
            pos = h2s[-1].start()
            new_content = content[:pos] + cross_link + content[pos:]
        else:
            new_content = content + cross_link

        for attempt in range(3):
            try:
                svc.posts().patch(blogId=BLOG_ID, postId=post_id,
                                  body={'content': new_content}).execute()
                linked_to = f'→ /certifications/{tbp_slug}' if tbp_slug else '→ /certifications (generic)'
                print(f'✅  {linked_to}')
                done.add(post_id)
                ok += 1
                break
            except Exception as e:
                if attempt < 2: time.sleep(3)
                else:
                    print(f'❌ {str(e)[:50]}')
                    fail += 1

        if i % 10 == 0:
            DONE_FILE.write_text(json.dumps(list(done)))
        time.sleep(0.8)

    DONE_FILE.write_text(json.dumps(list(done)))
    print(f"\n{'='*60}")
    print(f"✅ Cross-linked: {ok}  ❌ Failed: {fail}  ⚪ Generic link: {no_match}")


if __name__ == '__main__':
    main()
