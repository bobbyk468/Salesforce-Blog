#!/usr/bin/env python3
"""
GSC URL Inspection — check all 117 canonical posts + pages.
Groups results by indexing status so you know what needs attention.

Usage:
  python3 gsc_inspect_all.py            # inspect all canonical URLs
  python3 gsc_inspect_all.py --limit 10 # test with first 10 only
"""

import json, time, sys, argparse
from pathlib import Path
from datetime import datetime

BASE_DIR   = Path(__file__).parent
MAP_FILE   = BASE_DIR / 'post_file_map.json'
TOKEN_FILE = BASE_DIR / 'gsc_token.json'
CREDS_FILE = Path('/Users/brahmajikatragadda/Downloads/client_secret_73655452385-663rt0ah01sugeljjcbmapa7ek5mkbma.apps.googleusercontent.com.json')
RESULTS_FILE = BASE_DIR / 'gsc_inspection_results.json'

BLOG_URL  = 'https://salesforcesamples.blogspot.com'
SITE_URL  = 'https://salesforcesamples.blogspot.com/'
SCOPES    = ['https://www.googleapis.com/auth/indexing',
             'https://www.googleapis.com/auth/webmasters.readonly']
API_DELAY = 0.6   # seconds between calls (stay well under rate limit)


def get_credentials():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow  = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json())
    return creds


def inspect_url(session, url):
    r = session.post(
        'https://searchconsole.googleapis.com/v1/urlInspection/index:inspect',
        json={'inspectionUrl': url, 'siteUrl': SITE_URL},
        timeout=15,
    )
    if r.status_code == 200:
        result = r.json().get('inspectionResult', {})
        idx    = result.get('indexStatusResult', {})
        return {
            'verdict':        idx.get('verdict', 'UNKNOWN'),
            'coverage_state': idx.get('coverageState', 'Unknown'),
            'last_crawled':   idx.get('lastCrawlTime', ''),
            'crawled_as':     idx.get('crawledAs', ''),
            'robots_txt':     idx.get('robotsTxtState', ''),
            'indexing_state': idx.get('indexingState', ''),
            'page_fetch':     idx.get('pageFetchState', ''),
            'canonical_page': result.get('indexStatusResult', {}).get('googleCanonical', ''),
            'error':          None,
        }
    else:
        return {'verdict': 'ERROR', 'coverage_state': f'HTTP {r.status_code}',
                'error': r.text[:200]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()

    from google.auth.transport.requests import AuthorizedSession
    import re

    print("=" * 70)
    print("GSC URL INSPECTION — ALL CANONICAL POSTS")
    print("=" * 70)

    creds   = get_credentials()
    session = AuthorizedSession(creds)

    # Load all canonical URLs from post_file_map
    with open(MAP_FILE) as f:
        data = json.load(f)

    canonical_urls = [
        m['post_url'] for m in data['matches']
        if not re.search(r'_\d+\.html$', m.get('post_url', ''))
        and '/p/' not in m.get('post_url', '')
    ]

    # Also add the live pages (clean URLs)
    page_urls = [
        'https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html',
        'https://salesforcesamples.blogspot.com/p/salesforce-certification-failed-retake_0289124627.html',
        'https://salesforcesamples.blogspot.com/p/how-long-does-it-take-to-get-salesforce_0919322912.html',
        'https://salesforcesamples.blogspot.com/p/about-krishnamohan-salesforce_01882250926.html',
        'https://salesforcesamples.blogspot.com/p/which-salesforce-certification-should-i_0219350101.html',
        'https://salesforcesamples.blogspot.com/p/salesforce-certification-glossary-2025_01284511918.html',
    ]

    all_urls = canonical_urls + page_urls
    if args.limit:
        all_urls = all_urls[:args.limit]

    print(f"Inspecting {len(all_urls)} URLs ({len(canonical_urls)} posts + {len(page_urls)} pages)...")
    if args.limit:
        print(f"  (limited to first {args.limit})")
    print()

    results = []
    verdict_counts = {}

    for i, url in enumerate(all_urls, 1):
        slug = url.replace(BLOG_URL, '').replace('/2026/04/', '').replace('/p/', '')
        print(f"  [{i:03d}/{len(all_urls)}] {slug[:55]:<55}", end=' ', flush=True)

        r = inspect_url(session, url)
        verdict   = r['verdict']
        coverage  = r['coverage_state']
        canonical = r.get('canonical_page', '')

        verdict_counts[verdict] = verdict_counts.get(verdict, 0) + 1

        # Status icon
        icon = {'PASS': '✅', 'NEUTRAL': '⚪', 'FAIL': '❌', 'ERROR': '💥'}.get(verdict, '❓')
        print(f"{icon} {verdict:<8} {coverage}")

        if canonical and canonical != url:
            print(f"              ⚠️  Google canonical → {canonical.replace(BLOG_URL,'')}")

        results.append({
            'url':      url,
            'verdict':  verdict,
            'coverage': coverage,
            'last_crawled': r.get('last_crawled',''),
            'canonical_page': canonical,
            'error':    r.get('error'),
        })
        time.sleep(API_DELAY)

    # Save results
    output = {
        'inspected_at': datetime.now().isoformat(),
        'total':        len(results),
        'summary':      verdict_counts,
        'results':      results,
    }
    with open(RESULTS_FILE, 'w') as f:
        json.dump(output, f, indent=2)

    # Summary
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    for verdict, count in sorted(verdict_counts.items(), key=lambda x: -x[1]):
        icon = {'PASS': '✅', 'NEUTRAL': '⚪', 'FAIL': '❌', 'ERROR': '💥'}.get(verdict, '❓')
        print(f"  {icon} {verdict:<10} {count:>4} URLs")

    # Show FAILs and wrong canonicals
    fails    = [r for r in results if r['verdict'] == 'FAIL']
    bad_canon = [r for r in results if r.get('canonical_page') and r['canonical_page'] != r['url']]

    if fails:
        print(f"\n❌ FAILED URLs ({len(fails)}):")
        for r in fails:
            print(f"   {r['url'].replace(BLOG_URL,'')}  → {r['coverage']}")

    if bad_canon:
        print(f"\n⚠️  Google chose a DIFFERENT canonical ({len(bad_canon)}):")
        for r in bad_canon:
            print(f"   Our URL:   {r['url'].replace(BLOG_URL,'')}")
            print(f"   G-canon:   {r['canonical_page'].replace(BLOG_URL,'')}")

    neutrals = [r for r in results if r['verdict'] == 'NEUTRAL']
    if neutrals:
        print(f"\n⚪ NEUTRAL / Not yet indexed ({len(neutrals)}) — these should be submitted to Indexing API")

    print(f"\n📝 Full results saved → {RESULTS_FILE.name}")


if __name__ == '__main__':
    main()
