"""
PageSpeed Insights audit for all blog pages + posts.
Runs PSI API (mobile) for each URL and reports scores + top issues.

Usage:
  python3 psi_audit.py                        # uses free tier (rate limited)
  python3 psi_audit.py --key YOUR_API_KEY     # recommended for 120+ pages
  python3 psi_audit.py --key YOUR_KEY --top 5 # show top 5 failing pages per category
"""
import argparse, json, time, sys
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import URLError
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID   = '2970751047681084253'
PSI_BASE  = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed'
STRATEGY  = 'mobile'   # mobile is stricter; change to 'desktop' if needed
DELAY     = 2          # seconds between requests (free tier: ~25/100s)

def get_all_urls():
    creds = Credentials.from_authorized_user_file('token.json')
    service = build('blogger', 'v3', credentials=creds)
    urls = []
    # Pages
    token = None
    while True:
        resp = service.pages().list(blogId=BLOG_ID, pageToken=token,
                                     fields='items(url,title),nextPageToken').execute()
        for p in resp.get('items', []):
            urls.append((p['url'], p['title']))
        token = resp.get('nextPageToken')
        if not token:
            break
    # Posts
    token = None
    while True:
        resp = service.posts().list(blogId=BLOG_ID, pageToken=token,
                                     fields='items(url,title),nextPageToken').execute()
        for p in resp.get('items', []):
            urls.append((p['url'], p['title']))
        token = resp.get('nextPageToken')
        if not token:
            break
    return urls

def run_psi(url, api_key=None, retries=2):
    params = [
        ('url', url),
        ('strategy', STRATEGY),
        ('category', 'performance'),
        ('category', 'accessibility'),
        ('category', 'best-practices'),
        ('category', 'seo'),
    ]
    if api_key:
        params.append(('key', api_key))
    query = urlencode(params)
    for attempt in range(retries + 1):
        try:
            with urlopen(f'{PSI_BASE}?{query}', timeout=120) as r:
                return json.loads(r.read())
        except URLError as e:
            if attempt < retries:
                time.sleep(5)
                continue
            return {'error': str(e)}

def extract_scores(data):
    cats = data.get('lighthouseResult', {}).get('categories', {})
    return {
        'performance':    round((cats.get('performance',    {}).get('score', 0) or 0) * 100),
        'accessibility':  round((cats.get('accessibility',  {}).get('score', 0) or 0) * 100),
        'best-practices': round((cats.get('best-practices', {}).get('score', 0) or 0) * 100),
        'seo':            round((cats.get('seo',            {}).get('score', 0) or 0) * 100),
    }

def extract_metrics(data):
    audits = data.get('lighthouseResult', {}).get('audits', {})
    def ms(key):
        v = audits.get(key, {}).get('numericValue')
        return f"{v/1000:.1f}s" if v else 'n/a'
    return {
        'FCP': ms('first-contentful-paint'),
        'LCP': ms('largest-contentful-paint'),
        'TBT': ms('total-blocking-time'),
        'CLS': audits.get('cumulative-layout-shift', {}).get('displayValue', 'n/a'),
        'SI':  ms('speed-index'),
    }

def extract_failing_audits(data):
    audits = data.get('lighthouseResult', {}).get('audits', {})
    failing = []
    for key, audit in audits.items():
        if audit.get('score') is not None and audit['score'] < 0.9:
            failing.append({
                'id':    key,
                'title': audit.get('title', key),
                'score': audit.get('score'),
                'savings': audit.get('details', {}).get('overallSavingsMs', 0),
            })
    return sorted(failing, key=lambda x: x.get('score') or 0)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--key',  default=None, help='PSI API key')
    parser.add_argument('--top',  type=int, default=10, help='Show top N worst pages')
    parser.add_argument('--url',  default=None, help='Test a single URL only')
    args = parser.parse_args()

    if args.url:
        urls = [(args.url, args.url)]
    else:
        print("Fetching all blog URLs from Blogger API...")
        urls = get_all_urls()
        print(f"Found {len(urls)} pages/posts\n")

    results = []
    for i, (url, title) in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] {title[:50]}")
        data = run_psi(url, args.key)
        if 'error' in data:
            print(f"  ⚠️  Error: {data['error']}")
            results.append({'url': url, 'title': title, 'error': data['error']})
        else:
            scores  = extract_scores(data)
            metrics = extract_metrics(data)
            failing = extract_failing_audits(data)
            results.append({
                'url': url, 'title': title,
                'scores': scores, 'metrics': metrics, 'failing': failing
            })
            s = scores
            print(f"  Perf:{s['performance']:3d}  A11y:{s['accessibility']:3d}  "
                  f"BP:{s['best-practices']:3d}  SEO:{s['seo']:3d}  "
                  f"FCP:{metrics['FCP']}  LCP:{metrics['LCP']}  CLS:{metrics['CLS']}")
        time.sleep(DELAY)

    # Save full results
    with open('psi_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nFull results saved to psi_results.json")

    # Summary report
    ok = [r for r in results if 'scores' in r]
    if not ok:
        return

    print(f"\n{'='*70}")
    print(f"SUMMARY — {len(ok)} pages audited ({STRATEGY.upper()})")
    print(f"{'='*70}")

    for cat in ['performance', 'accessibility', 'best-practices', 'seo']:
        scores = [r['scores'][cat] for r in ok]
        avg = sum(scores) / len(scores)
        below90 = [r for r in ok if r['scores'][cat] < 90]
        print(f"\n{cat.upper()}  avg={avg:.0f}  below-90={len(below90)}")
        if below90:
            for r in sorted(below90, key=lambda x: x['scores'][cat])[:args.top]:
                print(f"  {r['scores'][cat]:3d}  {r['title'][:60]}")

    # Most common failing audits
    audit_counts = {}
    for r in ok:
        for a in r.get('failing', []):
            audit_counts[a['title']] = audit_counts.get(a['title'], 0) + 1
    print(f"\n{'='*70}")
    print("TOP FAILING AUDITS (across all pages)")
    print(f"{'='*70}")
    for title, cnt in sorted(audit_counts.items(), key=lambda x: -x[1])[:15]:
        print(f"  {cnt:3d} pages  {title}")

if __name__ == '__main__':
    main()
