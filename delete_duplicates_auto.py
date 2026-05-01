#!/usr/bin/env python3
"""
Delete Duplicate Posts from Blogger (Auto Mode)
Non-interactive version - automatically deletes 27 old duplicate posts
"""

import os, json, sys, time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
BLOG_ID = '2970751047681084253'

# The 27 duplicate post IDs
POSTS_TO_DELETE = [
    9174374255479104511, 3672985396516989673, 3915420159833663749, 7037915214077090055,
    37751262986785037, 1967334153223101801, 4654390172188049639, 2499131554870782619,
    8680022075073026259, 5348256605159831844, 2340513906299776149, 4837515546471715610,
    327528134510232163, 7504450961158389114, 4006379169198459003, 2184393789098341521,
    257530079355482856, 8776947290535711744, 5389265892620787291, 3840635457624497355,
    4334159619556455143, 9193315053970564076, 8237873253190956578, 5032438126518760345,
    4982820205280633405, 6300195145064987013, 7712279593915316430
]

def get_service():
    """Authenticate and return Blogger API service."""
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        print("ERROR: Install google-api-python-client")
        sys.exit(1)

    SCOPES = ['https://www.googleapis.com/auth/blogger']
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)

def delete_post(service, post_id):
    """Delete a single post"""
    try:
        service.posts().delete(blogId=BLOG_ID, postId=str(post_id)).execute()
        return True, "OK"
    except Exception as e:
        if '404' in str(e):
            return True, "OK"
        elif '429' in str(e):
            return False, "QUOTA"
        else:
            return False, "ERROR"

def main():
    print("=" * 80)
    print("DELETE 27 DUPLICATE POSTS FROM BLOGGER")
    print("=" * 80)

    print(f"\n[1/2] Authenticating...")
    try:
        service = get_service()
        print("✅ Authenticated")
    except Exception as e:
        print(f"❌ Failed: {e}")
        return

    print(f"\n[2/2] Deleting {len(POSTS_TO_DELETE)} duplicate posts...")
    print("=" * 80)

    successful = 0
    failed = 0

    for i, post_id in enumerate(POSTS_TO_DELETE, 1):
        success, msg = delete_post(service, post_id)

        if success:
            successful += 1
            if i % 5 == 0 or i <= 2 or i == len(POSTS_TO_DELETE):
                print(f"[{i:2d}/{len(POSTS_TO_DELETE)}] ✅ Deleted")
        else:
            failed += 1
            print(f"[{i:2d}/{len(POSTS_TO_DELETE)}] ❌ {msg}")
            if msg == "QUOTA":
                print(f"\n⏱️  API quota exhausted at post {i}")
                break

        if i < len(POSTS_TO_DELETE):
            time.sleep(0.5)

    print("\n" + "=" * 80)
    print(f"✅ Deleted: {successful}")
    print(f"❌ Failed: {failed}")
    print("=" * 80)

    if successful == len(POSTS_TO_DELETE):
        print(f"\n🎉 SUCCESS! All {successful} duplicate posts removed from Blogger!")
        print(f"\n   Blog status:")
        print(f"   • Unique posts: 126 (certification pages with stable URLs)")
        print(f"   • Duplicate/old posts: DELETED ✅")
        print(f"   • Ready for: Google Search Console submission")

if __name__ == '__main__':
    main()
