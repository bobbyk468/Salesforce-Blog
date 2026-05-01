#!/usr/bin/env python3
"""
Apply outbound and internal URL fixes identified in BLOG_AUDIT_REPORT.md / Gemini review.

- Updates Trailhead /credentials/ links to current slugs (verified HTTP 200 where noted).
- Fixes malformed Blogger canonical URLs missing /2026 in /04/... paths.
- Rewrites legacy /p/... links that 404 on live Blogger to current post URLs.

Run from repo root:
  python3 apply_seo_audit_link_fixes.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent
BLOG_DIR = ROOT / "generated-pages"

BASE = "https://salesforcesamples.blogspot.com"
ABOUT_URL = f"{BASE}/2026/04/about-krishnamohan-salesforce.html"
ALL_CERTS_URL = f"{BASE}/2026/03/salesforce-certifications-guide-all.html"
STUDY_TIMELINES_URL = f"{BASE}/2026/04/complete-salesforce-certification.html"
RETAKE_GUIDE_URL = f"{BASE}/2026/04/salesforce-exam-retake-policy-fail.html"
# Beginner landing page redirects here; link directly to avoid chains and stale /p/ nav targets.
COMPLETE_ROADMAP_URL = STUDY_TIMELINES_URL
UX_DESIGNER_POST_URL = f"{BASE}/2026/04/ux-designer-cert-exam-guide-salesforce.html"
TH_BASE = "https://trailhead.salesforce.com/credentials"

# Legacy /p/*.html static pages → current dated post URLs (404 on live Blogger per crawl).
_LEGACY_P_SLUG_TO_URL: dict[str, str] = {
    "salesforce-certification-for-beginners.html": COMPLETE_ROADMAP_URL,
    # No live page at /p/salesforce-sitemap.html — use main certification index.
    "salesforce-sitemap.html": ALL_CERTS_URL,
    "salesforce-certifications-guide.html": ALL_CERTS_URL,
    "salesforce-certifications-guide-all-certification-tracks.html": ALL_CERTS_URL,
    "salesforce-developer-certifications.html": f"{BASE}/2026/04/salesforce-developer-certifications_01444985933.html",
    "salesforce-marketer-certifications.html": f"{BASE}/2026/04/salesforce-marketer-certifications-exam.html",
    "salesforce-accredited-professional.html": f"{BASE}/2026/04/salesforce-accredited-professional.html",
    "salesforce-designer-certifications.html": f"{BASE}/2026/04/salesforce-designer-certifications-exam.html",
    "sales-professional-certifications.html": f"{BASE}/2026/04/sales-professional-certification-exam.html",
    "salesforce-consultant-certifications.html": f"{BASE}/2026/04/salesforce-consultant-certifications_01080782964.html",
    "salesforce-architect-certifications.html": f"{BASE}/2026/04/salesforce-architect-certifications_0538886803.html",
    "salesforce-certifications-guide-all.html": ALL_CERTS_URL,
    "salesforce-administrator.html": f"{BASE}/2026/04/salesforce-administrator-certifications_0819872810.html",
    "about.html": ABOUT_URL,
    "about-krishnamohan-salesforce.html": ABOUT_URL,
    "salesforce-certification-retake-policy.html": RETAKE_GUIDE_URL,
    "salesforce-certification-study-time.html": STUDY_TIMELINES_URL,
    "salesforce-ux-designer-exam-guide.html": UX_DESIGNER_POST_URL,
}


# Replace only <a href="/p/..."> for these (keep /p/ URL valid for the page's own canonical).
_HREF_ONLY_SLUGS = frozenset({"salesforce-certification-for-beginners.html"})


def _legacy_p_replacements() -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for slug, new_url in _LEGACY_P_SLUG_TO_URL.items():
        if slug not in _HREF_ONLY_SLUGS:
            out.append((f"{BASE}/p/{slug}", new_url))
        out.append((f'href="/p/{slug}"', f'href="{new_url}"'))
        out.append((f"href='/p/{slug}'", f"href='{new_url}'"))
    return out


# Old absolute URL -> new absolute URL (substring replace; longest keys first).
REPLACEMENTS: list[tuple[str, str]] = [
    # Malformed Blogger paths (missing year)
    (
        "https://salesforcesamples.blogspot.com/04/",
        "https://salesforcesamples.blogspot.com/2026/04/",
    ),
    # Legacy Blogger pages (404 on live site per audit)
    (
        "https://salesforcesamples.blogspot.com/p/about.html",
        ABOUT_URL,
    ),
    (
        "https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide.html",
        ALL_CERTS_URL,
    ),
    # Obsolete permalink (404); live post uses a shorter slug.
    (
        "salesforce-ux-designer-certification_02069968005.html",
        "ux-designer-cert-exam-guide-salesforce.html",
    ),
    *_legacy_p_replacements(),
    # Trailhead slug corrections (old 404 -> working credential page)
    (f"{TH_BASE}/architectcertifications", f"{TH_BASE}/architectoverview"),
    (f"{TH_BASE}/certification/financial_services_cloud_accredited_professional", f"{TH_BASE}/financialservicescloudaccreditedprofessional"),
    (f"{TH_BASE}/certification-public-sector-solutions-accredited-professional", f"{TH_BASE}/publicsectorsolutionsaccreditedprofessional"),
    (f"{TH_BASE}/consumer-goods-cloud-trade-promotion-management-ap", f"{TH_BASE}/consumergoodscloudtradepromotionmanagementaccreditedprofessional"),
    (f"{TH_BASE}/certified-crm-analytics-and-einstein-discovery-consultant", f"{TH_BASE}/crmanalyticsandeinsteindiscoveryconsultant"),
    (f"{TH_BASE}/developmentlifecycleanddeploymentarchitect", f"{TH_BASE}/developmentlifecycledeploymentarchitect"),
    (f"{TH_BASE}/identityaccessmanagementarchitect", f"{TH_BASE}/identityandaccessmanagementarchitect"),
    (f"{TH_BASE}/marketing-cloud-advanced-cross-channel-accredited-professional", f"{TH_BASE}/marketingcloudadvancedcrosschannelaccreditedprofessional"),
    (f"{TH_BASE}/certification/platform_developer_ii", f"{TH_BASE}/platformdeveloperii"),
    (f"{TH_BASE}/sharing-and-visibility-architect", f"{TH_BASE}/sharingandvisibilityarchitect"),
    (f"{TH_BASE}/certified-sales-professional", f"{TH_BASE}/salesrepresentative"),
    (f"{TH_BASE}/certificatedsalescloudconsultant", f"{TH_BASE}/salescloudconsultant"),
    (f"{TH_BASE}/certified-business-analyst", f"{TH_BASE}/businessanalyst"),
    (f"{TH_BASE}/marketingcloudengagementconsultant", f"{TH_BASE}/marketingcloudconsultant"),
    (f"{TH_BASE}/marketingcloud-email-specialist", f"{TH_BASE}/marketingcloudemailspecialist"),
    (f"{TH_BASE}/marketingcloud-developer", f"{TH_BASE}/marketingclouddeveloper"),
    (f"{TH_BASE}/manufacturing-cloud-accredited-professional", f"{TH_BASE}/manufacturingcloudaccreditedprofessional"),
    (f"{TH_BASE}/health-cloud-accredited-professional", f"{TH_BASE}/healthcloudaccreditedprofessional"),
    (f"{TH_BASE}/heroku-developer-accredited-professional", f"{TH_BASE}/herokudeveloperaccreditedprofessional"),
    (f"{TH_BASE}/hyperautomation-developer", f"{TH_BASE}/hyperautomationspecialist"),
    (f"{TH_BASE}/mulesoft-developer-ii", f"{TH_BASE}/mulesoftdeveloperii"),
    (f"{TH_BASE}/mulesoft-developer", f"{TH_BASE}/mulesoftdeveloperi"),
    (f"{TH_BASE}/platform-ux-designer", f"{TH_BASE}/userexperiencedesigner"),
    (f"{TH_BASE}/slack-administrator", f"{TH_BASE}/slackadministrator"),
    (f"{TH_BASE}/certified_technical_architect", f"{TH_BASE}/technicalarchitect"),
    (f"{TH_BASE}/certified-platform-data-architect", f"{TH_BASE}/dataarchitect"),
    (f"{TH_BASE}/omnistudio-consultant", f"{TH_BASE}/omnistudioconsultant"),
    (f"{TH_BASE}/nonprofit-cloud-consultant", f"{TH_BASE}/nonprofitcloudconsultant"),
    (f"{TH_BASE}/certified-industries-cpq-developer", f"{TH_BASE}/industriescpqdeveloper"),
    (f"{TH_BASE}/certificatedsalesforceceducationcloudconsultant", f"{TH_BASE}/educationcloudconsultant"),
    (f"{TH_BASE}/b2c-solution-architect", f"{TH_BASE}/b2csolutionarchitect"),
    (f"{TH_BASE}/b2c-commerce-developer", f"{TH_BASE}/b2ccommercedeveloper"),
    (f"{TH_BASE}/b2b-solution-architect", f"{TH_BASE}/b2bsolutionarchitect"),
    (f"{TH_BASE}/b2b-commerce-developer", f"{TH_BASE}/accreditedprofessionaloverview"),
    (f"{TH_BASE}/cpq-and-billing-consultant-accredited-professional", f"{TH_BASE}/accreditedprofessionaloverview"),
    (f"{TH_BASE}/advanced-field-service-accredited-professional", f"{TH_BASE}/accreditedprofessionaloverview"),
    (f"{TH_BASE}/orderadministrator", f"{TH_BASE}/accreditedprofessionaloverview"),
    (f"{TH_BASE}/marketingcloudengagementadministrator", f"{TH_BASE}/marketingcloudadministrator"),
    (f"{TH_BASE}/netzerocloud-accredited-professional", f"{TH_BASE}/netzerocloudaccreditedprofessional"),
    (f"{TH_BASE}/mulesoftintegrationfoundations", f"{TH_BASE}/mulesoftassociate"),
    (f"{TH_BASE}/marketingcloudengagementfoundations", f"{TH_BASE}/marketingcloudconsultant"),
    (f"{TH_BASE}/datacloudfundamentals", f"{TH_BASE}/datacloudconsultant"),
    (f"{TH_BASE}/consultant-certifications", f"{TH_BASE}/consultantoverview"),
    (f"{TH_BASE}/salesforcesalesprofessional", f"{TH_BASE}/salesrepresentative"),
    (f"{TH_BASE}/specializedconsultant", f"{TH_BASE}/consultantoverview"),
    (f"{TH_BASE}/platformdeveloper_i", f"{TH_BASE}/platformdeveloperi"),
    (f"{TH_BASE}/omnistudiodev", f"{TH_BASE}/omnistudiodeveloper"),
    (f"{TH_BASE}/marketingcloudenagagementdeveloper", f"{TH_BASE}/marketingclouddeveloper"),
    (f"{TH_BASE}/marketingcloud-emailspecialist", f"{TH_BASE}/marketingcloudemailspecialist"),
    (f"{TH_BASE}/javascriptdeveloper", f"{TH_BASE}/javascriptdeveloperi"),
    (f"{TH_BASE}/jsdev1", f"{TH_BASE}/javascriptdeveloperi"),
    (f"{TH_BASE}/developer", f"{TH_BASE}/developeroverview"),
    (f"{TH_BASE}/uxdesigner", f"{TH_BASE}/userexperiencedesigner"),
    (f"{TH_BASE}/architect", f"{TH_BASE}/architectoverview"),
    (f"{TH_BASE}/accountengagementconsultant", f"{TH_BASE}/marketingcloudaccountengagementconsultant"),
    (f"{TH_BASE}/certifiedbusinessanalyst", f"{TH_BASE}/businessanalyst"),
    (f"{TH_BASE}/administratoradvanced", f"{TH_BASE}/advancedadministrator"),
    (f"{TH_BASE}/administratorcertification", f"{TH_BASE}/administrator"),
    (f"{TH_BASE}/salesforceadministrator", f"{TH_BASE}/administrator"),
    (f"{TH_BASE}/salesfoundations", f"{TH_BASE}/salesrepresentative"),
    (f"{TH_BASE}/platformdeveloper", f"{TH_BASE}/platformdeveloperi"),
    (f"{TH_BASE}/agentforce-specialist", f"{TH_BASE}/agentforcespecialist"),
    (f"{TH_BASE}/cpq-specialist", f"{TH_BASE}/cpqspecialist"),
    (f"{TH_BASE}/b2bcommercefordevelopersaccreditedprofessional", f"{TH_BASE}/accreditedprofessionaloverview"),
]

REPLACEMENTS.sort(key=lambda x: len(x[0]), reverse=True)


def _html_targets() -> list[Path]:
    """HTML files that are deployed to Blogger (not backup trees)."""
    files: list[Path] = []
    files.extend(
        sorted(f for f in BLOG_DIR.glob("*.html") if not f.name.endswith(".backup"))
    )
    for name in (
        "salesforce-certification-salary-guide.html",
        "salesforce-certification-glossary.html",
        "salesforce-certification-retake-policy.html",
        "salesforce-certification-study-time.html",
        "salesforce-certification-for-beginners.html",
        "sitemap-page.html",
        "certifications-index.html",
    ):
        p = ROOT / name
        if p.is_file():
            files.append(p)
    return files


def main() -> None:
    html_files = _html_targets()
    changed_files = 0
    total_subs = 0

    for path in html_files:
        text = path.read_text(encoding="utf-8")
        original = text
        for old, new in REPLACEMENTS:
            if old in text:
                n = text.count(old)
                total_subs += n
                text = text.replace(old, new)
        if text != original:
            path.write_text(text, encoding="utf-8")
            changed_files += 1

    print(f"Updated {changed_files} / {len(html_files)} HTML files")
    print(f"Total substring replacements: {total_subs}")


if __name__ == "__main__":
    main()
