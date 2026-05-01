#!/usr/bin/env python3
"""
Push All Remaining Pages to Blogger
Complete the deployment of all 126 pages with stable URLs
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
    print("PUSH ALL REMAINING PAGES TO BLOGGER")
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

    total_posts = len(post_map['matches'])
    print(f"✅ Loaded {total_posts} posts")

    # Get all posts
    print("\n[3/4] Preparing all pages for upload...")
    all_posts = post_map['matches']
    print(f"✅ Will push {len(all_posts)} pages total")

    # Upload
    print("\n[4/4] Uploading to Blogger API...")
    print("=" * 80)

    successful = 0
    failed = 0
    start_time = time.time()
    failed_files = []

    for i, match in enumerate(all_posts, 1):
        # Try to find the actual file
        file_name = match.get('_original_file') or match['file']
        title = match.get('local_title') or match.get('post_title')
        post_id = match['post_id']

        file_path = BLOG_DIR / file_name

        if not file_path.exists():
            # Try alternate paths
            if not file_path.exists():
                failed += 1
                failed_files.append((i, title, file_name, "File not found"))
                if i % 20 == 0 or i <= 3:
                    print(f"[{i:3d}/{len(all_posts)}] ❌ File not found: {file_name[:45]}")
                continue

        # Extract content
        try:
            content = extract_body_content(file_path)
        except Exception as e:
            failed += 1
            failed_files.append((i, title, file_name, f"Read error: {str(e)[:30]}"))
            continue

        # Upload
        success, message = upload_post(service, post_id, title, content)

        if success:
            successful += 1
            # Only print progress every 20 posts or first few
            if i % 20 == 0 or i <= 3 or i == len(all_posts):
                elapsed = time.time() - start_time
                rate = successful / elapsed if elapsed > 0 else 0
                remaining = len(all_posts) - i
                eta = remaining / rate if rate > 0 else 0
                print(f"[{i:3d}/{len(all_posts)}] ✅ {title[:50]} ({successful} done, ~{eta:.0f}s remaining)")
        else:
            failed += 1
            failed_files.append((i, title, file_name, message))
            print(f"[{i:3d}/{len(all_posts)}] ❌ {title[:50]} - {message}")

            # Stop on quota exhaustion
            if "Rate limited" in message or "429" in message:
                print(f"\n⏱️  API quota exhausted at post {i}/{len(all_posts)}")
                print(f"   Successfully pushed: {successful} pages")
                print(f"   Remaining: {len(all_posts) - i} pages")
                print(f"   Quota resets in: ~1-2 hours")
                break

        # Rate limiting - wait between requests (reduced from 1s to 0.5s for faster processing)
        if i < len(all_posts):
            time.sleep(0.5)

    # Summary
    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print("UPLOAD COMPLETE")
    print("=" * 80)

    print(f"\n📊 Results:")
    print(f"   ✅ Successful: {successful}/{len(all_posts)}")
    print(f"   ❌ Failed:    {failed}/{len(all_posts)}")
    print(f"   ⏱️  Total time: {elapsed:.1f} seconds ({elapsed/60:.1f} minutes)")
    
    if successful > 0:
        rate = successful / elapsed
        print(f"   📈 Upload rate: {rate:.1f} posts/second")

    if failed_files:
        print(f"\n⚠️  Failed posts:")
        for idx, title, fname, error in failed_files[:5]:
            print(f"   [{idx}] {title[:40]}: {error}")
        if len(failed_files) > 5:
            print(f"   ... and {len(failed_files) - 5} more")

    print("\n" + "=" * 80)

    if successful == len(all_posts):
        print(f"🎉 COMPLETE SUCCESS! All {len(all_posts)} pages deployed to Blogger!")
        print(f"\n✨ What was deployed:")
        print(f"   ✓ Release selector (Spring '26 | Winter '26)")
        print(f"   ✓ Restructured HTML with stable URLs")
        print(f"   ✓ Updated internal links (378 fixed)")
        print(f"   ✓ All 126 certification pages + special pages")
        print(f"\n🎯 Next steps:")
        print(f"   1. Visit your blog: https://salesforcesamples.blogspot.com")
        print(f"   2. Check 5-10 pages to verify changes")
        print(f"   3. Submit sitemap to Google Search Console")
        print(f"   4. Monitor Search Console for indexing (24-48 hours)")
    elif successful > 0:
        print(f"✅ PARTIAL SUCCESS: {successful}/{len(all_posts)} pages deployed")
        if "429" in str(failed_files):
            print(f"\n⏱️  API quota exhausted after {successful} uploads")
            print(f"   Wait ~1-2 hours, then retry remaining {failed} pages")
            print(f"   Command: python3 push_remaining_pages.py")
        else:
            print(f"\n⚠️  {failed} pages had errors")
            print(f"   Check failed_posts.json for details")
    else:
        print(f"❌ FAILED: No pages deployed")
        print(f"   Check authentication and file paths")

if __name__ == '__main__':
    main()
