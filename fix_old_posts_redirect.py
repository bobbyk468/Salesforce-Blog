#!/usr/bin/env python3
"""
Update old /2025/11/ Blogger posts with redirect content pointing to new /2026/04/ URLs.
This fixes the stale content (showing "2025", truncated descriptions, no question numbers)
that users see when landing on old URLs from Google or bookmarks.
"""

import sys, time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
TOKEN_FILE = ROOT_DIR / 'token.json'
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
BLOG_ID = '2970751047681084253'

ALL_CERTS = 'https://salesforcesamples.blogspot.com/2026/03/salesforce-certifications-guide-all.html'

# Old URL → New URL mapping (same as fix_old_url_links.py)
OLD_TO_NEW = {
    'https://salesforcesamples.blogspot.com/2025/11/complete-salesforce-administrator.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-administrator-certification.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-marketing-cloud-cpq.html':
        'https://salesforcesamples.blogspot.com/2026/04/marketing-cloud-email-specialist.html',
    'https://salesforcesamples.blogspot.com/2025/11/business-analyst-certification-2025.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-business-analyst_0442521702.html',
    'https://salesforcesamples.blogspot.com/2025/11/complete-salesforce-certification.html':
        'https://salesforcesamples.blogspot.com/2026/04/complete-salesforce-certification.html',
    'https://salesforcesamples.blogspot.com/2025/11/free-salesforce-certifications-2025.html':
        'https://salesforcesamples.blogspot.com/2026/04/free-salesforce-certifications-2025-no_01293892034.html',
    'https://salesforcesamples.blogspot.com/2026/03/mulesoft-integration-foundations-exam.html':
        'https://salesforcesamples.blogspot.com/2026/04/mulesoft-integration-foundations_01419128697.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-administrator-certifications.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-administrator-certifications.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-advanced-certification-guide.html':
        'https://salesforcesamples.blogspot.com/2026/04/advanced-salesforce-certifications_01335398493.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-associate-foundations.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-associate-foundations.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-certification-prerequisites.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-certification-prerequisites_0399751587.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-consultant-certifications.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-consultant-certifications_01080782964.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-developer-certifications.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-developer-certifications.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-education-nonprofit-cloud.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-education-nonprofit-cloud.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-javascript-specialized.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-javascript-specialized.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-marketing-cloud.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-platform-developer-i.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-platform-developer-i.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-sales-professional.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-sales-professional.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-specialized-cloud.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-specialized-cloud_01031262748.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-strategy-business-analyst.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-strategy-business-analyst_0848133624.html',
    'https://salesforcesamples.blogspot.com/2025/11/salesforce-ux-designer-certification.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-ux-designer-certification_01540636108.html',
    'https://salesforcesamples.blogspot.com/2025/11/which-salesforce-architect.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-architect-certification_0336289348.html',
    'https://salesforcesamples.blogspot.com/2026/03/salesforce-marketing-cloud-engagement_01741095849.html':
        ALL_CERTS,
}


def make_redirect_html(old_url, new_url):
    """Generate a clean redirect page that immediately sends users to new URL."""
    return f"""<style>
.redirect-wrap {{
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  max-width: 600px;
  margin: 60px auto;
  padding: 40px 24px;
  text-align: center;
  color: #1a1a2e;
}}
.redirect-wrap h2 {{ font-size: 1.4rem; margin-bottom: 12px; }}
.redirect-wrap p {{ color: #555; margin-bottom: 24px; }}
.redirect-btn {{
  display: inline-block;
  background: #0070d2;
  color: #fff;
  padding: 12px 28px;
  border-radius: 6px;
  text-decoration: none;
  font-weight: 600;
}}
.redirect-btn:hover {{ background: #005fb2; }}
</style>
<script>
// Immediate redirect — no delay
window.location.replace("{new_url}");
</script>
<div class="redirect-wrap">
  <h2>Page Moved</h2>
  <p>This content has been updated and moved to a new location. You will be redirected automatically.</p>
  <a class="redirect-btn" href="{new_url}">Go to Updated Page &rarr;</a>
</div>"""


def get_service():
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        print("Run: pip3 install google-auth-oauthlib google-api-python-client --break-system-packages")
        sys.exit(1)
    SCOPES = ['https://www.googleapis.com/auth/blogger']
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            from google_auth_oauthlib.flow import InstalledAppFlow
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())
    from googleapiclient.discovery import build
    return build('blogger', 'v3', credentials=creds)


def get_post_by_path(service, path):
    """Fetch a Blogger post using its URL path (e.g. /2025/11/slug.html)."""
    try:
        result = service.posts().getByPath(
            blogId=BLOG_ID,
            path=path
        ).execute()
        return result
    except Exception as e:
        return None


def main():
    print("Authenticating...")
    service = get_service()
    print("Authenticated\n")

    ok, skip, fail = 0, 0, []

    total = len(OLD_TO_NEW)
    for i, (old_url, new_url) in enumerate(OLD_TO_NEW.items(), 1):
        # Extract path from full URL
        from urllib.parse import urlparse
        path = urlparse(old_url).path  # e.g. /2025/11/complete-salesforce-administrator.html

        print(f"[{i}/{total}] {path}", end='', flush=True)

        post = get_post_by_path(service, path)
        if not post:
            print(" — not found (may already be deleted or path changed)")
            skip += 1
            continue

        post_id = post['id']
        title = post.get('title', 'Salesforce Certification Guide')
        redirect_content = make_redirect_html(old_url, new_url)

        try:
            service.posts().update(
                blogId=BLOG_ID,
                postId=post_id,
                body={'title': title, 'content': redirect_content},
                publish=True
            ).execute()
            print(f" → redirects to {new_url.split('/')[-1]}")
            ok += 1
        except Exception as e:
            print(f" FAILED: {e}")
            fail.append(path)

        time.sleep(0.8)

    print(f"\nDone. Updated: {ok}  Skipped (not found): {skip}  Failed: {len(fail)}")
    if fail:
        print("Failed paths:", fail)


if __name__ == '__main__':
    main()
