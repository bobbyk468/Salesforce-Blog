#!/usr/bin/env python3
"""
Delete Duplicate/Old Posts from Blogger
Remove the 27 old versions that were replaced by stable URL versions
"""

import os, json, re, sys, time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
MAP_FILE = ROOT_DIR / 'post_file_map.json'

BLOG_ID = '2970751047681084253'

# Post IDs to delete (the 27 duplicates)
POSTS_TO_DELETE = [
    9174374255479104511, 3672985396516989673, 3915420159833663749, 7037915214077090055,
    37751262986785037, 1967334153223101801, 4654390172188049639, 2499131554870782619,
    8680022075073026259, 5348256605159831844, 2340513906299776149, 4837501546471715610,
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
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)

def delete_post(service, post_id):
    """Delete a single post from Blogger"""
    try:
        request = service.posts().delete(blogId=BLOG_ID, postId=str(post_id))
        request.execute()
        return True, "Deleted"
    except Exception as e:
        error_str = str(e)
        if '404' in error_str:
            return True, "Not found (already deleted?)"
        elif '429' in error_str:
            return False, "Rate limited (429)"
        else:
            return False, str(e)[:60]

def get_post_info(service, post_id):
    """Get post title for display"""
    try:
        request = service.posts().get(blogId=BLOG_ID, postId=str(post_id))
        result = request.execute()
        return result.get('title', 'Unknown')
    except:
        return 'Unknown'

def main():
    print("=" * 80)
    print("DELETE DUPLICATE POSTS FROM BLOGGER")
    print("=" * 80)
    print(f"\n⚠️  WARNING: This will DELETE {len(POSTS_TO_DELETE)} old duplicate posts")
    print(f"   These are older versions replaced by the stable URL versions")
    print(f"\n   Posts to delete:")
    
    # Get post details
    print("\n[1/3] Authenticating...")
    try:
        service = get_service()
        print("✅ Authenticated")
    except Exception as e:
        print(f"❌ Failed: {e}")
        sys.exit(1)

    print("\n[2/3] Retrieving post details...")
    post_details = {}
    for post_id in POSTS_TO_DELETE[:10]:  # Get details for first 10
        title = get_post_info(service, post_id)
        post_details[post_id] = title

    for i, (post_id, title) in enumerate(list(post_details.items())[:5], 1):
        print(f"   {i}. {title[:60]}")
    if len(POSTS_TO_DELETE) > 5:
        print(f"   ... and {len(POSTS_TO_DELETE) - 5} more")

    # Confirm deletion
    print("\n" + "=" * 80)
    response = input("\n⚠️  Confirm deletion of these 27 posts? (type 'yes' to confirm): ")
    
    if response.lower() != 'yes':
        print("\n❌ Cancelled - no posts deleted")
        sys.exit(0)

    print("\n[3/3] Deleting posts from Blogger...")
    print("=" * 80)

    successful = 0
    failed = 0
    start_time = time.time()

    for i, post_id in enumerate(POSTS_TO_DELETE, 1):
        success, message = delete_post(service, post_id)

        if success:
            successful += 1
            if i % 5 == 0 or i <= 3 or i == len(POSTS_TO_DELETE):
                print(f"[{i:2d}/{len(POSTS_TO_DELETE)}] ✅ Deleted (post_id: {post_id})")
        else:
            failed += 1
            print(f"[{i:2d}/{len(POSTS_TO_DELETE)}] ❌ {message} (post_id: {post_id})")
            
            if "429" in message:
                print(f"\n⏱️  API quota exhausted")
                print(f"   Deleted: {successful}/{len(POSTS_TO_DELETE)}")
                break

        # Rate limiting
        if i < len(POSTS_TO_DELETE):
            time.sleep(0.5)

    elapsed = time.time() - start_time

    print("\n" + "=" * 80)
    print("DELETION COMPLETE")
    print("=" * 80)

    print(f"\n✅ Successfully deleted: {successful}")
    print(f"❌ Failed to delete: {failed}")
    print(f"⏱️  Time: {elapsed:.1f} seconds")

    if successful == len(POSTS_TO_DELETE):
        print(f"\n🎉 All {successful} duplicate posts removed!")
        print(f"\n   Blog now has:")
        print(f"   • 126 unique certification pages (with stable URLs)")
        print(f"   • 0 duplicate/old posts")
        print(f"   • Clean, optimized structure")
        print(f"\n   Next: Update sitemap.xml with correct URL count")
    elif successful > 0:
        print(f"\n⚠️  Partially deleted {successful} posts")
        print(f"   Remaining {failed} may have failed due to quota")

if __name__ == '__main__':
    main()
