"""Check more failing pages for exact failing elements."""
import json
from urllib.request import urlopen
from urllib.parse import urlencode
import time

API_KEY = 'AIzaSyAvKzOO-1aeITlp0CoxVNy0eNP9HZNMttI'

# Fetch page URLs from Blogger API
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

TARGET_TITLES = [
    'Salesforce MC Account Engagement Consultant 2026',
    'Salesforce B2B Commerce Developer Exam Guide 2026',
    'Salesforce Experience Cloud Consultant Exam Guide 2026',
    'Salesforce Agentforce Specialist Exam Guide 2026',
    'Salesforce Certification Glossary 2026: 60+ Key Terms',
    'Salesforce Exam Retake Policy & Recovery Plan 2026',
    'Which Salesforce Certification to Get First? 2026',
    'All Salesforce Certifications 2026',
]

# Get URLs
url_map = {}
for method in [service.pages(), service.posts()]:
    token = None
    while True:
        resp = method.list(blogId=BLOG_ID, pageToken=token,
                           fields='items(url,title),nextPageToken',
                           maxResults=50).execute()
        for p in resp.get('items', []):
            url_map[p['title']] = p['url'].replace('http://', 'https://', 1)
        token = resp.get('nextPageToken')
        if not token: break

for title in TARGET_TITLES:
    url = url_map.get(title)
    if not url:
        print(f'\nNOT FOUND: {title}')
        continue

    params = [('url', url), ('strategy', 'mobile'),
              ('category', 'accessibility'), ('key', API_KEY)]
    query = urlencode(params)
    print(f'\n{"="*60}')
    print(f'PAGE: {title}')
    try:
        with urlopen(f'https://www.googleapis.com/pagespeedonline/v5/runPagespeed?{query}', timeout=120) as r:
            data = json.loads(r.read())
    except Exception as e:
        print(f'ERROR: {e}')
        time.sleep(2)
        continue

    cats = data.get('lighthouseResult', {}).get('categories', {})
    a11y_score = round((cats.get('accessibility', {}).get('score', 0) or 0) * 100)
    print(f'A11y: {a11y_score}/100')

    audits = data.get('lighthouseResult', {}).get('audits', {})
    for key, audit in audits.items():
        score = audit.get('score')
        if score is None or score >= 1.0: continue
        if audit.get('scoreDisplayMode') in ('notApplicable', 'manual', 'informative'): continue
        title_a = audit.get('title', key)
        items = audit.get('details', {}).get('items', [])
        print(f'  FAIL [{score:.2f}] {title_a}')
        for item in items[:4]:
            node = item.get('node', {})
            snippet = node.get('snippet', str(item)[:100])
            print(f'    -> {snippet[:120]}')
    time.sleep(1)
