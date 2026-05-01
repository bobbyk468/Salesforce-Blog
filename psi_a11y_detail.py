"""
Run PSI on a few pages and dump ALL failing accessibility audits.
"""
import json
from urllib.request import urlopen
from urllib.parse import urlencode

API_KEY = 'AIzaSyAvKzOO-1aeITlp0CoxVNy0eNP9HZNMttI'

URLS = [
    ('MC Account Engagement Specialist',
     'https://salesforcesamples.blogspot.com/p/salesforce-mc-account-engagement.html'),
    ('Marketing Cloud Email Specialist',
     'https://salesforcesamples.blogspot.com/p/salesforce-marketing-cloud-email.html'),
    ('Slack Developer',
     'https://salesforcesamples.blogspot.com/p/salesforce-slack-developer-exam-guide.html'),
    ('Advanced Administrator',
     'https://salesforcesamples.blogspot.com/p/salesforce-advanced-administrator.html'),
    ('Certification Salary Guide',
     'https://salesforcesamples.blogspot.com/p/salesforce-certification-salary-guide.html'),
]

for label, url in URLS:
    params = [
        ('url', url),
        ('strategy', 'mobile'),
        ('category', 'accessibility'),
        ('key', API_KEY),
    ]
    query = urlencode(params)
    print(f'\n{"="*60}')
    print(f'PAGE: {label}')
    print(f'URL:  {url}')
    print(f'{"="*60}')
    try:
        with urlopen(f'https://www.googleapis.com/pagespeedonline/v5/runPagespeed?{query}', timeout=120) as r:
            data = json.loads(r.read())
    except Exception as e:
        print(f'ERROR: {e}')
        continue

    cats = data.get('lighthouseResult', {}).get('categories', {})
    a11y_score = round((cats.get('accessibility', {}).get('score', 0) or 0) * 100)
    print(f'Accessibility: {a11y_score}/100')

    audits = data.get('lighthouseResult', {}).get('audits', {})
    failing = [(k, v) for k, v in audits.items()
               if v.get('score') is not None and v['score'] < 1.0
               and v.get('scoreDisplayMode') not in ('notApplicable', 'manual', 'informative')]

    print(f'\nFailing audits ({len(failing)}):')
    for key, audit in sorted(failing, key=lambda x: x[1].get('score', 1)):
        score = audit.get('score', '?')
        title = audit.get('title', key)
        items = audit.get('details', {}).get('items', [])
        print(f'\n  [{score:.2f}] {title}')
        for item in items[:3]:
            # show snippet or node info
            node = item.get('node', {})
            snippet = node.get('snippet', item.get('snippet', str(item)[:100]))
            print(f'    -> {snippet[:120]}')
