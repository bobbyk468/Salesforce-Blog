#!/usr/bin/env python3
"""Fix internal links pointing to old /2025/11/ and /2026/03/ URLs not in the live set."""

from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
ALL_CERTS = 'https://salesforcesamples.blogspot.com/2026/03/salesforce-certifications-guide-all.html'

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
    # Orphan - point to all-certs
    'https://salesforcesamples.blogspot.com/2026/03/salesforce-marketing-cloud-engagement_01741095849.html':
        ALL_CERTS,
}

html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))
fixed_files = 0
total = 0

for html_file in html_files:
    content = html_file.read_text(encoding='utf-8')
    original = content
    for old, new in OLD_TO_NEW.items():
        if old in content:
            total += content.count(old)
            content = content.replace(old, new)
    if content != original:
        html_file.write_text(content, encoding='utf-8')
        fixed_files += 1

print(f'Files updated:      {fixed_files}/{len(html_files)}')
print(f'Total replacements: {total}')
print('Done.')
