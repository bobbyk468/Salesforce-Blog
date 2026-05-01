#!/usr/bin/env python3
"""
Rebuild all related-links sections across 126 HTML pages with proper
cluster-based hub-and-spoke internal linking.

Replaces the existing 3 groups (which had poor quality links:
 - "Same Certification Track" had random/wrong pages
 - "Related Skills" was hardcoded to AI Specialist on every page
 - "Career Planning" had the Certification Roadmap)

New structure per page:
 - Group 1: "Same Certification Track" — 3 relevant cluster peers
 - Group 2: "Career Path" — 1 cluster hub link

Two pages with no section at all get a full section injected.
"""

import glob, json, re, html as html_lib

PAGES_DIR = 'generated-pages'

# ── Cluster definitions ────────────────────────────────────────────────────
# Each cluster: label, hub filename, list of member filenames (hub included)
CLUSTERS = {
    'admin': {
        'label': 'Salesforce Administrator Certifications',
        'hub': 'salesforce-administrator-certifications.html',
        'members': [
            'complete-salesforce-administrator-certification-guide-2025-study-tips-exam-detai.html',
            'salesforce-administrator-certification-exam-guide.html',
            'salesforce-advanced-administrator-exam-guide.html',
            'platform-app-builder-certification-2025-declarative-development-winter-26-update.html',
            'salesforce-platform-app-builder-certification-exam-guide.html',
            'salesforce-platform-app-builder-exam-guide-crt-402-winter-26-syllabus-practice-q.html',
            'salesforce-platform-foundations.html',
            'sales-professional-certifications.html',
            'salesforce-sales-professional-credential-exam-guide-winter-26-skills-objectives-.html',
            'salesforce-cpq-specialist-certification-exam-guide.html',
            'cpq-specialist-certification-2025-configure-price-quote-mastery-winter-26-update.html',
            'salesforce-agentforce-specialist-exam-guide-winter-26-ai-agents-prompt-builder-d.html',
            'salesforce-ai-specialist-certification-exam-guide.html',
            'ai-specialist-certification-2025-einstein-ai-implementation-winter-26-updates-pr.html',
            'salesforce-ai-associate.html',
            'salesforce-slack-administrator-certification-exam-guide.html',
            'salesforce-slack-consultant.html',
            'free-salesforce-certifications-2025-complete-guide-to-no-cost-no-prerequisite-ex.html',
            'salesforce-associate-foundations-certifications-2025-your-entry-level-roadmap.html',
            'salesforce-ai-data-analytics-certifications-2025-ai-specialist-agentforce-tablea.html',
            # hubs
            'salesforce-administrator-certifications.html',
            'salesforce-administrator-certifications-2025-complete-path-from-beginner-to-adva.html',
            'salesforce-sales-professional-certifications-boost-your-quota-attainment-and-ear.html',
        ],
    },
    'developer': {
        'label': 'Salesforce Developer Certifications',
        'hub': 'salesforce-developer-certifications.html',
        'members': [
            'salesforce-platform-developer-exam-guide-winter-26-syllabus-questions.html',
            'salesforce-platform-developer-i-certification-your-path-from-admin-to-developer-.html',
            'salesforce-platform-developer-ii-pdii-exam-guide-winter-26-syllabus-questions.html',
            'salesforce-javascript-developer-i-exam-guide-winter-26-domains-js-topics-practic.html',
            'salesforce-javascript-developer-i-js-dev-101-exam-guide-winter-26-syllabus-quest.html',
            'salesforce-omnistudio-developer-exam-guide-plat-dev-210-winter-26-domains-practi.html',
            'salesforce-b2c-commerce-cloud-developer-exam-guide-ccd-101-winter-26-objectives-.html',
            'salesforce-b2c-commerce-developer-exam-guide-winter-26-sfra-cartridges-ocapi.html',
            'salesforce-certified-slack-developer-exam-guide-winter-26-syllabus-practice-ques.html',
            'salesforce-developer-certifications-2025-platform-developer-i-ii-complete-master.html',
            # hubs
            'salesforce-developer-certifications.html',
            'salesforce-javascript-specialized-developer-certifications-2025-b2c-commerce-mul.html',
        ],
    },
    'architect': {
        'label': 'Salesforce Architect Certifications',
        'hub': 'salesforce-architect-certifications.html',
        'members': [
            'salesforce-b2b-solution-architect-exam-guide-multi-cloud-b2b-architectures.html',
            'salesforce-b2c-solution-architect-exam-guide-multi-cloud-b2c-experiences.html',
            'salesforce-b2c-commerce-architect-exam-guide-sfcc-architecture-multi-site-design.html',
            'salesforce-certified-platform-data-architect-exam-guide-study-plan.html',
            'salesforce-development-lifecycle-deployment-architect-exam-guide-devops-release-.html',
            'salesforce-heroku-architect-exam-guide-apps-data-services-integrations.html',
            'salesforce-identity-access-management-architect-exam-guide-sso-oauth-security.html',
            'salesforce-integration-architect-exam-guide-apis-events-integration-patterns.html',
            'salesforce-sharing-visibility-architect-exam-guide-security-model-data-access.html',
            'salesforce-cta-certification-path-how-to-become-a-salesforce-technical-architect.html',
            # hubs
            'salesforce-architect-certifications.html',
            'salesforce-architect-certifications-2025-application-system-integration-identity.html',
            'which-salesforce-architect-certification-should-you-get-first-complete-compariso.html',
        ],
    },
    'marketing_cloud': {
        'label': 'Salesforce Marketing Cloud Certifications',
        'hub': 'salesforce-marketer-certifications.html',
        'members': [
            'marketing-cloud-administrator-certification-2025-email-campaign-management-winte.html',
            'salesforce-marketing-cloud-administrator-certification-exam-guide.html',
            'marketing-cloud-advanced-cross-channel-accredited-professional-exam-guide-winter.html',
            'marketing-cloud-engagement-foundations.html',
            'marketing-cloud-intelligence-accredited-professional-exam-guide-winter-26-data-h.html',
            'marketing-cloud-personalization-accredited-professional-exam-guide-winter-26-rea.html',
            'salesforce-marketing-cloud-account-engagement-consultant-exam-guide-winter-26-sy.html',
            'salesforce-marketing-cloud-account-engagement-specialist-exam-guide-winter-26-sy.html',
            'salesforce-marketing-cloud-developer-exam-guide-2025-ampscript-apis-data-modelin.html',
            'salesforce-marketing-cloud-developer-exam-guide-mce-dev-201-winter-26-objectives.html',
            'salesforce-marketing-cloud-email-specialist-exam-guide-winter-26-syllabus-practi.html',
            'salesforce-marketing-cloud-engagement-administrator-exam-guide-winter-26-objecti.html',
            'salesforce-marketing-cloud-engagement-consultant-exam-guide-winter-26-journeys-d.html',
            'salesforce-marketing-cloud-engagement-consultant-exam-guide-winter-26-objectives.html',
            'salesforce-marketing-cloud-engagement-developer-exam-guide-winter-26-ampscript-a.html',
            'salesforce-certified-marketing-cloud-engagement-consultant.html',
            'salesforce-certified-account-engagement-pardot-consultant.html',
            # hubs
            'salesforce-marketer-certifications.html',
            'salesforce-marketing-cloud-certifications-2025-email-specialist-vs-administrator.html',
            'salesforce-marketing-cloud-cpq-certifications-2025-email-specialist-administrato.html',
        ],
    },
    'consultant': {
        'label': 'Salesforce Consultant Certifications',
        'hub': 'salesforce-consultant-certifications.html',
        'members': [
            'salesforce-sales-cloud-consultant-certification-exam-guide.html',
            'salesforce-service-cloud-consultant-certification-exam-guide.html',
            'salesforce-certified-experience-cloud-consultant.html',
            'salesforce-certified-field-service-consultant.html',
            'salesforce-certified-revenue-cloud-consultant.html',
            'salesforce-certified-omnistudio-consultant.html',
            'salesforce-certified-nonprofit-cloud-consultant.html',
            'salesforce-certified-nonprofit-success-pack-consultant.html',
            'salesforce-certified-education-cloud-consultant-exam.html',
            'salesforce-certified-crm-analytics-and-einstein-discovery-consultant.html',
            'salesforce-certified-data-cloud-consultant.html',
            'salesforce-education-nonprofit-cloud-certifications-2025-mission-driven-technolo.html',
            # hubs
            'salesforce-consultant-certifications.html',
            'salesforce-consultant-certifications-sales-cloud-vs-service-cloud-which-should-y.html',
        ],
    },
    'industry_cloud': {
        'label': 'Salesforce Accredited Professional (AP) Certifications',
        'hub': 'salesforce-accredited-professional-credentials-guide-all-ap-exams.html',
        'members': [
            'advanced-field-service-accredited-professional-exam-guide-winter-26-domains-samp.html',
            'b2b-commerce-for-administrators-accredited-professional-exam-guide-winter-26.html',
            'b2b-commerce-for-developers-accredited-professional-exam-guide-winter-26.html',
            'cpq-and-billing-consultant-accredited-professional-exam-guide-winter-26-domains-.html',
            'energy-and-utilities-cloud-accredited-professional-exam-guide-winter-26-domains-.html',
            'financial-services-cloud-accredited-professional-exam-guide-winter-26-domains-sa.html',
            'media-cloud-accredited-professional-exam-guide-winter-26-ad-sales-rights-campaig.html',
            'net-zero-cloud-accredited-professional-exam-guide-winter-26-emissions-data-repor.html',
            'order-management-administrator-accredited-professional-exam-guide-winter-26-orde.html',
            'order-management-developer-accredited-professional-exam-guide-winter-26-extensib.html',
            'process-automation-accredited-professional-exam-guide-winter-26-flow-orchestrati.html',
            'public-sector-solutions-accredited-professional-exam-guide-winter-26-licensing-c.html',
            'salesforce-certified-industries-cpq-developer-exam-guide-winter-26-syllabus-prac.html',
            'salesforce-communications-cloud-accredited-professional-exam-guide-winter-26-dom.html',
            'salesforce-consumer-goods-cloud-accredited-professional-exam-guide-winter-26-dom.html',
            'salesforce-consumer-goods-cloud-trade-promotion-management-ap-winter-26-domains-.html',
            'salesforce-contact-center-accredited-professional-exam-guide-winter-26-domains-s.html',
            'salesforce-health-cloud-accredited-professional-exam-guide-winter-26-domains-sam.html',
            'salesforce-heroku-developer-accredited-professional-exam-guide-winter-26-domains.html',
            'salesforce-loyalty-management-accredited-professional-exam-guide-winter-26-domai.html',
            'salesforce-manufacturing-cloud-accredited-professional-exam-guide-winter-26-doma.html',
            # hubs
            'salesforce-accredited-professional-credentials-guide-all-ap-exams.html',
            'salesforce-industry-data-cloud-certifications-2025-manufacturing-financial-servi.html',
            'salesforce-specialized-cloud-certifications-2025-sales-service-experience-field-.html',
        ],
    },
    'mulesoft': {
        'label': 'Salesforce MuleSoft Certifications',
        'hub': 'mulesoft-integration-foundations.html',
        'members': [
            'mulesoft-integration-foundations.html',
            'salesforce-mulesoft-developer-exam-guide-mule-dev-201-winter-26-apis-dataweave-i.html',
            'salesforce-mulesoft-developer-ii-exam-guide-mule-dev-301-winter-26-apis-security.html',
            'salesforce-mulesoft-hyperautomation-developer-exam-guide-mule-dev-202-winter-26-.html',
        ],
    },
    'analyst': {
        'label': 'Salesforce Business Analyst & Designer Certifications',
        'hub': 'salesforce-designer-certifications.html',
        'members': [
            'business-analyst-certification-2025-requirements-gathering-process-analysis-wint.html',
            'salesforce-business-analyst-certification-exam-guide.html',
            'salesforce-certified-business-analyst-exam-guide-winter-26-domains-sample-questi.html',
            'salesforce-strategy-business-analyst-certifications-2025-consultant-skills-requi.html',
            'salesforce-ux-designer-exam-guide-winter-26-objectives-ux-methods-practice-quest.html',
            'salesforce-ux-designer-certification-2025-design-beautiful-user-experiences-that.html',
            'salesforce-platform-strategy-designer-exam-guide-winter-26-domains-sample-questi.html',
            # hubs
            'salesforce-designer-certifications.html',
        ],
    },
}

# Pages that span all tracks — link to top spoke pages from different clusters
GENERAL_PAGES = {
    'mainpage.html',
    'complete-salesforce-certification-roadmap-2025-master-guide-to-all-87-certificat.html',
    'salesforce-certifications-guide-all-certification-tracks.html',
    'salesforce-certification-prerequisites-and-career-pathways-2025-strategic-planni.html',
    'salesforce-advanced-certification-guide-2025-marketing-personalization-technical.html',
    'salesforce-certification-failed-retake.html',
    'about-krishnamohan-salesforce.html',
}

# Representative spoke pages to link from general hub pages (one per cluster)
GENERAL_LINKS = [
    'salesforce-administrator-certification-exam-guide.html',
    'salesforce-platform-developer-i-certification-your-path-from-admin-to-developer-.html',
    'salesforce-b2b-solution-architect-exam-guide-multi-cloud-b2b-architectures.html',
    'salesforce-marketing-cloud-email-specialist-exam-guide-winter-26-syllabus-practi.html',
    'salesforce-sales-cloud-consultant-certification-exam-guide.html',
    'salesforce-health-cloud-accredited-professional-exam-guide-winter-26-domains-sam.html',
]

# ── Load URL + title data ──────────────────────────────────────────────────
def load_page_data():
    with open('stable_url_mapping.json') as f:
        mapping = json.load(f)['mappings']
    file_to_url = {m['current_file']: m['current_url'] for m in mapping}

    file_to_title = {}
    for filepath in glob.glob(f'{PAGES_DIR}/*.html'):
        fname = filepath.split('/')[-1]
        with open(filepath, encoding='utf-8') as f:
            content = f.read()
        m = re.search(r'<title[^>]*>(.*?)</title>', content, re.DOTALL)
        if m:
            title = ' '.join(html_lib.unescape(re.sub(r'<[^>]+>', '', m.group(1))).split())
            file_to_title[fname] = title

    return file_to_url, file_to_title


def build_file_to_cluster():
    result = {}
    for cname, cdata in CLUSTERS.items():
        for fname in cdata['members']:
            result[fname] = cname
    for fname in GENERAL_PAGES:
        result[fname] = 'general'
    return result


def pick_peers(fname, cluster_name, file_to_url, file_to_title, n=3):
    """Select n peer pages from the same cluster, excluding self and hub."""
    cdata = CLUSTERS[cluster_name]
    hub = cdata['hub']
    candidates = [
        f for f in cdata['members']
        if f != fname and f != hub and f in file_to_url and f in file_to_title
    ]
    # Prefer non-duplicate content (avoid two files that are very similar names)
    seen_prefixes = set()
    deduped = []
    for c in candidates:
        prefix = c[:30]
        if prefix not in seen_prefixes:
            seen_prefixes.add(prefix)
            deduped.append(c)
    return deduped[:n]


def build_section_html(peers, hub_file, cluster_label, file_to_url, file_to_title):
    """Build the full related-certifications-section HTML."""
    peer_items = ''
    for pf in peers:
        url   = file_to_url.get(pf, '#')
        title = file_to_title.get(pf, pf)
        peer_items += f'        <li><a href="{url}" class="related-link">{html_lib.escape(title)}</a></li>\n'

    hub_url   = file_to_url.get(hub_file, '#')
    hub_title = file_to_title.get(hub_file, cluster_label)

    return f'''<div class="related-certifications-section">
  <h3 class="related-certifications-title">📚 Related Certifications & Resources</h3>

  <div class="related-certifications-container">
    <div class="related-links-group">
      <h4 class="related-links-group-title">{html_lib.escape(cluster_label)}</h4>
      <ul class="related-links-list">
{peer_items.rstrip()}
      </ul>
    </div>

    <div class="related-links-group">
      <h4 class="related-links-group-title">Career Path</h4>
      <ul class="related-links-list">
        <li><a href="{hub_url}" class="related-link">{html_lib.escape(hub_title)}</a></li>
      </ul>
    </div>
  </div>
</div>'''


def build_general_section_html(fname, file_to_url, file_to_title):
    """Build a section for hub/general pages, linking to one rep from each cluster."""
    items = ''
    for pf in GENERAL_LINKS:
        if pf == fname:
            continue
        url   = file_to_url.get(pf, '#')
        title = file_to_title.get(pf, pf)
        items += f'        <li><a href="{url}" class="related-link">{html_lib.escape(title)}</a></li>\n'

    roadmap_url = file_to_url.get(
        'complete-salesforce-certification-roadmap-2025-master-guide-to-all-87-certificat.html', '#')

    return f'''<div class="related-certifications-section">
  <h3 class="related-certifications-title">📚 Related Certifications & Resources</h3>

  <div class="related-certifications-container">
    <div class="related-links-group">
      <h4 class="related-links-group-title">Popular Certification Guides</h4>
      <ul class="related-links-list">
{items.rstrip()}
      </ul>
    </div>

    <div class="related-links-group">
      <h4 class="related-links-group-title">Career Planning</h4>
      <ul class="related-links-list">
        <li><a href="{roadmap_url}" class="related-link">Salesforce Certification Roadmap [Spring &#x27;26]</a></li>
      </ul>
    </div>
  </div>
</div>'''


def fix_file(filepath, cluster_name, file_to_url, file_to_title):
    fname = filepath.split('/')[-1]
    with open(filepath, encoding='utf-8') as f:
        content = f.read()

    if cluster_name == 'general':
        new_section = build_general_section_html(fname, file_to_url, file_to_title)
    else:
        cdata = CLUSTERS[cluster_name]
        peers = pick_peers(fname, cluster_name, file_to_url, file_to_title)
        if not peers:
            return False, 'no peers'
        new_section = build_section_html(peers, cdata['hub'], cdata['label'], file_to_url, file_to_title)

    has_section = 'related-certifications-section' in content

    if has_section:
        # Replace existing section
        new_content = re.sub(
            r'<div class="related-certifications-section">.*?</div>(?=\s*\n\s*<div class="end-article-cta">)',
            new_section,
            content,
            flags=re.DOTALL,
        )
    else:
        # Inject before </body>
        new_content = content.replace('</body>', new_section + '\n</body>', 1)

    if new_content == content:
        return False, 'no change'

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    return True, 'ok' if has_section else 'injected'


def main():
    file_to_url, file_to_title = load_page_data()
    file_to_cluster = build_file_to_cluster()

    files = sorted(glob.glob(f'{PAGES_DIR}/*.html'))
    fixed = 0
    injected = 0
    skipped = 0

    for filepath in files:
        fname = filepath.split('/')[-1]
        cluster = file_to_cluster.get(fname)
        if not cluster:
            print(f'  SKIP (no cluster): {fname}')
            skipped += 1
            continue

        changed, reason = fix_file(filepath, cluster, file_to_url, file_to_title)
        if changed:
            fixed += 1
            if reason == 'injected':
                injected += 1
                print(f'  INJECTED [{cluster}]: {fname}')
            else:
                print(f'  REBUILT  [{cluster}]: {fname}')
        elif reason == 'no peers':
            print(f'  SKIP (no peers): {fname}')
            skipped += 1

    print(f'\nDone. Rebuilt: {fixed - injected}  Injected: {injected}  Skipped: {skipped}')


if __name__ == '__main__':
    main()
