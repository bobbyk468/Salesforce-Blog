#!/usr/bin/env python3
"""
Blogger Auto-Upload Script
Automatically updates all 120 existing posts + creates new pages on salesforcesamples.blogspot.com

SETUP (one-time):
1. Go to https://console.cloud.google.com/
2. Create a new project (or select existing)
3. Go to "APIs & Services" → "Library" → search "Blogger API v3" → Enable
4. Go to "APIs & Services" → "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
5. Choose "Desktop app" → name it anything → click Create
6. Click the download icon (⬇) → save as 'credentials.json' in this folder
7. Run: python3 blogger_upload.py

The script will open your browser once for Google login, then run automatically.
"""

import os, json, re, sys, time
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ROOT_DIR = Path(__file__).parent
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
# Use the local post_file_map.json in the project root so the script
# works consistently without relying on a temporary /tmp path.
MAP_FILE = ROOT_DIR / 'post_file_map.json'

BLOG_ID = '2970751047681084253'

# New pages to CREATE (don't exist in Blogger yet)
NEW_PAGES = [
    {
        'file': ROOT_DIR / 'about-salesforce-certifications-guide.html',
        'title': 'About KrishnaMohan – Salesforce Certifications Guide',
        'url_slug': 'about'
    },
    {
        'file': ROOT_DIR / 'salesforce-certification-for-beginners.html',
        'title': 'Which Salesforce Certification Should I Get First? (2025 Beginner Guide)',
        'url_slug': 'salesforce-certification-for-beginners'
    },
    {
        'file': ROOT_DIR / 'salesforce-certification-study-time.html',
        'title': 'How Long Does It Take to Get a Salesforce Certification? (2025 Data)',
        'url_slug': 'salesforce-certification-study-time'
    },
    {
        'file': ROOT_DIR / 'salesforce-certification-retake-policy.html',
        'title': 'Salesforce Certification Failed: Retake Policy & Recovery Plan (2025)',
        'url_slug': 'salesforce-certification-retake-policy'
    },
    {
        'file': ROOT_DIR / 'salesforce-certification-glossary.html',
        'title': 'Salesforce Certification Glossary 2025: 60+ Key Terms Defined',
        'url_slug': 'salesforce-certification-glossary'
    },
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
                print("Please follow the setup instructions at the top of this script.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return build('blogger', 'v3', credentials=creds)


def extract_body_content(fpath):
    """Extract the full HTML content suitable for Blogger (everything in <body>)."""
    content = open(fpath, encoding='utf-8').read()
    # Extract body content
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.IGNORECASE)
    if body_m:
        body = body_m.group(1).strip()
    else:
        body = content  # fallback

    # Extract all <style> blocks from <head> to include in body
    styles = re.findall(r'<style[^>]*>[\s\S]*?</style>', content, re.IGNORECASE)
    style_block = '\n'.join(styles) if styles else ''

    # Combine styles + body
    return style_block + '\n' + body


def update_post(service, post_id, title, content, retries=3):
    """Update an existing Blogger post."""
    for attempt in range(retries):
        try:
            result = service.posts().update(
                blogId=BLOG_ID,
                postId=post_id,
                body={'title': title, 'content': content},
                publish=True
            ).execute()
            return result
        except Exception as e:
            if attempt < retries - 1:
                print(f"  Retry {attempt+1} after error: {e}")
                time.sleep(2 ** attempt)
            else:
                raise


def create_page(service, title, content, retries=3):
    """Create a new Blogger page."""
    for attempt in range(retries):
        try:
            result = service.pages().insert(
                blogId=BLOG_ID,
                body={'title': title, 'content': content},
                isDraft=False
            ).execute()
            return result
        except Exception as e:
            if attempt < retries - 1:
                print(f"  Retry {attempt+1} after error: {e}")
                time.sleep(2 ** attempt)
            else:
                raise


def create_post(service, title, content, retries=3):
    """Create a new Blogger blog post."""
    for attempt in range(retries):
        try:
            result = service.posts().insert(
                blogId=BLOG_ID,
                body={'title': title, 'content': content},
                isDraft=False
            ).execute()
            return result
        except Exception as e:
            if attempt < retries - 1:
                print(f"  Retry {attempt+1} after error: {e}")
                time.sleep(2 ** attempt)
            else:
                raise


def extract_title_from_file(fpath):
    """Extract title from HTML file."""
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


def main():
    print("=" * 60)
    print("Salesforce Certifications Guide — Blogger Upload")
    print("=" * 60)

    # Load match map
    if not MAP_FILE.exists():
        print(f"ERROR: Match map not found at {MAP_FILE}")
        sys.exit(1)

    map_data = json.load(open(MAP_FILE))
    matches = map_data['matches']
    print(f"\nLoaded {len(matches)} post-to-file matches")

    # Authenticate
    print("\nAuthenticating with Google...")
    service = get_service()
    print("✅ Authenticated successfully")

    # -------------------------------------------------------
    # STEP 1: Update existing posts
    # -------------------------------------------------------
    print(f"\n{'='*60}")
    print(f"STEP 1: Updating {len(matches)} existing posts")
    print(f"{'='*60}")

    updated = 0
    errors = []

    for i, match in enumerate(matches, 1):
        fpath = BLOG_DIR / match['file']
        if not fpath.exists():
            print(f"  [{i}/{len(matches)}] ⚠️  File not found: {match['file']}")
            continue

        # Get post title from file
        content_html = open(fpath, encoding='utf-8').read()
        title_m = re.search(r'<meta property="og:title" content="([^"]*)"', content_html)
        h1_m = re.search(r'<h1[^>]*class="cert-h1"[^>]*>(.*?)</h1>', content_html, re.DOTALL)
        post_title = title_m.group(1) if title_m else re.sub(r'<[^>]+>', '', h1_m.group(1) if h1_m else match['post_title'])

        print(f"  [{i}/{len(matches)}] Updating: {post_title[:55]}...", end='', flush=True)

        try:
            body = extract_body_content(fpath)
            update_post(service, match['post_id'], post_title, body)
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            errors.append({'post_id': match['post_id'], 'title': post_title, 'error': str(e)})

        # Rate limit: Blogger API allows ~100 requests/100 seconds
        if i % 10 == 0:
            print(f"  [Pausing 5s to respect rate limits...]")
            time.sleep(5)
        else:
            time.sleep(0.6)

    print(f"\n✅ Updated: {updated}/{len(matches)} posts")
    if errors:
        print(f"❌ Errors: {len(errors)}")
        for e in errors:
            print(f"   {e['title'][:50]}: {e['error']}")

    # -------------------------------------------------------
    # STEP 2: Create new blog posts from unmatched files
    # -------------------------------------------------------
    print(f"\n{'='*60}")
    print("STEP 2: Creating new blog posts from unmatched files")
    print(f"{'='*60}")

    # Get list of matched files
    matched_files = {match['file'] for match in matches}

    # Find all HTML files in generated-pages (excluding backups)
    all_files = [f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup')]
    unmatched_files = [f for f in all_files if f.name not in matched_files]

    print(f"Found {len(unmatched_files)} unmatched files to upload")

    posts_created = 0
    post_errors = []
    new_matches = []

    for i, fpath in enumerate(sorted(unmatched_files), 1):
        title = extract_title_from_file(fpath)
        if not title:
            print(f"  [{i}/{len(unmatched_files)}] ⚠️  Could not extract title from {fpath.name}")
            continue

        print(f"  [{i}/{len(unmatched_files)}] Creating: {title[:55]}...", end='', flush=True)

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
        except Exception as e:
            print(f" ❌ {e}")
            post_errors.append({'file': fpath.name, 'title': title, 'error': str(e)})

        # Rate limit
        time.sleep(0.6)

    # Update post_file_map.json with new posts
    if new_matches:
        map_data['matches'].extend(new_matches)
        map_data['total_matches'] = len(map_data['matches'])
        with open(MAP_FILE, 'w') as f:
            json.dump(map_data, f, indent=2)
        print(f"\n✅ Updated post_file_map.json with {len(new_matches)} new posts")

    print(f"✅ Posts created: {posts_created}/{len(unmatched_files)}")
    if post_errors:
        print(f"❌ Errors: {len(post_errors)}")
        for e in post_errors[:5]:
            print(f"   {e['title'][:50]}: {e['error']}")

    # -------------------------------------------------------
    # STEP 3: Create new pages
    # -------------------------------------------------------
    print(f"\n{'='*60}")
    print(f"STEP 3: Creating {len(NEW_PAGES)} new pages")
    print(f"{'='*60}")

    # First, get existing pages to avoid duplicates
    try:
        existing_pages = service.pages().list(blogId=BLOG_ID).execute()
        existing_titles = {p['title'] for p in existing_pages.get('items', [])}
        print(f"Found {len(existing_titles)} existing pages")
    except Exception as e:
        print(f"Could not list pages: {e}")
        existing_titles = set()

    pages_created = 0
    for page in NEW_PAGES:
        fpath = page['file']
        if not Path(fpath).exists():
            print(f"  ⚠️  File not found: {fpath}")
            continue

        if page['title'] in existing_titles:
            print(f"  ⏭️  Already exists: {page['title'][:50]}")
            continue

        print(f"  Creating: {page['title'][:55]}...", end='', flush=True)
        try:
            body = extract_body_content(fpath)
            result = create_page(service, page['title'], body)
            print(f" ✅ → {result.get('url', 'created')}")
            pages_created += 1
        except Exception as e:
            print(f" ❌ {e}")
        time.sleep(1)

    # -------------------------------------------------------
    # STEP 4: Update existing index + salary pages
    # -------------------------------------------------------
    print(f"\n{'='*60}")
    print("STEP 4: Updating certifications index page")
    print(f"{'='*60}")

    # The certifications index is deployed as a blog POST (post #102 in STEP 1),
    # not as a Blogger Page, so no Page update is needed here.
    print("  (Index is a blog post — already updated in STEP 1, skipping)")

    # -------------------------------------------------------
    # Summary
    # -------------------------------------------------------
    print(f"\n{'='*60}")
    print("UPLOAD COMPLETE")
    print(f"{'='*60}")
    print(f"✅ Posts updated: {updated}")
    print(f"✅ Posts created: {posts_created}")
    print(f"✅ Pages created: {pages_created}")
    print(f"❌ Errors: {len(errors) + len(post_errors)}")
    print()
    print("Next steps:")
    print("1. Visit https://salesforcesamples.blogspot.com to verify")
    print("2. Check Google Search Console for indexing status")
    print("3. Submit sitemap: https://salesforcesamples.blogspot.com/sitemap.xml")

if __name__ == '__main__':
    main()
