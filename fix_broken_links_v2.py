#!/usr/bin/env python3
"""
Fix current broken outgoing links in all generated HTML files:
  1. Remove dead CSS reference (/static/styles-seo-optimization.css)
  2. Fix 5 phantom/dead internal post URLs → correct live canonical URLs
Then re-push all changed files to Blogger.
"""

import re, sys, time
from pathlib import Path

BLOG_DIR = Path(__file__).parent / "generated-pages"
BASE = "https://salesforcesamples.blogspot.com"
BLOG_ID = "2970751047681084253"

LINK_FIXES = {
    f"{BASE}/2026/04/salesforce-platform-app-builder.html":
        f"{BASE}/2026/04/salesforce-platform-app-builder_02133027066.html",
    f"{BASE}/2026/04/salesforce-business-analyst_0442521702.html":
        f"{BASE}/2026/04/salesforce-business-analyst_0388262076.html",
    f"{BASE}/2026/04/marketing-cloud-personalization_0208423528.html":
        f"{BASE}/2026/04/marketing-cloud-personalization.html",
    f"{BASE}/2026/04/salesforce-ux-designer-certification_02069968005.html":
        f"{BASE}/p/salesforce-ux-designer-exam-guide.html",
    f"{BASE}/2026/04/salesforce-communications-cloud_0518264635.html":
        f"{BASE}/2026/04/communications-cloud-ap-cert-exam-guide.html",
}

CSS_RE = re.compile(
    r'\s*<link[^>]+href=["\']' + re.escape(f"{BASE}/static/styles-seo-optimization.css") + r'["\'][^>]*>\n?',
    re.I,
)


def fix_file(fpath: Path) -> bool:
    content = fpath.read_text(encoding="utf-8")
    original = content
    content = CSS_RE.sub("\n", content)
    for dead, live in LINK_FIXES.items():
        content = content.replace(dead, live)
    if content != original:
        fpath.write_text(content, encoding="utf-8")
        return True
    return False


def get_service():
    root = Path(__file__).parent
    token_file = root / "token.json"
    creds_file = root / "credentials.json"
    scopes = ["https://www.googleapis.com/auth/blogger"]
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        sys.exit(1)
    creds = None
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), scopes)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_file), scopes)
            creds = flow.run_local_server(port=0)
        token_file.write_text(creds.to_json(), encoding="utf-8")
    from googleapiclient.discovery import build
    return build("blogger", "v3", credentials=creds)


def normalize_url(url):
    url = url.strip().replace("http://", "https://")
    if "?" in url: url = url.split("?", 1)[0]
    if url.endswith("/") and url.count("/") > 2: url = url.rstrip("/")
    return url


def api_retry(fn):
    delay = 30
    for _ in range(6):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if "429" in msg or "ratelimitexceeded" in msg.lower():
                print(f"  429 — waiting {delay}s...")
                time.sleep(delay)
                delay = min(delay * 2, 180)
            elif "500" in msg or "503" in msg:
                time.sleep(20)
            else:
                raise
    raise RuntimeError("Failed after retries")


def fetch_live(service):
    items = {}
    for endpoint, typ in [(service.posts(), "post"), (service.pages(), "page")]:
        token = None
        while True:
            kw = dict(blogId=BLOG_ID, maxResults=500, status="LIVE",
                      fetchBodies=False, fields="items(id,url,title),nextPageToken")
            if token: kw["pageToken"] = token
            resp = api_retry(lambda e=endpoint, k=kw: e.list(**k).execute())
            for it in resp.get("items", []):
                u = normalize_url(it.get("url", ""))
                if u: items[u] = {"id": it["id"], "type": typ}
            token = resp.get("nextPageToken")
            if not token: break
    return items


def extract_body(fpath):
    content = fpath.read_text(encoding="utf-8")
    body_m = re.search(r"<body[^>]*>(.*?)</body>", content, re.I | re.DOTALL)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r"<style[^>]*>.*?</style>", content, re.I | re.DOTALL)
    return "\n".join(styles) + "\n" + body


def extract_canonical(html):
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', html, re.I)
    if not m:
        m = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', html, re.I)
    return m.group(1).strip() if m else ""


def extract_title(html):
    m = re.search(r'<meta\s+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
    if m and m.group(1).strip(): return m.group(1).strip()
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if m:
        t = re.sub(r"<[^>]+>", " ", m.group(1))
        return re.sub(r"\s+", " ", t).strip()
    return "Salesforce Certifications Guide"


def main():
    print("=" * 60)
    print("Fix broken links in generated HTML → re-push to Blogger")
    print("=" * 60)

    print("\nStep 1: Applying link fixes to local HTML files...")
    changed = []
    for fpath in sorted(BLOG_DIR.glob("*.html")):
        if fix_file(fpath):
            changed.append(fpath)

    print(f"  Modified {len(changed)} files")
    for f in changed:
        print(f"    {f.name[:60]}")

    if not changed:
        print("No files changed.")
        return

    print(f"\nStep 2: Re-pushing {len(changed)} files to Blogger...")
    service = get_service()
    print("  Authenticated")

    live = fetch_live(service)
    print(f"  Live items: {len(live)}")

    updated = skipped = errors = 0
    for i, fpath in enumerate(changed, 1):
        html = fpath.read_text(encoding="utf-8")
        canonical = extract_canonical(html)
        if not canonical:
            skipped += 1
            continue
        key = normalize_url(canonical)
        item = live.get(key) or live.get(key.rstrip("/")) or live.get(key + "/")
        if not item:
            print(f"  [{i}/{len(changed)}] NOT FOUND: {key}")
            skipped += 1
            continue

        title = extract_title(html)
        content = extract_body(fpath)
        print(f"  [{i}/{len(changed)}] {item['type']}: {title[:55]}...", end="", flush=True)
        try:
            if item["type"] == "post":
                api_retry(lambda pid=item["id"], t=title, c=content:
                          service.posts().update(blogId=BLOG_ID, postId=pid,
                                                 body={"title": t, "content": c},
                                                 publish=True).execute())
            else:
                api_retry(lambda pid=item["id"], t=title, c=content:
                          service.pages().update(blogId=BLOG_ID, pageId=pid,
                                                 body={"title": t, "content": c}).execute())
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            errors += 1

        time.sleep(5) if updated % 10 == 0 else time.sleep(0.7)

    print(f"\n{'='*60}")
    print(f"Updated: {updated}  Skipped: {skipped}  Errors: {errors}")


if __name__ == "__main__":
    main()
