#!/usr/bin/env python3
"""
Retry creating redirect pages/posts that hit 429 rate limits last time.
Uses exponential backoff and longer delays to avoid hitting the quota again.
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

# (title, expected_slug_suffix, target_url)
# Blogger generates /p/{slug}.html from title
PAGE_REDIRECTS = [
    (
        "Salesforce Advanced Administrator Exam",
        "/p/salesforce-advanced-administrator-exam.html",
        f"{BASE}/2026/04/salesforce-advanced-administrator.html",
    ),
    (
        "Salesforce Sales Cloud Consultant Exam",
        "/p/salesforce-sales-cloud-consultant-exam.html",
        f"{BASE}/2026/04/salesforce-sales-cloud-consultant.html",
    ),
    (
        "Salesforce Platform Foundations Certification",
        "/p/salesforce-platform-foundations-certification.html",
        f"{BASE}/2026/04/salesforce-platform-foundations.html",
    ),
    (
        "Salesforce Certification Glossary",
        "/p/salesforce-certification-glossary.html",
        f"{BASE}/2026/04/complete-salesforce-certification.html",
    ),
    (
        "Salesforce Certification for Beginners",
        "/p/salesforce-certification-for-beginners.html",
        f"{BASE}/2026/04/complete-salesforce-certification.html",
    ),
    (
        "Mulesoft Integration Foundations Certification",
        "/p/mulesoft-integration-foundations-certification.html",
        f"{BASE}/2026/04/mulesoft-integration-foundations.html",
    ),
    (
        "Salesforce AI Specialist Certification Exam Guide",
        "/p/salesforce-ai-specialist-certification-exam-guide.html",
        f"{BASE}/2026/04/ai-specialist-certification-exam-guide.html",
    ),
]

# (title, published_iso, expected_path, target_url)
POST_REDIRECTS = [
    (
        "Salesforce Business Analyst",
        "2026-04-01T00:00:00-07:00",
        "/2026/04/salesforce-business-analyst.html",
        f"{BASE}/2026/04/salesforce-business-analyst_0388262076.html",
    ),
    (
        "Marketing Cloud Administrator",
        "2026-11-01T00:00:00-07:00",
        "/2026/11/marketing-cloud-administrator.html",
        f"{BASE}/2026/04/marketing-cloud-administrator.html",
    ),
    (
        "AI Specialist Certification 2026",
        "2026-11-01T00:00:00-07:00",
        "/2026/11/ai-specialist-certification-2026.html",
        f"{BASE}/2026/04/ai-specialist-certification-exam-guide.html",
    ),
    (
        "CPQ Specialist Certification 2026",
        "2026-11-01T00:00:00-07:00",
        "/2026/11/cpq-specialist-certification-2026.html",
        f"{BASE}/2026/04/cpq-specialist-certification-exam-guide_0473566662.html",
    ),
    (
        "Complete Salesforce Administrator",
        "2026-11-01T00:00:00-07:00",
        "/2026/11/complete-salesforce-administrator.html",
        f"{BASE}/2026/04/complete-salesforce-certification.html",
    ),
]


def redirect_html(target: str) -> str:
    return (
        f'<meta http-equiv="refresh" content="0; url={target}">'
        f'<script>window.location.replace("{target}");</script>'
        f'<p>Redirecting… <a href="{target}">Click here if not redirected.</a></p>'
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
            if not CREDENTIALS_FILE.exists():
                print(f"ERROR: Missing {CREDENTIALS_FILE}")
                sys.exit(1)
            from google_auth_oauthlib.flow import InstalledAppFlow
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    from googleapiclient.discovery import build
    return build("blogger", "v3", credentials=creds)


def api_with_backoff(fn, label):
    delay = 60
    for attempt in range(6):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if "429" in msg or "rateLimitExceeded" in msg.lower():
                print(f"  429 rate limit — waiting {delay}s before retry {attempt+1}/5 [{label}]")
                time.sleep(delay)
                delay = min(delay * 2, 300)
            elif "500" in msg or "503" in msg:
                print(f"  Server error — waiting 30s [{label}]")
                time.sleep(30)
            else:
                raise
    raise RuntimeError(f"Failed after retries: {label}")


def main():
    print("=" * 60)
    print("Retry redirect creation with backoff")
    print("=" * 60)

    service = get_service()
    print("Authenticated\n")

    created = 0
    failed = 0

    print(f"--- PAGE REDIRECTS ({len(PAGE_REDIRECTS)}) ---")
    for i, (title, expected_path, target) in enumerate(PAGE_REDIRECTS, 1):
        content = redirect_html(target)
        label = expected_path
        print(f"[{i}/{len(PAGE_REDIRECTS)}] Creating page: {title}")
        print(f"  expected: {BASE}{expected_path}")
        print(f"  → {target}")
        try:
            result = api_with_backoff(
                lambda t=title, c=content: service.pages().insert(
                    blogId=BLOG_ID,
                    body={"title": t, "content": c},
                    isDraft=False,
                ).execute(),
                label,
            )
            actual_url = result.get("url", "?")
            print(f"  Created: {actual_url}")
            created += 1
        except Exception as e:
            print(f"  FAILED: {e}")
            failed += 1

        # Long delay between creates to avoid quota
        if i < len(PAGE_REDIRECTS):
            print("  Waiting 10s...")
            time.sleep(10)

    print(f"\n--- POST REDIRECTS ({len(POST_REDIRECTS)}) ---")
    for i, (title, published, expected_path, target) in enumerate(POST_REDIRECTS, 1):
        content = redirect_html(target)
        label = expected_path
        print(f"[{i}/{len(POST_REDIRECTS)}] Creating post: {title}")
        print(f"  published: {published}")
        print(f"  expected: {BASE}{expected_path}")
        print(f"  → {target}")
        try:
            result = api_with_backoff(
                lambda t=title, c=content, p=published: service.posts().insert(
                    blogId=BLOG_ID,
                    body={"title": t, "content": c, "published": p},
                    isDraft=False,
                    publish=True,
                ).execute(),
                label,
            )
            actual_url = result.get("url", "?")
            print(f"  Created: {actual_url}")
            created += 1
        except Exception as e:
            print(f"  FAILED: {e}")
            failed += 1

        if i < len(POST_REDIRECTS):
            print("  Waiting 10s...")
            time.sleep(10)

    print(f"\n{'='*60}")
    print(f"Created: {created}  |  Failed: {failed}")
    print("NOTE: /p/salesforce-marketing-cloud-developer_21.html and")
    print("      /2026/04/salesforce-business-analyst_0442521702.html")
    print("      were skipped — Blogger cannot reproduce old-style _N suffixes.")


if __name__ == "__main__":
    main()
