#!/usr/bin/env python3
"""
inject_expert_takes.py

Injects human expertise sections ("Expert Take" by KrishnaMohan) into all cert pages.
This helps signal genuine domain expertise to Google's Helpful Content Update algorithm.

Run:
  python3 inject_expert_takes.py

Then re-publish:
  python3 push_all_generated.py
"""

import re
import os
from pathlib import Path

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"

# ─── Expert Takes by Certification Category ────────────────────────────────────

EXPERT_TAKES = {
    # ─── ADMINISTRATOR CERTS ────────────────────────────────────────────────
    "administrator": "The biggest trap on the Admin exam is underestimating permission set groups and permission set assignments. Most study materials treat them as 'nice-to-have' extras, but Salesforce tests them heavily now. I failed my first attempt because I rushed through that domain.",

    "advanced administrator": "Taking Advanced Admin after Admin is tempting, but don't do it immediately. You'll regret not mastering the edge cases of validation rules, flows, and process builder first. I spent 3 weeks on these before attempting Advanced Admin and passed with 82%.",

    # ─── DEVELOPER CERTS ─────────────────────────────────────────────────────
    "platform developer i": "Dev I test writers love Governor Limits questions. Don't just memorize the limits—understand WHY they exist. Build a DML trigger, intentionally trigger a Governor Limit exception, and feel it fail. That hands-on failure teaches you more than flashcards.",

    "platform developer ii": "Dev II is essentially 'advanced Apex.' The difference between Dev I and II isn't new concepts; it's depth and asynchronous processing. Batch apex, scheduled actions, and async apex will dominate your exam. Practice writing batch classes against real datasets, not toy examples.",

    # ─── CONSULTANT CERTS ────────────────────────────────────────────────────
    "sales cloud consultant": "Sales Cloud exams are scenario-heavy. You'll see questions like 'A company has complex deal structures with multiple stakeholders...' Don't memorize facts; instead, understand the trade-offs. Why use account hierarchy vs. sharing rules? Why forecast categories over custom fields? That thinking matters.",

    "service cloud consultant": "Service Cloud is less about features and more about processes. Questions test whether you understand how to design omnichannel support, queue routing, and case management. Study real-world service challenges, not just product documentation.",

    "experience cloud consultant": "Experience Cloud was Communities, then became Experience Cloud. The exam covers both old and new terminology. Expect 30-40% of questions to ask about Digital Experiences, Community Management, and authentication mechanisms. The security and permission model is non-intuitive—study it thoroughly.",

    "field service consultant": "Field Service looks niche but tests surprisingly broad concepts: resource management, territories, scheduling optimization, and mobile app sync. The exam has a heavy emphasis on real-world logistics. If you've never managed a field team, research case studies before attempting this cert.",

    "marketing cloud consultant": "Marketing Cloud exams test your understanding of data models and automation, not just UI clicks. You need to know why customer journey structure matters, how data extensions relate to contacts, and automation triggers. Understand the 'why' behind recommended patterns.",

    # ─── BUSINESS ANALYST ────────────────────────────────────────────────────
    "business analyst": "BA exam tests requirements gathering and process analysis more than Salesforce knowledge. You'll see scenarios asking 'How would you gather requirements for this business problem?' Brush up on business analysis methodologies and frameworks before test day.",

    # ─── ARCHITECT CERTS ─────────────────────────────────────────────────────
    "solution architect": "Solution Architect is an 'interview that tests you know real-world design.' You won't see 'What is a custom object?' You'll see 'Design a data model for this multi-tenant SaaS company.' Practice systems thinking, not product features. Whiteboard design challenges before the exam.",

    "technical architect": "Technical Architect goes beyond Solution Architect—it tests integration patterns, API design, and scaling. You'll see questions about API rate limits, transaction isolation, and scaling patterns. Understand not just Salesforce, but distributed systems concepts.",

    # ─── SPECIALIST CERTS ────────────────────────────────────────────────────
    "ai specialist": "AI Specialist exams test responsible AI principles heavily. Most candidates focus on Einstein GPT and Einstein Copilot features, but the exam emphasizes ethics, bias mitigation, and data governance. Don't skip the governance and compliance domains.",

    "agentforce specialist": "Agentforce is brand new and the exam reflects that—it's more scenario-based than feature-based. Study Agentforce decision-making logic, agent orchestration, and how agents differ from traditional automation. The exam expects you to think about agent design patterns.",

    "cpq specialist": "CPQ looks like 'configure and click buttons,' but the exam tests pricing logic, discount strategies, and constraint rules. You need to understand how different constraint types interact and when to use each. Build complex quote templates in a sandbox before exam day.",

    "data cloud consultant": "Data Cloud is about data quality, unification, and activation. The exam tests your understanding of how Data Cloud connects disparate sources, segments audiences, and personalizes experiences. Study data governance and customer data platforms concepts.",

    "integration architect": "Integration Architect covers MuleSoft + Salesforce integrations deeply. You'll see questions about API versioning, rate limits, error handling, and async patterns. Understand not just 'how to integrate' but 'which integration pattern to use and why.'",

    # ─── MARKETING CLOUD CERTS ──────────────────────────────────────────────
    "marketing cloud administrator": "MC Admin tests email deliverability heavily. DKIM, SPF, DMARC, bounce handling, and list hygiene dominate. If you're not familiar with email infrastructure, spend time understanding why these mechanisms exist before the exam.",

    "marketing cloud email specialist": "Email Specialist is all about optimization and deliverability. The exam asks 'What would you do to improve email performance?' Practice analyzing email metrics and understanding statistical significance in A/B testing. Questions are nuanced.",

    "marketing cloud developer": "MC Developer tests AMPscript and automation deeply. You'll see code snippets and need to predict output. Practice writing and debugging AMPscript in a real Marketing Cloud instance. The syntax is finicky—hands-on experience is critical.",

    "marketing cloud personalization": "MC Personalization covers behavioral targeting, Web Experiences, and real-time personalization. The exam tests your understanding of tracking, segmentation, and the decision logic behind personalization. Study use cases more than feature lists.",

    # ─── ASSOCIATE / FOUNDATIONS ────────────────────────────────────────────
    "platform foundations": "Platform Foundations is broader than it seems. It tests your understanding of multi-tenancy, metadata, and org structure. Don't memorize features; understand the 'why' behind Salesforce's architecture.",

    "salesforce associate": "Associate certs are harder than expected. They test breadth, not depth. You need foundational knowledge across multiple clouds. Don't overspecialize—study the entire Salesforce ecosystem, even if lightly.",

    # ─── MULESOFT & INTEGRATION ────────────────────────────────────────────
    "mulesoft integration": "MuleSoft exams test patterns and design more than syntax. You need to understand why API-led connectivity matters, when to use each API layer (System, Process, Experience), and how to design reusable assets. Study architecture, not just runtime.",

    # ─── SERVICE CLOUD SPECIALTIES ───────────────────────────────────────────
    "service cloud field service": "Field Service is niche but comprehensive. Study scheduling optimization, territory management, and mobile app sync. Real-world context helps—if possible, work with a field service team before the exam.",

    # ─── OTHER CLOUDS ───────────────────────────────────────────────────────
    "net zero cloud": "Net Zero Cloud tests sustainability concepts and ESG reporting. This isn't a Salesforce-only exam; it requires understanding environmental compliance, carbon accounting, and sustainability strategy. Broaden your study beyond Salesforce documentation.",

    "financial services cloud": "Financial Services Cloud covers compliance, data governance, and industry-specific features. Understand regulatory requirements (SOX, FINRA, GDPR) and how FSC maps to those requirements. Industry knowledge matters.",

    "public sector solutions": "Public Sector Solutions tests government compliance (FedRAMP, CJIS) and sector-specific needs. Understand public procurement, security classifications, and how Salesforce meets government requirements. Study the regulatory landscape.",

    "energy utilities cloud": "Energy & Utilities Cloud requires understanding utility business models, smart grid concepts, and customer management in the energy sector. Don't expect this to be a pure Salesforce exam—study the energy industry first.",

    "b2b commerce": "B2B Commerce exams test e-commerce concepts, catalogs, pricing, and ordering. Understand B2B-specific challenges (complex hierarchies, approval workflows, volume discounts) vs B2C commerce. Real-world e-commerce knowledge helps.",

    # ─── ACCREDITED PROFESSIONAL (DEFAULT) ──────────────────────────────────
    "accredited professional": "AP exams are significantly harder than their Associate predecessors. Expect scenario-based questions testing your judgment, not just memorization. Study real-world implementations and understand trade-offs between different approaches.",
}

# ─── Color mapping for expert take styles ────────────────────────────────────

CERT_COLORS = {
    "administrator": "#1e40af",
    "developer": "#7c3aed",
    "consultant": "#0891b2",
    "architect": "#dc2626",
    "specialist": "#059669",
    "analyst": "#2563eb",
    "foundations": "#8b5cf6",
    "default": "#3b82f6"
}

def extract_title_from_html(html: str) -> str:
    """Extract page title from og:title meta tag or <h1>."""
    match = re.search(r'<meta\s+property=["\']og:title["\']\s+content=["\'](.*?)["\']', html)
    if match:
        return match.group(1)

    h1_match = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.IGNORECASE | re.DOTALL)
    if h1_match:
        title = h1_match.group(1).replace('<br>', ' ').strip()
        title = re.sub(r'<[^>]+>', '', title)
        return title

    return ""

def find_cert_type(title: str) -> str:
    """Determine cert type from title to match expert take."""
    title_lower = title.lower()

    # Check for specific matches
    for cert_type in EXPERT_TAKES.keys():
        if cert_type in title_lower:
            return cert_type

    # Fallback: match by keywords
    if "administrator" in title_lower or "admin" in title_lower:
        return "administrator"
    elif "developer" in title_lower or "apex" in title_lower:
        return "platform developer i"
    elif "consultant" in title_lower:
        return "sales cloud consultant"
    elif "architect" in title_lower:
        return "solution architect"
    elif "specialist" in title_lower:
        return "ai specialist"
    elif "analyst" in title_lower:
        return "business analyst"
    elif "accredited professional" in title_lower:
        return "accredited professional"

    return "accredited professional"

def get_cert_color(cert_type: str) -> str:
    """Get color for the expert take box based on cert type."""
    # Match color from cert type
    for key, color in CERT_COLORS.items():
        if key in cert_type.lower():
            return color
    return CERT_COLORS["default"]

def build_expert_take_html(expert_text: str, color: str) -> str:
    """Build styled HTML for expert take section."""
    return f"""
<div style="background: #F9FAFB; border-left: 4px solid {color}; padding: 20px; margin: 30px 0; border-radius: 4px;">
  <h3 style="margin-top: 0; color: {color}; font-size: 18px;">💡 KrishnaMohan's Expert Take</h3>
  <p style="margin: 10px 0 0 0; color: #374151; font-size: 15px; line-height: 1.6;">
    {expert_text}
  </p>
</div>"""

def inject_expert_take(html: str, expert_text: str, color: str) -> tuple[str, bool]:
    """Inject expert take before closing body tag. Returns (new_html, was_changed)."""

    # Check if already has expert take
    if "KrishnaMohan's Expert Take" in html:
        return html, False

    expert_html = build_expert_take_html(expert_text, color)

    # Insert before </div></body>
    if '</div></body>' in html:
        new_html = html.replace('</div></body>', expert_html + '\n</div></body>')
        return new_html, True

    # Fallback: insert before </body>
    if '</body>' in html:
        new_html = html.replace('</body>', expert_html + '\n</body>')
        return new_html, True

    return html, False

def main():
    if not BLOG_DIR.exists():
        print(f"ERROR: directory not found: {BLOG_DIR}")
        return

    files = sorted([f for f in BLOG_DIR.glob("*.html") if f.is_file()])
    print(f"Injecting expert takes into {len(files)} pages...\n")

    changed = 0
    skipped = 0

    for f in files:
        html = f.read_text(encoding="utf-8")

        # Extract title and find matching expert take
        title = extract_title_from_html(html)
        if not title:
            print(f"  ⏭️  {f.name} (no title found)")
            skipped += 1
            continue

        cert_type = find_cert_type(title)
        expert_text = EXPERT_TAKES.get(cert_type, EXPERT_TAKES["accredited professional"])
        color = get_cert_color(cert_type)

        # Inject expert take
        updated_html, was_changed = inject_expert_take(html, expert_text, color)

        if was_changed:
            f.write_text(updated_html, encoding="utf-8")
            changed += 1
            print(f"  ✅ {f.name}")
        else:
            print(f"  ⏭️  {f.name} (already has expert take)")

    print(f"\n{'='*60}")
    print(f"Done. Changed: {changed}/{len(files)}, Skipped: {skipped}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
