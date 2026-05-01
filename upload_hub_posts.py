#!/usr/bin/env python3
"""
upload_hub_posts.py
Auto-discovers all Blogger post IDs by listing posts from the API,
matches them to local HTML files in generated-pages/ by title,
then updates each matching post with the corrected content.

Run: python3 upload_hub_posts.py
"""

import os, re, sys, time, json
from pathlib import Path
from difflib import SequenceMatcher

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / 'generated-pages'
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'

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
                print("Please follow the setup instructions in blogger_upload.py.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)


def extract_title(fpath):
    """Extract the post title from an HTML file."""
    content = open(fpath, encoding='utf-8').read()
    # Try og:title meta tag first
    m = re.search(r'<meta property="og:title" content="([^"]*)"', content)
    if m:
        return m.group(1).strip()
    # Try <title> tag
    m = re.search(r'<title>([^<]*)</title>', content, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    # Try h1 with cert-h1 class
    m = re.search(r'<h1[^>]*class="cert-h1"[^>]*>(.*?)</h1>', content, re.DOTALL)
    if m:
        return re.sub(r'<[^>]+>', '', m.group(1)).strip()
    return fpath.stem


def extract_body_content(fpath):
    """Extract the full HTML content suitable for Blogger (body + styles)."""
    content = open(fpath, encoding='utf-8').read()
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.IGNORECASE)
    if body_m:
        body = body_m.group(1).strip()
    else:
        body = content

    styles = re.findall(r'<style[^>]*>[\s\S]*?</style>', content, re.IGNORECASE)
    style_block = '\n'.join(styles) if styles else ''

    return style_block + '\n' + body


def similarity(a, b):
    """Return similarity ratio between two strings (case-insensitive)."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def normalize_title(title):
    """Normalize title for comparison."""
    # Remove common suffixes/prefixes that differ between local and live
    title = re.sub(r'\s*\|\s*.*$', '', title)  # strip " | Site Name"
    title = re.sub(r'\s*[-–]\s*Salesforce.*$', '', title, flags=re.IGNORECASE)
    return title.strip().lower()


def get_all_posts(service):
    """Fetch all posts from the blog (handles pagination)."""
    posts = []
    page_token = None
    print("  Fetching posts list from Blogger API...", end='', flush=True)
    while True:
        kwargs = dict(blogId=BLOG_ID, maxResults=500, status='LIVE', fetchBodies=False)
        if page_token:
            kwargs['pageToken'] = page_token
        result = service.posts().list(**kwargs).execute()
        batch = result.get('items', [])
        posts.extend(batch)
        page_token = result.get('nextPageToken')
        if not page_token:
            break
    print(f" {len(posts)} posts found.")
    return posts


def main():
    print("=" * 60)
    print("Salesforce Blog — Hub Posts Upload (Auto-Discovery)")
    print("=" * 60)

    # Collect all local HTML files
    local_files = sorted(BLOG_DIR.glob("*.html"))
    print(f"\nLocal files in generated-pages/: {len(local_files)}")

    # Build local file → title map
    print("Reading titles from local files...")
    local_map = {}  # filename → title
    for f in local_files:
        title = extract_title(f)
        local_map[f.name] = title

    # Authenticate
    print("\nAuthenticating with Google...")
    service = get_service()
    print("✅ Authenticated")

    # Fetch all Blogger posts
    print("\nFetching all posts from Blogger...")
    blog_posts = get_all_posts(service)

    # Build post title → post_id map
    post_title_map = {}  # normalized_title → (post_id, original_title, url)
    for p in blog_posts:
        norm = normalize_title(p.get('title', ''))
        post_title_map[norm] = {
            'id': p['id'],
            'title': p.get('title', ''),
            'url': p.get('url', '')
        }

    print(f"\nMatching {len(local_files)} local files to {len(blog_posts)} blog posts...")

    # Match local files to blog posts
    matched = []
    unmatched = []
    SIMILARITY_THRESHOLD = 0.90

    for fname, local_title in local_map.items():
        norm_local = normalize_title(local_title)

        # Try exact match first
        if norm_local in post_title_map:
            matched.append({
                'file': fname,
                'local_title': local_title,
                'post_id': post_title_map[norm_local]['id'],
                'post_title': post_title_map[norm_local]['title'],
                'post_url': post_title_map[norm_local]['url'],
                'match_score': 1.0
            })
            continue

        # Try fuzzy match
        best_score = 0
        best_post = None
        for norm_post, post_data in post_title_map.items():
            score = similarity(norm_local, norm_post)
            if score > best_score:
                best_score = score
                best_post = post_data

        if best_score >= SIMILARITY_THRESHOLD:
            matched.append({
                'file': fname,
                'local_title': local_title,
                'post_id': best_post['id'],
                'post_title': best_post['title'],
                'post_url': best_post['url'],
                'match_score': best_score
            })
        else:
            unmatched.append({
                'file': fname,
                'local_title': local_title,
                'best_score': best_score,
                'best_match': best_post['title'] if best_post else 'none'
            })

    print(f"\n✅ Matched: {len(matched)} files")
    print(f"❓ Unmatched: {len(unmatched)} files")

    # Show unmatched
    if unmatched:
        print("\nUnmatched files (will be skipped):")
        for u in unmatched:
            print(f"  [{u['best_score']:.2f}] {u['file']}")
            print(f"         Local:  {u['local_title'][:70]}")
            print(f"         Closest: {u['best_match'][:70]}")

    # Show low-confidence matches (0.90-0.95)
    low_conf = [m for m in matched if m['match_score'] < 0.95]
    if low_conf:
        print(f"\nLow-confidence matches (verify these look correct):")
        for m in low_conf:
            print(f"  [{m['match_score']:.2f}] {m['file']}")
            print(f"         Local:  {m['local_title'][:70]}")
            print(f"         Post:   {m['post_title'][:70]}")

    print(f"\nReady to update {len(matched)} posts. Proceeding automatically...")

    # Update posts
    print(f"\n{'='*60}")
    print(f"Updating {len(matched)} posts...")
    print(f"{'='*60}")

    updated = 0
    errors = []

    for i, m in enumerate(matched, 1):
        fpath = BLOG_DIR / m['file']
        print(f"  [{i}/{len(matched)}] {m['post_title'][:55]}...", end='', flush=True)

        try:
            body = extract_body_content(fpath)
            # Retry up to 3 times
            for attempt in range(3):
                try:
                    service.posts().update(
                        blogId=BLOG_ID,
                        postId=m['post_id'],
                        body={'title': m['post_title'], 'content': body},
                        publish=True
                    ).execute()
                    break
                except Exception as e:
                    if attempt < 2:
                        time.sleep(2 ** attempt)
                    else:
                        raise
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            errors.append({'file': m['file'], 'title': m['post_title'], 'error': str(e)})

        # Rate limit: ~100 requests/100 seconds
        if i % 10 == 0:
            print(f"  [Pausing 5s for rate limit...]")
            time.sleep(5)
        else:
            time.sleep(0.6)

    # Summary
    print(f"\n{'='*60}")
    print("DONE")
    print(f"{'='*60}")
    print(f"✅ Updated: {updated}/{len(matched)}")
    if errors:
        print(f"❌ Errors: {len(errors)}")
        for e in errors:
            print(f"   {e['title'][:55]}: {e['error']}")

    # Save match map for future use
    map_out = ROOT_DIR / 'post_file_map.json'
    with open(map_out, 'w') as f:
        json.dump({'matches': matched, 'unmatched': unmatched}, f, indent=2)
    print(f"\n💾 Match map saved to: {map_out}")
    print("\nNext: verify the posts at salesforcesamples.blogspot.com")


if __name__ == '__main__':
    main()
