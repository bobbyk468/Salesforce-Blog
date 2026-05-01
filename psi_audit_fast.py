"""
Fast PageSpeed Insights audit using ThreadPoolExecutor for parallel requests.
Usage:
  python3 psi_audit_fast.py --key YOUR_API_KEY
  python3 psi_audit_fast.py --key YOUR_API_KEY --workers 5 --top 10
  python3 psi_audit_fast.py --key YOUR_API_KEY --url https://example.com  # single URL

Rate limits with API key: ~1600 req/min. Default 5 workers is safe.
"""
import argparse, json, time, sys, threading
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import URLError
from concurrent.futures import ThreadPoolExecutor, as_completed
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID  = '2970751047681084253'
PSI_BASE = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed'
STRATEGY = 'mobile'

print_lock = threading.Lock()

def get_all_urls():
    creds = Credentials.from_authorized_user_file('token.json')
    service = build('blogger', 'v3', credentials=creds)
    urls = []
    for method in [service.pages(), service.posts()]:
        token = None
        while True:
            resp = method.list(blogId=BLOG_ID, pageToken=token,
                               fields='items(url,title),nextPageToken',
                               maxResults=50).execute()
            for p in resp.get('items', []):
                # Normalize to HTTPS
                url = p['url'].replace('http://', 'https://', 1)
                urls.append((url, p['title']))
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
                time.sleep(5 * (attempt + 1))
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
        return f'{v/1000:.1f}s' if v else 'n/a'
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
                'id':      key,
                'title':   audit.get('title', key),
                'score':   audit.get('score'),
                'savings': audit.get('details', {}).get('overallSavingsMs', 0),
            })
    return sorted(failing, key=lambda x: x.get('score') or 0)


def audit_url(args):
    idx, total, url, title, api_key = args
    data = run_psi(url, api_key)
    if 'error' in data:
        with print_lock:
            print(f'[{idx}/{total}] ⚠️  Error: {data["error"]} — {title[:50]}')
        return {'url': url, 'title': title, 'error': data['error']}
    scores  = extract_scores(data)
    metrics = extract_metrics(data)
    failing = extract_failing_audits(data)
    s = scores
    with print_lock:
        print(f'[{idx}/{total}] Perf:{s["performance"]:3d}  A11y:{s["accessibility"]:3d}  '
              f'BP:{s["best-practices"]:3d}  SEO:{s["seo"]:3d}  '
              f'FCP:{metrics["FCP"]}  LCP:{metrics["LCP"]}  '
              f'{title[:45]}')
    return {'url': url, 'title': title, 'scores': scores, 'metrics': metrics, 'failing': failing}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--key',     default=None,  help='PSI API key')
    parser.add_argument('--top',     type=int, default=10, help='Show top N worst pages')
    parser.add_argument('--url',     default=None,  help='Test a single URL only')
    parser.add_argument('--workers', type=int, default=5,  help='Parallel workers (default 5)')
    args = parser.parse_args()

    if args.url:
        urls = [(args.url.replace('http://', 'https://', 1), args.url)]
    else:
        print('Fetching all blog URLs from Blogger API...')
        urls = get_all_urls()
        print(f'Found {len(urls)} pages/posts\n')

    total = len(urls)
    tasks = [(i+1, total, url, title, args.key) for i, (url, title) in enumerate(urls)]

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(audit_url, t): t for t in tasks}
        for future in as_completed(futures):
            results.append(future.result())

    # Sort results by original URL order for consistent output
    url_order = {url: i for i, (url, _) in enumerate(urls)}
    results.sort(key=lambda r: url_order.get(r['url'], 9999))

    # Save full results
    with open('psi_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f'\nFull results saved to psi_results.json')

    # Summary report
    ok = [r for r in results if 'scores' in r]
    if not ok:
        return

    print(f'\n{"="*70}')
    print(f'SUMMARY — {len(ok)} pages audited ({STRATEGY.upper()})')
    print(f'{"="*70}')

    for cat in ['performance', 'accessibility', 'best-practices', 'seo']:
        scores = [r['scores'][cat] for r in ok]
        avg = sum(scores) / len(scores)
        below90 = [r for r in ok if r['scores'][cat] < 90]
        print(f'\n{cat.upper()}  avg={avg:.0f}  below-90={len(below90)}')
        if below90:
            for r in sorted(below90, key=lambda x: x['scores'][cat])[:args.top]:
                print(f'  {r["scores"][cat]:3d}  {r["title"][:60]}')

    # Most common failing audits
    audit_counts = {}
    for r in ok:
        for a in r.get('failing', []):
            audit_counts[a['title']] = audit_counts.get(a['title'], 0) + 1
    print(f'\n{"="*70}')
    print('TOP FAILING AUDITS (across all pages)')
    print(f'{"="*70}')
    for title, cnt in sorted(audit_counts.items(), key=lambda x: -x[1])[:15]:
        print(f'  {cnt:3d} pages  {title}')


if __name__ == '__main__':
    main()
