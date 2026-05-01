#!/usr/bin/env python3
"""Create the 5 post-based redirects — fixed: removed invalid publish kwarg."""

import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"
BASE = "https://salesforcesamples.blogspot.com"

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
        sys.exit(1)

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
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
                print(f"  429 — waiting {delay}s (attempt {attempt+1}/5) [{label}]")
                time.sleep(delay)
                delay = min(delay * 2, 300)
            elif "500" in msg or "503" in msg:
                print(f"  Server error — waiting 30s")
                time.sleep(30)
            else:
                raise
    raise RuntimeError(f"Failed after retries: {label}")


def main():
    print("=" * 60)
    print("Creating post-based redirects")
    print("=" * 60)

    service = get_service()
    print("Authenticated\n")

    created = 0
    failed = 0

    for i, (title, published, expected_path, target) in enumerate(POST_REDIRECTS, 1):
        content = redirect_html(target)
        print(f"[{i}/{len(POST_REDIRECTS)}] Post: {title}")
        print(f"  published: {published}")
        print(f"  expected:  {BASE}{expected_path}")
        print(f"  → {target}")
        try:
            result = api_with_backoff(
                lambda t=title, c=content, p=published: service.posts().insert(
                    blogId=BLOG_ID,
                    isDraft=False,
                    body={"title": t, "content": c, "published": p},
                ).execute(),
                expected_path,
            )
            actual_url = result.get("url", "?")
            match = "✅" if actual_url.endswith(expected_path.split("/")[-1]) else "⚠️  URL mismatch"
            print(f"  Created: {actual_url} {match}")
            created += 1
        except Exception as e:
            print(f"  FAILED: {e}")
            failed += 1

        if i < len(POST_REDIRECTS):
            print("  Waiting 12s...")
            time.sleep(12)

    print(f"\n{'='*60}")
    print(f"Created: {created}  |  Failed: {failed}")


if __name__ == "__main__":
    main()
