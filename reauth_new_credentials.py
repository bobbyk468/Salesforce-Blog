#!/usr/bin/env python3
"""
Re-authenticate with new Google Cloud project credentials.
Run this after downloading credentials_new.json from Google Cloud Console.

This will:
  1. Verify the new credentials file exists
  2. Open a browser to authenticate with Blogger scope
  3. Open a browser to authenticate with Indexing + Search Console scopes
  4. Save new tokens: blogger_token.json, gsc_token.json, indexing_token.json
"""

import json, sys
from pathlib import Path

BASE_DIR   = Path(__file__).parent
NEW_CREDS  = Path('/Users/brahmajikatragadda/Downloads/client_secret_73655452385-n6b6uq13c36fpe8ge5b9d4uhrlm0p10t.apps.googleusercontent.com.json')

# Token files to create/overwrite
BLOGGER_TOKEN  = BASE_DIR / 'blogger_token.json'
GSC_TOKEN      = BASE_DIR / 'gsc_token.json'
INDEXING_TOKEN = BASE_DIR / 'indexing_token.json'

# Also update the shared indexing script token path
INDEXING_TOKEN2 = BASE_DIR / 'indexing_token.json'


def check_file():
    if not NEW_CREDS.exists():
        print("❌ credentials_new.json not found!")
        print(f"   Expected at: {NEW_CREDS}")
        print()
        print("Steps to get it:")
        print("  1. Go to https://console.cloud.google.com/apis/credentials")
        print("  2. Select your new project")
        print("  3. Click your OAuth 2.0 Client ID → Download JSON")
        print(f"  4. Save as: {NEW_CREDS}")
        sys.exit(1)

    with open(NEW_CREDS) as f:
        d = json.load(f)
    client_id = d.get('installed', {}).get('client_id', 'unknown')
    print(f"✅ Found credentials_new.json")
    print(f"   Client ID: {client_id}")
    print()


def auth_blogger():
    from google_auth_oauthlib.flow import InstalledAppFlow
    SCOPES = ['https://www.googleapis.com/auth/blogger']
    print("[1/3] Authenticating Blogger API...")
    print("      A browser window will open — sign in with brahmaji.bobby@gmail.com")
    flow  = InstalledAppFlow.from_client_secrets_file(str(NEW_CREDS), SCOPES)
    creds = flow.run_local_server(port=0)
    BLOGGER_TOKEN.write_text(creds.to_json())
    print(f"  ✅ Blogger token saved → {BLOGGER_TOKEN.name}\n")
    return creds


def auth_gsc_and_indexing():
    from google_auth_oauthlib.flow import InstalledAppFlow
    SCOPES = [
        'https://www.googleapis.com/auth/indexing',
        'https://www.googleapis.com/auth/webmasters.readonly',
    ]
    print("[2/3] Authenticating Indexing + Search Console APIs...")
    print("      A browser window will open — sign in with brahmaji.bobby@gmail.com")
    flow  = InstalledAppFlow.from_client_secrets_file(str(NEW_CREDS), SCOPES)
    creds = flow.run_local_server(port=0)
    token_json = creds.to_json()
    GSC_TOKEN.write_text(token_json)
    INDEXING_TOKEN.write_text(token_json)
    print(f"  ✅ GSC token saved      → {GSC_TOKEN.name}")
    print(f"  ✅ Indexing token saved → {INDEXING_TOKEN.name}\n")


def update_indexing_script():
    """Update submit_google_indexing.py to point to new credentials."""
    script = Path('/Users/brahmajikatragadda/Downloads/salesforce-certifications/submit_google_indexing.py')
    if not script.exists():
        return
    text = script.read_text()
    old_creds_pattern = "CREDS_FILE   = Path('/Users/brahmajikatragadda/Downloads/client_secret_"
    if old_creds_pattern in text:
        import re
        updated = re.sub(
            r"CREDS_FILE\s+=\s+Path\('[^']+'\)",
            f"CREDS_FILE   = Path('{NEW_CREDS}')",
            text
        )
        script.write_text(updated)
        print(f"[3/3] ✅ Updated submit_google_indexing.py to use new credentials\n")
    else:
        print(f"[3/3] ℹ️  submit_google_indexing.py already up to date or uses different format\n")


def verify():
    """Quick verification that the new tokens work."""
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request, AuthorizedSession

    print("Verifying tokens...")

    # Test Blogger
    try:
        creds = Credentials.from_authorized_user_file(str(BLOGGER_TOKEN))
        if creds.expired:
            creds.refresh(Request())
        from googleapiclient.discovery import build
        svc = build('blogger', 'v3', credentials=creds)
        blog = svc.blogs().get(blogId='2970751047681084253').execute()
        print(f"  ✅ Blogger API: connected to '{blog['name']}'")
    except Exception as e:
        print(f"  ❌ Blogger API error: {e}")

    # Test Search Console
    try:
        creds = Credentials.from_authorized_user_file(str(GSC_TOKEN))
        if creds.expired:
            creds.refresh(Request())
        session = AuthorizedSession(creds)
        r = session.get('https://www.googleapis.com/webmasters/v3/sites', timeout=10)
        if r.status_code == 200:
            sites = r.json().get('siteEntry', [])
            print(f"  ✅ Search Console API: {len(sites)} verified properties found")
            for s in sites:
                if 'salesforce' in s['siteUrl'].lower() or 'blogspot' in s['siteUrl'].lower():
                    print(f"     • {s['siteUrl']}  ({s.get('permissionLevel','')})")
        else:
            print(f"  ❌ Search Console API error: {r.status_code} — {r.text[:200]}")
    except Exception as e:
        print(f"  ❌ Search Console error: {e}")


def main():
    print("=" * 60)
    print("RE-AUTHENTICATE WITH NEW CREDENTIALS")
    print("=" * 60)
    print()

    check_file()
    auth_blogger()
    auth_gsc_and_indexing()
    update_indexing_script()
    verify()

    print()
    print("=" * 60)
    print("✅ ALL DONE")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Run: python3 gsc_diagnose.py")
    print("     (should now show your GSC properties)")
    print()
    print("  2. Run: cd ~/Downloads/salesforce-certifications")
    print("          python3 submit_google_indexing.py")
    print("     (submit pending indexing URLs)")


if __name__ == '__main__':
    main()
