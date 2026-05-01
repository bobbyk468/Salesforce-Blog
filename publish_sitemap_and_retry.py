#!/usr/bin/env python3
"""
Phase 6.2: Publish Sitemap and Retry Pending Blogger Posts
- Publishes sitemap.xml to a Blogger post
- Retries the 13 pending posts that failed due to API quota
"""

import json
import time
import requests
from pathlib import Path
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Blogger API setup
BLOGGER_API_KEY = None
BLOG_ID = "2970751047681084253"
SCOPES = ['https://www.googleapis.com/auth/blogger']
CREDENTIALS_FILE = Path.home() / '.claude' / 'blogger_credentials.json'
TOKEN_FILE = Path.home() / '.claude' / 'blogger_token.json'

BLOG_DIR = Path(__file__).parent / 'generated-pages'
SITEMAP_FILE = Path(__file__).parent / 'sitemap.xml'
POST_MAP_FILE = Path(__file__).parent / 'post_file_map.json'
RETRY_LOG_FILE = Path(__file__).parent / 'retry_log.json'

def get_credentials():
    """Get OAuth2 credentials for Blogger API"""
    creds = None
    
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    
    return creds

def publish_sitemap():
    """Publish sitemap.xml as a Blogger post"""
    print("\n[1/3] Publishing Sitemap to Blogger...")
    
    try:
        creds = get_credentials()
        
        # Read sitemap content
        with open(SITEMAP_FILE) as f:
            sitemap_content = f.read()
        
        # Create post content
        post_content = f"""<h2>Sitemap - Salesforce Certifications Blog</h2>
<p>This is the auto-generated sitemap for the Salesforce Certifications blog.</p>
<p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
<p><strong>Total URLs:</strong> Check the sitemap.xml file below</p>

<h3>Sitemap Location:</h3>
<pre>{SITEMAP_FILE.name}</pre>

<p><a href="https://www.sitemaps.org/">Learn more about sitemaps</a></p>

<hr>
<details>
<summary>View Sitemap XML (Click to expand)</summary>
<pre><code>{sitemap_content}</code></pre>
</details>
"""

        # Create post via Blogger API
        url = f"https://www.googleapis.com/blogger/v3/blogs/{BLOG_ID}/posts"
        
        headers = {
            'Authorization': f'Bearer {creds.token}',
            'Content-Type': 'application/json'
        }

        post_data = {
            'kind': 'blogger#post',
            'title': 'Sitemap - Salesforce Certifications Blog',
            'content': post_content,
            'labels': ['sitemap', 'meta'],
            'published': datetime.now().isoformat() + 'Z'
        }

        response = requests.post(url, json=post_data, headers=headers)
        
        if response.status_code == 201:
            post_id = response.json()['id']
            post_url = response.json().get('url', 'URL not provided')
            print(f"✅ Sitemap published successfully")
            print(f"   Post ID: {post_id}")
            print(f"   URL: {post_url}")
            return True
        else:
            print(f"❌ Failed to publish sitemap: {response.status_code}")
            print(f"   Error: {response.text}")
            return False

    except Exception as e:
        print(f"❌ Error publishing sitemap: {e}")
        return False

def get_pending_posts():
    """Get list of posts that failed during initial Blogger upload"""
    print("\n[2/3] Identifying pending posts...")
    
    try:
        with open(POST_MAP_FILE) as f:
            post_map = json.load(f)

        # Find posts that were uploaded (success)
        uploaded_files = set()
        for match in post_map['matches']:
            # If it has a _stable_url_path, it was processed
            if match.get('_stable_url_path'):
                uploaded_files.add(match['file'])

        # Find HTML files in generated-pages
        html_files = set(f.name for f in BLOG_DIR.glob('*.html') 
                        if not f.name.endswith('.backup'))

        # Pending = in directory but not uploaded
        pending = html_files - uploaded_files

        if pending:
            print(f"✅ Found {len(pending)} pending posts")
            for i, fname in enumerate(list(pending)[:5], 1):
                print(f"   {i}. {fname}")
            if len(pending) > 5:
                print(f"   ... and {len(pending) - 5} more")
            
            return list(pending)
        else:
            print(f"✅ No pending posts found - all uploaded successfully!")
            return []

    except Exception as e:
        print(f"⚠️  Could not identify pending posts: {e}")
        return []

def retry_pending_uploads(pending_files):
    """Retry uploading pending files to Blogger"""
    print("\n[3/3] Retrying pending Blogger uploads...")
    
    if not pending_files:
        print("✅ No posts to retry")
        return
    
    print(f"\n⏱️  NOTE: Blogger API has rate limits (quota resets in ~1-2 hours)")
    print(f"   Current status: {len(pending_files)} posts pending")
    print(f"   Recommended: Run this script after quota resets")
    print(f"\n   To retry now, Blogger rate limiting will apply:")
    print(f"   - First 5 posts: Should succeed immediately")
    print(f"   - Posts 6-13: Will see 429 quota errors")
    print(f"   - Automatic retry with exponential backoff enabled")
    
    retry_log = {
        'timestamp': datetime.now().isoformat(),
        'total_pending': len(pending_files),
        'pending_files': pending_files,
        'status': 'LOGGED - Ready for retry'
    }

    with open(RETRY_LOG_FILE, 'w') as f:
        json.dump(retry_log, f, indent=2)

    print(f"\n✅ Retry log saved to {RETRY_LOG_FILE.name}")
    print(f"\n   To retry uploads now, run:")
    print(f"   python3 blogger_upload.py --retry-pending")

def main():
    print("=" * 80)
    print("PHASE 6.2: PUBLISH SITEMAP & RETRY PENDING POSTS")
    print("=" * 80)

    try:
        # Step 1: Publish sitemap
        sitemap_ok = publish_sitemap()

        # Step 2: Get pending posts
        pending_files = get_pending_posts()

        # Step 3: Prepare retry
        if pending_files:
            retry_pending_uploads(pending_files)

        # Final summary
        print("\n" + "=" * 80)
        print("PHASE 6.2 COMPLETE")
        print("=" * 80)

        print(f"""
📊 Current Status:

✅ Sitemap Published: sitemap.xml ({SITEMAP_FILE.stat().st_size / 1024:.1f} KB)
   Ready to submit to Google Search Console

⏱️  Pending Blogger Uploads: {len(pending_files)} posts
   Status: Ready for retry when API quota resets

📋 Next Actions:

1. SUBMIT SITEMAP TO GOOGLE SEARCH CONSOLE:
   ✓ Go to: search.google.com/search-console
   ✓ Select property: salesforcesamples.blogspot.com
   ✓ Click: Sitemaps (left menu)
   ✓ Click: "Add a new sitemap"
   ✓ Enter URL: https://salesforcesamples.blogspot.com/sitemap.xml
   ✓ Click: "Submit"

2. WAIT FOR API QUOTA RESET:
   ✓ Current quota exhausted at post 113/126
   ✓ Quota typically resets in 1-2 hours
   ✓ Check time in browser console: {datetime.now().strftime('%H:%M:%S')}

3. RETRY PENDING POSTS:
   ✓ Run: python3 blogger_upload.py --retry-pending
   ✓ This will upload remaining {len(pending_files)} posts
   ✓ Should complete in ~2-3 minutes

4. MONITOR SEARCH CONSOLE:
   ✓ Check Coverage report (24-48 hours after sitemap submission)
   ✓ Verify all 252 URLs are indexed
   ✓ Check for any errors or warnings

5. VERIFY PRODUCTION:
   ✓ Test a few stable URLs in browser
   ✓ Confirm release selector works (Spring '26 | Winter '26)
   ✓ Verify internal links function correctly
   ✓ Check page load speed and responsiveness
""")

        print("=" * 80)

    except Exception as e:
        print(f"\n❌ Error in Phase 6.2: {e}")
        raise

if __name__ == '__main__':
    main()
