#!/usr/bin/env python3
"""
Push ALL local generated HTML files to Blogger (posts + pages).

Why this exists:
- Blogger has two content types with different APIs:
  - Posts  → /YYYY/MM/... URLs → service.posts().update(...)
  - Pages  → /p/... URLs       → service.pages().update(...)
- A stale map or pushing Pages via posts().update causes 404 Not Found.

This script:
1) Authenticates (reuses token.json created earlier)
2) Fetches ALL live posts + pages (URL → {id,type,title})
3) For each local file in ./generated-pages:
   - extract canonical URL
   - locate matching live item by URL (normalizing http/https, trailing slash)
   - update the correct endpoint with <style>+<body> content and a best-effort title

Run:
  python3 push_all_generated.py
"""

import re
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"

# Static pages at repo root (Blogger "Pages" → /p/...); same update flow as generated-pages.
EXTRA_ROOT_HTML = [
    ROOT_DIR / "salesforce-certification-salary-guide.html",
    ROOT_DIR / "salesforce-certification-glossary.html",
    ROOT_DIR / "salesforce-certification-for-beginners.html",
    ROOT_DIR / "salesforce-certification-retake-policy.html",
    ROOT_DIR / "salesforce-certification-study-time.html",
    ROOT_DIR / "sitemap-page.html",
]

CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
TOKEN_FILE = ROOT_DIR / "token.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]

BLOG_ID = "2970751047681084253"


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
            if not CREDENTIALS_FILE.exists():
                print(f"ERROR: Missing {CREDENTIALS_FILE}")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    return build("blogger", "v3", credentials=creds)


def api_call_with_retry(fn, max_retries=6):
    for attempt in range(max_retries):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if "429" in msg or "500" in msg or "503" in msg:
                wait = min(15 * (attempt + 1), 90)
                print(f"    ⏳ Rate limited / server error, waiting {wait}s (attempt {attempt+1})...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError(f"Failed after {max_retries} retries")


def extract_seo_head_tags(content: str) -> str:
    """Extract meta description, OG tags, and JSON-LD from <head> to inject into body.

    Blogger's template has no native meta description or OG tag support.
    By injecting these as hidden divs in the body, crawlers like Ahrefs can
    see them even though they're rendered by Blogger's body, not its <head>.
    """
    tags = []

    # OG meta tags
    for og_tag in re.findall(r'<meta[^>]+property=["\']og:[^"\']+["\'][^>]*/?>',
                              content, re.I | re.DOTALL):
        tags.append(og_tag)

    # Twitter card tags
    for tw_tag in re.findall(r'<meta[^>]+name=["\']twitter:[^"\']+["\'][^>]*/?>',
                               content, re.I | re.DOTALL):
        tags.append(tw_tag)

    # JSON-LD blocks from head
    for jblock in re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>.*?</script>',
        content, re.I | re.DOTALL
    ):
        tags.append(jblock)

    if not tags:
        return ""

    # Wrap in a hidden div so Blogger doesn't render it visually
    inner = "\n".join(tags)
    return f'<div style="display:none" aria-hidden="true">\n{inner}\n</div>'


def extract_body_content(fpath: Path) -> str:
    content = fpath.read_text(encoding="utf-8")
    body_m = re.search(r"<body[^>]*>(.*?)</body>", content, re.IGNORECASE | re.DOTALL)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r"<style[^>]*>.*?</style>", content, re.IGNORECASE | re.DOTALL)
    style_block = "\n".join(styles) if styles else ""
    seo_head = extract_seo_head_tags(content)
    return seo_head + "\n" + style_block + "\n" + body


def extract_canonical_url(html: str) -> str:
    m = re.search(
        r'<link[^>]+rel=["\\\']canonical["\\\'][^>]+href=["\\\']([^"\\\']+)["\\\']',
        html,
        re.IGNORECASE,
    )
    if not m:
        m = re.search(
            r'<link[^>]+href=["\\\']([^"\\\']+)["\\\'][^>]+rel=["\\\']canonical["\\\']',
            html,
            re.IGNORECASE,
        )
    return (m.group(1).strip() if m else "").strip()


def extract_best_title(html: str) -> str:
    # Prefer og:title, then <title>, then <h1 class="cert-h1">.
    m = re.search(r'<meta\\s+property=["\\\']og:title["\\\']\\s+content=["\\\']([^"\\\']+)["\\\']', html, re.I)
    if m and m.group(1).strip():
        return m.group(1).strip()
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if m:
        t = re.sub(r"<[^>]+>", " ", m.group(1))
        t = re.sub(r"\\s+", " ", t).strip()
        if t:
            return t
    m = re.search(r'<h1[^>]*class=["\\\']cert-h1["\\\'][^>]*>(.*?)</h1>', html, re.I | re.S)
    if m:
        t = re.sub(r"<[^>]+>", " ", m.group(1))
        t = re.sub(r"\\s+", " ", t).strip()
        if t:
            return t
    return "Salesforce Certifications Guide"


def normalize_url(url: str) -> str:
    url = url.strip()
    url = url.replace("http://", "https://")
    # Strip query string (?m=1 mobile param, UTM, etc.) so canonical matches GSC
    if "?" in url:
        url = url.split("?", 1)[0]
    # normalize common blogger url variants
    url = url.replace("https://www.salesforcesamples.blogspot.com", "https://salesforcesamples.blogspot.com")
    url = url.replace("https://salesforcesamples.blogspot.com/", "https://salesforcesamples.blogspot.com/")
    # drop trailing slash for stable matching (except root)
    if url.endswith("/") and url.count("/") > 2:
        url = url.rstrip("/")
    return url


def fetch_all_posts(service):
    items = {}
    page_token = None
    while True:
        kwargs = dict(blogId=BLOG_ID, maxResults=500, status="LIVE", fetchBodies=False, fields="items(id,url,title),nextPageToken")
        if page_token:
            kwargs["pageToken"] = page_token
        resp = api_call_with_retry(lambda kw=kwargs: service.posts().list(**kw).execute())
        for it in resp.get("items", []):
            url = normalize_url(it.get("url", ""))
            if url:
                items[url] = {"id": it["id"], "type": "post", "title": it.get("title", "")}
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return items


def fetch_all_pages(service):
    """Fetch ALL live pages with proper pagination."""
    items = {}
    page_token = None
    while True:
        kwargs = dict(blogId=BLOG_ID, maxResults=500, status="LIVE", fetchBodies=False, fields="items(id,url,title),nextPageToken")
        if page_token:
            kwargs["pageToken"] = page_token
        resp = api_call_with_retry(lambda kw=kwargs: service.pages().list(**kw).execute())
        for it in resp.get("items", []):
            url = normalize_url(it.get("url", ""))
            if url:
                items[url] = {"id": it["id"], "type": "page", "title": it.get("title", "")}
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return items


def main():
    print("=" * 60)
    print("Push ALL generated pages/posts → Blogger")
    print("=" * 60)

    if not BLOG_DIR.exists():
        print(f"ERROR: Missing directory: {BLOG_DIR}")
        sys.exit(1)

    service = get_service()
    print("✅ Authenticated")

    print("Fetching live posts...")
    live = fetch_all_posts(service)
    print(f"  posts: {sum(1 for v in live.values() if v['type']=='post')}")
    print("Fetching live pages...")
    live_pages = fetch_all_pages(service)
    live.update(live_pages)
    print(f"  total live items (posts+pages): {len(live)}")

    files = sorted(BLOG_DIR.glob("*.html")) + [p for p in EXTRA_ROOT_HTML if p.is_file()]
    print(f"Local generated files: {len(files)} (includes {len(EXTRA_ROOT_HTML)} optional root pages)")

    updated = 0
    skipped_no_canonical = 0
    skipped_not_found = 0
    errors = 0

    for i, fpath in enumerate(files, 1):
        html = fpath.read_text(encoding="utf-8")
        canonical = extract_canonical_url(html)
        if not canonical:
            skipped_no_canonical += 1
            continue

        key = normalize_url(canonical)
        item = live.get(key)

        # try variants: with/without trailing slash
        if not item:
            alt = key.rstrip("/") if key.endswith("/") else (key + "/")
            alt = normalize_url(alt)
            item = live.get(alt)

        if not item:
            skipped_not_found += 1
            continue

        title = extract_best_title(html)
        content = extract_body_content(fpath)

        print(f"[{i}/{len(files)}] Updating ({item['type']}): {title[:70]}...", end="", flush=True)
        try:
            if item["type"] == "post":
                api_call_with_retry(
                    lambda pid=item["id"], t=title, c=content: service.posts()
                    .update(blogId=BLOG_ID, postId=pid, body={"title": t, "content": c}, publish=True)
                    .execute()
                )
            else:
                api_call_with_retry(
                    lambda pid=item["id"], t=title, c=content: service.pages()
                    .update(blogId=BLOG_ID, pageId=pid, body={"title": t, "content": c})
                    .execute()
                )
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            errors += 1

        # Rate limiting safety
        if updated % 10 == 0:
            time.sleep(5)
        else:
            time.sleep(0.6)

    print("\n" + "=" * 60)
    print("DONE")
    print("=" * 60)
    print(f"✅ Updated: {updated}")
    print(f"⏭️  Skipped (no canonical): {skipped_no_canonical}")
    print(f"⚠️  Skipped (not found on blog): {skipped_not_found}")
    print(f"❌ Errors: {errors}")


if __name__ == "__main__":
    main()

