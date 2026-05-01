#!/usr/bin/env python3
"""Deploy only the 10 test batch pages to Blogger."""

import os, json, re, sys, time
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ROOT_DIR  = Path(__file__).parent
MAP_FILE  = ROOT_DIR / 'post_file_map.json'
TOKEN_FILE = ROOT_DIR / 'token.json'
CREDENTIALS_FILE = ROOT_DIR / 'credentials.json'
BLOG_ID   = '2970751047681084253'

BATCH_FILES = [
    'about-krishnamohan-salesforce.html',
    'media-cloud-accredited-professional-exam-guide-winter-26-ad-sales-rights-campaig.html',
    'salesforce-sales-professional-credential-exam-guide-winter-26-skills-objectives-.html',
    'salesforce-education-nonprofit-cloud-certifications-2025-mission-driven-technolo.html',
    'salesforce-b2c-commerce-architect-exam-guide-sfcc-architecture-multi-site-design.html',
    'marketing-cloud-intelligence-accredited-professional-exam-guide-winter-26-data-h.html',
    'energy-and-utilities-cloud-accredited-professional-exam-guide-winter-26-domains-.html',
    'salesforce-mulesoft-developer-ii-exam-guide-mule-dev-301-winter-26-apis-security.html',
    'salesforce-slack-administrator-certification-exam-guide.html',
    'salesforce-ux-designer-exam-guide-winter-26-objectives-ux-methods-practice-quest.html',
]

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
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(str(TOKEN_FILE), 'w') as f:
            f.write(creds.to_json())
    return build('blogger', 'v3', credentials=creds)


def extract_body_content(fpath):
    content = open(fpath, encoding='utf-8').read()
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.IGNORECASE)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r'<style[^>]*>[\s\S]*?</style>', content, re.IGNORECASE)
    return '\n'.join(styles) + '\n' + body


def main():
    map_data = json.load(open(MAP_FILE))
    matches  = {m['file']: m for m in map_data['matches']}

    print("Authenticating...")
    service = get_service()
    print("✅ Authenticated\n")

    ok, fail = 0, []
    for i, fname in enumerate(BATCH_FILES, 1):
        fpath = BLOG_DIR / fname
        if not fpath.exists():
            print(f"[{i}/10] ⚠️  File not found: {fname}")
            continue
        if fname not in matches:
            print(f"[{i}/10] ⚠️  No post mapping: {fname}")
            continue

        m = matches[fname]
        content = open(fpath, encoding='utf-8').read()
        title_m = re.search(r'<meta property="og:title" content="([^"]*)"', content)
        title = title_m.group(1) if title_m else m['post_title']

        print(f"[{i}/10] {title[:60]}...", end='', flush=True)
        try:
            body = extract_body_content(fpath)
            service.posts().update(
                blogId=BLOG_ID, postId=m['post_id'],
                body={'title': title, 'content': body},
                publish=True
            ).execute()
            print(f" ✅  {m['post_url']}")
            ok += 1
        except Exception as e:
            print(f" ❌ {e}")
            fail.append(fname)
        time.sleep(1)

    print(f"\n✅ Deployed: {ok}/10")
    if fail:
        print(f"❌ Failed: {fail}")

if __name__ == '__main__':
    main()
