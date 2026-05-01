#!/usr/bin/env python3
"""
Fix Dirty Canonical URLs
========================
Swaps content between dirty-hash canonical posts and their clean-URL counterparts
(redirect pages). After the swap:
  - Clean URL  → has the full canonical content
  - Dirty URL  → has a JS redirect pointing to the clean URL
  - sitemap.xml → updated with clean URLs
  - post_file_map.json → updated with new post IDs and clean URLs
  - pending_indexing_urls.txt → new clean URLs queued for Google Indexing API

Usage:
  python3 fix_canonical_urls.py            # run all (live)
  python3 fix_canonical_urls.py --dry-run  # inspect without changing anything
  python3 fix_canonical_urls.py --limit 5  # process only 5 posts (testing)
"""

import json
import re
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

# ── Config ─────────────────────────────────────────────────────────────────────
BLOG_ID   = "2970751047681084253"
BLOG_URL  = "https://salesforcesamples.blogspot.com"
BASE_DIR  = Path(__file__).parent

MAP_FILE          = BASE_DIR / 'post_file_map.json'
SITEMAP_FILE      = BASE_DIR / 'sitemap.xml'
RESULTS_FILE      = BASE_DIR / 'fix_canonical_results.json'
CREDS_FILE        = BASE_DIR / 'credentials.json'
TOKEN_FILE        = BASE_DIR / 'blogger_token.json'
INDEXING_QUEUE    = BASE_DIR.parent / 'salesforce-certifications' / 'pending_indexing_urls.txt'

SCOPES = ['https://www.googleapis.com/auth/blogger']

API_DELAY = 1.2   # seconds between API calls (avoid rate-limit)


# ── Auth ───────────────────────────────────────────────────────────────────────
def get_credentials():
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
    return creds


# ── Helpers ────────────────────────────────────────────────────────────────────
def extract_clean_slug(url: str) -> str | None:
    """Return slug without trailing _DIGITS, or None if URL is already clean."""
    filename = url.rstrip('/').split('/')[-1].removesuffix('.html')
    m = re.search(r'^(.+?)_\d+$', filename)
    return m.group(1) if m else None


def build_clean_url(dirty_url: str, clean_slug: str) -> str:
    """Same date-path as dirty URL but with clean slug."""
    base = dirty_url.rsplit('/', 1)[0]   # e.g. https://.../2026/04
    return f"{base}/{clean_slug}.html"


def is_redirect_post(content: str | None) -> bool:
    """True if the post body is just a redirect stub."""
    if not content:
        return True
    return (
        'window.location.replace' in content
        or 'window.location =' in content
        or ('<meta http-equiv="refresh"' in content and 'url=' in content.lower())
    )


def redirect_html(target_url: str, title: str) -> str:
    return (
        f'<script>window.location.replace("{target_url}");</script>\n'
        f'<noscript><meta http-equiv="refresh" content="0;url={target_url}"></noscript>\n'
        f'<p>This page has moved. <a href="{target_url}">{title}</a></p>'
    )


def update_sitemap(old_url: str, new_url: str):
    text = SITEMAP_FILE.read_text(encoding='utf-8')
    updated = text.replace(old_url, new_url)
    if updated != text:
        SITEMAP_FILE.write_text(updated, encoding='utf-8')
        return True
    return False


def queue_for_indexing(urls: list[str]):
    if not INDEXING_QUEUE.exists():
        existing = set()
    else:
        existing = set(INDEXING_QUEUE.read_text().splitlines())
    new_urls = [u for u in urls if u not in existing]
    if new_urls:
        with open(INDEXING_QUEUE, 'a') as f:
            f.write('\n'.join(new_urls) + '\n')
        print(f"  ✅ Queued {len(new_urls)} clean URLs for Google Indexing API")


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description='Swap canonical content to clean-URL posts')
    parser.add_argument('--dry-run', action='store_true',
                        help='Show what would happen without making any changes')
    parser.add_argument('--limit', type=int, default=0,
                        help='Process at most N posts (0 = all)')
    args = parser.parse_args()

    print("=" * 80)
    print("FIX DIRTY CANONICAL URLs")
    print("=" * 80)
    if args.dry_run:
        print("⚠️  DRY-RUN MODE — no API writes, no file changes")
    print()

    # 1. Auth
    print("[1/6] Authenticating with Blogger API...")
    creds   = get_credentials()
    service = build('blogger', 'v3', credentials=creds)
    print("  ✅ Authenticated\n")

    # 2. Load map
    print("[2/6] Loading post_file_map.json...")
    with open(MAP_FILE) as f:
        map_data = json.load(f)
    print(f"  ✅ {len(map_data['matches'])} entries loaded\n")

    # 3. Identify dirty canonical posts (skip /p/ pages — different API)
    print("[3/6] Identifying dirty canonical posts...")
    dirty_list = []
    for entry in map_data['matches']:
        url = entry['post_url']
        if '/p/' in url:
            continue   # pages handled separately
        clean_slug = extract_clean_slug(url)
        if clean_slug:
            dirty_list.append({
                'entry':      entry,
                'dirty_url':  url,
                'clean_url':  build_clean_url(url, clean_slug),
                'clean_slug': clean_slug,
                'post_id':    entry['post_id'],
                'title':      entry['post_title'],
            })

    print(f"  ✅ {len(dirty_list)} dirty canonical posts found")
    if args.limit:
        dirty_list = dirty_list[:args.limit]
        print(f"  ⚙️  Limited to first {args.limit} for this run")
    print()

    # 4. Process each
    print("[4/6] Processing posts...\n")
    swapped, skipped, errored = [], [], []
    newly_queued_urls = []

    for i, dp in enumerate(dirty_list, 1):
        dirty_url  = dp['dirty_url']
        clean_url  = dp['clean_url']
        post_id    = dp['post_id']
        title      = dp['title']
        clean_slug = dp['clean_slug']

        print(f"  [{i:02d}/{len(dirty_list)}] {clean_slug}")
        print(f"         Dirty → {dirty_url}")
        print(f"         Clean → {clean_url}")

        clean_path = clean_url.replace(BLOG_URL, '')

        # ── A. Find the redirect post at the clean URL ────────────────────────
        try:
            clean_post = service.posts().getByPath(
                blogId=BLOG_ID,
                path=clean_path
            ).execute()
            clean_post_id = clean_post['id']
            time.sleep(API_DELAY)
        except HttpError as e:
            if e.resp.status == 404:
                print(f"         ⚠️  No post at clean URL — skipping (no redirect page to swap with)")
                skipped.append({'url': dirty_url, 'reason': 'no_clean_url_post'})
                print()
                continue
            else:
                print(f"         ❌ API error looking up clean URL: {e}")
                errored.append({'url': dirty_url, 'error': str(e)})
                time.sleep(API_DELAY)
                print()
                continue

        # ── B. Verify clean URL post is a redirect stub ───────────────────────
        clean_content = clean_post.get('content', '')
        if not is_redirect_post(clean_content):
            print(f"         ⚠️  Clean URL post has real content — skipping (would overwrite)")
            skipped.append({'url': dirty_url, 'reason': 'clean_post_has_real_content'})
            print()
            continue

        # ── C. Fetch canonical content from dirty post ────────────────────────
        try:
            dirty_post = service.posts().get(
                blogId=BLOG_ID,
                postId=post_id,
                fetchBody=True
            ).execute()
            time.sleep(API_DELAY)
        except HttpError as e:
            print(f"         ❌ Could not fetch dirty canonical post: {e}")
            errored.append({'url': dirty_url, 'error': str(e)})
            print()
            continue

        canonical_content  = dirty_post.get('content', '')
        canonical_title    = dirty_post.get('title', title)
        canonical_labels   = dirty_post.get('labels', [])

        if is_redirect_post(canonical_content):
            print(f"         ⚠️  Dirty canonical post already has redirect content — skipping")
            skipped.append({'url': dirty_url, 'reason': 'dirty_post_already_redirect'})
            print()
            continue

        print(f"         ✅ Fetched canonical content ({len(canonical_content):,} chars, "
              f"{len(canonical_labels)} labels)")

        # ── D. DRY RUN exits here ─────────────────────────────────────────────
        if args.dry_run:
            print(f"         [DRY-RUN] Would copy content to {clean_post_id} and redirect {post_id}")
            swapped.append({'dirty_url': dirty_url, 'clean_url': clean_url,
                            'clean_post_id': clean_post_id})
            print()
            continue

        # ── E. Update clean post → gets canonical content ─────────────────────
        try:
            service.posts().update(
                blogId=BLOG_ID,
                postId=clean_post_id,
                body={
                    'title':   canonical_title,
                    'content': canonical_content,
                    'labels':  canonical_labels,
                }
            ).execute()
            time.sleep(API_DELAY)
            print(f"         ✅ Clean post updated with canonical content")
        except HttpError as e:
            print(f"         ❌ Failed to update clean post: {e}")
            errored.append({'url': dirty_url, 'error': f'clean_update: {e}'})
            print()
            continue

        # ── F. Update dirty post → gets redirect stub ─────────────────────────
        try:
            service.posts().update(
                blogId=BLOG_ID,
                postId=post_id,
                body={
                    'title':   f'[Redirect] {canonical_title}',
                    'content': redirect_html(clean_url, canonical_title),
                }
            ).execute()
            time.sleep(API_DELAY)
            print(f"         ✅ Dirty post updated with redirect to clean URL")
        except HttpError as e:
            print(f"         ❌ Failed to update dirty post redirect: {e}")
            errored.append({'url': dirty_url, 'error': f'dirty_redirect: {e}'})
            # Content is already at clean URL — still record as swapped (partial)
            swapped.append({'dirty_url': dirty_url, 'clean_url': clean_url,
                            'clean_post_id': clean_post_id, 'partial': True})
            print()
            continue

        # ── G. Update sitemap ──────────────────────────────────────────────────
        if update_sitemap(dirty_url, clean_url):
            print(f"         ✅ Sitemap updated")
        else:
            print(f"         ⚠️  Sitemap: URL not found (may already be clean)")

        # ── H. Update post_file_map entry in memory ───────────────────────────
        for m_entry in map_data['matches']:
            if m_entry['post_id'] == post_id:
                m_entry['post_url'] = clean_url
                m_entry['post_id']  = clean_post_id
                break

        swapped.append({'dirty_url': dirty_url, 'clean_url': clean_url,
                        'clean_post_id': clean_post_id})
        newly_queued_urls.append(clean_url)
        print(f"         ✅ DONE\n")

    # 5. Persist map + queue indexing
    print("[5/6] Saving updated files...")
    if not args.dry_run:
        if swapped:
            map_data['generated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with open(MAP_FILE, 'w', encoding='utf-8') as f:
                json.dump(map_data, f, indent=2, ensure_ascii=False)
            print(f"  ✅ post_file_map.json saved ({len(swapped)} entries updated)")

            queue_for_indexing(newly_queued_urls)
        else:
            print("  ℹ️  No swaps performed — files unchanged")
    else:
        print("  [DRY-RUN] Skipping file writes")

    # 6. Save results report
    results = {
        'run_at':  datetime.now().isoformat(),
        'dry_run': args.dry_run,
        'swapped': swapped,
        'skipped': skipped,
        'errors':  errored,
        'summary': {
            'total_processed': len(dirty_list),
            'swapped':  len(swapped),
            'skipped':  len(skipped),
            'errored':  len(errored),
        }
    }
    with open(RESULTS_FILE, 'w') as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"  ✅ Swapped (content moved to clean URL): {len(swapped)}")
    print(f"  ⏭️  Skipped:                              {len(skipped)}")
    print(f"  ❌ Errors:                               {len(errored)}")
    print(f"  📝 Full results:                         {RESULTS_FILE.name}")

    if skipped:
        print(f"\n  Skipped breakdown:")
        by_reason: dict = {}
        for s in skipped:
            r = s['reason']
            by_reason[r] = by_reason.get(r, 0) + 1
        for reason, count in sorted(by_reason.items(), key=lambda x: -x[1]):
            print(f"    {reason}: {count}")

    if errored:
        print(f"\n  Errors:")
        for e in errored:
            print(f"    {e['url']}")
            print(f"      → {e['error']}")

    print()
    if not args.dry_run and swapped:
        print("📋 Next steps:")
        print("  1. Run google_indexing_api.py to submit clean URLs to Google")
        print("  2. Add 301 redirects in Blogger Settings for the dirty URLs")
        print("     (Blogger → Settings → Errors and redirects → Custom redirects)")
        print("  3. Monitor Google Search Console for recrawl of clean URLs")


if __name__ == '__main__':
    main()
