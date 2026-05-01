#!/usr/bin/env python3
"""
Test Blogger Upload - Push First 10 Pages
Tests if we can push changes to Blogger with a small batch (10 pages)
"""

import json
import time
import requests
from pathlib import Path
from datetime import datetime

BLOG_ID = "2970751047681084253"
BLOG_DIR = Path(__file__).parent / 'generated-pages'
POST_MAP_FILE = Path(__file__).parent / 'post_file_map.json'

def get_oauth_token():
    """Get fresh OAuth token from browser"""
    print("\n🔐 Getting OAuth token...")
    print("A browser window will open. Please authenticate with your Google account.")
    print("After authentication, copy the access token from the console if needed.")
    
    # For this test, we'll try to use cached token
    token_file = Path.home() / '.claude' / 'blogger_token.json'
    
    if token_file.exists():
        try:
            with open(token_file) as f:
                token_data = json.load(f)
                token = token_data.get('access_token')
                if token:
                    print(f"✅ Using cached OAuth token")
                    return token
        except:
            pass
    
    print("❌ No cached OAuth token found")
    print("   Please authenticate at: https://accounts.google.com/")
    return None

def upload_post_to_blogger(file_path, post_title, post_url, post_id, token):
    """Upload a single post to Blogger"""
    try:
        # Read HTML content
        with open(file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()

        # Extract body content
        import re
        body_match = re.search(r'<body[^>]*>(.*?)</body>', html_content, re.IGNORECASE | re.DOTALL)
        body_content = body_match.group(1) if body_match else html_content

        # Prepare API request
        url = f"https://www.googleapis.com/blogger/v3/blogs/{BLOG_ID}/posts/{post_id}"
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        post_data = {
            'kind': 'blogger#post',
            'id': post_id,
            'title': post_title,
            'content': body_content,
            'published': datetime.now().isoformat() + 'Z',
            'updated': datetime.now().isoformat() + 'Z'
        }

        response = requests.put(url, json=post_data, headers=headers, timeout=10)

        if response.status_code == 200:
            return True, "Updated successfully"
        elif response.status_code == 429:
            return False, "Rate limited (429 - quota exhausted)"
        elif response.status_code == 401:
            return False, "Unauthorized (401 - token invalid)"
        else:
            return False, f"Error {response.status_code}: {response.text[:100]}"

    except requests.Timeout:
        return False, "Request timeout"
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 80)
    print("BLOGGER UPLOAD TEST - FIRST 10 PAGES")
    print("=" * 80)

    # Get token
    token = get_oauth_token()
    if not token:
        print("\n❌ Cannot proceed without OAuth token")
        print("   Please run: python3 blogger_auth.py")
        return

    # Load post map
    print("\n[1/3] Loading post file map...")
    with open(POST_MAP_FILE) as f:
        post_map = json.load(f)

    total_posts = len(post_map['matches'])
    print(f"✅ Loaded {total_posts} posts from post_file_map.json")

    # Get first 10 posts
    print("\n[2/3] Preparing first 10 pages for upload...")
    test_posts = post_map['matches'][:10]
    print(f"✅ Will test with {len(test_posts)} pages:")
    
    for i, match in enumerate(test_posts, 1):
        print(f"   {i:2d}. {match['file'][:60]}")

    # Upload posts
    print("\n[3/3] Uploading to Blogger...")
    print("=" * 80)

    successful = 0
    failed = 0
    errors = []

    for i, match in enumerate(test_posts, 1):
        file_name = match['file']
        post_title = match['local_title'] or match['post_title']
        post_id = match['post_id']
        post_url = match['post_url']

        file_path = BLOG_DIR / file_name

        if not file_path.exists():
            print(f"\n[{i:2d}/10] ❌ {file_name[:45]} - File not found")
            failed += 1
            errors.append((file_name, "File not found"))
            continue

        # Attempt upload
        success, message = upload_post_to_blogger(file_path, post_title, post_url, post_id, token)

        if success:
            print(f"[{i:2d}/10] ✅ {file_name[:45]} - {message}")
            successful += 1
        else:
            print(f"[{i:2d}/10] ❌ {file_name[:45]} - {message}")
            failed += 1
            errors.append((file_name, message))

            # If rate limited, stop and wait
            if "429" in message or "Rate limited" in message:
                print(f"\n⏱️  API quota exhausted after {successful} successful uploads")
                print(f"   Remaining: {len(test_posts) - i} posts")
                print(f"   Quota will reset in ~1-2 hours")
                print(f"   You can retry remaining posts after quota reset")
                break

        # Add slight delay between requests
        if i < len(test_posts):
            time.sleep(0.5)

    # Summary
    print("\n" + "=" * 80)
    print("TEST UPLOAD SUMMARY")
    print("=" * 80)

    print(f"\n📊 Results:")
    print(f"   ✅ Successful: {successful}/10")
    print(f"   ❌ Failed:    {failed}/10")

    if errors:
        print(f"\n⚠️  Errors encountered:")
        for file_name, error in errors[:5]:
            print(f"   • {file_name[:50]}: {error}")
        if len(errors) > 5:
            print(f"   ... and {len(errors) - 5} more")

    print("\n" + "=" * 80)
    
    if successful > 0:
        print(f"✅ TEST SUCCESSFUL - {successful} pages uploaded to Blogger")
        print(f"\n🎯 Next Steps:")
        print(f"   1. Check Blogger to verify posts were updated")
        print(f"   2. If quota not exhausted, can push more pages")
        print(f"   3. If quota exhausted, wait for reset (~1-2 hours)")
        print(f"   4. Run: python3 blogger_upload.py --retry-pending")
    else:
        print(f"⚠️  TEST FAILED - No posts uploaded")
        if any("429" in err[1] for err in errors):
            print(f"   Reason: API quota exhausted")
            print(f"   Wait ~1-2 hours for quota reset, then retry")
        elif any("401" in err[1] for err in errors):
            print(f"   Reason: OAuth token invalid")
            print(f"   Run: python3 blogger_auth.py")

if __name__ == '__main__':
    main()
