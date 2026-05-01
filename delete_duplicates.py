"""Delete 5 duplicate/old pages from Blogger."""
import time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

DUPS = [
    ('8378643519629582000', 'salesforce-marketing-cloud-engagement_3.html', 'MC Engagement Consultant (duplicate)'),
    ('4695791766899643469', 'salesforce-marketing-cloud-developer_21.html', 'MC Developer (old duplicate)'),
    ('8264330077526986400', 'salesforce-b2c-commerce-developer-exam.html',  'B2C Commerce Developer (old)'),
    ('3105650807842134230', 'salesforce-javascript-developer-i-js.html',     'JS Developer I (duplicate)'),
    ('905165484363389745',  'salesforce-platform-app-builder.html',          'Platform App Builder (duplicate)'),
]

print("=== Deleting duplicate pages ===")
for page_id, slug, note in DUPS:
    try:
        service.pages().delete(blogId=BLOG_ID, pageId=page_id).execute()
        print(f"  ✓ Deleted: {slug}  ({note})")
    except Exception as e:
        print(f"  ✗ Error deleting {slug}: {e}")
    time.sleep(1)

print("\nDuplicate cleanup done.")
