#!/usr/bin/env python3
"""
Fix the 16 remaining unmatched links that require manual mapping.
"""

import re
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'

# Manual mappings: old broken href value -> correct live URL
MANUAL_MAP = {
    # /certifications/ relative slugs with truncated/mismatched names
    '/certifications/ai-specialist-certification-einstein-ai-implementation-updates-pr/':
        'https://salesforcesamples.blogspot.com/2026/04/ai-specialist-certification-exam-guide_01791385664.html',
    '/certifications/business-analyst-certification-requirements-gathering-process-analysis-wint/':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-business-analyst_0388262076.html',
    '/certifications/marketing-cloud-administrator-certification-email-campaign-management-winte/':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud.html',
    '/certifications/salesforce-ai-data-analytics-certifications-ai-specialist-agentforce-tablea/':
        'https://salesforcesamples.blogspot.com/2025/11/salesforce-ai-data-analytics.html',
    '/certifications/salesforce-architect-certifications-application-system-integration-identity/':
        'https://salesforcesamples.blogspot.com/2025/11/salesforce-architect-certifications.html',
    '/certifications/salesforce-industry-data-cloud-certifications-manufacturing-financial-servi/':
        'https://salesforcesamples.blogspot.com/2025/11/salesforce-industry-data-cloud.html',

    # /p/ links with variant suffixes or different slugs
    'https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-ai-associate-certification_01934050335.html',
    'https://salesforcesamples.blogspot.com/p/salesforce-certified-slack-consultant.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-slack-consultant_01638536170.html',
    'https://salesforcesamples.blogspot.com/p/salesforce-marketing-cloud-account_22.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud-account_01104643211.html',
    'https://salesforcesamples.blogspot.com/p/salesforce-marketing-cloud-engagement_22.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud-engagement.html',
    'https://salesforcesamples.blogspot.com/p/salesforce-marketing-cloud-engagement_97.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud-engagement_01395526628.html',
    'https://salesforcesamples.blogspot.com/p/salesforce-marketing-cloud-engagement_01741095849.html':
        'https://salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud-engagement_0414434787.html',
}

html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))
fixed_files = 0
total_replacements = 0

for html_file in html_files:
    content = html_file.read_text(encoding='utf-8')
    original = content

    for old, new in MANUAL_MAP.items():
        if old in content:
            content = content.replace(f'href="{old}"', f'href="{new}"')
            # Also handle bare occurrence (not inside href="")
            content = content.replace(old, new)

    if content != original:
        html_file.write_text(content, encoding='utf-8')
        fixed_files += 1
        total_replacements += sum(1 for o, n in MANUAL_MAP.items() if o in original)

print(f"Files updated:      {fixed_files}")
print(f"Total replacements: {total_replacements}")
print("Done.")
