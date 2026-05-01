#!/usr/bin/env python3
"""
fix_cert_urls.py
Replaces broken /p/ certification page URLs in all generated-pages HTML files
and homepage-widget.html with the actual URLs that exist on Blogger.

Run: python3 fix_cert_urls.py
"""

import os
import re
from pathlib import Path

BASE = Path(__file__).parent

# Maps old (broken) slug → actual existing Blogger page slug
# Based on Blogger Pages feed: salesforcesamples.blogspot.com/feeds/pages/default
URL_MAP = {
    # ── FOUNDATIONS ──────────────────────────────────────────────────────────
    # These pages don't exist yet; links left as-is (will 404 until pages created)

    # ── ADMINISTRATOR TRACK ──────────────────────────────────────────────────
    "salesforce-advanced-administrator.html":
        "salesforce-advanced-administrator-exam-guide.html",

    "salesforce-platform-app-builder-exam.html":
        "salesforce-platform-app-builder.html",

    "salesforce-agentforce-specialist-exam-guide-winter-26-objectives-sample-questions.html":
        "salesforce-agentforce-specialist-exam.html",

    "salesforce-certified-business-analyst.html":
        "salesforce-business-analyst-certification-exam-guide.html",

    "salesforce-cpq-specialist-certification.html":
        "salesforce-cpq-specialist-certification-exam-guide.html",

    "salesforce-marketing-cloud-engagement.html":
        "salesforce-marketing-cloud.html",

    "salesforce-slack-administrator.html":
        "salesforce-slack-administrator-certification-exam-guide.html",

    # ── DEVELOPER TRACK ──────────────────────────────────────────────────────
    "salesforce-platform-developer-exam.html":
        "salesforce-platform-developer-exam-guide-winter-26-syllabus-questions.html",

    "salesforce-platform-developer-i-exam-guide-pdx-101-winter-26-syllabus-practice-questions.html":
        "salesforce-platform-developer-exam-guide-winter-26-syllabus-questions.html",

    "salesforce-platform-developer-ii-pdii.html":
        "salesforce-platform-developer-ii-pdii-exam-guide-winter-26-syllabus-questions.html",

    "salesforce-platform-developer-ii-exam-guide-pdx-201-winter-26-syllabus-practice-questions.html":
        "salesforce-platform-developer-ii-pdii-exam-guide-winter-26-syllabus-questions.html",

    "salesforce-javascript-developer-i-exam.html":
        "salesforce-javascript-developer-i-js.html",

    "salesforce-javascript-developer-i-js-dev-101-exam-guide-winter-26-syllabus-questions.html":
        "salesforce-javascript-developer-i-js.html",

    "salesforce-b2c-commerce-developer-exam.html":
        "salesforce-b2c-commerce-cloud-developer-exam-guide-ccd-101-winter-26-objectives-sample-questions.html",

    "salesforce-b2b-commerce-developer-exam.html":
        "salesforce-b2b-commerce-developer-exam-guide-winter-26-architecture-apis-customization.html",

    "salesforce-mulesoft-developer-exam.html":
        "salesforce-mulesoft-developer-exam-guide-winter-26-apis-dataweave-integrations.html",

    "salesforce-mulesoft-developer-i-exam-guide-winter-26-objectives-sample-questions.html":
        "salesforce-mulesoft-developer-exam-guide-winter-26-apis-dataweave-integrations.html",

    "salesforce-mulesoft-developer-ii-exam.html":
        "salesforce-mulesoft-developer-ii-exam-guide-mule-dev-301-winter-26-apis-security-devops-integrations.html",

    "salesforce-mulesoft-hyperautomation.html":
        "salesforce-mulesoft-hyperautomation-developer-exam-guide-mule-dev-202-winter-26-rpa-composer-flow-orchestration.html",

    "salesforce-omnistudio-developer-exam.html":
        "salesforce-omnistudio-developer-exam-guide-plat-dev-210-winter-26-domains-practice-questions.html",

    # ── CONSULTANT TRACK ─────────────────────────────────────────────────────
    "salesforce-sales-cloud-consultant.html":
        "salesforce-sales-cloud-consultant-certification-exam-guide.html",

    "salesforce-sales-cloud-consultant-exam-guide-winter-26-objectives-sample-questions.html":
        "salesforce-sales-cloud-consultant-certification-exam-guide.html",

    "salesforce-service-cloud-consultant-exam-guide-winter-26-objectives-sample-questions.html":
        "salesforce-service-cloud-consultant.html",

    "salesforce-certified-data-cloud.html":
        "salesforce-certified-data-cloud-consultant.html",

    "salesforce-certified-field-service.html":
        "salesforce-certified-field-service-consultant.html",

    "salesforce-certified-crm-analytics-and.html":
        "salesforce-certified-crm-analytics-and-einstein-discovery-consultant.html",

    "salesforce-certified-education-cloud.html":
        "salesforce-certified-education-cloud-consultant-exam.html",

    "salesforce-certified-nonprofit-cloud.html":
        "salesforce-certified-nonprofit-cloud-consultant.html",

    "salesforce-certified-omnistudio.html":
        "salesforce-certified-omnistudio-consultant.html",

    "salesforce-certified-revenue-cloud.html":
        "salesforce-certified-revenue-cloud-consultant.html",

    # ── MARKETER TRACK ───────────────────────────────────────────────────────
    "salesforce-marketing-cloud-email.html":
        "salesforce-marketing-cloud-email-specialist-exam-guide-winter-26-syllabus-practice-questions.html",

    "salesforce-marketing-cloud-email-specialist-exam-guide-mce-101-winter-26-objectives.html":
        "salesforce-marketing-cloud-email-specialist-exam-guide-winter-26-syllabus-practice-questions.html",

    "salesforce-certified-marketing-cloud.html":
        "salesforce-certified-marketing-cloud-engagement-consultant.html",

    "salesforce-marketing-cloud-account_22.html":
        "salesforce-marketing-cloud-account-engagement-specialist-exam-guide-winter-26-syllabus-practice-questions.html",

    "salesforce-marketing-cloud-personalization.html":
        "marketing-cloud-personalization-accredited-professional-exam-guide-winter-26-real-time-web-journey-personalization.html",

    "marketing-cloud-personalization.html":
        "marketing-cloud-personalization-accredited-professional-exam-guide-winter-26-real-time-web-journey-personalization.html",

    # ── ARCHITECT TRACK ──────────────────────────────────────────────────────
    "salesforce-integration-architect-exam.html":
        "salesforce-integration-architect-exam-guide-apis-events-integration-patterns.html",

    "salesforce-identity-access-management.html":
        "salesforce-identity-access-management-architect-exam-guide-sso-oauth-security.html",

    "salesforce-sharing-visibility-architect.html":
        "salesforce-sharing-visibility-architect-exam-guide-security-model-data-access.html",

    "salesforce-b2c-solution-architect-exam.html":
        "salesforce-b2c-solution-architect-exam-guide-multi-cloud-b2c-experiences.html",

    "salesforce-b2b-solution-architect-exam.html":
        "salesforce-b2b-solution-architect-exam-guide-multi-cloud-b2b-architectures.html",

    "salesforce-b2c-commerce-architect-exam.html":
        "salesforce-b2c-commerce-architect-exam-guide-sfcc-architecture-multi-site-design.html",

    "salesforce-cta-certification-path-how.html":
        "salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html",

    # ── DESIGNER TRACK ───────────────────────────────────────────────────────
    "salesforce-ux-designer-exam-guide.html":
        "salesforce-ux-designer-exam-guide-winter-26-objectives-ux-methods-practice-questions.html",

    # ── ACCREDITED PROFESSIONAL ──────────────────────────────────────────────
    "public-sector-solutions-accredited.html":
        "public-sector-solutions-accredited-professional-exam-guide-winter-26-licensing-cases-digital-services.html",

    "salesforce-consumer-goods-cloud.html":
        "salesforce-consumer-goods-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html",

    "salesforce-consumer-goods-cloud-trade.html":
        "salesforce-consumer-goods-cloud-trade-promotion-management-ap-winter-26-domains-sample-questions.html",

    "salesforce-communications-cloud.html":
        "salesforce-communications-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html",

    "salesforce-health-cloud-accredited.html":
        "salesforce-health-cloud-accredited.html",  # no change, placeholder

    "salesforce-heroku-developer-accredited.html":
        "salesforce-heroku-developer-accredited-professional-exam-guide-winter-26-domains-sample-questions.html",

    "salesforce-manufacturing-cloud.html":
        "salesforce-manufacturing-cloud-accredited-professional-exam-guide-winter-26-domains-sample-questions.html",

    "media-cloud-accredited-professional.html":
        "media-cloud-accredited-professional-exam-guide-winter-26-ad-sales-rights-campaign-management.html",

    "cpq-and-billing-consultant-accredited.html":
        "cpq-and-billing-consultant-accredited-professional-exam-guide-winter-26-domains-sample-questions.html",

    "b2b-commerce-for-developers-accredited.html":
        "b2b-commerce-for-developers-accredited-professional-exam-guide-winter-26.html",

    "net-zero-cloud-accredited-professional.html":
        "net-zero-cloud-accredited-professional-exam-guide-winter-26-emissions-data-reporting.html",
}

BASE_URL = "https://salesforcesamples.blogspot.com/p/"

def fix_file(fpath: Path) -> int:
    """Replace broken URLs in a file. Returns number of replacements made."""
    text = fpath.read_text(encoding="utf-8")
    original = text
    count = 0
    for old_slug, new_slug in URL_MAP.items():
        old_full = BASE_URL + old_slug
        new_full = BASE_URL + new_slug
        if old_full in text:
            text = text.replace(old_full, new_full)
            count += text.count(new_full) - original.count(new_full)
            # recount more accurately
    if text != original:
        fpath.write_text(text, encoding="utf-8")
    return 0 if text == original else 1


def main():
    files_to_fix = []

    # homepage widget
    widget = BASE / "homepage-widget.html"
    if widget.exists():
        files_to_fix.append(widget)

    # all generated-pages HTML files
    gen_dir = BASE / "generated-pages"
    if gen_dir.exists():
        files_to_fix.extend(sorted(gen_dir.glob("*.html")))

    changed = 0
    for f in files_to_fix:
        original = f.read_text(encoding="utf-8")
        fixed = original
        replacements = 0
        for old_slug, new_slug in URL_MAP.items():
            old_full = BASE_URL + old_slug
            new_full = BASE_URL + new_slug
            if old_slug == new_slug:
                continue
            if old_full in fixed:
                occurrences = fixed.count(old_full)
                fixed = fixed.replace(old_full, new_full)
                replacements += occurrences
        if fixed != original:
            f.write_text(fixed, encoding="utf-8")
            print(f"  ✅ Fixed {replacements} URL(s) in {f.name}")
            changed += 1

    print(f"\nDone. Updated {changed} file(s).")
    print("Next: re-upload the updated hub posts via blogger_upload.py")
    print("      and paste the updated homepage-widget.html into the Blogger HTML widget.")


if __name__ == "__main__":
    main()
