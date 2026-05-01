import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from difflib import SequenceMatcher

creds = Credentials.from_authorized_user_file('token.json', ['https://www.googleapis.com/auth/blogger'])
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

# Get all actual page slugs
result = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE').execute()
pages = result.get('items', [])
actual_slugs = {p['url'].split('/p/')[-1] for p in pages}

# Manual overrides for known mappings
manual_map = {
    'salesforce-advanced-administrator-exam-guide.html': 'salesforce-advanced-administrator.html',
    'salesforce-administrator-certification-exam-guide.html': 'salesforce-administrator-certification.html',
    'salesforce-accredited-professional-credentials-guide-all-ap-exams.html': 'salesforce-accredited-professional.html',
    'salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html': 'salesforce-cta-certification-path-how.html',
    'salesforce-administrator-certifications.html': 'salesforce-administrator.html',
    'salesforce-data-analyst.html': 'salesforce-certifications-guide-all.html',
    'salesforce-data-architect.html': 'salesforce-certified-platform-data.html',
    # Long slug → short slug patterns
    'public-sector-solutions-accredited-professional-exam-guide-winter-26-licensing-cases-digital-services.html': 'public-sector-solutions-accredited.html',
    'process-automation-accredited-professional-exam-guide-winter-26-flow-orchestration-integration.html': 'process-automation-accredited.html',
    'order-management-developer-accredited-professional-exam-guide-winter-26-extensibility-integrations-orchestration.html': 'order-management-developer-accredited.html',
    'order-management-administrator-accredited-professional-exam-guide-winter-26-orders-fulfillment-orchestration.html': 'order-management-administrator.html',
    'net-zero-cloud-accredited-professional-exam-guide-winter-26-emissions-data-reporting.html': 'net-zero-cloud-accredited-professional.html',
    'media-cloud-accredited-professional-exam-guide-winter-26-ad-sales-rights-campaign-management.html': 'media-cloud-accredited-professional.html',
    'marketing-cloud-intelligence-accredited-professional-exam-guide-winter-26-data-harmonization-dashboards.html': 'marketing-cloud-intelligence-accredited.html',
    'marketing-cloud-personalization-accredited-professional-exam-guide-winter-26-real-time-web-journey-personalization.html': 'marketing-cloud-personalization.html',
    'marketing-cloud-advanced-cross-channel-accredited-professional-exam-guide-winter-26-journeys-data-personalization.html': 'marketing-cloud-advanced-cross-channel.html',
    'salesforce-manufacturing-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-manufacturing-cloud.html',
    'salesforce-loyalty-management-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-loyalty-management.html',
    'salesforce-heroku-developer-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-heroku-developer-accredited.html',
    'salesforce-health-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-health-cloud-accredited.html',
    'financial-services-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'financial-services-cloud-accredited.html',
    'energy-and-utilities-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'energy-and-utilities-cloud-accredited.html',
    'cpq-and-billing-consultant-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'cpq-and-billing-consultant-accredited.html',
    'salesforce-contact-center-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-contact-center-accredited.html',
    'salesforce-consumer-goods-cloud-trade-promotion-management-ap-winter-26-domains-sample-questions.html': 'salesforce-consumer-goods-cloud-trade.html',
    'salesforce-consumer-goods-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-consumer-goods-cloud.html',
    'salesforce-communications-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-communications-cloud.html',
    'b2b-commerce-for-developers-accredited-professional-exam-guide-winter-26.html': 'b2b-commerce-for-developers-accredited.html',
    'b2b-commerce-for-administrators-accredited-professional-exam-guide-winter-26.html': 'b2b-commerce-for-administrators.html',
    'advanced-field-service-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'advanced-field-service-accredited.html',
    'salesforce-heroku-architect-exam-guide-apps-data-services-integrations.html': 'salesforce-heroku-architect-exam-guide.html',
    'salesforce-b2c-commerce-architect-exam-guide-sfcc-architecture-multi-site-design.html': 'salesforce-b2c-commerce-architect-exam.html',
    'salesforce-b2c-solution-architect-exam-guide-multi-cloud-b2c-experiences.html': 'salesforce-b2c-solution-architect-exam.html',
    'salesforce-b2b-solution-architect-exam-guide-multi-cloud-b2b-architectures.html': 'salesforce-b2b-solution-architect-exam.html',
    'salesforce-development-lifecycle-deployment-architect-exam-guide-devops-release-strategy.html': 'salesforce-development-lifecycle.html',
    'salesforce-sharing-visibility-architect-exam-guide-security-model-data-access.html': 'salesforce-sharing-visibility-architect.html',
    'salesforce-integration-architect-exam-guide-apis-events-integration-patterns.html': 'salesforce-integration-architect-exam.html',
    'salesforce-identity-access-management-architect-exam-guide-sso-oauth-security.html': 'salesforce-identity-access-management.html',
    'salesforce-certified-platform-data-architect-exam-guide-study-plan.html': 'salesforce-certified-platform-data.html',
    'salesforce-certified-business-analyst-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-certified-business-analyst.html',
    'salesforce-platform-strategy-designer-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-platform-strategy-designer.html',
    'salesforce-ux-designer-exam-guide-winter-26-objectives-ux-methods-practice-questions.html': 'salesforce-ux-designer-exam-guide.html',
    'salesforce-marketing-cloud-engagement-developer-exam-guide-winter-26-ampscript-apis-data-modeling.html': 'salesforce-marketing-cloud-engagement_97.html',
    'salesforce-marketing-cloud-engagement-consultant-exam-guide-winter-26-journeys-data-strategy.html': 'salesforce-marketing-cloud-engagement_3.html',
    'salesforce-marketing-cloud-engagement-consultant-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-engagement_22.html',
    'salesforce-marketing-cloud-engagement-administrator-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-engagement.html',
    'salesforce-marketing-cloud-email-specialist-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-email.html',
    'salesforce-marketing-cloud-account-engagement-specialist-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-account_22.html',
    'salesforce-marketing-cloud-account-engagement-consultant-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-account.html',
    'salesforce-sales-professional-credential-exam-guide-winter-26-skills-objectives-sample-questions.html': 'salesforce-sales-professional.html',
    'salesforce-mulesoft-hyperautomation-developer-exam-guide-mule-dev-202-winter-26-rpa-composer-flow-orchestration.html': 'salesforce-mulesoft-hyperautomation.html',
    'salesforce-mulesoft-developer-ii-exam-guide-mule-dev-301-winter-26-apis-security-devops-integrations.html': 'salesforce-mulesoft-developer-ii-exam.html',
    'salesforce-agentforce-specialist-exam-guide-winter-26-ai-agents-prompt-builder-data-cloud.html': 'salesforce-agentforce-specialist-exam.html',
    'salesforce-mulesoft-developer-exam-guide-mule-dev-201-winter-26-apis-dataweave-integrations.html': 'salesforce-mulesoft-developer-exam.html',
    'salesforce-certified-slack-developer-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-certified-slack-developer.html',
    'salesforce-b2b-commerce-developer-exam-guide-winter-26-architecture-apis-customization.html': 'salesforce-b2b-commerce-developer-exam.html',
    'salesforce-certified-industries-cpq-developer-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-certified-industries-cpq.html',
    'salesforce-marketing-cloud-developer-exam-guide-2025-ampscript-apis-data-modeling.html': 'salesforce-marketing-cloud-developer_21.html',
    'salesforce-b2c-commerce-developer-exam-guide-winter-26-sfra-cartridges-ocapi.html': 'salesforce-b2c-commerce-developer-exam.html',
    'salesforce-javascript-developer-i-exam-guide-winter-26-domains-js-topics-practice-questions.html': 'salesforce-javascript-developer-i-exam.html',
    'salesforce-omnistudio-developer-exam-guide-plat-dev-210-winter-26-domains-practice-questions.html': 'salesforce-omnistudio-developer-exam.html',
    'salesforce-marketing-cloud-developer-exam-guide-mce-dev-201-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-developer.html',
    'salesforce-platform-app-builder-exam-guide-crt-402-winter-26-syllabus-practice-questions.html': 'salesforce-platform-app-builder-exam.html',
    'salesforce-b2c-commerce-cloud-developer-exam-guide-ccd-101-winter-26-objectives-sample-questions.html': 'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-javascript-developer-i-js-dev-101-exam-guide-winter-26-syllabus-questions.html': 'salesforce-javascript-developer-i-js.html',
    'salesforce-platform-developer-ii-pdii-exam-guide-winter-26-syllabus-questions.html': 'salesforce-platform-developer-ii-pdii.html',
    'salesforce-platform-developer-exam-guide-winter-26-syllabus-questions.html': 'salesforce-platform-developer-exam.html',
    'salesforce-slack-administrator-certification-exam-guide.html': 'salesforce-slack-administrator.html',
    'salesforce-slack-consultant.html': 'salesforce-certified-slack-consultant.html',
    'salesforce-certified-nonprofit-success-pack-consultant.html': 'salesforce-certified-nonprofit-success.html',
    'salesforce-certified-marketing-cloud-engagement-consultant.html': 'salesforce-certified-marketing-cloud.html',
    'salesforce-certified-omnistudio-consultant.html': 'salesforce-certified-omnistudio.html',
    'salesforce-certified-education-cloud-consultant-exam.html': 'salesforce-certified-education-cloud.html',
    'salesforce-certified-nonprofit-cloud-consultant.html': 'salesforce-certified-nonprofit-cloud.html',
    'salesforce-certified-crm-analytics-and-einstein-discovery-consultant.html': 'salesforce-certified-crm-analytics-and.html',
    'salesforce-certified-data-cloud-consultant.html': 'salesforce-certified-data-cloud.html',
    'salesforce-certified-revenue-cloud-consultant.html': 'salesforce-certified-revenue-cloud.html',
    'salesforce-certified-field-service-consultant.html': 'salesforce-certified-field-service.html',
    'salesforce-certified-experience-cloud-consultant.html': 'salesforce-certified-experience-cloud.html',
    'salesforce-certified-account-engagement-pardot-consultant.html': 'salesforce-certified-account-engagement.html',
    'salesforce-service-cloud-consultant-certification-exam-guide.html': 'salesforce-service-cloud-consultant.html',
    'salesforce-sales-cloud-consultant-certification-exam-guide.html': 'salesforce-sales-cloud-consultant.html',
    'salesforce-marketing-cloud-administrator-certification-exam-guide.html': 'salesforce-marketing-cloud.html',
    'salesforce-ai-specialist-certification-exam-guide.html': 'salesforce-ai-specialist-certification.html',
    'salesforce-business-analyst-certification-exam-guide.html': 'salesforce-business-analyst.html',
    'salesforce-cpq-specialist-certification-exam-guide.html': 'salesforce-cpq-specialist-certification.html',
    'salesforce-platform-app-builder-certification-exam-guide.html': 'salesforce-platform-app-builder.html',
    # Missing pages — link to certifications guide
    'tableau-data-analyst.html': 'salesforce-certifications-guide-all.html',
    'tableau-server-administrator.html': 'salesforce-certifications-guide-all.html',
    'tableau-architect.html': 'salesforce-certifications-guide-all.html',
    'tableau-consultant.html': 'salesforce-certifications-guide-all.html',
    'salesforce-platform-foundations-certification.html': 'salesforce-certifications-guide-all.html',
    'marketing-cloud-engagement-foundations-certification.html': 'salesforce-certifications-guide-all.html',
    'salesforce-ai-associate-certification.html': 'salesforce-certifications-guide-all.html',
    'mulesoft-integration-foundations-certification.html': 'salesforce-certifications-guide-all.html',
}

BASE = 'https://salesforcesamples.blogspot.com/p/'

def fix_content(content):
    replacements = 0
    for broken, fixed in manual_map.items():
        broken_url = BASE + broken
        fixed_url = BASE + fixed
        if broken_url in content:
            content = content.replace(broken_url, fixed_url)
            replacements += 1
    return content, replacements

# Fix all pages
print(f"Processing {len(pages)} pages...")
total_fixed = 0
pages_fixed = 0

for i, page in enumerate(pages):
    slug = page['url'].split('/p/')[-1]
    content = page.get('content', '')
    fixed_content, reps = fix_content(content)
    
    if reps > 0:
        service.pages().update(blogId=BLOG_ID, pageId=page['id'],
            body={'title': page['title'], 'content': fixed_content}).execute()
        pages_fixed += 1
        total_fixed += reps
        print(f"  ✅ Fixed {reps} links in: {slug}")
        if i % 10 == 0:
            time.sleep(1)  # Rate limit
    
print(f"\n✅ Done: {pages_fixed} pages updated, {total_fixed} link replacements")
