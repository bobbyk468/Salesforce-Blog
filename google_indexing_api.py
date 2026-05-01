#!/usr/bin/env python3
"""
Google Indexing API — bulk submit all live blog URLs for immediate Googlebot crawl.

Uses OAuth2 (Desktop app credentials). On first run a browser window opens for
Google login; the token is saved to indexing_token.json for future runs.

IMPORTANT: The Google account you log in with must be a verified Owner of the
Search Console property (salesforcesamples.blogspot.com).
  GSC → Settings → Users and permissions → Add user → your email → Owner

Run:
  python3 google_indexing_api.py
"""

import json, time, sys, urllib.request, urllib.error
from pathlib import Path

ROOT_DIR     = Path(__file__).parent
SITEMAP_FILE = ROOT_DIR / 'sitemap.xml'
CREDS_FILE   = Path("/Users/brahmajikatragadda/Downloads/client_secret_455821035102-5d7ivr36gblfvj5i3dqad4f3futt8omj.apps.googleusercontent.com.json")
TOKEN_FILE   = ROOT_DIR / 'indexing_token.json'
SCOPE        = 'https://www.googleapis.com/auth/indexing'
INDEXING_URL = 'https://indexing.googleapis.com/v3/urlNotifications:publish'
SLEEP_SECS   = 0.5   # stay well under 600 req/min burst limit


def get_credentials():
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        print("Install: pip3 install google-auth-oauthlib --break-system-packages")
        sys.exit(1)

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), [SCOPE])

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDS_FILE.exists():
                print(f"ERROR: credentials file not found: {CREDS_FILE}")
                sys.exit(1)
            flow  = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), [SCOPE])
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json())

    return creds


def extract_urls():
    import re
    return re.findall(r'<loc>(.*?)</loc>', SITEMAP_FILE.read_text(encoding='utf-8'))


def submit(urls, creds):
    from google.auth.transport.requests import AuthorizedSession

    session = AuthorizedSession(creds)
    ok, fail = [], []

    for i, url in enumerate(urls, 1):
        try:
            resp = session.post(
                INDEXING_URL,
                json={'url': url, 'type': 'URL_UPDATED'},
                timeout=15
            )
            if resp.status_code == 200:
                print(f"  [{i:>3}/{len(urls)}] OK  {url.replace('https://salesforcesamples.blogspot.com', '')}")
                ok.append(url)
            else:
                print(f"  [{i:>3}/{len(urls)}] ERR {resp.status_code} {url.replace('https://salesforcesamples.blogspot.com', '')}")
                fail.append((url, f"HTTP {resp.status_code}: {resp.text[:120]}"))
        except Exception as e:
            print(f"  [{i:>3}/{len(urls)}] ERR {e}")
            fail.append((url, str(e)))

        time.sleep(SLEEP_SECS)

    return ok, fail


def main():
    print("=" * 60)
    print("Google Indexing API — Bulk URL Submission")
    print("=" * 60)

    if not SITEMAP_FILE.exists():
        print("ERROR: sitemap.xml not found. Run generate_sitemap.py first.")
        sys.exit(1)

    urls = extract_urls()
    print(f"\nLoaded {len(urls)} URLs from sitemap.xml")
    print("Authenticating (browser will open on first run)...\n")

    creds = get_credentials()
    print("Authenticated\n")
    print(f"Submitting {len(urls)} URLs to Google Indexing API...")
    print("Googlebot will crawl these within minutes–hours.\n")

    ok, fail = submit(urls, creds)

    print(f"\n{'='*60}")
    print(f"Submitted: {len(ok)}/{len(urls)}   Failed: {len(fail)}")

    if fail:
        print("\nFailed:")
        for url, err in fail:
            print(f"  {url}")
            print(f"    {err}")

    print("\nCheck progress: Google Search Console → URL Inspection")
    print("Or Coverage report in 24–48 hours")


if __name__ == '__main__':
    main()
