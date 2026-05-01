#!/usr/bin/env python3
"""
Regenerate post_file_map.json by fetching all current posts from Blogger

This script:
1. Connects to Blogger API
2. Fetches all posts from the blog
3. Matches them with local HTML files by title
4. Rebuilds post_file_map.json with current post IDs
5. Shows matching results for manual verification
"""

import os, json, sys, re, time
from pathlib import Path

# ─── Setup ────────────────────────────────────────────────────────────────────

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
                print("Please follow the setup instructions in blogger_upload.py")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)

def extract_title_from_file(fpath):
    """Extract title from HTML file"""
    try:
        content = open(fpath, encoding='utf-8').read()
        # Try og:title first
        title_m = re.search(r'<meta property="og:title" content="([^"]*)"', content)
        if title_m:
            return title_m.group(1)
        # Try h1 tag
        h1_m = re.search(r'<h1[^>]*>(.*?)</h1>', content, re.DOTALL)
        if h1_m:
            return re.sub(r'<[^>]+>', '', h1_m.group(1)).strip()
        # Fallback to <title> tag if og:title and h1 not found
        title_tag_m = re.search(r'<title[^>]*>(.*?)</title>', content, re.IGNORECASE)
        if title_tag_m:
            return title_tag_m.group(1).strip()
        return None
    except:
        return None

def normalize_title(title):
    """Normalize title for matching"""
    if not title:
        return ""
    # Remove version indicators and common suffixes
    normalized = re.sub(r'\s*[-–—]\s*(Winter|Spring|Summer|Fall)\s*[\'`]?\d+', '', title)
    normalized = re.sub(r'\s*\|\s*.*', '', normalized)
    normalized = re.sub(r'\s*&amp;\s*', ' & ', normalized)
    return normalized.strip().lower()

def main():
    print("=" * 70)
    print("REGENERATING POST MAP FROM BLOGGER")
    print("=" * 70)

    # Step 1: Authenticate
    print("\n[1/4] Authenticating with Google...")
    service = get_service()
    print("✅ Authenticated")

    # Step 2: Fetch all posts from Blogger
    print("\n[2/4] Fetching all posts from Blogger (blog ID: {})...".format(BLOG_ID))
    all_posts = []
    page_token = None

    try:
        while True:
            request = service.posts().list(
                blogId=BLOG_ID,
                maxResults=500,
                pageToken=page_token,
                fields='items(id,title,url),nextPageToken'
            )
            result = request.execute()
            posts = result.get('items', [])
            all_posts.extend(posts)
            print(f"  Fetched {len(posts)} posts...", end='', flush=True)
            page_token = result.get('nextPageToken')
            if not page_token:
                break
            print(f"\r  Fetching more posts... ({len(all_posts)} total)", end='', flush=True)
            time.sleep(1)
    except Exception as e:
        print(f"\n❌ Error fetching posts: {e}")
        sys.exit(1)

    print(f"\n✅ Fetched {len(all_posts)} total posts from Blogger")

    # Step 3: Match posts with local files
    print("\n[3/4] Matching posts with local files...")

    local_files = list(BLOG_DIR.glob('*.html'))
    matches = []
    unmatched_posts = list(all_posts)
    unmatched_files = list(local_files)

    print(f"  Found {len(local_files)} local HTML files")
    print(f"  Finding matches...")

    for fpath in local_files:
        local_title = extract_title_from_file(fpath)
        if not local_title:
            print(f"  ⚠️  Could not extract title from {fpath.name}")
            continue

        normalized_local = normalize_title(local_title)

        # Try exact title match first
        matched_post = None
        for post in unmatched_posts:
            post_title = post.get('title', '')
            normalized_post = normalize_title(post_title)

            if normalized_local == normalized_post:
                matched_post = post
                unmatched_posts.remove(post)
                unmatched_files.remove(fpath)
                break

        if matched_post:
            matches.append({
                'file': fpath.name,
                'post_id': matched_post['id'],
                'post_title': matched_post.get('title', ''),
                'post_url': matched_post.get('url', ''),
                'local_title': local_title
            })

    print(f"✅ Matched {len(matches)} files with posts")

    # Step 4: Save new mapping
    print("\n[4/4] Saving new post_file_map.json...")

    mapping = {
        'blog_id': BLOG_ID,
        'generated_at': time.strftime('%Y-%m-%d %H:%M:%S'),
        'total_matches': len(matches),
        'matches': matches
    }

    with open(MAP_FILE, 'w') as f:
        json.dump(mapping, f, indent=2)

    print(f"✅ Saved to {MAP_FILE}")

    # Summary
    print("\n" + "=" * 70)
    print("REGENERATION COMPLETE")
    print("=" * 70)
    print(f"✅ Posts matched: {len(matches)}")
    print(f"⚠️  Posts unmatched: {len(unmatched_posts)}")
    print(f"⚠️  Files unmatched: {len(unmatched_files)}")

    if unmatched_posts:
        print(f"\n📍 Unmatched posts in Blogger ({len(unmatched_posts)}):")
        for post in unmatched_posts[:10]:  # Show first 10
            print(f"  • {post.get('title', 'N/A')[:60]}")
        if len(unmatched_posts) > 10:
            print(f"  ... and {len(unmatched_posts) - 10} more")

    if unmatched_files:
        print(f"\n📍 Unmatched local files ({len(unmatched_files)}):")
        for fpath in unmatched_files[:10]:
            print(f"  • {fpath.name[:60]}")
        if len(unmatched_files) > 10:
            print(f"  ... and {len(unmatched_files) - 10} more")

    print("\n" + "=" * 70)
    print("NEXT STEP:")
    print("=" * 70)
    print("Run the upload script again:")
    print("  python3 blogger_upload.py")
    print("\nThis will now upload all {} matched posts/files!".format(len(matches)))

if __name__ == '__main__':
    main()
