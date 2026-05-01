#!/usr/bin/env python3
"""
Create 9 clean /p/ redirect pages on Blogger for broken navigation hub links.

Background: Blogger permanently marks deleted slugs as "used", so trying to
recreate /p/salesforce-administrator.html after it was deleted would get a
numeric suffix. This script uses fresh "Hub" titles that have never existed,
guaranteeing clean /p/ URLs (e.g. /p/salesforce-admin-hub.html) with no suffix.

After running:
  1. Note the 9 URLs printed at the end.
  2. In Blogger: Layout > Edit the navigation List gadget > update each link.
"""

import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"
BASE = "https://salesforcesamples.blogspot.com"

# (nav_label, page_title → slug, target_post_url)
# Titles are brand-new — never created as Blogger pages before → no numeric suffix
NAV_PAGES = [
    (
        "All Certifications Guide",
        "Salesforce Certifications All Tracks",
        f"{BASE}/2026/03/salesforce-certifications-guide-all.html",
    ),
    (
        "Administrator",
        "Salesforce Admin Hub",
        f"{BASE}/2026/04/salesforce-administrator-certifications_0819872810.html",
    ),
    (
        "Developer",
        "Salesforce Developer Hub",
        f"{BASE}/2026/04/salesforce-developer-certifications_01444985933.html",
    ),
    (
        "Consultant",
        "Salesforce Consultant Hub",
        f"{BASE}/2026/04/salesforce-consultant-certifications_01080782964.html",
    ),
    (
        "Marketer",
        "Salesforce Marketer Hub",
        f"{BASE}/2026/04/salesforce-marketer-certifications-exam.html",
    ),
    (
        "Designer",
        "Salesforce Designer Hub",
        f"{BASE}/2026/04/salesforce-designer-certifications-exam.html",
    ),
    (
        "Architect",
        "Salesforce Architect Hub",
        f"{BASE}/2026/04/salesforce-architect-certifications_0538886803.html",
    ),
    (
        "Accredited Professional",
        "Salesforce Accredited Professional Hub",
        f"{BASE}/2026/04/salesforce-accredited-professional.html",
    ),
    (
        "Sales Professional",
        "Salesforce Sales Professional Hub",
        f"{BASE}/2026/04/sales-professional-certification-exam.html",
    ),
]


def make_redirect_content(target: str, title: str) -> str:
    return (
        f'<script>window.location.replace("{target}");</script>\n'
        f'<noscript>\n'
        f'  <meta http-equiv="refresh" content="0;url={target}">\n'
        f'  <p>Redirecting to <a href="{target}">{title}</a>...</p>\n'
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


def main():
    print("=" * 60)
    print("Create 9 clean /p/ redirect pages — nav hub fix")
    print("=" * 60)

    service = get_service()
    print("Authenticated\n")

    created = []
    failed = []

    for nav_label, title, target in NAV_PAGES:
        content = make_redirect_content(target, title)
        print(f"  [{nav_label}] '{title}'...", end="", flush=True)
        try:
            result = api_retry(
                lambda t=title, c=content: service.pages().insert(
                    blogId=BLOG_ID,
                    body={"title": t, "content": c},
                ).execute(),
                label=nav_label,
            )
            assigned_url = result.get("url", "???")
            print(f" ✅  {assigned_url}")
            created.append((nav_label, title, target, assigned_url))
        except Exception as e:
            print(f" ❌ {e}")
            failed.append((nav_label, title, str(e)))
        time.sleep(2)

    print("\n" + "=" * 60)
    print("DONE — Update Blogger nav widget with these URLs:")
    print("(Dashboard > Layout > Edit the navigation gadget)")
    print("=" * 60)
    for nav_label, title, target, url in created:
        print(f"\n  Nav tab:  {nav_label}")
        print(f"  /p/ URL:  {url}")
        print(f"  → target: {target}")

    if failed:
        print("\nFailed:")
        for nav_label, title, err in failed:
            print(f"  ❌ {nav_label} ({title}): {err}")

    print(f"\n✅ Created: {len(created)}  ❌ Failed: {len(failed)}")


if __name__ == "__main__":
    main()
