#!/usr/bin/env python3
"""
Fix H1 issues in generated-pages/*.html:
  1. Hub/overview pages with completely wrong H1s  → replaced with correct, keyword-rich H1
  2. Individual cert pages with doubled consecutive word in H1
     (e.g. "Certification Certification") → deduplicated
"""

import glob
import re
import html as html_lib

PAGES_DIR = 'generated-pages'

# Specific correct H1s for hub/overview pages whose H1 content was wrong
H1_OVERRIDES = {
    'mainpage.html':
        "Salesforce Certifications Guide [Spring '26] – All 87+ Certification Tracks",
    'free-salesforce-certifications-2025-complete-guide-to-no-cost-no-prerequisite-ex.html':
        "Free Salesforce Certifications [Spring '26] – No-Cost Entry-Level Exam Guide",
    'salesforce-accredited-professional-credentials-guide-all-ap-exams.html':
        "Salesforce Accredited Professional (AP) Credentials Guide [Spring '26]",
    'salesforce-administrator-certifications-2025-complete-path-from-beginner-to-adva.html':
        "Salesforce Administrator Certification Path [Spring '26] – Admin to Advanced Admin",
    'salesforce-administrator-certifications.html':
        "Salesforce Administrator Certifications [Spring '26] – Complete Guide",
    'salesforce-advanced-certification-guide-2025-marketing-personalization-technical.html':
        "Advanced Salesforce Certifications [Spring '26] – Marketing, Personalization & Technical",
    'salesforce-ai-data-analytics-certifications-2025-ai-specialist-agentforce-tablea.html':
        "Salesforce AI & Agentforce Certifications [Spring '26] – AI Specialist, Einstein & Tableau",
    'salesforce-architect-certifications-2025-application-system-integration-identity.html':
        "Salesforce Architect Certifications [Spring '26] – App, System, Integration & Identity",
    'salesforce-associate-foundations-certifications-2025-your-entry-level-roadmap.html':
        "Salesforce Associate & Foundations Certifications [Spring '26] – Entry-Level Roadmap",
    'salesforce-certification-prerequisites-and-career-pathways-2025-strategic-planni.html':
        "Salesforce Certification Prerequisites & Career Pathways [Spring '26]",
    'salesforce-consultant-certifications-sales-cloud-vs-service-cloud-which-should-y.html':
        "Sales Cloud vs Service Cloud Consultant: Which Cert Should You Take? [Spring '26]",
    'salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html':
        "Salesforce Certified Technical Architect (CTA) Certification Path [Spring '26]",
    'salesforce-industry-data-cloud-certifications-2025-manufacturing-financial-servi.html':
        "Salesforce Industry & Data Cloud Certifications [Spring '26] – Manufacturing, Financial & Health",
    'salesforce-javascript-specialized-developer-certifications-2025-b2c-commerce-mul.html':
        "Salesforce JavaScript & Specialized Developer Certifications [Spring '26]",
    'salesforce-marketing-cloud-certifications-2025-email-specialist-vs-administrator.html':
        "Salesforce Marketing Cloud Certifications [Spring '26] – Email Specialist vs Admin vs Developer",
    'salesforce-sales-professional-certifications-boost-your-quota-attainment-and-ear.html':
        "Salesforce Sales Professional Certifications [Spring '26] – Career Paths & ROI Guide",
    'salesforce-specialized-cloud-certifications-2025-sales-service-experience-field-.html':
        "Salesforce Specialized Cloud Certifications [Spring '26] – Sales, Service, Experience & Field",
    'which-salesforce-architect-certification-should-you-get-first-complete-compariso.html':
        "Salesforce Architect Certification Paths [Spring '26] – Which Track to Pursue First?",
}


def fix_doubled_words(text):
    """Remove consecutive duplicate words (case-sensitive) e.g. 'Certification Certification' → 'Certification'."""
    return re.sub(r'\b(\w+) \1\b', r'\1', text)


def fix_file(filepath):
    fname = filepath.split('/')[-1]
    with open(filepath, encoding='utf-8') as f:
        content = f.read()

    # Find the H1 tag (may span multiple lines, may contain inner HTML)
    h1_match = re.search(r'(<h1[^>]*>)(.*?)(</h1>)', content, re.DOTALL)
    if not h1_match:
        return False, None, None

    original_inner = h1_match.group(2)
    plain_h1 = ' '.join(html_lib.unescape(re.sub(r'<[^>]+>', '', original_inner)).split())

    if fname in H1_OVERRIDES:
        new_inner = html_lib.escape(H1_OVERRIDES[fname], quote=False)
        reason = 'override'
    else:
        # Check for doubled consecutive words
        fixed = fix_doubled_words(plain_h1)
        if fixed == plain_h1:
            return False, None, None
        new_inner = html_lib.escape(fixed, quote=False)
        reason = 'dedup'

    new_tag = h1_match.group(1) + new_inner + h1_match.group(3)
    new_content = content[:h1_match.start()] + new_tag + content[h1_match.end():]

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

    return True, plain_h1, H1_OVERRIDES.get(fname) or fix_doubled_words(plain_h1)


def main():
    files = sorted(glob.glob(f'{PAGES_DIR}/*.html'))
    fixed = 0
    override_count = 0
    dedup_count = 0

    for filepath in files:
        changed, old_h1, new_h1 = fix_file(filepath)
        if changed:
            fixed += 1
            fname = filepath.split('/')[-1]
            if fname in H1_OVERRIDES:
                override_count += 1
                tag = 'override'
            else:
                dedup_count += 1
                tag = 'dedup'
            print(f'  FIXED [{tag}]: {fname}')
            print(f'    Before: {old_h1}')
            print(f'    After:  {new_h1}')
            print()

    print(f'Done. Fixed {fixed} H1 tags ({override_count} overrides, {dedup_count} dedup).')


if __name__ == '__main__':
    main()
