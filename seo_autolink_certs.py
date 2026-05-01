#!/usr/bin/env python3
"""
seo_autolink_certs.py

Automatically turns plain-text mentions of key Salesforce certifications
into internal links to their canonical guide pages, without touching
existing <a> tags.

Uses varied anchor text to avoid Penguin penalties from exact-match repetition.

Run:
  python3 seo_autolink_certs.py

Then re-publish:
  python3 push_all_generated.py
"""

import re
import random
from pathlib import Path

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"

BASE = "https://salesforcesamples.blogspot.com"

# Cert → (canonical URL, [anchor text variations])
# Multiple anchor texts for natural link variety (avoids exact-match anchor text penalties)
CERT_MAP = {
    "salesforce administrator": (
        f"{BASE}/p/salesforce-administrator-certification.html",
        ["Salesforce Administrator", "Admin certification guide", "Certified Admin exam", "Administrator certification"]
    ),
    "advanced administrator": (
        f"{BASE}/p/salesforce-advanced-administrator-exam.html",
        ["Advanced Administrator", "Advanced Admin exam", "Advanced Admin certification", "Salesforce Advanced Admin"]
    ),
    "platform app builder": (
        f"{BASE}/p/salesforce-platform-app-builder-exam.html",
        ["Platform App Builder", "App Builder certification", "Platform App Builder exam", "App Builder guide"]
    ),
    "platform developer i": (
        f"{BASE}/p/salesforce-platform-developer-i.html",
        ["Platform Developer I", "Developer I exam", "Platform Developer certification", "Developer I guide"]
    ),
    "platform developer ii": (
        f"{BASE}/2026/04/salesforce-developer-certifications_01444985933.html",
        ["Platform Developer II", "Developer II exam", "Advanced Developer certification", "Developer II guide"]
    ),
    "sales cloud consultant": (
        f"{BASE}/p/salesforce-sales-cloud-consultant-exam.html",
        ["Sales Cloud Consultant", "Sales Cloud exam", "Sales consultant certification", "Sales Cloud guide"]
    ),
    "service cloud consultant": (
        f"{BASE}/p/salesforce-service-cloud-consultant.html",
        ["Service Cloud Consultant", "Service Cloud exam", "Service consultant certification", "Service Cloud guide"]
    ),
    "experience cloud consultant": (
        f"{BASE}/p/salesforce-certified-experience-cloud.html",
        ["Experience Cloud Consultant", "Experience Cloud exam", "Experience consultant certification", "Experience Cloud guide"]
    ),
    "field service consultant": (
        f"{BASE}/p/salesforce-certified-field-service.html",
        ["Field Service Consultant", "Field Service exam", "Field Service certification", "Field Service guide"]
    ),
    "business analyst": (
        f"{BASE}/p/salesforce-certified-business-analyst.html",
        ["Business Analyst", "Business Analyst certification", "BA exam", "Business Analyst guide"]
    ),
    "ai specialist": (
        f"{BASE}/p/salesforce-ai-specialist-certification-exam-guide.html",
        ["AI Specialist", "AI Specialist certification", "AI Specialist exam", "Salesforce AI guide"]
    ),
    "agentforce specialist": (
        f"{BASE}/p/salesforce-agentforce-specialist-exam.html",
        ["Agentforce Specialist", "Agentforce certification", "Agentforce exam", "Agentforce guide"]
    ),
    "data cloud consultant": (
        f"{BASE}/p/salesforce-certified-data-cloud.html",
        ["Data Cloud Consultant", "Data Cloud exam", "Data Cloud certification", "Data Cloud guide"]
    ),
    "marketing cloud administrator": (
        f"{BASE}/p/salesforce-marketing-cloud-engagement.html",
        ["Marketing Cloud Administrator", "Marketing Cloud Admin", "MC Admin certification", "Marketing Cloud Engagement"]
    ),
    "marketing cloud email specialist": (
        f"{BASE}/p/salesforce-marketing-cloud-email.html",
        ["Marketing Cloud Email Specialist", "Email Specialist exam", "MC Email certification", "Email Specialist guide"]
    ),
    "marketing cloud developer": (
        f"{BASE}/p/salesforce-marketing-cloud-developer.html",
        ["Marketing Cloud Developer", "MC Developer exam", "Marketing Cloud Dev certification", "MC Developer guide"]
    ),
    "marketing cloud engagement consultant": (
        f"{BASE}/p/salesforce-marketing-cloud-engagement_01741095849.html",
        ["Marketing Cloud Engagement Consultant", "MC Engagement exam", "Engagement consultant cert", "MC Engagement guide"]
    ),
    "cpq specialist": (
        f"{BASE}/p/salesforce-cpq-specialist-certification.html",
        ["CPQ Specialist", "CPQ certification", "CPQ exam", "CPQ Specialist guide"]
    ),
    "revenue cloud consultant": (
        f"{BASE}/p/salesforce-certified-revenue-cloud.html",
        ["Revenue Cloud Consultant", "Revenue Cloud exam", "Revenue Cloud certification", "Revenue Cloud guide"]
    ),
}


def build_patterns():
    """Pre-build regex patterns sorted by phrase length (longest first)."""
    items = []
    for phrase, (url, anchor_texts) in CERT_MAP.items():
        # word-boundary-ish match, case-insensitive
        pat = re.compile(rf"(?<![A-Za-z0-9])({re.escape(phrase)})(?![A-Za-z0-9])", re.IGNORECASE)
        items.append((phrase, url, anchor_texts, pat))
    # Longest phrases first to avoid partial overlaps
    items.sort(key=lambda x: len(x[0]), reverse=True)
    return items


PATTERNS = build_patterns()


def autolink_text_segment(text: str) -> str:
    """
    Apply auto-linking to a plain-text HTML segment that does NOT contain <a> tags.
    We only replace the *first* occurrence for each phrase per segment.
    Uses randomly selected anchor text from variations to avoid exact-match penalties.
    """
    new_text = text
    for _, url, anchor_texts, regex in PATTERNS:
        # Only one replacement per phrase per segment
        def _repl(m):
            # Pick a random anchor text from available variations
            anchor = random.choice(anchor_texts)
            return f'<a href="{url}">{anchor}</a>'

        new_text, count = regex.subn(_repl, new_text, count=1)
    return new_text


def autolink_html(html: str) -> str:
    """
    Split HTML on <a>...</a> so we never modify inside existing links.
    Apply autolinking only to non-link segments.
    """
    parts = re.split(r"(<a\b[^>]*>.*?</a>)", html, flags=re.IGNORECASE | re.DOTALL)
    for i in range(0, len(parts)):
        # Skip link segments entirely
        if i % 2 == 1 and parts[i].lower().lstrip().startswith("<a"):
            continue
        # Heuristic: avoid headings, TOC blocks by skipping very short segments
        if "<h1" in parts[i].lower() or "<h2" in parts[i].lower():
            continue
        parts[i] = autolink_text_segment(parts[i])
    return "".join(parts)


def main():
    if not BLOG_DIR.exists():
        print(f"ERROR: directory not found: {BLOG_DIR}")
        return

    files = sorted(BLOG_DIR.glob("*.html"))
    print(f"Auto-linking cert mentions in {len(files)} generated files...")

    changed = 0
    for f in files:
        original = f.read_text(encoding="utf-8")
        updated = autolink_html(original)
        if updated != original:
            f.write_text(updated, encoding="utf-8")
            changed += 1
            print(f"  ✅ Linked certs in: {f.name}")

    print(f"\nDone. Files changed: {changed}/{len(files)}")


if __name__ == "__main__":
    main()

