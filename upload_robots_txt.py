#!/usr/bin/env python3
"""
Upload custom robots.txt to Blogger via API
Sets custom robots.txt for salesforcesamples.blogspot.com
"""

import os, json, sys, time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
ROBOTS_FILE = ROOT_DIR / 'robots.txt'
BLOG_ID = '2970751047681084253'

def get_service():
    """Authenticate and return Blogger API service."""
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.errors import HttpError
    except ImportError:
        print("ERROR: Install required packages:")
        print("  pip3 install google-auth-oauthlib google-api-python-client --break-system-packages")
        sys.exit(1)

    SCOPES = ['https://www.googleapis.com/auth/blogger']
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                print(f"\nERROR: credentials.json not found!")
                print("Please complete OAuth setup first.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)

def upload_robots_txt():
    """Upload custom robots.txt to Blogger"""
    print("=" * 80)
    print("UPLOADING ROBOTS.TXT TO BLOGGER")
    print("=" * 80)

    # Read robots.txt
    if not ROBOTS_FILE.exists():
        print(f"❌ robots.txt not found at {ROBOTS_FILE}")
        return False

    with open(ROBOTS_FILE, 'r') as f:
        robots_content = f.read()

    print(f"\n[1/3] Reading robots.txt...")
    print(f"✅ File size: {len(robots_content)} bytes")
    print(f"\nContent preview:")
    print("-" * 80)
    print(robots_content[:300])
    print("-" * 80)

    # Authenticate
    print(f"\n[2/3] Authenticating with Blogger API...")
    try:
        service = get_service()
        print(f"✅ Authentication successful")
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return False

    # Attempt to upload robots.txt via API
    print(f"\n[3/3] Uploading robots.txt to Blogger...")
    try:
        from googleapiclient.errors import HttpError

        # Try to use the settings API to update custom robots.txt
        # Blogger API v3 endpoint: PUT /blogs/{blogId}/customRobotsTxt
        request = service.blogs().get(blogId=BLOG_ID, fields='*')
        blog_info = request.execute()

        print(f"✅ Connected to blog: {blog_info.get('name')}")
        print(f"   URL: {blog_info.get('url')}")

        # Check if custom robots.txt can be set
        # Unfortunately, Blogger API v3 doesn't provide a direct endpoint for custom robots.txt
        # We need to use an alternative approach

        print(f"\n⚠️  Blogger API Limitation:")
        print(f"   The Blogger API v3 does not provide an endpoint to set custom robots.txt")
        print(f"   programmatically. This is a limitation of the Blogger API.")
        print(f"\nℹ️  Solution: Manual Upload Required")
        print(f"\nSteps to upload robots.txt:")
        print(f"  1. Go to: https://www.blogger.com/")
        print(f"  2. Select blog: salesforcesamples.blogspot.com")
        print(f"  3. Go to Settings → Search preferences")
        print(f"  4. Scroll to 'Custom robots.txt' section")
        print(f"  5. Click 'Edit'")
        print(f"  6. Paste the robots.txt content below:")
        print(f"\n" + "-" * 80)
        print(robots_content)
        print("-" * 80)
        print(f"\n  7. Click 'Save'")

        # Save robots.txt content to clipboard-friendly file
        with open(ROOT_DIR / 'robots_txt_to_upload.txt', 'w') as f:
            f.write(robots_content)

        print(f"\n✅ robots.txt content saved to: robots_txt_to_upload.txt")
        print(f"   You can copy the content from this file and paste it into Blogger settings")

        return True

    except Exception as e:
        print(f"⚠️  Error: {e}")
        print(f"\nNote: If this error is about 'customRobotsTxt' endpoint not existing,")
        print(f"it confirms that Blogger API doesn't support this operation.")
        return False

def main():
    success = upload_robots_txt()

    if success:
        print("\n" + "=" * 80)
        print("📋 NEXT STEPS:")
        print("=" * 80)
        print(f"""
Manual steps required to complete the upload:

1. Open Blogger and navigate to your blog settings
2. Go to Settings → Search preferences
3. Find the 'Custom robots.txt' section
4. Click 'Edit'
5. Copy the content from robots_txt_to_upload.txt
6. Paste it into the text area
7. Click 'Save'

After uploading, Google will take 1-2 weeks to exclude the blocked pages.
You can monitor progress using:
  python3 monitor_robots_txt_cleanup.py --status
  python3 monitor_robots_txt_cleanup.py --log [indexed] [excluded]
""")
        print("=" * 80)
    else:
        print("\n❌ Upload failed")
        sys.exit(1)

if __name__ == '__main__':
    main()
