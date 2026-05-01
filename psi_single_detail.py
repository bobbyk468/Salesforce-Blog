"""
Run PSI on a single URL and dump the full color-contrast audit details.
"""
import json, sys
from urllib.request import urlopen
from urllib.parse import urlencode

API_KEY = 'AIzaSyAvKzOO-1aeITlp0CoxVNy0eNP9HZNMttI'
URL = 'https://salesforcesamples.blogspot.com/p/salesforce-mc-account-engagement.html'

params = [
    ('url', URL),
    ('strategy', 'mobile'),
    ('category', 'accessibility'),
    ('key', API_KEY),
]
query = urlencode(params)
print(f'Auditing: {URL}')
with urlopen(f'https://www.googleapis.com/pagespeedonline/v5/runPagespeed?{query}', timeout=120) as r:
    data = json.loads(r.read())

audits = data.get('lighthouseResult', {}).get('audits', {})
contrast_audit = audits.get('color-contrast', {})

print(f'\nScore: {contrast_audit.get("score")}')
print(f'Title: {contrast_audit.get("title")}')
print(f'Description: {contrast_audit.get("description", "")[:200]}')

details = contrast_audit.get('details', {})
items = details.get('items', [])
print(f'\nFailing items ({len(items)}):')
for i, item in enumerate(items):
    print(f'\n  [{i+1}] {json.dumps(item, indent=4)[:600]}')
