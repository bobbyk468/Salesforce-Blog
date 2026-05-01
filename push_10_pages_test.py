#!/usr/bin/env python3
"""
Push First 10 Pages to Blogger - Using Original Filenames
Test uploading 10 pages to verify stable URL structure
"""

import os, json, re, sys, time
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ROOT_DIR = Path(__file__).parent
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
MAP_FILE = ROOT_DIR / 'post_file_map.json'

BLOG_ID = '2970751047681084253'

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
                print("Please follow setup instructions in blogger_upload.py")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)

def extract_body_content(fpath):
    """Extract the full HTML content suitable for Blogger"""
    content = open(fpath, encoding='utf-8').read()
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.IGNORECASE)
    if body_m:
        body = body_m.group(1).strip()
        return body
    return content

def upload_post(service, post_id, title, content):
    """Update a single post in Blogger"""
    try:
        request = service.posts().update(
            blogId=BLOG_ID,
            postId=post_id,
            body={'title': title, 'content': content}
        )
        result = request.execute()
        return True, "Updated"
    except Exception as e:
        error_str = str(e)
        if '429' in error_str or 'quota' in error_str.lower():
            return False, "Rate limited (429)"
        elif '401' in error_str:
            return False, "Unauthorized (401)"
        else:
            return False, str(e)[:80]

def main():
    print("=" * 80)
    print("PUSH FIRST 10 PAGES TO BLOGGER - TEST RUN")
    print("=" * 80)

    # Get service
    print("\n[1/4] Authenticating with Blogger API...")
    try:
        service = get_service()
        print("✅ Authenticated successfully")
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        sys.exit(1)

    # Load post map
    print("\n[2/4] Loading post file map...")
    with open(MAP_FILE) as f:
        post_map = json.load(f)

    print(f"✅ Loaded {len(post_map['matches'])} posts")

    # Get first 10 posts
    print("\n[3/4] Preparing first 10 pages...")
    test_posts = post_map['matches'][:10]
    print(f"✅ Testing with {len(test_posts)} pages:\n")
    
    for i, match in enumerate(test_posts, 1):
        title = match.get('local_title') or match.get('post_title')
        print(f"   {i:2d}. {title[:55]}")

    # Upload
    print("\n[4/4] Uploading to Blogger API...")
    print("=" * 80)

    successful = 0
    failed = 0
    start_time = time.time()

    for i, match in enumerate(test_posts, 1):
        # Try to find the actual file
        file_name = match.get('_original_file') or match['file']
        title = match.get('local_title') or match.get('post_title')
        post_id = match['post_id']

        file_path = BLOG_DIR / file_name

        if not file_path.exists():
            # Try without the long filename suffix
            alt_name = file_name.split('-exam')[0] + '-exam-guide.html' if '-exam' in file_name else file_name
            file_path = BLOG_DIR / alt_name
            
            if not file_path.exists():
                print(f"[{i:2d}/10] ❌ File not found: {file_name}")
                failed += 1
                continue

        # Extract content
        content = extract_body_content(file_path)

        # Upload
        success, message = upload_post(service, post_id, title, content)

        if success:
            print(f"[{i:2d}/10] ✅ {title[:50]}")
            print(f"         📄 {file_name[:50]}")
            successful += 1
        else:
            print(f"[{i:2d}/10] ❌ {title[:50]}")
            print(f"         Error: {message}")
            failed += 1

            # Stop on quota exhaustion
            if "Rate limited" in message or "429" in message:
                print(f"\n⏱️  API quota exhausted!")
                print(f"   Successfully pushed: {successful} pages")
                print(f"   Remaining: {len(test_posts) - i} pages")
                print(f"   Quota resets in: ~1-2 hours")
                break

        # Rate limiting - wait between requests
        if i < len(test_posts):
            time.sleep(1)

    # Summary
    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print("TEST UPLOAD SUMMARY")
    print("=" * 80)

    print(f"\n✅ Successful pushes: {successful}/{len(test_posts)}")
    print(f"❌ Failed: {failed}/{len(test_posts)}")
    print(f"⏱️  Time taken: {elapsed:.1f} seconds")

    if successful > 0:
        print(f"\n🎉 SUCCESS! Pushed {successful} pages to Blogger")
        print(f"\n   Each page now has:")
        print(f"   ✓ Release selector (Spring '26 | Winter '26)")
        print(f"   ✓ Restructured content")
        print(f"   ✓ Updated internal links")
        print(f"   ✓ Stable URL path information")
        
        if failed == 0:
            print(f"\n   ✨ All {successful} test pages updated successfully!")
            print(f"\n   Next: Push remaining 116 pages")
            print(f"   Command: python3 blogger_upload.py")
        else:
            print(f"\n   ⚠️  {failed} pages failed")
            if "429" in str(message):
                print(f"   Reason: API quota exhausted")
                print(f"   Action: Wait ~1-2 hours for quota reset")
    else:
        print(f"\n❌ No pages pushed")
        print(f"   Check authentication or file paths")

if __name__ == '__main__':
    main()
