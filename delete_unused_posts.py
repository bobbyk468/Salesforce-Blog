#!/usr/bin/env python3
"""
Delete all Blogger posts and pages that are NOT:
  1. In the current canonical URL set (109 active pages), OR
  2. A /p/ page linked from our active HTML files (about, glossary, salary, etc.)

Leaves the blog clean with only active content.
"""

import re, sys, time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"

# /p/ pages linked from our active HTML that are NOT in canonical set but must stay live
KEEP_P_PAGES = {
    "https://salesforcesamples.blogspot.com/p/about.html",
    "https://salesforcesamples.blogspot.com/p/salesforce-certification-for-beginners.html",
    "https://salesforcesamples.blogspot.com/p/salesforce-certification-glossary.html",
    "https://salesforcesamples.blogspot.com/p/salesforce-certification-retake-policy.html",
    "https://salesforcesamples.blogspot.com/p/salesforce-certification-salary-guide.html",
    "https://salesforcesamples.blogspot.com/p/salesforce-certification-study-time.html",
}


def normalize_url(url):
    return url.strip().replace("http://", "https://").split("?")[0].rstrip("/")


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
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("blogger", "v3", credentials=creds)


def api_retry(fn, label=""):
    delay = 30
    for attempt in range(6):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if "429" in msg or "ratelimitexceeded" in msg.lower():
                print(f"  429 — waiting {delay}s... [{label}]")
                time.sleep(delay)
                delay = min(delay * 2, 180)
            elif "500" in msg or "503" in msg:
                time.sleep(20)
            else:
                raise
    raise RuntimeError(f"Failed after retries: {label}")


def fetch_all_live(service):
    items = {}
    for endpoint, typ in [(service.posts(), "post"), (service.pages(), "page")]:
        token = None
        while True:
            kw = dict(blogId=BLOG_ID, maxResults=500, status="LIVE",
                      fetchBodies=False, fields="items(id,url,title),nextPageToken")
            if token:
                kw["pageToken"] = token
            resp = api_retry(lambda e=endpoint, k=kw: e.list(**k).execute())
            for it in resp.get("items", []):
                u = normalize_url(it.get("url", ""))
                if u:
                    items[u] = {"id": it["id"], "type": typ, "title": it.get("title", ""), "url": it.get("url", "")}
            token = resp.get("nextPageToken")
            if not token:
                break
    return items


def build_current_canonicals():
    canon = set()
    for fpath in sorted(f for f in BLOG_DIR.glob("*.html") if not f.name.endswith(".backup")):
        content = fpath.read_text(encoding="utf-8")
        m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', content, re.I)
        if m:
            canon.add(normalize_url(m.group(1).strip()))
    return canon


def main():
    print("=" * 60)
    print("Delete unused Blogger posts and pages")
    print("=" * 60)

    current = build_current_canonicals()
    keep_all = current | {normalize_url(u) for u in KEEP_P_PAGES}
    print(f"\nActive canonical URLs: {len(current)}")
    print(f"Extra /p/ pages to keep: {len(KEEP_P_PAGES)}")
    print(f"Total to KEEP: {len(keep_all)}")

    service = get_service()
    print("Authenticated")

    live = fetch_all_live(service)
    print(f"Live items on Blogger: {len(live)}")

    to_delete = [(u, v) for u, v in live.items() if u not in keep_all]
    to_delete.sort(key=lambda x: (x[1]["type"], x[0]))

    print(f"\nItems to DELETE: {len(to_delete)}")
    print(f"Items to KEEP:   {len(live) - len(to_delete)}")

    # Show what we're about to delete
    print("\n--- Will delete ---")
    for u, v in to_delete:
        print(f"  [{v['type']}] {v['title'][:55]:55s} {u[:70]}")

    print(f"\nProceeding with deletion of {len(to_delete)} items...")
    print("(10s delay before starting — Ctrl+C to abort)\n")
    time.sleep(10)

    deleted = errors = 0
    for i, (u, v) in enumerate(to_delete, 1):
        print(f"[{i}/{len(to_delete)}] DELETE {v['type']}: {v['title'][:55]}...", end="", flush=True)
        try:
            if v["type"] == "post":
                api_retry(
                    lambda pid=v["id"]: service.posts().delete(blogId=BLOG_ID, postId=pid).execute(),
                    label=u,
                )
            else:
                api_retry(
                    lambda pid=v["id"]: service.pages().delete(blogId=BLOG_ID, pageId=pid).execute(),
                    label=u,
                )
            print(" ✅")
            deleted += 1
        except Exception as e:
            print(f" ❌ {e}")
            errors += 1

        # Rate limit: 1 delete/s for pages, slightly faster for posts
        time.sleep(1.5 if v["type"] == "page" else 0.8)
        if deleted % 20 == 0 and deleted > 0:
            print("  (pausing 10s to respect quota...)")
            time.sleep(10)

    print(f"\n{'='*60}")
    print(f"Deleted: {deleted}  |  Errors: {errors}")
    remaining = len(live) - deleted
    print(f"Remaining live items: ~{remaining}")


if __name__ == "__main__":
    main()
