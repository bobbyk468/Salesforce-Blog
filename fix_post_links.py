import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json', ['https://www.googleapis.com/auth/blogger'])
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

BASE = 'https://salesforcesamples.blogspot.com/p/'
BASE_HTTP = 'http://salesforcesamples.blogspot.com/p/'

fix_map = {
    # Most frequent
    'salesforce-certifications-guide.html': 'salesforce-certifications-guide-all.html',
    'salesforce-business-analyst-certification-exam-guide.html': 'salesforce-business-analyst.html',
    'salesforce-javascript-developer-i-js-dev-101-exam-guide-winter-26-syllabus-questions.html': 'salesforce-javascript-developer-i-js.html',
    'advanced-field-service-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'advanced-field-service-accredited.html',
    'cpq-and-billing-consultant-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'cpq-and-billing-consultant-accredited.html',
    'salesforce-certified-account-engagement-pardot-consultant.html': 'salesforce-certified-account-engagement.html',
    'salesforce-advanced-administrator-exam-guide.html': 'salesforce-advanced-administrator.html',
    'order-management-developer-accredited-professional-exam-guide-winter-26-extensibility-integrations-orchestration.html': 'order-management-developer-accredited.html',
    'salesforce-b2c-commerce-cloud-developer-exam-guide-ccd-101-winter-26-objectives-sample-questions.html': 'salesforce-b2c-commerce-cloud-developer.html',
    'salesforce-b2c-commerce-developer-exam-guide-winter-26-sfra-cartridges-ocapi.html': 'salesforce-b2c-commerce-developer-exam.html',
    'salesforce-certified-industries-cpq-developer-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-certified-industries-cpq.html',
    'salesforce-certified-slack-developer-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-certified-slack-developer.html',
    'salesforce-heroku-developer-accredited-professional-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-heroku-developer-accredited.html',
    'salesforce-agentforce-specialist-exam-guide-winter-26-ai-agents-prompt-builder-data-cloud.html': 'salesforce-agentforce-specialist-exam.html',
    'b2b-commerce-for-administrators-accredited-professional-exam-guide-winter-26.html': 'b2b-commerce-for-administrators.html',
    'order-management-administrator-accredited-professional-exam-guide-winter-26-orders-fulfillment-orchestration.html': 'order-management-administrator.html',
    'salesforce-certified-business-analyst-exam-guide-winter-26-domains-sample-questions.html': 'salesforce-certified-business-analyst.html',
    'salesforce-ai-associate-certification.html': 'salesforce-certifications-guide-all.html',  # no page exists
    'salesforce-ai-specialist-certification-exam-guide.html': 'salesforce-ai-specialist-certification.html',
    'salesforce-administrator-certifications.html': 'salesforce-administrator.html',
    'salesforce-platform-developer-i-exam-guide-pdx-101-winter-26-syllabus-practice-questions.html': 'salesforce-platform-developer-exam.html',
    'salesforce-marketing-cloud-email-specialist-exam-guide-mce-101-winter-26-objectives.html': 'salesforce-marketing-cloud-email.html',
    'salesforce-application-architect-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-architect-certifications.html',
    'salesforce-certified-crm-analytics-and-einstein-discovery-consultant.html': 'salesforce-certified-crm-analytics-and.html',
    'salesforce-platform-app-builder-exam-guide-crt-402-winter-26-syllabus-practice-questions.html': 'salesforce-platform-app-builder-exam.html',
    'salesforce-platform-developer-ii-exam-guide-pdx-201-winter-26-syllabus-practice-questions.html': 'salesforce-platform-developer-ii-pdii.html',
    'salesforce-sales-cloud-consultant-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-sales-cloud-consultant.html',
    'salesforce-service-cloud-consultant-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-service-cloud-consultant.html',
    'salesforce-agentforce-specialist-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-agentforce-specialist-exam.html',
    'salesforce-certified-technical-architect-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-cta-certification-path-how.html',
    'salesforce-mulesoft-developer-i-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-mulesoft-developer-exam.html',
    'salesforce-tableau-desktop-specialist-exam-guide-winter-26-objectives-sample-questions.html': 'salesforce-certifications-guide-all.html',  # no tableau page
    'salesforce-b2b-solution-architect-exam-guide-multi-cloud-b2b-architectures.html': 'salesforce-b2b-solution-architect-exam.html',
    'salesforce-b2c-commerce-architect-exam-guide-sfcc-architecture-multi-site-design.html': 'salesforce-b2c-commerce-architect-exam.html',
    'salesforce-b2c-solution-architect-exam-guide-multi-cloud-b2c-experiences.html': 'salesforce-b2c-solution-architect-exam.html',
    'salesforce-certified-platform-data-architect-exam-guide-study-plan.html': 'salesforce-certified-platform-data.html',
    'salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html': 'salesforce-cta-certification-path-how.html',
    'marketing-cloud-advanced-cross-channel-accredited-professional-exam-guide-winter-26-journeys-data-personalization.html': 'marketing-cloud-advanced-cross-channel.html',
    'marketing-cloud-engagement-foundations-certification.html': 'salesforce-certifications-guide-all.html',
    'marketing-cloud-intelligence-accredited-professional-exam-guide-winter-26-data-harmonization-dashboards.html': 'marketing-cloud-intelligence-accredited.html',
    'marketing-cloud-personalization-accredited-professional-exam-guide-winter-26-real-time-web-journey-personalization.html': 'marketing-cloud-personalization.html',
    'salesforce-certified-marketing-cloud-engagement-consultant.html': 'salesforce-certified-marketing-cloud.html',
    'salesforce-development-lifecycle-deployment-architect-exam-guide-devops-release-strategy.html': 'salesforce-development-lifecycle.html',
    'salesforce-certified-data-cloud-consultant.html': 'salesforce-certified-data-cloud.html',
    'salesforce-marketing-cloud-account-engagement-specialist-exam-guide-winter-26-syllabus-practice-questions.html': 'salesforce-marketing-cloud-account_22.html',
    'salesforce-marketing-cloud-developer-exam-guide-mce-dev-201-winter-26-objectives-sample-questions.html': 'salesforce-marketing-cloud-developer.html',
    'salesforce-heroku-architect-exam-guide-apps-data-services-integrations.html': 'salesforce-heroku-architect-exam-guide.html',
}

def fix_content(content):
    count = 0
    for broken, fixed in fix_map.items():
        for base in [BASE, BASE_HTTP]:
            old = base + broken
            new = BASE + fixed
            if old in content:
                content = content.replace(old, new)
                count += 1
    return content, count

# Fetch and fix all posts
posts_result = service.posts().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fetchBodies=True).execute()
all_posts = posts_result.get('items', [])
print(f"Checking {len(all_posts)} posts...")

updated = 0
for i, post in enumerate(all_posts):
    content = post.get('content', '')
    fixed, count = fix_content(content)
    if count > 0:
        service.posts().update(blogId=BLOG_ID, postId=post['id'],
            body={'title': post['title'], 'content': fixed, 'status': 'LIVE'}, publish=True).execute()
        updated += 1
        print(f"  ✅ [{count}] {post['url'].split('blogspot.com')[-1]}")
        if updated % 10 == 0:
            time.sleep(2)

print(f"\n✅ Done: {updated} posts updated")
