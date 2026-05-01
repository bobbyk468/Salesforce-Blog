"""
Fix ALL broken /p/ links across all Blogger pages.
Scanned: 11 pages have broken links (113 total broken).
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'

# ── Master broken → correct slug mapping ──────────────────────────────────────
SLUG_MAP = {
    # Common broken slugs across many pages
    'about.html':                                   'about-krishnamohan-salesforce.html',
    'salesforce-certifications-guide.html':         'salesforce-certifications-guide-all.html',
    'salesforce-certifications-guide-all-certification-tracks.html': 'salesforce-certifications-guide-all.html',
    'salesforce-certification-glossary.html':       'salesforce-certification-glossary-2025.html',
    'salesforce-certification-for-beginners.html':  'which-salesforce-certification-should-i.html',
    'salesforce-certification-study-time.html':     'how-long-does-it-take-to-get-salesforce.html',
    'salesforce-certification-retake-policy.html':  'salesforce-certification-failed-retake.html',
    'salesforce-sitemap.html':                      'salesforce-certification-sitemap-all.html',

    # Exam guide long slugs → short slugs
    'salesforce-advanced-administrator-exam-guide.html':            'salesforce-advanced-administrator.html',
    'salesforce-platform-foundations-certification.html':           'salesforce-certified-platform.html',
    'salesforce-platform-foundations.html':                         'salesforce-certified-platform.html',
    'salesforce-tableau-server-administrator.html':                 'salesforce-certified-tableau-server.html',
    'salesforce-administrator-certifications.html':                 'salesforce-administrator.html',
    'salesforce-accredited-professional-credentials-guide-all-ap-exams.html': 'salesforce-accredited-professional.html',
    'salesforce-ai-associate-certification.html':                   'salesforce-ai-specialist-certification.html',
    'salesforce-ai-specialist-certification-exam-guide.html':       'salesforce-ai-specialist-certification.html',

    # Long → short: Certs A–B
    'advanced-field-service-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'advanced-field-service-accredited.html',
    'b2b-commerce-for-administrators-accredited-professional-exam-guide-winter-26.html': 'b2b-commerce-for-administrators.html',
    'b2b-commerce-for-developers-accredited-professional-exam-guide-winter-26.html':     'b2b-commerce-for-developers-accredited.html',
    'salesforce-b2b-commerce-developer-exam-guide-winter-26-architecture-apis-customization.html': 'salesforce-b2b-commerce-developer-exam.html',
    'salesforce-b2b-solution-architect-exam-guide-multi-cloud-b2b-architectures.html':  'salesforce-b2b-solution-architect-exam.html',
    'salesforce-b2c-commerce-architect-exam-guide-sfcc-architecture-multi-site-design.html': 'salesforce-b2c-commerce-architect-exam.html',
    'salesforce-b2c-commerce-cloud-developer-exam-guide-ccd-101-winter-26-objectives-sample-questions.html': 'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-b2c-commerce-developer-exam-guide-winter-26-sfra-cartridges-ocapi.html': 'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-b2c-commerce-developer-exam.html':                  'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-b2c-solution-architect-exam-guide-multi-cloud-b2c-experiences.html':    'salesforce-b2c-solution-architect-exam.html',
    'salesforce-business-analyst-certification-exam-guide.html':    'salesforce-certified-business-analyst.html',

    # Long → short: Certs C
    'salesforce-certified-account-engagement-pardot-consultant.html':  'salesforce-certified-account-engagement.html',
    'salesforce-certified-business-analyst-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-certified-business-analyst.html',
    'salesforce-certified-crm-analytics-and-einstein-discovery-consultant.html': 'salesforce-certified-crm-analytics-and.html',
    'salesforce-certified-data-cloud-consultant.html':              'salesforce-certified-data-cloud.html',
    'salesforce-certified-education-cloud-consultant-exam.html':    'salesforce-certified-education-cloud.html',
    'salesforce-certified-experience-cloud-consultant.html':        'salesforce-certified-experience-cloud.html',
    'salesforce-certified-field-service-consultant.html':           'salesforce-certified-field-service.html',
    'salesforce-certified-industries-cpq-developer-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-certified-industries-cpq.html',
    'salesforce-certified-marketing-cloud-engagement-consultant.html': 'salesforce-certified-marketing-cloud.html',
    'salesforce-certified-nonprofit-cloud-consultant.html':         'salesforce-certified-nonprofit-cloud.html',
    'salesforce-certified-nonprofit-success-pack-consultant.html':  'salesforce-certified-nonprofit-success.html',
    'salesforce-certified-omnistudio-consultant.html':              'salesforce-certified-omnistudio.html',
    'salesforce-certified-platform-data-architect-exam-guide-study-plan.html': 'salesforce-certified-platform-data.html',
    'salesforce-certified-revenue-cloud-consultant.html':           'salesforce-certified-revenue-cloud.html',
    'salesforce-certified-slack-developer-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-certified-slack-developer.html',
    'salesforce-certified-tableau-consultant.html':                 'salesforce-certified-tableau-consultant.html',  # already correct but just in case

    # Long → short: Certs C–P (CPQ, Communications, Consumer Goods, Contact, etc.)
    'cpq-and-billing-consultant-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'cpq-and-billing-consultant-accredited.html',
    'salesforce-communications-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-communications-cloud.html',
    'salesforce-consumer-goods-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-consumer-goods-cloud.html',
    'salesforce-consumer-goods-cloud-trade-promotion-management-ap-winter-26-domains-sample-questions.html': 'salesforce-consumer-goods-cloud-trade.html',
    'salesforce-contact-center-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-contact-center-accredited.html',
    'salesforce-cpq-specialist-certification-exam-guide.html':      'salesforce-cpq-specialist-certification.html',
    'salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html': 'salesforce-cta-certification-path-how.html',

    # Long → short: D
    'salesforce-development-lifecycle-deployment-architect-exam-guide-devops-release-strategy.html': 'salesforce-development-lifecycle.html',

    # Long → short: E–I
    'energy-and-utilities-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'energy-and-utilities-cloud-accredited.html',
    'financial-services-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'financial-services-cloud-accredited.html',
    'salesforce-health-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-health-cloud-accredited.html',
    'salesforce-heroku-architect-exam-guide-apps-data-services-integrations.html': 'salesforce-heroku-architect-exam-guide.html',
    'salesforce-heroku-developer-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-heroku-developer-accredited.html',
    'salesforce-identity-access-management-architect-exam-guide-sso-oauth-security.html': 'salesforce-identity-access-management.html',
    'salesforce-integration-architect-exam-guide-apis-events-integration-patterns.html': 'salesforce-integration-architect-exam.html',

    # Long → short: J–M
    'salesforce-javascript-developer-i-js-dev-101-exam-guide-winter-26-syllabus-questions.html': 'salesforce-javascript-developer-i-exam.html',
    'salesforce-loyalty-management-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-loyalty-management.html',
    'salesforce-manufacturing-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-manufacturing-cloud.html',
    'marketing-cloud-advanced-cross-channel-accredited-professional-exam-guide-winter-26-journeys-data-personalization.html': 'marketing-cloud-advanced-cross-channel.html',
    'marketing-cloud-engagement-foundations-certification.html':    'salesforce-certified-marketing-cloud_01694014658.html',
    'marketing-cloud-intelligence-accredited-professional-exam-guide-winter-26-data-harmonization-dashboards.html': 'marketing-cloud-intelligence-accredited.html',
    'marketing-cloud-personalization-accredited-professional-exam-guide-winter-26-real-time-web-journey-personalization.html': 'marketing-cloud-personalization.html',
    'media-cloud-accredited-professional-exam-guide-winter-26-ad-sales-rights-campaign-management.html': 'media-cloud-accredited-professional.html',
    'mulesoft-integration-foundations-certification.html':          'salesforce-certified-mulesoft.html',
    'salesforce-marketing-cloud-account-engagement-consultant-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-account.html',
    'salesforce-marketing-cloud-account-engagement-specialist-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-account_22.html',
    'salesforce-marketing-cloud-administrator-certification-exam-guide.html': 'salesforce-marketing-cloud.html',
    'salesforce-marketing-cloud-developer-exam-guide-mce-dev-201-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-developer.html',
    'salesforce-marketing-cloud-email-specialist-exam-guide-mce-101-winter-26-objectives.html': 'salesforce-marketing-cloud-email.html',
    'salesforce-marketing-cloud-email-specialist-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-email.html',
    'salesforce-marketing-cloud-engagement-administrator-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-engagement.html',
    'salesforce-marketing-cloud-engagement-consultant-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-engagement_22.html',
    'salesforce-marketing-cloud-engagement-developer-exam-guide-winter-26-ampscript-apis-data-modeling.html': 'salesforce-marketing-cloud-engagement_97.html',
    'salesforce-mulesoft-developer-exam-guide-mule-dev-201-winter-26-apis-dataweave-integrations.html': 'salesforce-mulesoft-developer-exam.html',
    'salesforce-mulesoft-developer-i-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-mulesoft-developer-exam.html',
    'salesforce-mulesoft-developer-ii-exam-guide-mule-dev-301-winter-26-apis-security-devops-integrations.html': 'salesforce-mulesoft-developer-ii-exam.html',
    'salesforce-mulesoft-hyperautomation-developer-exam-guide-mule-dev-202-winter-26-rpa-composer-flow-orchestration.html': 'salesforce-mulesoft-hyperautomation.html',

    # Long → short: N–P
    'net-zero-cloud-accredited-professional-exam-guide-winter-26-emissions-data-reporting.html': 'net-zero-cloud-accredited-professional.html',
    'salesforce-agentforce-specialist-exam-guide-winter-26-ai-agents-prompt-builder-data-cloud.html': 'salesforce-agentforce-specialist-exam.html',
    'salesforce-agentforce-specialist-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-agentforce-specialist-exam.html',
    'salesforce-omnistudio-developer-exam-guide-plat-dev-210-winter-26-domains-practice-questions.html': 'salesforce-omnistudio-developer-exam.html',
    'order-management-administrator-accredited-professional-exam-guide-winter-26-orders-fulfillment-orchestration.html': 'order-management-administrator.html',
    'order-management-developer-accredited-professional-exam-guide-winter-26-extensibility-integrations-orchestration.html': 'order-management-developer-accredited.html',
    'salesforce-platform-app-builder-exam-guide-crt-402-winter-26-syllabus-practice-questions.html': 'salesforce-platform-app-builder-exam.html',
    'salesforce-platform-developer-exam-guide-winter-26-syllabus-questions.html': 'salesforce-platform-developer-exam.html',
    'salesforce-platform-developer-i-exam-guide-pdx-101-winter-26-syllabus-practice-questions.html': 'salesforce-platform-developer-exam.html',
    'salesforce-platform-developer-ii-exam-guide-pdx-201-winter-26-syllabus-practice-questions.html': 'salesforce-platform-developer-ii-pdii.html',
    'salesforce-platform-developer-ii-pdii-exam-guide-winter-26-syllabus-questions.html': 'salesforce-platform-developer-ii-pdii.html',
    'salesforce-platform-strategy-designer-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-platform-strategy-designer.html',
    'process-automation-accredited-professional-exam-guide-winter-26-flow-orchestration-integration.html': 'process-automation-accredited.html',
    'public-sector-solutions-accredited-professional-exam-guide-winter-26-licensing-cases-digital-services.html': 'public-sector-solutions-accredited.html',

    # Long → short: S
    'salesforce-sales-cloud-consultant-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-sales-cloud-consultant.html',
    'salesforce-sales-cloud-consultant-certification-exam-guide.html': 'salesforce-sales-cloud-consultant.html',
    'salesforce-sales-professional-credential-exam-guide.html':     'salesforce-sales-professional.html',
    'salesforce-sales-professional-credential-exam-guide-winter-26-skills-objectives-sample-questions.html': 'salesforce-sales-professional.html',
    'salesforce-service-cloud-consultant-certification-exam-guide.html': 'salesforce-service-cloud-consultant.html',
    'salesforce-sharing-visibility-architect-exam-guide-security-model-data-access.html': 'salesforce-sharing-visibility-architect.html',
    'salesforce-slack-administrator-certification-exam-guide.html': 'salesforce-slack-administrator.html',
    'salesforce-slack-consultant.html':                             'salesforce-certified-slack-consultant.html',

    # Long → short: U–Z
    'salesforce-ux-designer-exam-guide-winter-26-objectives-ux-methods-practice-questions.html': 'salesforce-ux-designer-exam-guide.html',
    'salesforce-application-architect-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-certified-application.html',
    'salesforce-certified-technical-architect-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-certified-technical.html',
}

# ── Fetch all pages with IDs ───────────────────────────────────────────────────
all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, fields='items(id,title,url)', status='LIVE').execute().get('items', [])
valid_slugs = {p['url'].split('/p/')[-1] for p in all_pages}
link_pat = re.compile(r'href="((?:https?://salesforcesamples\.blogspot\.com)?/p/[^"]+)"')

total_pages_fixed = 0
total_links_fixed = 0

for p in all_pages:
    page_slug = p['url'].split('/p/')[-1]
    content = service.pages().get(blogId=BLOG_ID, pageId=p['id'], fields='content').execute().get('content', '')

    # Find all broken links in this page
    all_links = link_pat.findall(content)
    broken = [l for l in all_links if l.split('/p/')[-1] not in valid_slugs]
    if not broken:
        continue

    new_content = content
    page_fixed = 0

    for broken_link in set(broken):
        broken_slug = broken_link.split('/p/')[-1]
        correct_slug = SLUG_MAP.get(broken_slug)

        if not correct_slug:
            print(f"  ⚠ No mapping for: {broken_slug} (in {page_slug})")
            continue

        if correct_slug not in valid_slugs:
            print(f"  ⚠ Target slug also invalid: {correct_slug} (for {broken_slug})")
            continue

        # Replace both absolute and relative forms
        abs_broken  = f'{BASE}/p/{broken_slug}'
        abs_correct = f'{BASE}/p/{correct_slug}'
        rel_broken  = f'/p/{broken_slug}'
        rel_correct = f'/p/{correct_slug}'

        count = new_content.count(abs_broken) + new_content.count(rel_broken)
        new_content = new_content.replace(abs_broken, abs_correct)
        new_content = new_content.replace(rel_broken, rel_correct)

        if count:
            page_fixed += count

    if new_content != content:
        service.pages().update(blogId=BLOG_ID, pageId=p['id'], body={
            'title': p['title'], 'content': new_content
        }).execute()
        print(f"  ✓ [{page_fixed} fixes] {page_slug}")
        total_pages_fixed += 1
        total_links_fixed += page_fixed
        time.sleep(0.8)

print(f"\n{'='*50}")
print(f"Done. {total_pages_fixed} pages updated, {total_links_fixed} links fixed.")
