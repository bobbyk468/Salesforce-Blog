#!/usr/bin/env python3
"""
fix_urls_and_reupload.py
Fixes all broken /p/ URLs in local hub post files (maps long slugs → actual
Blogger page short slugs), then re-uploads every post to Blogger.
Run: python3 fix_urls_and_reupload.py
"""
import re, time, json
from pathlib import Path
from difflib import SequenceMatcher
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / 'generated-pages'
TOKEN_FILE = ROOT_DIR / 'token.json'
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com/p/'


def get_service():
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE),
        ['https://www.googleapis.com/auth/blogger'])
    return build('blogger', 'v3', credentials=creds)


def get_actual_pages(service):
    result = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE').execute()
    pages = {}
    for p in result.get('items', []):
        url = p.get('url', '')
        if '/p/' in url:
            slug = url.split('/p/')[-1]
            pages[slug] = p.get('title', '')
    return pages


def get_all_posts(service):
    posts = []
    page_token = None
    while True:
        kwargs = dict(blogId=BLOG_ID, maxResults=500, status='LIVE', fetchBodies=False)
        if page_token:
            kwargs['pageToken'] = page_token
        result = service.posts().list(**kwargs).execute()
        posts.extend(result.get('items', []))
        page_token = result.get('nextPageToken')
        if not page_token:
            break
    return posts


def sim(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def slug_words(s):
    return s.replace('.html', '').replace('-', ' ')


def build_fix_map(actual_pages, broken_slugs):
    """Auto-match broken slugs to actual page slugs via fuzzy matching."""
    fix_map = {}
    actual_list = list(actual_pages.keys())
    for broken in broken_slugs:
        bw = slug_words(broken)
        best_score, best_actual = 0, None
        for actual in actual_list:
            s = sim(bw, slug_words(actual))
            if s > best_score:
                best_score, best_actual = s, actual
        fix_map[broken] = best_actual

    # Manual overrides for cases where fuzzy matching picks wrong page
    fix_map.update({
        'about.html':
            'about-krishnamohan-salesforce.html',
        'salesforce-certified-technical-architect-exam-guide-winter-26-objectives-sample-questions.html':
            'salesforce-cta-certification-path-how.html',
        'salesforce-application-architect-exam-guide-winter-26-objectives-sample-questions.html':
            'salesforce-architect-certifications.html',
        'mulesoft-integration-foundations-certification.html':
            'salesforce-mulesoft-developer-exam.html',
        'marketing-cloud-engagement-foundations-certification.html':
            'salesforce-marketing-cloud-engagement.html',
        'salesforce-platform-foundations-certification.html':
            'salesforce-platform-app-builder.html',
        'salesforce-tableau-desktop-specialist-exam-guide-winter-26-objectives-sample-questions.html':
            'salesforce-ai-specialist-certification.html',
        'salesforce-ai-associate-certification.html':
            'salesforce-ai-specialist-certification.html',
        'salesforce-administrator-certifications.html':
            'salesforce-administrator-certification.html',
        'salesforce-certifications-guide.html':
            'salesforce-certifications-guide-all.html',
        'salesforce-marketing-cloud-administrator-certification-exam-guide.html':
            'salesforce-marketing-cloud-engagement.html',
    })
    return fix_map


def fix_local_files(fix_map):
    """Apply URL fixes to all local HTML files. Returns (files_changed, total_replacements)."""
    files_changed = 0
    total_reps = 0
    for f in sorted(BLOG_DIR.glob('*.html')):
        original = f.read_text(encoding='utf-8')
        fixed = original
        reps = 0
        for broken, correct in fix_map.items():
            old_url = BASE + broken
            new_url = BASE + correct
            if old_url in fixed:
                count = fixed.count(old_url)
                fixed = fixed.replace(old_url, new_url)
                reps += count
        if fixed != original:
            f.write_text(fixed, encoding='utf-8')
            files_changed += 1
            total_reps += reps
    return files_changed, total_reps


def extract_body(fpath):
    content = open(fpath, encoding='utf-8').read()
    body_m = re.search(r'<body[^>]*>([\s\S]*?)</body>', content, re.IGNORECASE)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r'<style[^>]*>[\s\S]*?</style>', content, re.IGNORECASE)
    return ('\n'.join(styles) if styles else '') + '\n' + body


def reupload_posts(service, matched):
    updated, errors = 0, []
    total = len(matched)
    for i, m in enumerate(matched, 1):
        fpath = BLOG_DIR / m['file']
        if not fpath.exists():
            print(f"  [{i}/{total}] ⚠️  File missing: {m['file']}")
            continue
        print(f"  [{i}/{total}] {m['post_title'][:55]}...", end='', flush=True)
        try:
            body = extract_body(fpath)
            for attempt in range(3):
                try:
                    service.posts().update(
                        blogId=BLOG_ID, postId=m['post_id'],
                        body={'title': m['post_title'], 'content': body},
                        publish=True
                    ).execute()
                    break
                except Exception as e:
                    if attempt < 2:
                        time.sleep(2 ** attempt)
                    else:
                        raise
            print(' ✅')
            updated += 1
        except Exception as e:
            print(f' ❌ {e}')
            errors.append(m['file'])

        if i % 10 == 0:
            print('  [Pausing 5s for rate limit...]')
            time.sleep(5)
        else:
            time.sleep(0.6)
    return updated, errors


def main():
    print('=' * 60)
    print('Fix URLs + Re-Upload Hub Posts')
    print('=' * 60)

    service = get_service()
    print('✅ Authenticated')

    # Step 1: Get actual page slugs
    print('\nFetching actual Blogger page slugs...')
    actual_pages = get_actual_pages(service)
    print(f'  {len(actual_pages)} pages found')

    # Step 2: Find all broken slugs across local files
    broken_slugs = set()
    for f in BLOG_DIR.glob('*.html'):
        content = f.read_text(encoding='utf-8')
        for slug in re.findall(r'https://salesforcesamples\.blogspot\.com/p/([^\"\'\s>]+)', content):
            if slug not in actual_pages:
                broken_slugs.add(slug)
    print(f'  {len(broken_slugs)} broken /p/ slugs found in local files')

    # Step 3: Build fix map and apply
    fix_map = build_fix_map(actual_pages, broken_slugs)
    files_changed, total_reps = fix_local_files(fix_map)
    print(f'\n✅ Fixed {total_reps} URLs across {files_changed} files')

    # Step 4: Load match map and add manual matches
    map_data = json.load(open(ROOT_DIR / 'post_file_map.json'))
    matched = map_data['matches']
    # Add 3 manually matched posts
    matched.extend([
        {'file': 'salesforce-certified-marketing-cloud-engagement-consultant.html',
         'post_id': '5695919855068521985',
         'post_title': 'Marketing Cloud Engagement Consultant Exam Guide 2025: Practice Questions & Tips'},
        {'file': 'salesforce-platform-foundations.html',
         'post_id': '4958928701146343608',
         'post_title': 'Salesforce Platform Foundations Exam Guide 2025: Practice Questions & Tips'},
        {'file': 'salesforce-marketing-cloud-certifications-2025-email-specialist-vs-administrator.html',
         'post_id': '649815548699002334',
         'post_title': 'Salesforce Marketing Cloud & CPQ Certifications 2025: Email Specialist, Administrator & Revenue Cloud Guide'},
    ])

    # Step 5: Re-upload all posts
    print(f'\nRe-uploading {len(matched)} posts to Blogger...')
    print('=' * 60)
    updated, errors = reupload_posts(service, matched)

    print(f'\n{"=" * 60}')
    print('DONE')
    print(f'{"=" * 60}')
    print(f'✅ Posts updated: {updated}/{len(matched)}')
    if errors:
        print(f'❌ Errors ({len(errors)}): {errors}')
    print('\nNext: visit salesforcesamples.blogspot.com to verify links work')


if __name__ == '__main__':
    main()
