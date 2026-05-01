#!/usr/bin/env python3
"""
run_seo_audit.py — Full Technical SEO Audit

Checks all 126 local HTML files AND spot-checks 10 live URLs against:
  1. article:modified_time  — must be within 30 days
  2. Quiz schema            — every page with practice questions must have it
  3. FAQPage schema         — present and has ≥1 question
  4. H1 hierarchy           — exactly one <h1> per page
  5. Viewport meta          — mobile-first indexing
  6. BreadcrumbList schema  — navigation context for Google
  7. Article schema         — base schema for all content pages
  8. og:title / og:description — Open Graph completeness
  9. Anchor text quality    — ratio of specific vs generic internal links
 10. Canonical tag          — self-referencing canonical present

Outputs:
  • Console: summary table
  • seo_audit_report.md: full per-page results
  • seo_audit_report.json: machine-readable for future diffs
"""

import re, json, sys, time
from pathlib import Path
from datetime import date, datetime, timedelta
from collections import defaultdict

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / 'generated-pages'
MD_OUT   = ROOT_DIR / 'seo_audit_report.md'
JSON_OUT = ROOT_DIR / 'seo_audit_report.json'

TODAY       = date.today()
STALE_DAYS  = 30   # modified_time older than this = warning
BLOG_DOMAIN = 'salesforcesamples.blogspot.com'

GENERIC_ANCHORS = {'home', 'all certifications', 'next', 'previous', 'back',
                   'here', 'click here', 'learn more', '→', '←', '', 'read more'}

# ── Checks ────────────────────────────────────────────────────────────────────

def check_modified_time(html):
    m = re.search(r'article:modified_time.*?content=["\']([^"\']+)["\']', html)
    if not m:
        return False, 'MISSING'
    val = m.group(1)[:10]
    try:
        dt = datetime.strptime(val, '%Y-%m-%d').date()
        age = (TODAY - dt).days
        if age > STALE_DAYS:
            return False, f'STALE ({val}, {age}d ago)'
        return True, val
    except:
        return False, f'BAD FORMAT ({val})'

def check_quiz_schema(html):
    has_pq   = bool(re.search(r'class=["\']practice-question-card["\']', html, re.I))
    has_quiz = bool(re.search(r'"@type":\s*"Quiz"', html))
    if not has_pq:
        return True, 'N/A (no practice Qs)'
    return has_quiz, 'OK' if has_quiz else 'MISSING'

def check_faqpage(html):
    m = re.search(r'"@type":\s*"FAQPage"', html)
    if not m:
        return False, 'MISSING'
    qs = re.findall(r'"@type":\s*"Question"', html)
    count = len(qs)
    return count > 0, f'{count} Qs' if count else 'NO QUESTIONS'

def check_h1(html):
    tags = re.findall(r'<h1[\s>]', html, re.I)
    n = len(tags)
    if n == 1: return True,  '1 H1 ✓'
    if n == 0: return False, 'NO H1'
    return False, f'{n} H1s (too many)'

def check_viewport(html):
    ok = bool(re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.I))
    return ok, 'OK' if ok else 'MISSING'

def check_breadcrumb(html):
    ok = bool(re.search(r'"@type":\s*"BreadcrumbList"', html))
    return ok, 'OK' if ok else 'MISSING'

def check_article_schema(html):
    ok = bool(re.search(r'"@type":\s*"Article"', html))
    return ok, 'OK' if ok else 'MISSING'

def check_opengraph(html):
    title = bool(re.search(r'og:title.*?content=["\'][^"\']{10,}["\']', html, re.I))
    desc  = bool(re.search(r'og:description.*?content=["\'][^"\']{30,}["\']', html, re.I))
    if title and desc: return True, 'OK'
    parts = []
    if not title: parts.append('no og:title')
    if not desc:  parts.append('no og:desc')
    return False, ', '.join(parts)

def check_anchor_text(html):
    links = re.findall(
        r'<a[^>]+href=["\'][^"\']*' + BLOG_DOMAIN + r'[^"\']*["\'][^>]*>(.*?)</a>',
        html, re.I | re.DOTALL
    )
    generic = specific = 0
    for txt in links:
        clean = re.sub(r'<[^>]+>', '', txt).strip().lower()
        if clean in GENERIC_ANCHORS or len(clean) < 4:
            generic += 1
        else:
            specific += 1
    total = generic + specific
    if total == 0:
        return True, 'N/A'
    ratio = specific / total
    ok = ratio >= 0.7
    return ok, f'{specific}/{total} specific ({ratio:.0%})'

def check_canonical(html):
    ok = bool(re.search(r'<link[^>]+rel=["\']canonical["\']', html, re.I))
    return ok, 'OK' if ok else 'MISSING'

CHECKS = [
    ('modified_time',    check_modified_time),
    ('quiz_schema',      check_quiz_schema),
    ('faqpage_schema',   check_faqpage),
    ('h1_hierarchy',     check_h1),
    ('viewport',         check_viewport),
    ('breadcrumb',       check_breadcrumb),
    ('article_schema',   check_article_schema),
    ('open_graph',       check_opengraph),
    ('anchor_text',      check_anchor_text),
    ('canonical',        check_canonical),
]

# ── Live spot-check ────────────────────────────────────────────────────────────

def live_spot_check(post_map_file, n=10):
    """Fetch n live pages and run the same checks."""
    try:
        import requests
    except ImportError:
        return []

    try:
        data  = json.load(open(post_map_file))
        urls  = [m['post_url'] for m in data['matches'] if m.get('post_url')][:n]
    except:
        return []

    results = []
    print(f"\nLive spot-checking {len(urls)} URLs...")
    for url in urls:
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code != 200:
                results.append({'url': url, 'error': f'HTTP {resp.status_code}'})
                continue
            html = resp.text
            row  = {'url': url}
            for name, fn in CHECKS:
                ok, detail = fn(html)
                row[name]  = {'ok': ok, 'detail': detail}
            results.append(row)
            sys.stdout.write('.')
            sys.stdout.flush()
            time.sleep(0.3)
        except Exception as e:
            results.append({'url': url, 'error': str(e)})
    print()
    return results

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    files = sorted(BLOG_DIR.glob('*.html'))
    print(f"Auditing {len(files)} local HTML files...")

    all_results = []
    totals      = defaultdict(lambda: {'pass': 0, 'fail': 0, 'na': 0})

    for f in files:
        html = f.read_text(encoding='utf-8', errors='ignore')
        row  = {'file': f.name}
        for name, fn in CHECKS:
            ok, detail = fn(html)
            row[name]  = {'ok': ok, 'detail': detail}
            if 'N/A' in detail:
                totals[name]['na'] += 1
            elif ok:
                totals[name]['pass'] += 1
            else:
                totals[name]['fail'] += 1
        all_results.append(row)
        sys.stdout.write('.' if all(row[n]['ok'] for n, _ in CHECKS
                                   if 'N/A' not in row[n]['detail']) else 'F')
        sys.stdout.flush()

    print('\n')

    # Live spot-check
    live_results = live_spot_check(ROOT_DIR / 'post_file_map.json', n=10)

    # ── Console summary ───────────────────────────────────────────────────────
    print('=' * 65)
    print(f'{"CHECK":<22} {"PASS":>6} {"FAIL":>6} {"N/A":>6}  STATUS')
    print('-' * 65)
    for name, _ in CHECKS:
        p = totals[name]['pass']
        f_ = totals[name]['fail']
        na = totals[name]['na']
        status = '✅' if f_ == 0 else ('⚠️ ' if f_ <= 5 else '❌')
        print(f'  {name:<20} {p:>6} {f_:>6} {na:>6}  {status}')
    print('=' * 65)

    # Pages with failures
    failures = [(r['file'], [n for n, _ in CHECKS
                              if not r[n]['ok'] and 'N/A' not in r[n]['detail']])
                for r in all_results if any(
                    not r[n]['ok'] and 'N/A' not in r[n]['detail']
                    for n, _ in CHECKS)]

    if failures:
        print(f'\nPages with issues ({len(failures)}):')
        for fname, issues in failures[:20]:
            print(f'  {fname[:55]}')
            for i in issues:
                detail = next(r for r in all_results if r['file'] == fname)[i]['detail']
                print(f'    ✗ {i}: {detail}')

    # ── Markdown report ───────────────────────────────────────────────────────
    lines = [
        f'# SEO Audit Report',
        f'**Date:** {TODAY}  |  **Pages audited:** {len(files)}',
        '',
        '## Summary',
        '',
        f'| Check | Pass | Fail | N/A | Status |',
        f'|-------|-----:|-----:|----:|--------|',
    ]
    for name, _ in CHECKS:
        p  = totals[name]['pass']
        f_ = totals[name]['fail']
        na = totals[name]['na']
        st = '✅' if f_ == 0 else ('⚠️' if f_ <= 5 else '❌')
        lines.append(f'| {name} | {p} | {f_} | {na} | {st} |')

    lines += ['', '## Pages With Issues', '']
    if failures:
        for fname, issues in failures:
            lines.append(f'### `{fname[:70]}`')
            for i in issues:
                detail = next(r for r in all_results if r['file'] == fname)[i]['detail']
                lines.append(f'- **{i}**: {detail}')
            lines.append('')
    else:
        lines.append('_No issues found — all checks passed!_')

    if live_results:
        lines += ['', '## Live Spot-Check (10 pages)', '']
        for lr in live_results:
            if 'error' in lr:
                lines.append(f'- ❌ `{lr["url"]}` — {lr["error"]}')
                continue
            fails = [n for n, _ in CHECKS if not lr.get(n, {}).get('ok')
                     and 'N/A' not in str(lr.get(n, {}).get('detail', ''))]
            icon  = '✅' if not fails else '❌'
            lines.append(f'- {icon} `{lr["url"].replace("https://salesforcesamples.blogspot.com","")}`')
            for n in fails:
                lines.append(f'  - {n}: {lr[n]["detail"]}')

    MD_OUT.write_text('\n'.join(lines), encoding='utf-8')

    # ── JSON report ───────────────────────────────────────────────────────────
    report = {
        'date':      str(TODAY),
        'pages':     len(files),
        'summary':   {n: dict(totals[n]) for n, _ in CHECKS},
        'details':   all_results,
        'live':      live_results,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')

    total_fails = sum(totals[n]['fail'] for n, _ in CHECKS)
    print(f'\nReports saved:')
    print(f'  {MD_OUT.name}   (human-readable)')
    print(f'  {JSON_OUT.name}  (machine-readable)')
    print(f'\nTotal issues found: {total_fails}')

if __name__ == '__main__':
    main()
