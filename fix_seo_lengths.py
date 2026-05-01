#!/usr/bin/env python3
"""
Fix all SEO length violations in generated-pages/*.html
Handles in one pass per file:
  1. Meta descriptions with embedded HTML tags (strips to plain text)
  2. Meta descriptions > 160 chars (truncates at word boundary)
  3. Page titles > 60 chars (rule-based shortening + manual overrides)
"""

import glob
import re
import html as html_lib

TITLE_MAX = 60
DESC_MAX = 160
PAGES_DIR = 'generated-pages'

# Manual overrides for hub/overview pages whose titles won't shorten cleanly via rules
TITLE_OVERRIDES = {
    'complete-salesforce-certification-roadmap-2025-master-guide-to-all-87-certificat.html':
        "Salesforce Certification Roadmap [Spring '26]",
    'free-salesforce-certifications-2025-complete-guide-to-no-cost-no-prerequisite-ex.html':
        "Free Salesforce Certifications Guide [Spring '26]",
    'mainpage.html':
        "Salesforce Certification Study Guide [Spring '26]",
    'salesforce-accredited-professional-credentials-guide-all-ap-exams.html':
        "Salesforce AP Credentials Guide [Spring '26]",
    'salesforce-administrator-certifications-2025-complete-path-from-beginner-to-adva.html':
        "Salesforce Admin Certification Path [Spring '26]",
    'salesforce-administrator-certifications.html':
        "Salesforce Administrator Certifications [Spring '26]",
    'salesforce-advanced-certification-guide-2025-marketing-personalization-technical.html':
        "Advanced Salesforce Certifications [Spring '26]",
    'salesforce-ai-data-analytics-certifications-2025-ai-specialist-agentforce-tablea.html':
        "Salesforce AI & Agentforce Cert Guide [Spring '26]",
    'salesforce-architect-certifications-2025-application-system-integration-identity.html':
        "Salesforce Architect Certifications [Spring '26]",
    'salesforce-associate-foundations-certifications-2025-your-entry-level-roadmap.html':
        "Salesforce Associate & Foundations Certs [Spring '26]",
    'salesforce-certification-prerequisites-and-career-pathways-2025-strategic-planni.html':
        "Salesforce Certification Prerequisites [Spring '26]",
    'salesforce-certified-account-engagement-pardot-consultant.html':
        "Account Engagement Consultant Exam Guide [Spring '26]",
    'salesforce-certified-crm-analytics-and-einstein-discovery-consultant.html':
        "CRM Analytics Consultant Exam Guide [Spring '26]",
    'salesforce-consultant-certifications-sales-cloud-vs-service-cloud-which-should-y.html':
        "Sales Cloud vs Service Cloud Consultant Cert [Spring '26]",
    'salesforce-consumer-goods-cloud-trade-promotion-management-ap-winter-26-domains-.html':
        "Consumer Goods Trade Promotion Management AP [Spring '26]",
    'salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html':
        "Salesforce CTA Certification Guide [Spring '26]",
    'salesforce-development-lifecycle-deployment-architect-exam-guide-devops-release-.html':
        "Development Lifecycle & Deployment Architect [Spring '26]",
    'salesforce-identity-access-management-architect-exam-guide-sso-oauth-security.html':
        "Identity & Access Management Architect [Spring '26]",
    'salesforce-industry-data-cloud-certifications-2025-manufacturing-financial-servi.html':
        "Salesforce Industry & Data Cloud Certifications [Spring '26]",
    'salesforce-javascript-specialized-developer-certifications-2025-b2c-commerce-mul.html':
        "Salesforce JavaScript & Specialized Dev Certs [Spring '26]",
    'salesforce-marketing-cloud-account-engagement-consultant-exam-guide-winter-26-sy.html':
        "MC Account Engagement Consultant Exam Guide [Spring '26]",
    'salesforce-marketing-cloud-account-engagement-specialist-exam-guide-winter-26-sy.html':
        "MC Account Engagement Specialist Exam Guide [Spring '26]",
    'salesforce-marketing-cloud-certifications-2025-email-specialist-vs-administrator.html':
        "MC Certifications: Email vs Admin vs Dev [Spring '26]",
    'salesforce-marketing-cloud-engagement-administrator-exam-guide-winter-26-objecti.html':
        "MC Engagement Administrator Exam Guide [Spring '26]",
    'salesforce-mulesoft-hyperautomation-developer-exam-guide-mule-dev-202-winter-26-.html':
        "MuleSoft Hyperautomation Developer Exam Guide [Spring '26]",
    'salesforce-sales-professional-certifications-boost-your-quota-attainment-and-ear.html':
        "Salesforce Sales Professional Certifications [Spring '26]",
    'salesforce-specialized-cloud-certifications-2025-sales-service-experience-field-.html':
        "Salesforce Specialized Cloud Certifications [Spring '26]",
    'salesforce-ux-designer-certification-2025-design-beautiful-user-experiences-that.html':
        "Salesforce UX Designer Certification [Spring '26]",
    'which-salesforce-architect-certification-should-you-get-first-complete-compariso.html':
        "Salesforce Architect Certification Paths [Spring '26]",
}


def decode(s):
    return html_lib.unescape(s)


def strip_html(s):
    return re.sub(r'<[^>]+>', '', s)


def normalize(s):
    return ' '.join(s.split())


def truncate_desc(text, max_len=DESC_MAX):
    if len(text) <= max_len:
        return text
    cut = text[:max_len - 1].rsplit(' ', 1)[0]
    return cut + '…'


def shorten_title(title):
    """Apply ordered shortening rules for standard exam pages."""
    if len(title) <= TITLE_MAX:
        return title

    t = title
    # 1. Remove long suffix
    t = t.replace(': Practice Questions & Tips', '')
    if len(t) <= TITLE_MAX:
        return t

    # 2. Modernize year
    t = re.sub(r"Exam Guide 20\d\d", "Exam Guide [Spring '26]", t)
    if len(t) <= TITLE_MAX:
        return t

    # 3. Abbreviate Accredited Professional
    t = t.replace('Accredited Professional', 'AP')
    if len(t) <= TITLE_MAX:
        return t

    # 4. Drop "Salesforce Certified " prefix
    t = t.replace('Salesforce Certified ', '')
    if len(t) <= TITLE_MAX:
        return t

    # 5. Abbreviate Marketing Cloud
    t = t.replace('Marketing Cloud', 'MC')
    if len(t) <= TITLE_MAX:
        return t

    # 6. Last resort: truncate at word boundary
    return t[:TITLE_MAX - 1].rsplit(' ', 1)[0] + '…'


def extract_desc_content(line):
    """
    Extract the full raw description value from a meta description line
    that may contain embedded HTML with inner double-quotes (e.g. <a href="...">).
    Returns (raw_content, value_start_idx, closing_quote_idx) or (None, None, None).
    """
    m = re.search(r'content="', line)
    if not m:
        return None, None, None
    value_start = m.end()           # index right after the opening "
    closing = line.rfind('">')      # last "> on the line closes the meta tag
    if closing <= value_start:
        return None, None, None
    return line[value_start:closing], value_start, closing


def fix_file(filepath):
    fname = filepath.split('/')[-1]
    with open(filepath, encoding='utf-8') as f:
        lines = f.readlines()

    changed = False
    new_lines = []
    desc_fixed = False
    title_fixed = False

    for line in lines:
        stripped = line.rstrip('\n')

        # --- Fix meta description ---
        if 'name="description"' in stripped and 'content="' in stripped and not desc_fixed:
            raw_content, val_start, closing = extract_desc_content(stripped)
            if raw_content is not None:
                plain = normalize(decode(strip_html(raw_content)))
                needs_fix = ('<' in raw_content or len(plain) > DESC_MAX)
                if needs_fix:
                    clean = truncate_desc(plain)
                    escaped = html_lib.escape(clean, quote=True)
                    before = stripped[:val_start]
                    after = stripped[closing + 2:]   # skip closing ">
                    stripped = f'{before}{escaped}">{after}'
                    changed = True
                    desc_fixed = True

        # --- Fix title ---
        elif re.search(r'<title[^>]*>', stripped) and not title_fixed:
            tm = re.search(r'<title[^>]*>([^<]*)</title>', stripped)
            if tm:
                raw_title = decode(tm.group(1).strip())
                if len(raw_title) > TITLE_MAX:
                    if fname in TITLE_OVERRIDES:
                        new_title = TITLE_OVERRIDES[fname]
                    else:
                        new_title = shorten_title(raw_title)
                    if new_title != raw_title:
                        escaped_title = html_lib.escape(new_title, quote=False)
                        stripped = stripped.replace(tm.group(0), f'<title>{escaped_title}</title>')
                        changed = True
                        title_fixed = True

        new_lines.append(stripped + '\n' if line.endswith('\n') else stripped)

    if changed:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)

    return changed, desc_fixed, title_fixed


def main():
    files = sorted(glob.glob(f'{PAGES_DIR}/*.html'))
    total = len(files)
    desc_fixed_count = 0
    title_fixed_count = 0
    modified_files = 0

    print(f'Processing {total} files in {PAGES_DIR}/...\n')

    for filepath in files:
        changed, desc_fixed, title_fixed = fix_file(filepath)
        fname = filepath.split('/')[-1]
        if changed:
            modified_files += 1
            tags = []
            if desc_fixed:
                desc_fixed_count += 1
                tags.append('desc')
            if title_fixed:
                title_fixed_count += 1
                tags.append('title')
            print(f'  FIXED [{", ".join(tags)}]: {fname}')

    print(f'\nDone. Modified {modified_files} files.')
    print(f'  Descriptions fixed: {desc_fixed_count}')
    print(f'  Titles fixed:       {title_fixed_count}')
    print('\nRun validate_seo_lengths.py to confirm 0 violations.')


if __name__ == '__main__':
    main()
