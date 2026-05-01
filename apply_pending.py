#!/usr/bin/env python3
"""
Apply pending tasks to salesforcesamples.blogspot.com:
  1. Inject JSON-LD structured data from seo-patches into all 120 live posts/pages
     (JSON-LD was in <head> of generated pages, never uploaded — this fixes the gap)
  2. Update the certifications-index page with corrected backlinks
  3. Create the salary guide page (if not already published)

Usage:
  python3 apply_pending.py              # runs all 3 tasks
  python3 apply_pending.py --jsonld     # only task 1 (JSON-LD injection)
  python3 apply_pending.py --index      # only task 2 (update index)
  python3 apply_pending.py --salary     # only task 3 (salary guide)
"""

import re, sys, time
from pathlib import Path

ROOT_DIR   = Path(__file__).parent
SEO_DIR    = ROOT_DIR / 'seo-patches'
SUMMARY_MD = SEO_DIR / '00-summary.md'
BLOG_ID    = '2970751047681084253'

CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE       = ROOT_DIR / 'token.json'
SCOPES           = ['https://www.googleapis.com/auth/blogger']

# ── pages to create / update ─────────────────────────────────────
INDEX_FILE  = ROOT_DIR / 'certifications-index.html'
INDEX_TITLE = 'All Salesforce Certifications 2026 | Complete Guide by Track'
INDEX_PAGE_ID = '7896182392729547421'   # verified Blogger page ID (salesforce-certifications-guide-all.html)

SALARY_FILE  = ROOT_DIR / 'salesforce-certification-salary-guide.html'
SALARY_TITLE = 'Salesforce Certification Salary Guide 2026 | ROI & Pay Bump by Cert'


# ─────────────────────────────────────────────────────────────────
#  Auth
# ─────────────────────────────────────────────────────────────────
def get_service():
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        print("ERROR: pip3 install google-auth-oauthlib google-api-python-client --break-system-packages")
        sys.exit(1)

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json())

    return build('blogger', 'v3', credentials=creds)


# ─────────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────────
def extract_body_content(fpath):
    """Return <style> blocks + <body> content ready for Blogger."""
    content = Path(fpath).read_text(encoding='utf-8')
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.I)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r'<style[^>]*>[\s\S]*?</style>', content, re.I)
    return '\n'.join(styles) + '\n' + body


def extract_jsonld(patch_path):
    """Extract all <script type="application/ld+json"> blocks from a patch file."""
    content = Path(patch_path).read_text(encoding='utf-8')
    blocks = re.findall(
        r'<script\s+type=["\']application/ld\+json["\'][^>]*>[\s\S]*?</script>',
        content, re.I
    )
    return '\n'.join(blocks)


def extract_patch_url(patch_path):
    """Extract the canonical URL from the patch file comment header."""
    content = Path(patch_path).read_text(encoding='utf-8')
    m = re.search(r'URL:\s*(https://[^\s\n]+)', content)
    return m.group(1).strip() if m else None


def api_call_with_retry(fn, max_retries=6):
    """Execute a Blogger API call with exponential backoff on 429/5xx."""
    for attempt in range(max_retries):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if '429' in msg or '500' in msg or '503' in msg:
                wait = min(30 * (attempt + 1), 120)
                print(f"    ⏳ Rate limited / server error, waiting {wait}s (attempt {attempt+1})...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError(f"Failed after {max_retries} retries")


# ─────────────────────────────────────────────────────────────────
#  Task 1 – Inject JSON-LD into all live posts / pages
# ─────────────────────────────────────────────────────────────────
def fetch_all_posts(service):
    """Return dict of {canonical_url: {id, type, url}} for all posts."""
    items = {}
    page_token = None
    while True:
        kwargs = dict(blogId=BLOG_ID, maxResults=500, fetchBodies=True,
                      fields='items(id,url,content),nextPageToken')
        if page_token:
            kwargs['pageToken'] = page_token
        resp = api_call_with_retry(lambda kw=kwargs: service.posts().list(**kw).execute())
        for item in resp.get('items', []):
            items[item['url']] = {'id': item['id'], 'type': 'post',
                                  'content': item.get('content', '')}
        page_token = resp.get('nextPageToken')
        if not page_token:
            break
    return items


def fetch_all_pages(service):
    """Return dict of {canonical_url: {id, type, content}} for all pages."""
    resp = api_call_with_retry(
        lambda: service.pages().list(blogId=BLOG_ID, fetchBodies=True).execute()
    )
    items = {}
    for item in resp.get('items', []):
        items[item['url']] = {'id': item['id'], 'type': 'page',
                              'content': item.get('content', '')}
    return items


def apply_jsonld_patches(service):
    patch_files = sorted(SEO_DIR.glob('[0-9]*.html'))
    if not patch_files:
        print("No seo-patch files found — skipping JSON-LD injection")
        return

    print(f"\n{'='*60}")
    print(f"TASK 1: Injecting JSON-LD into live posts/pages ({len(patch_files)} patches)")
    print(f"{'='*60}")

    # Build URL → live item map
    print("  Fetching all live posts...")
    live = fetch_all_posts(service)
    print(f"  Fetching all live pages...")
    live.update(fetch_all_pages(service))
    print(f"  Found {len(live)} live items")

    injected = skipped_exists = skipped_not_found = errors = 0

    for i, patch_path in enumerate(patch_files, 1):
        url = extract_patch_url(patch_path)
        if not url:
            print(f"  [{i}/{len(patch_files)}] ⚠️  No URL in {patch_path.name}")
            continue

        item = live.get(url)
        if not item:
            # Try URL without trailing slash variants
            alt = url.rstrip('/') + ('/' if not url.endswith('/') else '')
            item = live.get(alt)

        if not item:
            print(f"  [{i}/{len(patch_files)}] ⚠️  Not found on blog: {url[-70:]}")
            skipped_not_found += 1
            continue

        # Skip if already has JSON-LD
        if 'application/ld+json' in item['content']:
            print(f"  [{i}/{len(patch_files)}] ⏭️  JSON-LD already present: {url[-65:]}")
            skipped_exists += 1
            continue

        jsonld = extract_jsonld(patch_path)
        if not jsonld:
            print(f"  [{i}/{len(patch_files)}] ⚠️  No JSON-LD in patch: {patch_path.name}")
            continue

        new_content = jsonld + '\n' + item['content']
        print(f"  [{i}/{len(patch_files)}] Injecting JSON-LD → {url[-65:]}...", end='', flush=True)

        try:
            if item['type'] == 'post':
                api_call_with_retry(lambda id=item['id'], c=new_content:
                    service.posts().patch(
                        blogId=BLOG_ID, postId=id,
                        body={'content': c}
                    ).execute()
                )
            else:
                api_call_with_retry(lambda id=item['id'], c=new_content:
                    service.pages().patch(
                        blogId=BLOG_ID, pageId=id,
                        body={'content': c}
                    ).execute()
                )
            print(" ✅")
            injected += 1
            # Update our in-memory cache so subsequent patches see the update
            item['content'] = new_content
        except Exception as e:
            print(f" ❌ {e}")
            errors += 1

        # Rate limiting: 1.5s between updates, 10s pause every 15 updates
        time.sleep(1.5)
        if injected % 15 == 0 and injected > 0:
            print("  [Pausing 10s to respect rate limits...]")
            time.sleep(10)

    print(f"\n  ✅ Injected: {injected}  ⏭️  Already had JSON-LD: {skipped_exists}"
          f"  ⚠️  Not found on blog: {skipped_not_found}  ❌ Errors: {errors}")


# ─────────────────────────────────────────────────────────────────
#  Task 2 – Update certifications-index page
# ─────────────────────────────────────────────────────────────────
def update_index_page(service):
    print(f"\n{'='*60}")
    print("TASK 2: Updating certifications-index page")
    print(f"{'='*60}")

    if not INDEX_FILE.exists():
        print(f"  ❌ File not found: {INDEX_FILE}")
        return

    try:
        content = extract_body_content(INDEX_FILE)
        result = api_call_with_retry(lambda:
            service.pages().update(
                blogId=BLOG_ID, pageId=INDEX_PAGE_ID,
                body={'title': INDEX_TITLE, 'content': content}
            ).execute()
        )
        print(f"  ✅ Updated: {result.get('url', INDEX_PAGE_ID)}")

    except Exception as e:
        print(f"  ❌ {e}")


# ─────────────────────────────────────────────────────────────────
#  Task 3 – Create salary guide page
# ─────────────────────────────────────────────────────────────────
def create_salary_page(service):
    print(f"\n{'='*60}")
    print("TASK 3: Creating salary guide page")
    print(f"{'='*60}")

    if not SALARY_FILE.exists():
        print(f"  ❌ File not found: {SALARY_FILE}")
        return

    try:
        resp = api_call_with_retry(
            lambda: service.pages().list(blogId=BLOG_ID, fetchBodies=False).execute()
        )
        for p in resp.get('items', []):
            if 'salary' in p.get('title', '').lower() or 'salary' in p.get('url', '').lower():
                print(f"  ⏭️  Already exists: {p['url']}")
                return

        content = extract_body_content(SALARY_FILE)
        result = api_call_with_retry(lambda:
            service.pages().insert(
                blogId=BLOG_ID,
                body={'title': SALARY_TITLE, 'content': content},
                isDraft=False
            ).execute()
        )
        print(f"  ✅ Created: {result.get('url', 'published')}")

    except Exception as e:
        print(f"  ❌ {e}")


# ─────────────────────────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────────────────────────
def main():
    args = sys.argv[1:]
    run_jsonld  = not args or '--jsonld' in args
    run_index   = not args or '--index'  in args
    run_salary  = not args or '--salary' in args

    print("=" * 60)
    print("Salesforce Blog — Pending Tasks Runner")
    print("=" * 60)
    print(f"  Tasks: JSON-LD={run_jsonld}  Index={run_index}  Salary={run_salary}")

    service = get_service()
    print("✅ Authenticated\n")

    if run_index:
        update_index_page(service)
        time.sleep(2)

    if run_salary:
        create_salary_page(service)
        time.sleep(2)

    if run_jsonld:
        apply_jsonld_patches(service)

    print(f"\n{'='*60}")
    print("Done!")
    print(f"{'='*60}")
    print("Next: run python3 /tmp/create_final_22.py to publish remaining 22 posts")


if __name__ == '__main__':
    main()
