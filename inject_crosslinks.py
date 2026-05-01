#!/usr/bin/env python3
"""
inject_crosslinks.py
====================
Single-pass update of all canonical blog posts:
  1. Strips _NNNNN hash suffixes from every internal Blogger URL in the content
     (fixes broken related-links that still point at the old dirty redirects)
  2. Injects a contextual "Practice on TrailblazePre" CTA section into posts
     that have a matching TrailblazePre study guide or exam-tips page
  3. Saves updated post_file_map.json and queues changed URLs for re-indexing

Usage:
  python3 inject_crosslinks.py             # live run (all posts)
  python3 inject_crosslinks.py --dry-run   # preview only
  python3 inject_crosslinks.py --limit 5   # test first 5
"""

import json, re, time, argparse
from pathlib import Path
from datetime import datetime

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

# ── Config ─────────────────────────────────────────────────────────────────────
BLOG_ID   = "2970751047681084253"
BLOG_URL  = "https://salesforcesamples.blogspot.com"
TB_BASE   = "https://www.trailblazeprep.com"
BASE_DIR  = Path(__file__).parent

MAP_FILE       = BASE_DIR / 'post_file_map.json'
CREDS_FILE     = BASE_DIR / 'credentials.json'
TOKEN_FILE     = BASE_DIR / 'blogger_token.json'
RESULTS_FILE   = BASE_DIR / 'crosslink_results.json'
INDEXING_QUEUE = BASE_DIR.parent / 'salesforce-certifications' / 'pending_indexing_urls.txt'

SCOPES    = ['https://www.googleapis.com/auth/blogger']
API_DELAY = 1.2

# ── TrailblazePre URL mapping ──────────────────────────────────────────────────
# blog post slug (partial match OK) → list of TrailblazePre page slugs
# First item = primary (linked), rest = secondary hints
TB_MAP = {
    'salesforce-administrator-certification':    ['adm-201-study-guide', 'adm-201-exam-tips'],
    'administrator-certifications':              ['admin-certification-path'],
    'salesforce-advanced-administrator':         ['advanced-administrator-study-guide', 'advanced-administrator-exam-tips'],
    'advanced-field-service':                    ['advanced-field-service-ap-exam-tips'],
    'agentforce-specialist':                     ['agentforce-specialist-study-guide', 'agentforce-specialist-exam-tips'],
    'salesforce-ai-associate':                   ['ai-associate-study-guide', 'ai-associate-exam-tips'],
    'ai-specialist':                             ['agentforce-specialist-study-guide'],
    'salesforce-platform-app-builder':           ['app-builder-study-guide', 'app-builder-exam-tips'],
    'platform-app-builder-certification-exam':   ['app-builder-study-guide', 'app-builder-exam-tips'],
    'salesforce-b2b-solution-architect':         ['b2b-solution-architect-study-guide', 'b2b-solution-architect-exam-tips'],
    'b2b-commerce-for-administrators':           ['b2b-commerce-admin-ap-exam-tips'],
    'salesforce-b2b-commerce-developer':         ['b2b-commerce-developer-ap-exam-tips'],
    'salesforce-b2c-commerce-architect':         ['b2c-commerce-architect-study-guide', 'b2c-commerce-architect-exam-tips'],
    'salesforce-b2c-commerce-developer':         ['b2c-commerce-developer-study-guide', 'b2c-commerce-developer-exam-tips'],
    'salesforce-b2c-commerce-cloud-developer':   ['b2c-commerce-developer-study-guide'],
    'salesforce-b2c-solution-architect':         ['b2c-solution-architect-study-guide', 'b2c-solution-architect-exam-tips'],
    'salesforce-certified-business-analyst':     ['business-analyst-study-guide', 'business-analyst-exam-tips'],
    'salesforce-business-analyst':               ['business-analyst-study-guide', 'business-analyst-exam-tips'],
    'salesforce-strategy-business-analyst':      ['business-analyst-study-guide'],
    'communications-cloud':                      ['communications-cloud-ap-exam-tips'],
    'salesforce-consumer-goods-cloud-trade':     ['consumer-goods-tpm-ap-exam-tips'],
    'salesforce-consumer-goods-cloud':           ['consumer-goods-cloud-ap-exam-tips'],
    'salesforce-contact-center':                 ['contact-center-ap-exam-tips'],
    'cpq-specialist-certification':              ['cpq-administrator-study-guide', 'cpq-administrator-exam-tips'],
    'salesforce-certified-industries-cpq':       ['industries-cpq-developer-exam-tips', 'cpq-administrator-exam-tips'],
    'cpq-and-billing-consultant':                ['cpq-billing-ap-exam-tips'],
    'salesforce-certified-crm-analytics':        ['crm-analytics-study-guide', 'crm-analytics-exam-tips'],
    'salesforce-certified-data-cloud':           ['data-cloud-consultant-study-guide', 'data-cloud-consultant-exam-tips'],
    'salesforce-certified-education-cloud':      ['education-cloud-consultant-study-guide', 'education-cloud-consultant-exam-tips'],
    'salesforce-certified-experience-cloud':     ['experience-cloud-consultant-study-guide', 'experience-cloud-exam-tips'],
    'salesforce-certified-field-service':        ['field-service-consultant-study-guide', 'field-service-exam-tips'],
    'salesforce-development-lifecycle':          ['dev-lifecycle-deployment-architect-study-guide', 'dev-lifecycle-deployment-architect-exam-tips'],
    'salesforce-certified-account-engagement':   ['pardot-specialist-study-guide', 'pardot-specialist-exam-tips'],
    'marketing-cloud-email-specialist':          ['email-specialist-study-guide', 'email-specialist-exam-tips'],
    'energy-and-utilities-cloud':                ['energy-utilities-ap-exam-tips'],
    'financial-services-cloud':                  ['financial-services-cloud-ap-exam-tips'],
    'salesforce-health-cloud':                   ['health-cloud-ap-exam-tips'],
    'salesforce-heroku-architect':               ['heroku-architect-exam-tips'],
    'salesforce-heroku-developer':               ['heroku-developer-ap-exam-tips'],
    'salesforce-identity-access-management':     ['identity-access-management-architect-study-guide', 'identity-access-management-architect-exam-tips'],
    'salesforce-integration-architect':          ['integration-architect-study-guide', 'integration-architect-exam-tips'],
    'salesforce-javascript-developer-i':         ['javascript-developer-i-study-guide', 'javascript-developer-i-exam-tips'],
    'salesforce-platform-developer-i':           ['pd1-study-guide', 'pd1-exam-tips'],
    'salesforce-platform-developer-ii':          ['pd2-study-guide', 'pd2-exam-tips'],
    'salesforce-platform-foundations':           ['platform-foundations-study-guide', 'platform-foundations-exam-tips'],
    'process-automation-accredited':             ['process-automation-ap-exam-tips'],
    'public-sector-solutions':                   ['public-sector-solutions-ap-exam-tips'],
    'salesforce-certified-revenue-cloud':        ['revenue-cloud-consultant-study-guide', 'revenue-cloud-consultant-exam-tips'],
    'salesforce-sales-cloud-consultant':         ['sales-cloud-consultant-study-guide', 'sales-cloud-exam-tips'],
    'salesforce-sales-professional':             ['sales-foundations-exam-tips'],
    'salesforce-service-cloud-consultant':       ['service-cloud-consultant-study-guide', 'service-cloud-consultant-exam-tips'],
    'salesforce-sharing-visibility-architect':   ['sharing-visibility-architect-study-guide', 'sharing-visibility-architect-exam-tips'],
    'salesforce-certified-slack-developer':      ['slack-developer-exam-tips'],
    'slack-administrator-certification':         ['slack-administrator-study-guide', 'slack-administrator-exam-tips'],
    'salesforce-slack-consultant':               ['slack-consultant-exam-tips'],
    'salesforce-platform-strategy-designer':     ['strategy-designer-study-guide', 'strategy-designer-exam-tips'],
    'salesforce-architect-certification':        ['application-architect-study-guide', 'system-architect-study-guide'],
    'salesforce-certified-technical':            ['technical-architect-study-guide', 'technical-architect-exam-tips'],
    'salesforce-ux-designer-certification':      ['ux-designer-study-guide', 'ux-designer-exam-tips'],
    'salesforce-mulesoft-developer-ii':          ['pd2-study-guide'],   # closest match
    'salesforce-mulesoft-developer':             ['pd1-study-guide'],
    'net-zero-cloud':                            ['energy-utilities-ap-exam-tips'],  # closest
    'marketing-cloud-personalization':           ['email-specialist-study-guide'],
    'marketing-cloud-engagement':                ['email-specialist-study-guide', 'email-specialist-exam-tips'],
    'salesforce-certified-omnistudio':           ['app-builder-study-guide'],
    'salesforce-omnistudio-developer':           ['pd1-study-guide'],
    'order-management-administrator':            ['app-builder-study-guide'],
    'order-management-developer':               ['pd1-study-guide'],
    'salesforce-certified-nonprofit':            ['education-cloud-consultant-study-guide'],
    'mulesoft-integration-foundations':          ['integration-architect-study-guide'],
    'advanced-salesforce-certifications':        ['technical-architect-study-guide'],
    'salesforce-certification-prerequisites':    ['admin-certification-path'],
    'salesforce-certification-guide':            ['admin-certification-path'],
    'salesforce-administrator-certifications':   ['admin-certification-path'],
    'salesforce-architect-certifications':       ['architect-certification-path'],
    'salesforce-consultant-certifications':      ['sales-cloud-consultant-study-guide'],
    'salesforce-developer-certifications':       ['pd1-study-guide'],
    'salesforce-accredited-professional':        ['advanced-field-service-ap-exam-tips'],
    'advanced-field-service-accredited':         ['advanced-field-service-ap-exam-tips'],
    'b2b-commerce-for-developers':               ['b2b-commerce-developer-ap-exam-tips'],
    'salesforce-manufacturing-cloud':            ['service-cloud-consultant-study-guide'],
    'salesforce-loyalty-management':             ['service-cloud-consultant-study-guide'],
    'salesforce-education-nonprofit-cloud':      ['education-cloud-consultant-study-guide'],
    'media-cloud-accredited':                    ['email-specialist-study-guide'],
    'marketing-cloud-intelligence':              ['crm-analytics-study-guide'],
    'salesforce-marketing-cloud-account':        ['pardot-specialist-study-guide'],
    'salesforce-marketing-cloud-developer':      ['email-specialist-study-guide', 'email-specialist-exam-tips'],
    'salesforce-marketing-cloud':                ['email-specialist-study-guide'],
    'marketing-cloud-certifications':            ['email-specialist-study-guide'],
    'marketing-cloud-advanced-cross-channel':    ['email-specialist-study-guide'],
    'salesforce-marketer-certifications':        ['email-specialist-study-guide'],
    'sales-cloud-vs-service-cloud':              ['sales-cloud-exam-tips', 'service-cloud-consultant-study-guide'],
    'salesforce-designer-certifications':        ['ux-designer-study-guide'],
    'salesforce-specialized-cloud':              ['health-cloud-ap-exam-tips'],
    'salesforce-communications-cloud':           ['communications-cloud-ap-exam-tips'],
    'free-salesforce-certifications':            ['admin-certification-path'],
    'salesforce-association':                    ['admin-certification-path'],
    'salesforce-associate-foundations':          ['adm-201-study-guide'],
    'salesforce-sales-certifications':           ['sales-cloud-exam-tips'],
    'salesforce-certified-platform-data':        ['data-architect-study-guide', 'data-architect-exam-tips'],
    'salesforce-b2b-solution-architect':         ['b2b-solution-architect-study-guide'],
    'crm-analytics':                             ['crm-analytics-study-guide', 'crm-analytics-exam-tips'],
    'salesforce-platform-developer':             ['pd1-study-guide', 'pd1-exam-tips'],
    'sales-professional-certification':          ['sales-foundations-exam-tips'],
    'cpq-specialist':                            ['cpq-administrator-study-guide'],
    'salesforce-heroku':                         ['heroku-architect-exam-tips'],
    'salesforce-certified-revenue':              ['revenue-cloud-consultant-study-guide'],
    'mulesoft':                                  ['integration-architect-study-guide'],
    'marketing-cloud-engagement-foundations':    ['email-specialist-study-guide'],
    'marketing-cloud-engagement-consultant':     ['email-specialist-study-guide'],
    'salesforce-javascript-specialized':         ['javascript-developer-i-study-guide'],
    'public-sector':                             ['public-sector-solutions-ap-exam-tips'],
    'salesforce-industry-data-cloud':            ['data-cloud-consultant-study-guide'],
    'salesforce-ai-data-analytics':              ['crm-analytics-study-guide'],
    'salesforce-certified-slack':                ['slack-developer-exam-tips'],
    'salesforce-marketing-cloud-cpq':            ['cpq-administrator-study-guide'],
}


def get_tb_pages(blog_slug: str) -> list[str]:
    """Return matching TrailblazePre page slugs for a blog post slug."""
    slug_lower = blog_slug.lower()
    for key, pages in TB_MAP.items():
        if key in slug_lower or slug_lower in key:
            return pages
    return []


def clean_internal_urls(content: str) -> tuple[str, int]:
    """Remove _NNNNN hash suffixes from all internal Blogger URLs."""
    pattern = r'(https://salesforcesamples\.blogspot\.com/[^"\'> ]*?)(_\d+)(\.html)'
    cleaned, n = re.subn(pattern, r'\1\3', content)
    return cleaned, n


def tb_cta_html(blog_title: str, tb_pages: list[str]) -> str:
    """Generate a TrailblazePre practice CTA section."""
    primary = tb_pages[0]
    primary_url = f"{TB_BASE}/{primary}"

    # Build secondary links if available
    secondary_html = ""
    if len(tb_pages) > 1:
        links = " · ".join(
            f'<a href="{TB_BASE}/{p}" target="_blank" rel="noopener">{p.replace("-", " ").title()}</a>'
            for p in tb_pages[1:3]
        )
        secondary_html = f'<p style="margin-top:8px;font-size:0.85em;color:#555">Also: {links}</p>'

    return f"""
<!-- TRAILBLAZEPREP CTA (AUTO-INJECTED) -->
<div style="background:linear-gradient(135deg,#0176d3 0%,#032d60 100%);border-radius:12px;padding:28px 32px;margin:32px 0;color:#fff;text-align:center;">
  <p style="margin:0 0 4px;font-size:0.8em;letter-spacing:1px;text-transform:uppercase;opacity:0.8;">READY TO TEST YOUR KNOWLEDGE?</p>
  <h3 style="margin:0 0 10px;font-size:1.3em;font-weight:700;">Practice {blog_title} Questions</h3>
  <p style="margin:0 0 20px;opacity:0.9;font-size:0.95em;">Reinforce what you just read with real exam-style practice questions on TrailblazePre — free, no signup required.</p>
  <a href="{primary_url}" target="_blank" rel="noopener"
     style="display:inline-block;background:#fff;color:#032d60;font-weight:700;padding:12px 28px;border-radius:8px;text-decoration:none;font-size:0.95em;">
    🎯 Start Practice Questions →
  </a>
  {secondary_html}
</div>
<!-- END TRAILBLAZEPREP CTA -->"""


def already_has_tb_cta(content: str) -> bool:
    return 'trailblazeprep' in content.lower()


# ── Auth ───────────────────────────────────────────────────────────────────────
def get_service():
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build('blogger', 'v3', credentials=creds)


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()

    print("=" * 80)
    print("INJECT CROSS-LINKS & FIX INTERNAL DIRTY URLs")
    print("=" * 80)
    if args.dry_run:
        print("⚠️  DRY-RUN — no writes\n")

    service = get_service()
    print("✅ Authenticated\n")

    with open(MAP_FILE) as f:
        map_data = json.load(f)

    # Only process canonical posts (no _NNNNN in URL, or /p/ pages)
    canonical = [m for m in map_data['matches']
                 if not re.search(r'_\d+\.html$', m['post_url'])]
    print(f"Canonical posts to process: {len(canonical)}")
    if args.limit:
        canonical = canonical[:args.limit]
        print(f"  (limited to {args.limit})\n")

    results = {'updated': [], 'skipped': [], 'errors': []}
    queued_urls = []

    for i, entry in enumerate(canonical, 1):
        post_id  = entry['post_id']
        post_url = entry['post_url']
        slug     = post_url.rstrip('/').split('/')[-1].removesuffix('.html')
        title    = entry['post_title'].replace('&amp;', '&')

        print(f"  [{i:03d}/{len(canonical)}] {slug[:55]}")

        # Fetch live content
        try:
            post = service.posts().get(
                blogId=BLOG_ID, postId=post_id, fetchBody=True
            ).execute()
            time.sleep(API_DELAY)
        except HttpError as e:
            print(f"           ❌ fetch error: {e}")
            results['errors'].append({'url': post_url, 'error': str(e)})
            continue

        content = post.get('content', '')
        if not content:
            print(f"           ⚠️  empty content — skip")
            results['skipped'].append(post_url)
            continue

        original_content = content
        changes = []

        # 1. Fix internal dirty URLs
        content, n_fixed = clean_internal_urls(content)
        if n_fixed:
            changes.append(f"fixed {n_fixed} dirty internal links")

        # 2. Inject TrailblazePre CTA if not already present
        tb_pages = get_tb_pages(slug)
        if tb_pages and not already_has_tb_cta(content):
            cta = tb_cta_html(title, tb_pages)
            # Inject just before the end-article-cta div (or before </body>)
            if '<div class="end-article-cta">' in content:
                content = content.replace(
                    '<div class="end-article-cta">',
                    cta + '\n<div class="end-article-cta">'
                )
            elif '</body>' in content:
                content = content.replace('</body>', cta + '\n</body>')
            else:
                content += cta
            changes.append(f"added TB CTA ({tb_pages[0]})")
        elif already_has_tb_cta(content):
            changes.append("TB CTA already present")

        if not changes or changes == ['TB CTA already present']:
            print(f"           ℹ️  no changes needed")
            results['skipped'].append(post_url)
            continue

        print(f"           📝 {' | '.join(changes)}")

        if args.dry_run:
            results['updated'].append({'url': post_url, 'changes': changes})
            continue

        # Push update
        try:
            service.posts().update(
                blogId=BLOG_ID,
                postId=post_id,
                body={'title': post.get('title', title), 'content': content}
            ).execute()
            time.sleep(API_DELAY)
            results['updated'].append({'url': post_url, 'changes': changes})
            queued_urls.append(post_url)
            print(f"           ✅ updated")
        except HttpError as e:
            print(f"           ❌ update error: {e}")
            results['errors'].append({'url': post_url, 'error': str(e)})

    # Queue for indexing
    if not args.dry_run and queued_urls:
        existing = set(INDEXING_QUEUE.read_text().splitlines()) if INDEXING_QUEUE.exists() else set()
        new_urls = [u for u in queued_urls if u not in existing]
        if new_urls:
            with open(INDEXING_QUEUE, 'a') as f:
                f.write('\n'.join(new_urls) + '\n')
            print(f"\n✅ Queued {len(new_urls)} updated URLs for re-indexing")

    # Save results
    with open(RESULTS_FILE, 'w') as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"  ✅ Updated:  {len(results['updated'])}")
    print(f"  ⏭️  Skipped:  {len(results['skipped'])}")
    print(f"  ❌ Errors:   {len(results['errors'])}")
    if results['errors']:
        for e in results['errors']:
            print(f"    {e['url']} — {e['error']}")


if __name__ == '__main__':
    main()
