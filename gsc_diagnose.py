#!/usr/bin/env python3
"""
GSC API Diagnostics
===================
1. List all verified Search Console properties under the authenticated account
2. Try URL Inspection with multiple site URL formats
3. Identify the correct format to use
"""

import json, time
from pathlib import Path
import requests as req

TOKEN_FILE = Path(__file__).parent / 'gsc_token.json'
CREDS_FILE = Path('/Users/brahmajikatragadda/Downloads/client_secret_455821035102-5d7ivr36gblfvj5i3dqad4f3futt8omj.apps.googleusercontent.com.json')

SCOPES = [
    'https://www.googleapis.com/auth/indexing',
    'https://www.googleapis.com/auth/webmasters.readonly',
]

def get_credentials():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request

    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("  Refreshing expired token...")
            creds.refresh(Request())
        else:
            print("  Starting OAuth flow (browser will open)...")
            flow  = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json())
        print("  Token saved.")
    return creds


def list_gsc_properties(session):
    """List all verified GSC properties."""
    print("\n[1] Listing all GSC properties under this account...")
    r = session.get('https://www.googleapis.com/webmasters/v3/sites', timeout=10)
    print(f"  Status: {r.status_code}")
    if r.status_code == 200:
        sites = r.json().get('siteEntry', [])
        if sites:
            print(f"  Found {len(sites)} verified properties:")
            for s in sites:
                print(f"    • {s['siteUrl']}  (permission: {s.get('permissionLevel','?')})")
            return [s['siteUrl'] for s in sites]
        else:
            print("  ⚠️  No verified properties found — wrong Google account?")
            return []
    else:
        print(f"  ❌ Error: {r.text[:300]}")
        return []


def test_url_inspection(session, site_url, test_url):
    """Try URL Inspection API with a given siteUrl format."""
    payload = {
        'inspectionUrl': test_url,
        'siteUrl':       site_url,
    }
    r = session.post(
        'https://searchconsole.googleapis.com/v1/urlInspection/index:inspect',
        json=payload,
        timeout=15,
    )
    return r.status_code, r.json() if r.headers.get('content-type','').startswith('application/json') else r.text


def main():
    print("=" * 70)
    print("GSC API DIAGNOSTICS")
    print("=" * 70)

    from google.auth.transport.requests import AuthorizedSession
    creds   = get_credentials()
    session = AuthorizedSession(creds)

    # 1. List all properties
    properties = list_gsc_properties(session)

    # 2. Determine which siteUrl formats to try for salesforcesamples
    target_blog = 'salesforcesamples.blogspot.com'
    formats_to_try = [
        f'https://{target_blog}/',
        f'http://{target_blog}/',
        f'sc-domain:{target_blog}',
        f'sc-domain:blogspot.com',
    ]

    # Prefer verified properties that match our blog
    matching = [p for p in properties if target_blog in p]
    if matching:
        print(f"\n  ✅ Found matching property in your account: {matching}")
        formats_to_try = matching + [f for f in formats_to_try if f not in matching]

    # 3. Test URL Inspection with each format
    test_url = f'https://{target_blog}/2026/04/salesforce-ai-specialist-certification.html'
    print(f"\n[2] Testing URL Inspection API with test URL:")
    print(f"  {test_url}")

    for site_url in formats_to_try[:6]:
        print(f"\n  → siteUrl = '{site_url}'")
        try:
            status, body = test_url_inspection(session, site_url, test_url)
            print(f"     HTTP {status}")
            if status == 200:
                result = body.get('inspectionResult', {})
                index_status = result.get('indexStatusResult', {})
                print(f"     ✅ SUCCESS!")
                print(f"     Coverage state: {index_status.get('coverageState', 'unknown')}")
                print(f"     Verdict: {index_status.get('verdict', 'unknown')}")
                print(f"\n  ✅✅ Use siteUrl = '{site_url}' in your inspection script")
                break
            elif status == 403:
                err = body if isinstance(body, str) else json.dumps(body.get('error', body))[:200]
                print(f"     ❌ 403 Forbidden: {err}")
            elif status == 400:
                err = body if isinstance(body, str) else json.dumps(body.get('error', body))[:200]
                print(f"     ⚠️  400 Bad Request: {err}")
            else:
                print(f"     ⚠️  {body if isinstance(body,str) else json.dumps(body)[:200]}")
        except Exception as e:
            print(f"     ❌ Exception: {e}")
        time.sleep(0.5)

    # 4. Check if Search Console API is enabled
    print("\n[3] Checking Search Console API availability...")
    r2 = session.get(
        'https://searchconsole.googleapis.com/v1/urlInspection/index:inspect',
        timeout=5,
    )
    # A GET to this POST-only endpoint should return 405, not 403/404
    if r2.status_code == 405:
        print("  ✅ Search Console API is reachable (405 Method Not Allowed = expected for GET)")
    elif r2.status_code == 403:
        print("  ❌ Search Console API returns 403 even for GET — API may not be enabled in Cloud project")
        print("  → Go to: https://console.cloud.google.com/apis/library/searchconsole.googleapis.com")
        print("  → Enable it for your project")
    elif r2.status_code == 404:
        print("  ❌ 404 — API endpoint not found")
    else:
        print(f"  Status {r2.status_code} — {r2.text[:150]}")

    print("\n" + "=" * 70)
    print("DIAGNOSTICS COMPLETE")
    print("=" * 70)


if __name__ == '__main__':
    main()
