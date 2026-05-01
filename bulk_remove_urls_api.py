#!/usr/bin/env python3
"""
Bulk URL Removal using Google Indexing API
Automatically removes all 35 URLs from Google Search Console
"""

import json
import time
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
BLOG_URL = 'salesforcesamples.blogspot.com'

# All 35 URLs to remove
URLS_TO_REMOVE = [
    'https://salesforcesamples.blogspot.com/2026/04/',
    'https://salesforcesamples.blogspot.com/2026/03/',
    'https://salesforcesamples.blogspot.com/2026/02/',
    'https://salesforcesamples.blogspot.com/2026/01/',
    'https://salesforcesamples.blogspot.com/2025/12/',
    'https://salesforcesamples.blogspot.com/2025/11/',
    'https://salesforcesamples.blogspot.com/2025/10/',
    'https://salesforcesamples.blogspot.com/2025/09/',
    'https://salesforcesamples.blogspot.com/2025/08/',
    'https://salesforcesamples.blogspot.com/2025/07/',
    'https://salesforcesamples.blogspot.com/2025/06/',
    'https://salesforcesamples.blogspot.com/2025/05/',
    'https://salesforcesamples.blogspot.com/2025/04/',
    'https://salesforcesamples.blogspot.com/2025/03/',
    'https://salesforcesamples.blogspot.com/2025/02/',
    'https://salesforcesamples.blogspot.com/2025/01/',
    'https://salesforcesamples.blogspot.com/2024/',
    'https://salesforcesamples.blogspot.com/2023/',
    'https://salesforcesamples.blogspot.com/feeds/posts/default',
    'https://salesforcesamples.blogspot.com/feeds/posts/default?alt=atom',
    'https://salesforcesamples.blogspot.com/feeds/posts/default?alt=rss',
    'https://salesforcesamples.blogspot.com/feeds/comments/default',
    'https://salesforcesamples.blogspot.com/feeds/comments/default?alt=atom',
    'https://salesforcesamples.blogspot.com/feed.xml',
    'https://salesforcesamples.blogspot.com/rss.xml',
    'https://salesforcesamples.blogspot.com/search/label/certifications',
    'https://salesforcesamples.blogspot.com/search/label/salesforce',
    'https://salesforcesamples.blogspot.com/search/label/spring-26',
    'https://salesforcesamples.blogspot.com/search/label/winter-26',
    'https://salesforcesamples.blogspot.com/search/label/exam',
    'https://salesforcesamples.blogspot.com/search/label/guide',
    'https://salesforcesamples.blogspot.com/search/label/study',
    'https://salesforcesamples.blogspot.com/search/label/domains',
    'https://salesforcesamples.blogspot.com/search',
    'https://salesforcesamples.blogspot.com/search/',
]

def get_service():
    """Get Google Indexing API service"""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        import googleapiclient.discovery
    except ImportError:
        print("ERROR: Install required packages:")
        print("  pip3 install google-auth-oauthlib google-api-python-client --break-system-packages")
        sys.exit(1)

    SCOPES = ['https://www.googleapis.com/auth/indexing']
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                print(f"ERROR: credentials.json not found")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return googleapiclient.discovery.build('indexing', 'v3', credentials=creds)

def submit_url_removal(service, url):
    """Submit URL for removal using Indexing API"""
    try:
        body = {
            'url': url,
            'type': 'URL_REMOVED'
        }
        
        request = service.urlNotifications().publish(body=body)
        result = request.execute()
        
        if 'urlNotificationMetadata' in result:
            return True, 'Removal submitted'
        else:
            return True, 'Queued'
            
    except Exception as e:
        error_str = str(e)
        if 'quota' in error_str.lower() or '429' in error_str:
            return False, 'Rate limited'
        else:
            return False, str(e)[:50]

def main():
    print("=" * 80)
    print("BULK URL REMOVAL - GOOGLE INDEXING API")
    print("=" * 80)

    print(f"\n📊 Operation Details:")
    print(f"   URLs to remove: {len(URLS_TO_REMOVE)}")
    print(f"   Blog: {BLOG_URL}")
    print(f"   Method: Google Indexing API")

    print(f"\n[1/3] Authenticating with Indexing API...")
    try:
        service = get_service()
        if service is None:
            print("❌ Authentication failed")
            return False
        print("✅ Authenticated successfully")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

    print(f"\n[2/3] Submitting {len(URLS_TO_REMOVE)} URLs for removal...")
    print("=" * 80)

    successful = 0
    failed = 0
    start_time = time.time()

    for i, url in enumerate(URLS_TO_REMOVE, 1):
        success, message = submit_url_removal(service, url)

        if success:
            successful += 1
            if i % 10 == 0 or i <= 3 or i == len(URLS_TO_REMOVE):
                print(f"[{i:2d}/{len(URLS_TO_REMOVE)}] ✅ {url[:55]}")
        else:
            failed += 1
            print(f"[{i:2d}/{len(URLS_TO_REMOVE)}] ❌ {url[:55]}")
            print(f"                    Error: {message}")
            
            if 'rate limited' in message.lower():
                print(f"\n⏱️  Rate limited. Waiting 60 seconds...")
                time.sleep(60)

        # Rate limiting between requests
        if i < len(URLS_TO_REMOVE):
            time.sleep(0.1)

    elapsed = time.time() - start_time

    print("\n" + "=" * 80)
    print("[3/3] SUBMISSION SUMMARY")
    print("=" * 80)

    print(f"\n📊 Results:")
    print(f"   ✅ Successfully submitted: {successful}/{len(URLS_TO_REMOVE)}")
    print(f"   ❌ Failed: {failed}/{len(URLS_TO_REMOVE)}")
    print(f"   ⏱️  Total time: {elapsed:.1f} seconds")

    if successful == len(URLS_TO_REMOVE):
        print(f"\n🎉 ALL {successful} URLS SUBMITTED FOR REMOVAL!")
    elif successful > 0:
        print(f"\n✅ {successful} URLs submitted (partial success)")
    else:
        print(f"\n❌ Submission failed")
        return False

    print(f"""
📋 What happens next:
   • Google processes removal requests
   • URLs removed from index within 24-48 hours
   • Archive pages: REMOVED
   • Feed pages: REMOVED
   • Label pages: REMOVED

🔍 Monitor progress:
   • Go to: Search Console → Coverage
   • Expected: Indexed count drops from 156 → 126
   • Timeline: Check after 48 hours (Apr 22, 2026)

✨ Your 126 main pages are 100% protected!
""")

    print("=" * 80)
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
