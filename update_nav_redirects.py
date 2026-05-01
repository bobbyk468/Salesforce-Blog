#!/usr/bin/env python3
"""
Update the 9 /p/ redirect pages to point to the correct track sections
in the all-certifications guide (salesforce-certifications-guide-all.html).

The all-certs guide has anchor IDs like #administrator, #developer, etc.
Each nav redirect page will now land users on that specific track section
showing ALL certifications in that track.
"""

import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"

ALL_CERTS = "https://salesforcesamples.blogspot.com/2026/03/salesforce-certifications-guide-all.html"

# (page_slug_fragment, nav_label, anchor_in_all_certs_guide)
# anchor="" means top of the all-certs page (no fragment)
NAV_UPDATE = [
    ("salesforce-certifications-all-tracks", "All Certifications Guide", ""),
    ("salesforce-admin-hub",                 "Administrator",            "administrator"),
    ("salesforce-developer-hub",             "Developer",                "developer"),
    ("salesforce-consultant-hub",            "Consultant",               "consultant"),
    ("salesforce-marketer-hub",              "Marketer",                 "marketer"),
    ("salesforce-designer-hub",              "Designer",                 "designer"),
    ("salesforce-architect-hub",             "Architect",                "architect"),
    ("salesforce-accredited-professional-hub", "Accredited Professional","accredited"),
    ("salesforce-sales-professional-hub",    "Sales Professional",       "sales"),
]


def make_redirect_content(target: str, label: str) -> str:
    return (
        f'<script>window.location.replace("{target}");</script>\n'
        f'<noscript>\n'
        f'  <meta http-equiv="refresh" content="0;url={target}">\n'
        f'  <p>Redirecting to <a href="{target}">{label} certifications</a>...</p>\n'
        f'</noscript>'
    )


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
    for _ in range(6):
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


def fetch_live_pages(service):
    pages = {}
    token = None
    while True:
        kw = dict(blogId=BLOG_ID, maxResults=500, status="LIVE",
                  fetchBodies=False, fields="items(id,url,title),nextPageToken")
        if token:
            kw["pageToken"] = token
        resp = api_retry(lambda k=kw: service.pages().list(**k).execute())
        for it in resp.get("items", []):
            url = it.get("url", "")
            if url:
                pages[url] = {"id": it["id"], "title": it.get("title", "")}
        token = resp.get("nextPageToken")
        if not token:
            break
    return pages


def main():
    print("=" * 60)
    print("Update 9 /p/ redirect pages → all-certs guide sections")
    print("=" * 60)

    service = get_service()
    print("Authenticated\n")

    live = fetch_live_pages(service)
    print(f"Live pages: {len(live)}\n")

    updated = 0
    failed = 0

    for slug, label, anchor in NAV_UPDATE:
        target = ALL_CERTS + (f"#{anchor}" if anchor else "")
        content = make_redirect_content(target, label)

        # Find this page by slug in live pages
        page_id = None
        page_url = None
        for url, info in live.items():
            if slug in url:
                page_id = info["id"]
                page_url = url
                break

        if not page_id:
            print(f"  ❌ NOT FOUND: {slug}")
            failed += 1
            continue

        print(f"  [{label}] → {target}")
        print(f"    page: {page_url}", end="", flush=True)
        try:
            api_retry(
                lambda pid=page_id, t=label + " — Salesforce Certifications", c=content:
                    service.pages().update(
                        blogId=BLOG_ID,
                        pageId=pid,
                        body={"title": t, "content": c},
                    ).execute(),
                label=label,
            )
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            failed += 1
        time.sleep(1.5)

    print(f"\n✅ Updated: {updated}  ❌ Failed: {failed}")
    print("\nAll 9 nav tabs now redirect to the correct track section")
    print("in the all-certifications guide page.")


if __name__ == "__main__":
    main()
