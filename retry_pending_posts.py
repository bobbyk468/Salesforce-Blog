#!/usr/bin/env python3
"""
Retry Script for Pending Blog Posts
Uploads remaining unmatched files with better rate limiting to avoid quota exhaustion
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
    """Extract the full HTML content suitable for Blogger."""
    content = open(fpath, encoding='utf-8').read()
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.IGNORECASE)
    if body_m:
        body = body_m.group(1).strip()
    else:
        body = content

    styles = re.findall(r'<style[^>]*>[\s\S]*?</style>', content, re.IGNORECASE)
    style_block = '\n'.join(styles) if styles else ''

    return style_block + '\n' + body


def extract_title_from_file(fpath):
    """Extract title from HTML file."""
    try:
        content = open(fpath, encoding='utf-8').read()
        title_m = re.search(r'<meta property="og:title" content="([^"]*)"', content)
        if title_m:
            return title_m.group(1)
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


def create_post(service, title, content, retries=5):
    """Create a new Blogger blog post with exponential backoff."""
    for attempt in range(retries):
        try:
            result = service.posts().insert(
                blogId=BLOG_ID,
                body={'title': title, 'content': content},
                isDraft=False
            ).execute()
            return result
        except Exception as e:
            error_str = str(e)
            if attempt < retries - 1:
                if '429' in error_str:
                    # Rate limit - wait longer
                    wait_time = (2 ** (attempt + 2))  # 4s, 8s, 16s, 32s, 64s
                    print(f"  Rate limited. Waiting {wait_time}s before retry {attempt+1}...", flush=True)
                    time.sleep(wait_time)
                elif '502' in error_str:
                    # Server error - wait and retry
                    wait_time = 10 * (attempt + 1)
                    print(f"  Server error. Waiting {wait_time}s before retry {attempt+1}...", flush=True)
                    time.sleep(wait_time)
                else:
                    # Other errors
                    print(f"  Retry {attempt+1} after error: {error_str[:50]}...", flush=True)
                    time.sleep(2 ** attempt)
            else:
                raise


def main():
    print("=" * 70)
    print("Retrying Pending Blog Posts with Improved Rate Limiting")
    print("=" * 70)

    # Load current post map
    if not MAP_FILE.exists():
        print(f"ERROR: Map file not found at {MAP_FILE}")
        sys.exit(1)

    map_data = json.load(open(MAP_FILE))
    matched_files = {match['file'] for match in map_data['matches']}
    print(f"\nCurrent posts in map: {len(matched_files)}")

    # Find unmatched files
    all_files = [f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup')]
    unmatched_files = [f for f in all_files if f.name not in matched_files]

    print(f"Unmatched files to upload: {len(unmatched_files)}\n")

    # Authenticate
    print("Authenticating with Google...")
    service = get_service()
    print("✅ Authenticated successfully\n")

    # Process files with long delays
    posts_created = 0
    post_errors = []
    new_matches = []

    for i, fpath in enumerate(sorted(unmatched_files), 1):
        title = extract_title_from_file(fpath)
        if not title:
            print(f"  [{i}/{len(unmatched_files)}] ⚠️  Could not extract title from {fpath.name}")
            continue

        print(f"  [{i}/{len(unmatched_files)}] Creating: {title[:60]}...", end='', flush=True)

        try:
            body = extract_body_content(fpath)
            result = create_post(service, title, body)
            print(f" ✅")
            posts_created += 1

            # Save new match
            new_matches.append({
                'file': fpath.name,
                'post_id': result['id'],
                'post_title': result.get('title', title),
                'post_url': result.get('url', ''),
                'local_title': title
            })

            # Update map periodically (every 5 posts)
            if posts_created % 5 == 0:
                map_data['matches'].extend(new_matches)
                map_data['total_matches'] = len(map_data['matches'])
                with open(MAP_FILE, 'w') as f:
                    json.dump(map_data, f, indent=2)
                print(f"    [Checkpoint: {len(map_data['matches'])} total posts, updated map]")
                new_matches = []

        except Exception as e:
            print(f" ❌")
            error_msg = str(e)[:80]
            post_errors.append({'file': fpath.name, 'title': title, 'error': error_msg})
            print(f"    Error: {error_msg}")

        # Wait longer between requests to avoid rate limiting
        # Increase wait time as we go to stay ahead of quota
        wait_time = 2 + (i // 10)  # 2s initially, increases gradually
        print(f"  [Waiting {wait_time}s]", end='\r', flush=True)
        time.sleep(wait_time)

    # Save any remaining new matches
    if new_matches:
        map_data['matches'].extend(new_matches)
        map_data['total_matches'] = len(map_data['matches'])
        with open(MAP_FILE, 'w') as f:
            json.dump(map_data, f, indent=2)
        print(f"\n✅ Updated post_file_map.json with {len(new_matches)} final posts")

    # Summary
    print(f"\n{'='*70}")
    print("RETRY COMPLETE")
    print(f"{'='*70}")
    print(f"✅ Posts created: {posts_created}/{len(unmatched_files)}")
    print(f"❌ Errors: {len(post_errors)}")
    print(f"📊 Total posts in map: {len(map_data['matches'])}")

    if post_errors:
        print(f"\nFailed posts (first 10):")
        for e in post_errors[:10]:
            print(f"   • {e['title'][:55]}: {e['error'][:40]}")

    print()
    print("Next steps:")
    print("1. If there are still errors, check the Blogger API quota status")
    print("2. Visit https://salesforcesamples.blogspot.com to verify posts")
    print("3. Submit sitemap: https://salesforcesamples.blogspot.com/sitemap.xml")


if __name__ == '__main__':
    main()
