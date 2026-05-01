"""
SEO Fix #4 — Add "Related Certifications" section to every cert page.

Why: Google uses internal link density as a topical authority signal.
Each cert page will get 3-4 related cert cards pointing to neighboring certs
in the same track. This:
  - Increases time-on-site (user discovers more pages)
  - Distributes PageRank across the site
  - Signals topical depth to Google
  - Reduces bounce rate

Skips: hub pages, resource guide pages (they already have full cert grids).
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE    = 'https://salesforcesamples.blogspot.com'
ALL     = f'{BASE}/p/salesforce-certifications-guide-all.html'

# ── Related cert map: slug → [(label, slug), ...] ──────────────────────────
RELATED = {
    # Administrator Track
    'salesforce-administrator-certification.html': [
        ('Advanced Administrator', 'salesforce-advanced-administrator.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('Platform Foundations', 'salesforce-certified-platform.html'),
        ('All Admin Certifications', 'salesforce-administrator.html'),
    ],
    'salesforce-advanced-administrator.html': [
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('All Admin Certifications', 'salesforce-administrator.html'),
    ],
    'salesforce-platform-app-builder-exam.html': [
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('Advanced Administrator', 'salesforce-advanced-administrator.html'),
        ('All Admin Certifications', 'salesforce-administrator.html'),
    ],
    'salesforce-certified-platform.html': [
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Sales Foundations', 'salesforce-certified-sales-foundations.html'),
        ('MuleSoft Integration Foundations', 'salesforce-certified-mulesoft.html'),
        ('All Admin Certifications', 'salesforce-administrator.html'),
    ],
    'salesforce-slack-administrator.html': [
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Slack Developer', 'salesforce-certified-slack-developer.html'),
        ('Slack Consultant', 'salesforce-certified-slack-consultant.html'),
        ('All Admin Certifications', 'salesforce-administrator.html'),
    ],
    'salesforce-marketing-cloud.html': [
        ('Marketing Cloud Engagement Administrator', 'salesforce-marketing-cloud-engagement.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Developer', 'salesforce-marketing-cloud-developer.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    'salesforce-marketing-cloud-engagement.html': [
        ('Marketing Cloud Administrator', 'salesforce-marketing-cloud.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    # Developer Track
    'salesforce-platform-developer-exam.html': [
        ('Platform Developer II', 'salesforce-platform-developer-ii-pdii.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('JavaScript Developer I', 'salesforce-javascript-developer-i-exam.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-platform-developer-ii-pdii.html': [
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('JavaScript Developer I', 'salesforce-javascript-developer-i-exam.html'),
        ('OmniStudio Developer', 'salesforce-omnistudio-developer-exam.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-javascript-developer-i-exam.html': [
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('Platform Developer II', 'salesforce-platform-developer-ii-pdii.html'),
        ('Slack Developer', 'salesforce-certified-slack-developer.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-omnistudio-developer-exam.html': [
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('OmniStudio Consultant', 'salesforce-certified-omnistudio.html'),
        ('Industries CPQ Developer', 'salesforce-certified-industries-cpq.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-b2c-commerce-cloud-developer.html': [
        ('B2C Commerce Architect', 'salesforce-b2c-commerce-architect-exam.html'),
        ('B2C Solution Architect', 'salesforce-b2c-solution-architect-exam.html'),
        ('B2B Commerce Developer', 'salesforce-b2b-commerce-developer-exam.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-b2b-commerce-developer-exam.html': [
        ('B2C Commerce Cloud Developer', 'salesforce-b2c-commerce-cloud-developer.html'),
        ('B2B Solution Architect', 'salesforce-b2b-solution-architect-exam.html'),
        ('B2B Commerce for Developers AP', 'b2b-commerce-for-developers-accredited.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-certified-industries-cpq.html': [
        ('CPQ Specialist', 'salesforce-cpq-specialist-certification.html'),
        ('OmniStudio Developer', 'salesforce-omnistudio-developer-exam.html'),
        ('Revenue Cloud Consultant', 'salesforce-certified-revenue-cloud.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-certified-slack-developer.html': [
        ('Slack Administrator', 'salesforce-slack-administrator.html'),
        ('Slack Consultant', 'salesforce-certified-slack-consultant.html'),
        ('JavaScript Developer I', 'salesforce-javascript-developer-i-exam.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-mulesoft-developer-exam.html': [
        ('MuleSoft Developer II', 'salesforce-mulesoft-developer-ii-exam.html'),
        ('MuleSoft Hyperautomation Developer', 'salesforce-mulesoft-hyperautomation.html'),
        ('MuleSoft Integration Foundations', 'salesforce-certified-mulesoft.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-mulesoft-developer-ii-exam.html': [
        ('MuleSoft Developer I', 'salesforce-mulesoft-developer-exam.html'),
        ('MuleSoft Hyperautomation Developer', 'salesforce-mulesoft-hyperautomation.html'),
        ('MuleSoft Platform Architect I', 'salesforce-certified-mulesoft-platform.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-mulesoft-hyperautomation.html': [
        ('MuleSoft Developer I', 'salesforce-mulesoft-developer-exam.html'),
        ('MuleSoft Developer II', 'salesforce-mulesoft-developer-ii-exam.html'),
        ('MuleSoft Integration Foundations', 'salesforce-certified-mulesoft.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-certified-mulesoft.html': [
        ('MuleSoft Developer I', 'salesforce-mulesoft-developer-exam.html'),
        ('MuleSoft Catalyst Consultant', 'salesforce-certified-mulesoft-catalyst.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-certified-platform-data.html': [
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('Data Cloud Consultant', 'salesforce-certified-data-cloud.html'),
        ('Sharing & Visibility Architect', 'salesforce-sharing-visibility-architect.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-marketing-cloud-developer.html': [
        ('Marketing Cloud Engagement Developer', 'salesforce-marketing-cloud-engagement_97.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Administrator', 'salesforce-marketing-cloud.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    'salesforce-marketing-cloud-engagement_97.html': [
        ('Marketing Cloud Developer', 'salesforce-marketing-cloud-developer.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('All Developer Certifications', 'salesforce-developer-certifications.html'),
    ],
    # Architect Track
    'salesforce-certified-application.html': [
        ('System Architect', 'salesforce-certified-system-architect.html'),
        ('Technical Architect (CTA)', 'salesforce-cta-certification-path-how.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-certified-system-architect.html': [
        ('Application Architect', 'salesforce-certified-application.html'),
        ('Technical Architect (CTA)', 'salesforce-cta-certification-path-how.html'),
        ('Identity & Access Management Architect', 'salesforce-identity-access-management.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-certified-technical.html': [
        ('Technical Architect Review Board', 'salesforce-certified-technical_01637671919.html'),
        ('Application Architect', 'salesforce-certified-application.html'),
        ('System Architect', 'salesforce-certified-system-architect.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-certified-technical_01637671919.html': [
        ('Technical Architect Evaluation', 'salesforce-certified-technical.html'),
        ('Application Architect', 'salesforce-certified-application.html'),
        ('CTA Certification Path', 'salesforce-cta-certification-path-how.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-b2b-solution-architect-exam.html': [
        ('B2C Solution Architect', 'salesforce-b2c-solution-architect-exam.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('B2B Commerce Developer', 'salesforce-b2b-commerce-developer-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-b2c-commerce-architect-exam.html': [
        ('B2C Commerce Cloud Developer', 'salesforce-b2c-commerce-cloud-developer.html'),
        ('B2C Solution Architect', 'salesforce-b2c-solution-architect-exam.html'),
        ('Heroku Architect', 'salesforce-heroku-architect-exam-guide.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-b2c-solution-architect-exam.html': [
        ('B2B Solution Architect', 'salesforce-b2b-solution-architect-exam.html'),
        ('B2C Commerce Architect', 'salesforce-b2c-commerce-architect-exam.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-development-lifecycle.html': [
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('Platform Developer II', 'salesforce-platform-developer-ii-pdii.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-heroku-architect-exam-guide.html': [
        ('Heroku Developer AP', 'salesforce-heroku-developer-accredited.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('B2C Commerce Architect', 'salesforce-b2c-commerce-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-identity-access-management.html': [
        ('Sharing & Visibility Architect', 'salesforce-sharing-visibility-architect.html'),
        ('System Architect', 'salesforce-certified-system-architect.html'),
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-integration-architect-exam.html': [
        ('MuleSoft Developer I', 'salesforce-mulesoft-developer-exam.html'),
        ('MuleSoft Platform Architect I', 'salesforce-certified-mulesoft-platform.html'),
        ('B2B Solution Architect', 'salesforce-b2b-solution-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-sharing-visibility-architect.html': [
        ('Identity & Access Management Architect', 'salesforce-identity-access-management.html'),
        ('Platform Data Architect', 'salesforce-certified-platform-data.html'),
        ('System Architect', 'salesforce-certified-system-architect.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-certified-mulesoft-platform.html': [
        ('MuleSoft Developer II', 'salesforce-mulesoft-developer-ii-exam.html'),
        ('MuleSoft Platform Integration Architect', 'salesforce-certified-mulesoft-platform_01448473433.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-certified-mulesoft-platform_01448473433.html': [
        ('MuleSoft Platform Architect I', 'salesforce-certified-mulesoft-platform.html'),
        ('MuleSoft Developer II', 'salesforce-mulesoft-developer-ii-exam.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    'salesforce-certified-tableau-architect.html': [
        ('Tableau Consultant', 'salesforce-certified-tableau-consultant.html'),
        ('Tableau Server Administrator', 'salesforce-certified-tableau-server.html'),
        ('Tableau Data Analyst', 'salesforce-certified-tableau-data.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
    # Consultant Track
    'salesforce-sales-cloud-consultant.html': [
        ('Service Cloud Consultant', 'salesforce-service-cloud-consultant.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('CPQ Specialist', 'salesforce-cpq-specialist-certification.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-service-cloud-consultant.html': [
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Field Service Consultant', 'salesforce-certified-field-service.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-account-engagement.html': [
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('Marketing Cloud Account Engagement Specialist', 'salesforce-marketing-cloud-account_22.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-crm-analytics-and.html': [
        ('Data Cloud Consultant', 'salesforce-certified-data-cloud.html'),
        ('AI Specialist', 'salesforce-ai-specialist-certification.html'),
        ('Tableau Consultant', 'salesforce-certified-tableau-consultant.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-data-cloud.html': [
        ('CRM Analytics & Einstein Discovery Consultant', 'salesforce-certified-crm-analytics-and.html'),
        ('AI Specialist', 'salesforce-ai-specialist-certification.html'),
        ('Platform Data Architect', 'salesforce-certified-platform-data.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-education-cloud.html': [
        ('Nonprofit Cloud Consultant', 'salesforce-certified-nonprofit-cloud.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-experience-cloud.html': [
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Service Cloud Consultant', 'salesforce-service-cloud-consultant.html'),
        ('OmniStudio Consultant', 'salesforce-certified-omnistudio.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-field-service.html': [
        ('Service Cloud Consultant', 'salesforce-service-cloud-consultant.html'),
        ('Advanced Field Service AP', 'advanced-field-service-accredited.html'),
        ('OmniStudio Consultant', 'salesforce-certified-omnistudio.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-marketing-cloud.html': [
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Account Engagement Consultant', 'salesforce-marketing-cloud-account.html'),
        ('Marketing Cloud Personalization AP', 'marketing-cloud-personalization.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-nonprofit-cloud.html': [
        ('Nonprofit Success Pack Consultant', 'salesforce-certified-nonprofit-success.html'),
        ('Education Cloud Consultant', 'salesforce-certified-education-cloud.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-nonprofit-success.html': [
        ('Nonprofit Cloud Consultant', 'salesforce-certified-nonprofit-cloud.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-omnistudio.html': [
        ('OmniStudio Developer', 'salesforce-omnistudio-developer-exam.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('Industries CPQ Developer', 'salesforce-certified-industries-cpq.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-revenue-cloud.html': [
        ('CPQ Specialist', 'salesforce-cpq-specialist-certification.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Industries CPQ Developer', 'salesforce-certified-industries-cpq.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-slack-consultant.html': [
        ('Slack Administrator', 'salesforce-slack-administrator.html'),
        ('Slack Developer', 'salesforce-certified-slack-developer.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-business-analyst.html': [
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-business-analyst.html': [
        ('Business Analyst', 'salesforce-business-analyst.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-cpq-specialist-certification.html': [
        ('Revenue Cloud Consultant', 'salesforce-certified-revenue-cloud.html'),
        ('CPQ and Billing Consultant AP', 'cpq-and-billing-consultant-accredited.html'),
        ('Industries CPQ Developer', 'salesforce-certified-industries-cpq.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-marketing-cloud-account.html': [
        ('Marketing Cloud Account Engagement Specialist', 'salesforce-marketing-cloud-account_22.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Account Engagement Consultant', 'salesforce-certified-account-engagement.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-marketing-cloud-account_22.html': [
        ('Marketing Cloud Account Engagement Consultant', 'salesforce-marketing-cloud-account.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-marketing-cloud-email.html': [
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('Marketing Cloud Administrator', 'salesforce-marketing-cloud.html'),
        ('Marketing Cloud Account Engagement Specialist', 'salesforce-marketing-cloud-account_22.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    'salesforce-marketing-cloud-engagement_22.html': [
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Engagement Developer', 'salesforce-marketing-cloud-engagement_97.html'),
        ('Marketing Cloud Account Engagement Consultant', 'salesforce-marketing-cloud-account.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    'salesforce-certified-mulesoft-catalyst.html': [
        ('MuleSoft Developer I', 'salesforce-mulesoft-developer-exam.html'),
        ('MuleSoft Integration Foundations', 'salesforce-certified-mulesoft.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    'salesforce-certified-tableau-consultant.html': [
        ('Tableau Architect', 'salesforce-certified-tableau-architect.html'),
        ('Tableau Server Administrator', 'salesforce-certified-tableau-server.html'),
        ('Tableau Data Analyst', 'salesforce-certified-tableau-data.html'),
        ('All Consultant Certifications', 'salesforce-consultant-certifications.html'),
    ],
    # Marketer Track
    'salesforce-agentforce-specialist-exam.html': [
        ('AI Specialist', 'salesforce-ai-specialist-certification.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    'salesforce-ai-specialist-certification.html': [
        ('Agentforce Specialist', 'salesforce-agentforce-specialist-exam.html'),
        ('Data Cloud Consultant', 'salesforce-certified-data-cloud.html'),
        ('CRM Analytics Consultant', 'salesforce-certified-crm-analytics-and.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    'salesforce-sales-professional.html': [
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Sales Foundations', 'salesforce-certified-sales-foundations.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    # Designer Track
    'salesforce-platform-strategy-designer.html': [
        ('UX Designer', 'salesforce-ux-designer-exam-guide.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('All Designer Certifications', 'salesforce-designer-certifications.html'),
    ],
    'salesforce-ux-designer-exam-guide.html': [
        ('Platform Strategy Designer', 'salesforce-platform-strategy-designer.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('All Designer Certifications', 'salesforce-designer-certifications.html'),
    ],
    # Tableau / Data
    'salesforce-certified-tableau-server.html': [
        ('Tableau Architect', 'salesforce-certified-tableau-architect.html'),
        ('Tableau Consultant', 'salesforce-certified-tableau-consultant.html'),
        ('Tableau Data Analyst', 'salesforce-certified-tableau-data.html'),
        ('All Certifications', 'salesforce-certifications-guide-all.html'),
    ],
    'salesforce-certified-tableau-data.html': [
        ('Tableau Desktop Foundations', 'salesforce-certified-tableau-desktop.html'),
        ('Tableau Consultant', 'salesforce-certified-tableau-consultant.html'),
        ('Tableau Architect', 'salesforce-certified-tableau-architect.html'),
        ('All Certifications', 'salesforce-certifications-guide-all.html'),
    ],
    'salesforce-certified-tableau-desktop.html': [
        ('Tableau Data Analyst', 'salesforce-certified-tableau-data.html'),
        ('Tableau Consultant', 'salesforce-certified-tableau-consultant.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('All Certifications', 'salesforce-certifications-guide-all.html'),
    ],
    # Foundations
    'salesforce-certified-sales-foundations.html': [
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Platform Foundations', 'salesforce-certified-platform.html'),
        ('All Certifications', 'salesforce-certifications-guide-all.html'),
    ],
    'salesforce-certified-marketing-cloud_01694014658.html': [
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Administrator', 'salesforce-marketing-cloud.html'),
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('All Marketer Certifications', 'salesforce-marketer-certifications.html'),
    ],
    # AP Track
    'advanced-field-service-accredited.html': [
        ('Field Service Consultant', 'salesforce-certified-field-service.html'),
        ('Service Cloud Consultant', 'salesforce-service-cloud-consultant.html'),
        ('Order Management Administrator AP', 'order-management-administrator.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'b2b-commerce-for-administrators.html': [
        ('B2B Commerce Developer AP', 'b2b-commerce-for-developers-accredited.html'),
        ('B2B Commerce Developer', 'salesforce-b2b-commerce-developer-exam.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'b2b-commerce-for-developers-accredited.html': [
        ('B2B Commerce for Administrators AP', 'b2b-commerce-for-administrators.html'),
        ('B2B Commerce Developer', 'salesforce-b2b-commerce-developer-exam.html'),
        ('B2B Solution Architect', 'salesforce-b2b-solution-architect-exam.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'cpq-and-billing-consultant-accredited.html': [
        ('CPQ Specialist', 'salesforce-cpq-specialist-certification.html'),
        ('Revenue Cloud Consultant', 'salesforce-certified-revenue-cloud.html'),
        ('Industries CPQ Developer', 'salesforce-certified-industries-cpq.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'energy-and-utilities-cloud-accredited.html': [
        ('Manufacturing Cloud AP', 'salesforce-manufacturing-cloud.html'),
        ('Consumer Goods Cloud AP', 'salesforce-consumer-goods-cloud.html'),
        ('Net Zero Cloud AP', 'net-zero-cloud-accredited-professional.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'financial-services-cloud-accredited.html': [
        ('Health Cloud AP', 'salesforce-health-cloud-accredited.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('Data Cloud Consultant', 'salesforce-certified-data-cloud.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'marketing-cloud-advanced-cross-channel.html': [
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Personalization AP', 'marketing-cloud-personalization.html'),
        ('Marketing Cloud Intelligence AP', 'marketing-cloud-intelligence-accredited.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'marketing-cloud-intelligence-accredited.html': [
        ('Marketing Cloud Advanced Cross-Channel AP', 'marketing-cloud-advanced-cross-channel.html'),
        ('CRM Analytics Consultant', 'salesforce-certified-crm-analytics-and.html'),
        ('Tableau Data Analyst', 'salesforce-certified-tableau-data.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'marketing-cloud-personalization.html': [
        ('Marketing Cloud Advanced Cross-Channel AP', 'marketing-cloud-advanced-cross-channel.html'),
        ('Marketing Cloud Email Specialist', 'salesforce-marketing-cloud-email.html'),
        ('Marketing Cloud Engagement Consultant', 'salesforce-marketing-cloud-engagement_22.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'media-cloud-accredited-professional.html': [
        ('Communications Cloud AP', 'salesforce-communications-cloud.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('Contact Center AP', 'salesforce-contact-center-accredited.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'net-zero-cloud-accredited-professional.html': [
        ('Energy and Utilities Cloud AP', 'energy-and-utilities-cloud-accredited.html'),
        ('Manufacturing Cloud AP', 'salesforce-manufacturing-cloud.html'),
        ('Consumer Goods Cloud AP', 'salesforce-consumer-goods-cloud.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'order-management-administrator.html': [
        ('Order Management Developer AP', 'order-management-developer-accredited.html'),
        ('Advanced Field Service AP', 'advanced-field-service-accredited.html'),
        ('Salesforce Administrator', 'salesforce-administrator-certification.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'order-management-developer-accredited.html': [
        ('Order Management Administrator AP', 'order-management-administrator.html'),
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('OmniStudio Developer', 'salesforce-omnistudio-developer-exam.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'process-automation-accredited.html': [
        ('Platform App Builder', 'salesforce-platform-app-builder-exam.html'),
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('MuleSoft Hyperautomation Developer', 'salesforce-mulesoft-hyperautomation.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'public-sector-solutions-accredited.html': [
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('OmniStudio Consultant', 'salesforce-certified-omnistudio.html'),
        ('Industries CPQ Developer', 'salesforce-certified-industries-cpq.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-communications-cloud.html': [
        ('Media Cloud AP', 'media-cloud-accredited-professional.html'),
        ('Contact Center AP', 'salesforce-contact-center-accredited.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-consumer-goods-cloud.html': [
        ('Consumer Goods Cloud TPM AP', 'salesforce-consumer-goods-cloud-trade.html'),
        ('Energy and Utilities Cloud AP', 'energy-and-utilities-cloud-accredited.html'),
        ('Manufacturing Cloud AP', 'salesforce-manufacturing-cloud.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-consumer-goods-cloud-trade.html': [
        ('Consumer Goods Cloud AP', 'salesforce-consumer-goods-cloud.html'),
        ('Energy and Utilities Cloud AP', 'energy-and-utilities-cloud-accredited.html'),
        ('Order Management Administrator AP', 'order-management-administrator.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-contact-center-accredited.html': [
        ('Communications Cloud AP', 'salesforce-communications-cloud.html'),
        ('Service Cloud Consultant', 'salesforce-service-cloud-consultant.html'),
        ('Media Cloud AP', 'media-cloud-accredited-professional.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-health-cloud-accredited.html': [
        ('Financial Services Cloud AP', 'financial-services-cloud-accredited.html'),
        ('Service Cloud Consultant', 'salesforce-service-cloud-consultant.html'),
        ('Experience Cloud Consultant', 'salesforce-certified-experience-cloud.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-heroku-developer-accredited.html': [
        ('Heroku Architect', 'salesforce-heroku-architect-exam-guide.html'),
        ('Platform Developer I', 'salesforce-platform-developer-exam.html'),
        ('Integration Architect', 'salesforce-integration-architect-exam.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-loyalty-management.html': [
        ('Revenue Cloud Consultant', 'salesforce-certified-revenue-cloud.html'),
        ('CPQ Specialist', 'salesforce-cpq-specialist-certification.html'),
        ('Sales Cloud Consultant', 'salesforce-sales-cloud-consultant.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    'salesforce-manufacturing-cloud.html': [
        ('Consumer Goods Cloud AP', 'salesforce-consumer-goods-cloud.html'),
        ('Energy and Utilities Cloud AP', 'energy-and-utilities-cloud-accredited.html'),
        ('Net Zero Cloud AP', 'net-zero-cloud-accredited-professional.html'),
        ('All AP Credentials', 'salesforce-accredited-professional.html'),
    ],
    # CTA path
    'salesforce-cta-certification-path-how.html': [
        ('Application Architect', 'salesforce-certified-application.html'),
        ('System Architect', 'salesforce-certified-system-architect.html'),
        ('Technical Architect Evaluation', 'salesforce-certified-technical.html'),
        ('All Architect Certifications', 'salesforce-architect-certifications.html'),
    ],
}

# ── HTML card builder ─────────────────────────────────────────────────────────
def related_block(links):
    cards = ''
    for label, slug in links:
        url = f'{BASE}/p/{slug}'
        cards += (
            f'<a href="{url}" style="display:block;padding:11px 16px;border-radius:10px;'
            f'border:1.5px solid #e2e8f0;background:#fff;text-decoration:none;color:#1e293b;'
            f'font-size:0.88rem;font-weight:600;transition:all .15s;" '
            f'onmouseover="this.style.borderColor=\'#1e4db7\';this.style.background=\'#eff6ff\'" '
            f'onmouseout="this.style.borderColor=\'#e2e8f0\';this.style.background=\'#fff\'">'
            f'{label} →</a>\n'
        )
    return (
        '\n<div style="margin-top:36px;padding:24px;background:#f8fafc;'
        'border-radius:14px;border:1.5px solid #e2e8f0;">'
        '<h3 style="font-size:1rem;font-weight:700;color:#1e3a8a;margin:0 0 14px;">'
        '📚 Related Certifications</h3>'
        f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px;">'
        f'\n{cards}'
        '</div></div>\n'
    )

ALREADY_PAT = re.compile(r'📚 Related Certifications', re.I)

# ── Fetch all pages ───────────────────────────────────────────────────────────
all_pages, token = [], None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID, maxResults=500, status='LIVE',
        fields='items(id,title,url)', pageToken=token
    ).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

slug_to_page = {p['url'].split('/p/')[-1]: p for p in all_pages}

print(f'=== SEO Internal Links — {len(RELATED)} cert pages ===\n')
updated = skipped = not_found = 0

for slug, links in RELATED.items():
    page = slug_to_page.get(slug)
    if not page:
        print(f'  ✗ Not found: {slug}')
        not_found += 1
        continue

    pg = service.pages().get(blogId=BLOG_ID, pageId=page['id'],
                             fields='id,title,content').execute()
    content = pg.get('content', '')
    title   = pg.get('title', '')

    if ALREADY_PAT.search(content):
        print(f'  ✓ Already has related: {slug}')
        skipped += 1
        time.sleep(0.2)
        continue

    block = related_block(links)

    # Insert before the last </div> or just append
    # Try to place before any trailing footer/back-button div
    back_pat = re.compile(
        r'(<div[^>]*margin-top:24px;text-align:center[^>]*>.*?←.*?</div>)',
        re.DOTALL | re.I
    )
    m = back_pat.search(content)
    if m:
        new_content = content[:m.start()] + block + content[m.start():]
    else:
        new_content = content + block

    service.pages().update(
        blogId=BLOG_ID, pageId=page['id'],
        body={'title': title, 'content': new_content}
    ).execute()
    print(f'  ↑ Added related links: {slug}')
    updated += 1
    time.sleep(0.5)

print(f'\n=== Done. {updated} updated, {skipped} already done, {not_found} not found ===')
