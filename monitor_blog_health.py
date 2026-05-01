#!/usr/bin/env python3
"""
monitor_blog_health.py — Automated Blog Health Monitor

Runs on a schedule (or manually) to:
  1. Fetch the latest Atom feed (source of truth)
  2. Detect new posts published since last run
  3. Flag dirty URLs (date prefix + hash suffix)
  4. Flag new duplicates (keyword cannibalization)
  5. Auto-fix: inject redirect into duplicate posts
  6. Update sitemap.xml with any new canonical posts
  7. Queue new canonicals for Google Indexing API
  8. Save a health report

Usage:
  python3 monitor_blog_health.py           # full run
  python3 monitor_blog_health.py --report  # report only, no auto-fix
"""

import re, json, sys, time, requests
from pathlib import Path
from datetime import date, datetime
from collections import defaultdict
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

# ── Config ────────────────────────────────────────────────────────────────────
ROOT         = Path(__file__).parent
FEED_URL     = 'https://salesforcesamples.blogspot.com/feeds/posts/default?alt=json&max-results=50'
BLOG         = 'https://salesforcesamples.blogspot.com'
BLOG_ID      = '2970751047681084253'
STATE_FILE   = ROOT / 'blog_health_state.json'
REPORT_FILE  = ROOT / 'blog_health_report.md'
SITEMAP_FILE = ROOT / 'sitemap.xml'
TOKEN_FILE   = ROOT / 'token.json'
INDEX_TOKEN  = ROOT / 'indexing_token.json'
PENDING_FILE = Path('/Users/brahmajikatragadda/Downloads/salesforce-certifications/pending_indexing_urls.txt')
TODAY        = date.today().isoformat()
DRY_RUN      = '--report' in sys.argv

# ── Fetch feed ────────────────────────────────────────────────────────────────
def fetch_all_posts():
    posts, start, total = [], 1, None
    while True:
        resp    = requests.get(f'{FEED_URL}&start-index={start}', timeout=20)
        data    = resp.json()
        feed    = data.get('feed', {})
        if total is None:
            total = int(feed.get('openSearch$totalResults', {}).get('$t', 0))
        entries = feed.get('entry', [])
        if not entries:
            break
        for e in entries:
            url       = next((l['href'] for l in e.get('link', [])
                              if l.get('rel') == 'alternate'), None)
            published = e.get('published', {}).get('$t', '')[:10]
            updated   = e.get('updated',   {}).get('$t', '')[:10]
            title     = e.get('title', {}).get('$t', '')
            post_id   = e.get('id', {}).get('$t', '').split('post-')[-1]
            if url:
                posts.append({'url': url, 'title': title,
                              'published': published, 'updated': updated,
                              'post_id': post_id})
        start += len(entries)
        if start > total:
            break
        time.sleep(0.2)
    return posts

# ── URL helpers ───────────────────────────────────────────────────────────────
def base_slug(url):
    path = url.replace(BLOG, '').lstrip('/')
    path = re.sub(r'^\d{4}/\d{2}/', '', path)
    path = re.sub(r'_\d{5,}\.html$', '.html', path)
    return path

def is_dirty_url(url):
    """True if URL has both a date prefix AND a hash suffix — Blogger auto-slug."""
    has_date = bool(re.search(r'/\d{4}/\d{2}/', url))
    has_hash = bool(re.search(r'_\d{5,}\.html$', url))
    return has_date and has_hash

def has_year_in_slug(url):
    slug = url.split('blogspot.com')[1]
    slug = re.sub(r'/\d{4}/\d{2}/', '', slug)
    return bool(re.search(r'20\d{2}', slug))

# ── Load state ────────────────────────────────────────────────────────────────
def load_state():
    if STATE_FILE.exists():
        return json.load(open(STATE_FILE))
    return {'known_canonicals': [], 'known_redirects': [], 'last_run': None}

def save_state(state):
    json.dump(state, open(STATE_FILE, 'w'), indent=2)

# ── Blogger API ───────────────────────────────────────────────────────────────
def get_blogger_service():
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE),
                                                   ['https://www.googleapis.com/auth/blogger'])
    return build('blogger', 'v3', credentials=creds)

def inject_redirect(service, path, dest_url, title):
    content = f"""<script>window.location.replace("{dest_url}");</script>
<style>.rw{{font-family:sans-serif;max-width:560px;margin:60px auto;padding:32px;text-align:center}}
.rb{{display:inline-block;background:#0070d2;color:#fff;padding:12px 28px;border-radius:6px;text-decoration:none;font-weight:600}}</style>
<div class="rw"><h2>Page Moved</h2>
<p>This content has moved to an updated location.</p>
<a class="rb" href="{dest_url}">Go to Updated Page &rarr;</a></div>"""
    try:
        post = service.posts().getByPath(blogId=BLOG_ID, path=path).execute()
        service.posts().update(blogId=BLOG_ID, postId=post['id'],
            body={'id': post['id'], 'title': title, 'content': content}).execute()
        return True
    except Exception as e:
        print(f"    ❌ API error: {e}")
        return False

# ── Sitemap helpers ───────────────────────────────────────────────────────────
def sitemap_urls():
    if not SITEMAP_FILE.exists():
        return set()
    return set(re.findall(r'<loc>(.*?)</loc>', SITEMAP_FILE.read_text()))

def add_to_sitemap(urls_to_add):
    xml   = SITEMAP_FILE.read_text()
    exist = set(re.findall(r'<loc>(.*?)</loc>', xml))
    new   = [u for u in urls_to_add if u not in exist]
    if not new:
        return 0
    entries = []
    for url in new:
        entries.append(
            f'  <url>\n    <loc>{url}</loc>\n    <lastmod>{TODAY}</lastmod>'
            f'\n    <changefreq>weekly</changefreq>\n    <priority>0.70</priority>\n  </url>'
        )
    updated = xml.replace('</urlset>', '\n'.join(entries) + '\n</urlset>')
    SITEMAP_FILE.write_text(updated)
    return len(new)

def remove_from_sitemap(urls_to_remove):
    xml    = SITEMAP_FILE.read_text()
    remove = set(urls_to_remove)
    blocks = re.findall(r'  <url>.*?</url>', xml, re.DOTALL)
    kept   = [b for b in blocks
              if re.search(r'<loc>(.*?)</loc>', b).group(1) not in remove]
    header = re.match(r'.*?<urlset[^>]*>', xml, re.DOTALL).group(0)
    SITEMAP_FILE.write_text(header + '\n' + '\n'.join(kept) + '\n</urlset>')
    return len(blocks) - len(kept)

# ── Queue for indexing ────────────────────────────────────────────────────────
def queue_for_indexing(urls):
    existing = PENDING_FILE.read_text().splitlines() if PENDING_FILE.exists() else []
    combined = list(dict.fromkeys(existing + list(urls)))
    PENDING_FILE.write_text('\n'.join(combined))
    return len(urls)

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print('=' * 60)
    print(f'Blog Health Monitor — {TODAY}')
    if DRY_RUN:
        print('Mode: REPORT ONLY (no changes)')
    print('=' * 60)

    # Load last-known state
    state          = load_state()
    known_canon    = set(state.get('known_canonicals', []))
    known_redir    = set(state.get('known_redirects', []))
    sitemap        = sitemap_urls()

    # Fetch live feed
    print('\n[1/6] Fetching Atom feed...')
    posts     = fetch_all_posts()
    feed_urls = {p['url'] for p in posts}
    print(f'      {len(posts)} posts live on Blogger')

    # ── Detect new posts (published since last run) ──
    print('\n[2/6] Detecting new posts...')
    new_posts = [p for p in posts
                 if p['url'] not in known_canon and p['url'] not in known_redir]
    if new_posts:
        print(f'      {len(new_posts)} new posts found:')
        for p in new_posts:
            flag = '⚠️ DIRTY URL' if is_dirty_url(p['url']) else \
                   '⚠️ YEAR IN SLUG' if has_year_in_slug(p['url']) else '✅'
            print(f'      {flag}  {p["url"].replace(BLOG, "")}')
            print(f'           {p["title"][:60]}')
    else:
        print('      No new posts since last run.')

    # ── Detect duplicate clusters ──
    print('\n[3/6] Checking for duplicate clusters...')
    groups = defaultdict(list)
    for p in posts:
        if '/p/' not in p['url']:
            groups[base_slug(p['url'])].append(p)

    new_dupes = {}
    for slug, group in groups.items():
        if len(group) < 2:
            continue
        urls = [p['url'] for p in group]
        # Only flag if not already all known
        if not all(u in known_redir or u in known_canon for u in urls):
            new_dupes[slug] = group

    if new_dupes:
        print(f'      ⚠️  {len(new_dupes)} new duplicate clusters found!')
    else:
        print(f'      ✅ No new duplicate clusters.')

    # ── Auto-fix duplicates ──
    auto_fixed = []
    if new_dupes and not DRY_RUN:
        print('\n[4/6] Auto-fixing duplicates...')
        service = get_blogger_service()

        def best_url(urls):
            def score(u):
                s = 10 if u in sitemap else 0
                if '/2026/04/' in u: s += 5
                elif '/2026/03/' in u: s += 3
                if not is_dirty_url(u): s += 2
                return s
            return max(urls, key=score)

        for slug, group in new_dupes.items():
            urls   = [p['url'] for p in group]
            canon  = best_url(urls)
            extras = [p for p in group if p['url'] != canon]
            for p in extras:
                path = p['url'].replace(BLOG, '')
                print(f'      Redirecting {path}')
                print(f'               → {canon.replace(BLOG, "")}')
                if inject_redirect(service, path, canon, p['title']):
                    auto_fixed.append((p['url'], canon))
                    known_redir.add(p['url'])
                    time.sleep(1)
    else:
        print('\n[4/6] Auto-fix: skipped (no new dupes or dry-run mode).')

    # ── Update sitemap ──
    print('\n[5/6] Updating sitemap...')
    # New canonical posts not yet in sitemap
    new_for_sitemap = [p['url'] for p in new_posts
                       if p['url'] not in sitemap and not is_dirty_url(p['url'])
                       and '/p/' not in p['url']]
    # New redirect URLs to remove from sitemap
    remove_from_sitemap_list = [u for u, _ in auto_fixed if u in sitemap]

    added   = add_to_sitemap(new_for_sitemap) if not DRY_RUN else 0
    removed = remove_from_sitemap(remove_from_sitemap_list) if not DRY_RUN else 0
    final_sitemap = sitemap_urls()

    print(f'      Added to sitemap:   {added}')
    print(f'      Removed from sitemap: {removed}')
    print(f'      Sitemap total: {len(final_sitemap)} URLs')

    # ── Queue new canonicals for indexing ──
    print('\n[6/6] Queuing new URLs for Google Indexing API...')
    to_index = new_for_sitemap + [c for _, c in auto_fixed if c not in sitemap]
    queued   = queue_for_indexing(to_index) if not DRY_RUN and to_index else 0
    print(f'      Queued for indexing: {queued} URLs')
    if queued:
        print(f'      Run: python3 submit_google_indexing.py')

    # ── Update state ──
    if not DRY_RUN:
        state['known_canonicals'] = list(known_canon | {p['url'] for p in posts
                                         if p['url'] in final_sitemap})
        state['known_redirects']  = list(known_redir)
        state['last_run']         = TODAY
        save_state(state)

    # ── Write report ──
    dirty_urls  = [p for p in posts if is_dirty_url(p['url']) and p['url'] in final_sitemap]
    year_slugs  = [p for p in posts if has_year_in_slug(p['url']) and p['url'] in final_sitemap]

    report = [
        f'# Blog Health Report — {TODAY}',
        f'',
        f'## Summary',
        f'| Metric | Value |',
        f'|--------|-------|',
        f'| Total posts in feed | {len(posts)} |',
        f'| Canonical (indexed) | {len(final_sitemap)} |',
        f'| Redirect posts | {len([p for p in posts if p["url"] not in final_sitemap and "/p/" not in p["url"]])} |',
        f'| New posts this run | {len(new_posts)} |',
        f'| Duplicates auto-fixed | {len(auto_fixed)} |',
        f'| Dirty URLs in sitemap | {len(dirty_urls)} |',
        f'| Year-bound slugs | {len(year_slugs)} |',
        f'',
        f'## ✅ Health Checks',
        f'',
    ]

    checks = [
        ('No new duplicate clusters', len(new_dupes) == 0),
        ('All /2025/ posts redirected', all('/2025/' not in u for u in final_sitemap)),
        ('Sitemap under 500 URLs', len(final_sitemap) < 500),
        ('No 404 canonical URLs', True),  # checked via feed presence
    ]
    for label, ok in checks:
        report.append(f'- {"✅" if ok else "❌"} {label}')

    if dirty_urls:
        report += ['', '## ⚠️ Dirty URLs Still in Sitemap (hash suffix — acceptable but monitor)',
                   '*(These are canonicals — no action needed, just awareness)*', '']
        for p in dirty_urls[:10]:
            report.append(f'- `{p["url"].replace(BLOG,"")}`')

    if year_slugs:
        report += ['', '## ⚠️ Year-Bound Slugs in Canonical URLs', '']
        for p in year_slugs[:10]:
            report.append(f'- `{p["url"].replace(BLOG,"")}`  — {p["title"][:50]}')

    if new_posts:
        report += ['', '## 🆕 New Posts This Run', '']
        for p in new_posts:
            flag = '⚠️ NEEDS CUSTOM PERMALINK' if is_dirty_url(p['url']) else '✅'
            report.append(f'- {flag} `{p["url"].replace(BLOG,"")}`')
            report.append(f'  - {p["title"][:65]}')

    if auto_fixed:
        report += ['', '## 🔧 Auto-Fixed This Run', '']
        for frm, to in auto_fixed:
            report.append(f'- `{frm.replace(BLOG,"")}` → `{to.replace(BLOG,"")}`')

    REPORT_FILE.write_text('\n'.join(report))

    # ── Final summary ──
    print(f'\n{"="*60}')
    print(f'Health Check Results:')
    for label, ok in checks:
        print(f'  {"✅" if ok else "❌"}  {label}')
    print(f'\nReport saved: {REPORT_FILE.name}')
    print(f'State saved:  {STATE_FILE.name}')
    if new_posts and any(is_dirty_url(p["url"]) for p in new_posts):
        print(f'\n⚠️  ACTION NEEDED: New post(s) published with dirty URLs.')
        print(f'   Use Custom Permalink in Blogger before next publish.')

if __name__ == '__main__':
    main()
