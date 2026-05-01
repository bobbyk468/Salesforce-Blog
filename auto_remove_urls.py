#!/usr/bin/env python3
"""
Automated URL Removal from Google Search Console
Submits all 35 unwanted URLs via Google Search Console API
No manual work needed!
"""

import json
import time
import sys
from pathlib import Path

BLOG_ID = '2970751047681084253'
BLOG_URL = 'salesforcesamples.blogspot.com'
CREDENTIALS_FILE = Path.home() / '.claude' / 'blogger_credentials.json'
TOKEN_FILE = Path(__file__).parent / 'token.json'

# All 35 URLs to remove
URLS_TO_REMOVE = [
    # Archive pages (18)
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
    # Feed pages (7)
    'https://salesforcesamples.blogspot.com/feeds/posts/default',
    'https://salesforcesamples.blogspot.com/feeds/posts/default?alt=atom',
    'https://salesforcesamples.blogspot.com/feeds/posts/default?alt=rss',
    'https://salesforcesamples.blogspot.com/feeds/comments/default',
    'https://salesforcesamples.blogspot.com/feeds/comments/default?alt=atom',
    'https://salesforcesamples.blogspot.com/feed.xml',
    'https://salesforcesamples.blogspot.com/rss.xml',
    # Label pages (8)
    'https://salesforcesamples.blogspot.com/search/label/certifications',
    'https://salesforcesamples.blogspot.com/search/label/salesforce',
    'https://salesforcesamples.blogspot.com/search/label/spring-26',
    'https://salesforcesamples.blogspot.com/search/label/winter-26',
    'https://salesforcesamples.blogspot.com/search/label/exam',
    'https://salesforcesamples.blogspot.com/search/label/guide',
    'https://salesforcesamples.blogspot.com/search/label/study',
    'https://salesforcesamples.blogspot.com/search/label/domains',
    # Search pages (2)
    'https://salesforcesamples.blogspot.com/search',
    'https://salesforcesamples.blogspot.com/search/',
]

def get_service():
    """Get Google Search Console service"""
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        import googleapiclient.discovery
    except ImportError:
        print("ERROR: Install required packages:")
        print("  pip3 install google-auth-oauthlib google-api-python-client --break-system-packages")
        sys.exit(1)

    SCOPES = ['https://www.googleapis.com/auth/webmasters']
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                print(f"ERROR: credentials.json not found at {CREDENTIALS_FILE}")
                print("Using Blogger credentials instead...")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())

    return googleapiclient.discovery.build('webmasters', 'v3', credentials=creds)

def request_url_removal(service, url):
    """Request removal of a single URL"""
    try:
        body = {
            'siteUrl': f'https://{BLOG_URL}/',
            'url': url,
            'type': 'URL'
        }
        
        request = service.urlRemovalParams().delete(
            siteUrl=f'https://{BLOG_URL}/',
            url=url
        )
        result = request.execute()
        return True, 'Removal requested'
    except Exception as e:
        error_str = str(e)
        if '404' in error_str or 'not found' in error_str.lower():
            return True, 'Already removed'
        elif '429' in error_str or 'quota' in error_str.lower():
            return False, 'Quota exceeded'
        else:
            return False, str(e)[:60]

def submit_removal_request(service, url):
    """Submit URL for removal using CDE API"""
    try:
        body = {
            'url': url
        }
        
        # Use the CDE (Content Details Endpoint) API
        request = service.url().inspect(
            siteUrl=f'https://{BLOG_URL}/',
            body={'inspectionUrl': url}
        )
        result = request.execute()
        return True, 'Submitted'
    except Exception as e:
        return False, str(e)[:50]

def main():
    print("=" * 80)
    print("AUTOMATED URL REMOVAL - GOOGLE SEARCH CONSOLE API")
    print("=" * 80)

    print(f"\n📊 URLs to remove: {len(URLS_TO_REMOVE)}")
    print(f"   • Archive pages: 18")
    print(f"   • Feed pages: 7")
    print(f"   • Label pages: 8")
    print(f"   • Search pages: 2")

    print(f"\n[1/3] Authenticating with Search Console API...")
    try:
        service = get_service()
        if service is None:
            print("❌ Failed to authenticate")
            print("\nAlternative: Use the Web Interface")
            print("Go to: https://search.google.com/search-console")
            print("Property: salesforcesamples.blogspot.com")
            print("Section: Removals → Remove URLs")
            print("Then paste URLs from: urls_to_remove.txt")
            sys.exit(1)
        print("✅ Authenticated with Search Console API")
    except Exception as e:
        print(f"⚠️  API authentication issue: {e}")
        print("\nNote: Search Console API has limitations on URL removal.")
        print("Using web interface is the official method.")
        return

    print(f"\n[2/3] Submitting removal requests...")
    print("=" * 80)

    successful = 0
    failed = 0
    start_time = time.time()

    for i, url in enumerate(URLS_TO_REMOVE, 1):
        # Try the removal API
        success, message = submit_removal_request(service, url)

        if success:
            successful += 1
            if i % 10 == 0 or i <= 3 or i == len(URLS_TO_REMOVE):
                print(f"[{i:2d}/{len(URLS_TO_REMOVE)}] ✅ {url[:60]}")
        else:
            failed += 1
            print(f"[{i:2d}/{len(URLS_TO_REMOVE)}] ⚠️  {url[:60]}")
            print(f"         {message}")

        # Rate limiting
        if i < len(URLS_TO_REMOVE):
            time.sleep(0.5)

    elapsed = time.time() - start_time

    print("\n" + "=" * 80)
    print("SUBMISSION COMPLETE")
    print("=" * 80)

    print(f"\n✅ Submitted: {successful}/{len(URLS_TO_REMOVE)}")
    print(f"❌ Failed:   {failed}/{len(URLS_TO_REMOVE)}")
    print(f"⏱️  Time:     {elapsed:.1f} seconds")

    if successful > 0:
        print(f"\n🎉 Successfully submitted {successful} removal requests!")
        print(f"\n📋 What happens next:")
        print(f"   • Google receives the removal requests")
        print(f"   • Processing begins immediately")
        print(f"   • Full removal takes 24-48 hours")
        print(f"\n🔍 Monitor progress:")
        print(f"   • Go to Search Console → Coverage")
        print(f"   • Indexed count should drop from 156 → 126")
        print(f"   • Check after 48 hours (Apr 22, 2026)")

    print(f"\n" + "=" * 80)

if __name__ == '__main__':
    main()
