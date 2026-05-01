#!/usr/bin/env python3
"""
Creates 3 missing Salesforce certification pages on Blogger:
1. Salesforce Certified MuleSoft Catalyst Consultant
2. Salesforce Certified MuleSoft Integration Foundations
3. Salesforce Certified Tableau Consultant

Uses the Slack Consultant page structure as template.
"""

import json
import sys
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

BLOG_ID = "2970751047681084253"
TOKEN_PATH = "/Users/brahmajikatragadda/Downloads/Salesforce Blog/token.json"
BACK_LINK_URL = "https://salesforcesamples.blogspot.com/p/salesforce-consultant-certifications.html"
BACK_LINK_TEXT = "← Back to Consultant Certifications"

# ── Auth ──────────────────────────────────────────────────────────────────────

def get_service():
    with open(TOKEN_PATH) as f:
        t = json.load(f)
    creds = Credentials(
        token=t["token"],
        refresh_token=t["refresh_token"],
        token_uri=t["token_uri"],
        client_id=t["client_id"],
        client_secret=t["client_secret"],
        scopes=t["scopes"],
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("blogger", "v3", credentials=creds)


# ── Page HTML builders ────────────────────────────────────────────────────────

COMMON_CSS = """<style>
body {
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #eef2f7;
    color: #1a1a1a;
    padding: 0;
    margin: 0;
    line-height: 1.6;
}
.cert-page-wrap {
    max-width: 860px;
    margin: 30px auto;
    background: #fff;
    border-radius: 12px;
    border: 1px solid #dee2e6;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    padding: 36px 40px 40px;
}
.cert-hero {
    background: linear-gradient(135deg, #032d60 0%, #0070d2 100%);
    border-radius: 10px;
    padding: 28px 28px 22px;
    margin-bottom: 28px;
    color: #fff;
}
.cert-hero h1 {
    font-size: 1.5rem;
    font-weight: 800;
    margin: 0 0 8px 0;
    color: #fff;
}
.cert-hero p {
    margin: 0;
    font-size: 0.95rem;
    color: rgba(255,255,255,0.85);
}
.cert-badge {
    display: inline-block;
    background: #00a1e0;
    color: #fff;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 3px 12px;
    border-radius: 20px;
    margin-bottom: 10px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.cert-nav {
    background: #f0f4f8;
    border-radius: 8px;
    padding: 14px 18px;
    margin-bottom: 28px;
}
.cert-nav h2 {
    font-size: 0.85rem;
    font-weight: 700;
    color: #032d60;
    margin: 0 0 8px 0;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.cert-nav ul {
    margin: 0;
    padding-left: 18px;
}
.cert-nav ul li {
    margin-bottom: 4px;
}
.cert-nav ul li a {
    color: #0070d2;
    text-decoration: none;
    font-size: 0.88rem;
}
.cert-nav ul li a:hover {
    color: #032d60;
    text-decoration: underline;
}
.cert-section {
    margin-bottom: 32px;
}
.cert-section h2 {
    font-size: 1.15rem;
    font-weight: 700;
    color: #032d60;
    border-bottom: 2px solid #0070d2;
    padding-bottom: 6px;
    margin-bottom: 14px;
}
.cert-section h3 {
    font-size: 1rem;
    font-weight: 700;
    color: #032d60;
    margin: 18px 0 8px 0;
}
.cert-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.9rem;
    margin-bottom: 14px;
}
.cert-table td {
    padding: 10px 14px;
    border: 1px solid #dee2e6;
    vertical-align: top;
}
.cert-table tr:nth-child(even) td {
    background: #f8f9fa;
}
.cert-table td:first-child {
    font-weight: 700;
    color: #032d60;
    width: 38%;
    white-space: nowrap;
}
.domain-list {
    margin: 0;
    padding-left: 0;
    list-style: none;
}
.domain-list li {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 14px;
    border-bottom: 1px solid #f0f4f8;
    font-size: 0.9rem;
}
.domain-list li:last-child {
    border-bottom: none;
}
.domain-list li .dpct {
    font-weight: 700;
    color: #0070d2;
    white-space: nowrap;
    margin-left: 12px;
}
.domain-bar-wrap {
    background: #eef2f7;
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 24px;
}
.tips-list {
    padding-left: 20px;
}
.tips-list li {
    margin-bottom: 8px;
    font-size: 0.92rem;
    color: #444;
}
.update-box {
    background: #e8f4fd;
    border-left: 4px solid #0070d2;
    border-radius: 0 8px 8px 0;
    padding: 14px 18px;
    margin-bottom: 18px;
    font-size: 0.9rem;
    color: #1a1a1a;
}
.update-box strong {
    color: #032d60;
}
.back-btn {
    display: inline-block;
    margin-top: 24px;
    background: #032d60;
    color: #fff;
    font-weight: 700;
    font-size: 0.9rem;
    padding: 10px 22px;
    border-radius: 6px;
    text-decoration: none;
    transition: background 0.2s;
}
.back-btn:hover {
    background: #0070d2;
    color: #fff;
}
hr.cert-divider {
    border: none;
    border-top: 1px solid #dee2e6;
    margin: 28px 0;
}
@media (max-width: 600px) {
    .cert-page-wrap { padding: 18px 14px 24px; }
    .cert-hero { padding: 18px 16px 14px; }
    .cert-hero h1 { font-size: 1.15rem; }
}
</style>"""


def build_page_html(
    title,
    description,
    level,
    audience,
    prerequisite,
    questions,
    duration,
    passing_score,
    fee,
    domains,
    back_url,
    back_text,
):
    """Build complete HTML for a certification page."""

    domain_rows = ""
    for i, (name, pct) in enumerate(domains, 1):
        domain_rows += f"""
        <li>
            <span>{i}. {name}</span>
            <span class="dpct">{pct}</span>
        </li>"""

    retake_fee_usd = int(fee.replace("$", "").replace(",", "")) // 2
    retake_fee = f"${retake_fee_usd}"

    html = f"""{COMMON_CSS}
<div class="cert-page-wrap">

  <!-- Hero -->
  <div class="cert-hero">
    <div class="cert-badge">{level}</div>
    <h1>{title}</h1>
    <p>{description}</p>
  </div>

  <!-- Quick Nav -->
  <div class="cert-nav">
    <h2>Quick Navigation</h2>
    <ul>
      <li><a href="#exam-overview">Exam Overview</a></li>
      <li><a href="#exam-domains">Exam Domains &amp; Weightage</a></li>
      <li><a href="#who-should-take">Who Should Take This Exam</a></li>
      <li><a href="#exam-tips">Exam Tips &amp; Study Strategy</a></li>
    </ul>
  </div>

  <!-- Winter '26 Update -->
  <div class="update-box">
    <strong>Updated for Winter &#39;26 Release</strong> | Last Updated: March 2026 | Exam Version: Winter &#39;26<br>
    This exam guide reflects the most current exam objectives as of the Winter &#39;26 release.
  </div>

  <!-- Exam At a Glance -->
  <div class="cert-section" id="exam-overview">
    <h2>Exam At a Glance</h2>
    <table class="cert-table">
      <tr><td>Certification Level</td><td>{level}</td></tr>
      <tr><td>Number of Questions</td><td>{questions}</td></tr>
      <tr><td>Time Allowed</td><td>{duration}</td></tr>
      <tr><td>Passing Score</td><td>{passing_score}</td></tr>
      <tr><td>Exam Fee</td><td>{fee} USD</td></tr>
      <tr><td>Retake Fee</td><td>{retake_fee} USD</td></tr>
      <tr><td>Prerequisite</td><td>{prerequisite}</td></tr>
      <tr><td>Delivery</td><td>Pearson VUE (testing center or online proctored)</td></tr>
      <tr><td>Target Audience</td><td>{audience}</td></tr>
    </table>
    <p style="font-size:0.85rem;color:#666;">
      <strong>Note:</strong> As of July 21, 2025, all Salesforce exams are delivered through Pearson VUE (Trailhead Academy).
      The exam can be taken at a testing center or online with remote proctoring.
    </p>
  </div>

  <!-- Exam Domains -->
  <div class="cert-section" id="exam-domains">
    <h2>Exam Domains &amp; Weightage</h2>
    <p>Focus your study time proportionally to each domain&#39;s weight. Higher-weighted domains appear more frequently in exam questions.</p>
    <div class="domain-bar-wrap">
      <ul class="domain-list">
{domain_rows}
      </ul>
    </div>
    <p style="font-size:0.85rem;color:#666;">
      Salesforce may update domain weights periodically. Always verify against the official exam guide on Trailhead.
    </p>
  </div>

  <!-- Who Should Take This -->
  <div class="cert-section" id="who-should-take">
    <h2>Who Should Take This Exam</h2>
    <p>This certification is designed for: <strong>{audience}</strong></p>
    <h3>Recommended Experience</h3>
    <ul class="tips-list">
      <li>Hands-on experience in the relevant Salesforce product area (6&#8211;12 months recommended)</li>
      <li>Completion of relevant Trailhead trails and superbadges</li>
      <li>Familiarity with real-world implementation scenarios</li>
      <li>Understanding of the exam domains listed above</li>
    </ul>
    <h3>Prerequisite</h3>
    <p>{prerequisite}</p>
  </div>

  <!-- Exam Tips -->
  <div class="cert-section" id="exam-tips">
    <h2>Exam Tips &amp; Study Strategy</h2>
    <h3>Recommended Study Plan</h3>
    <table class="cert-table">
      <tr><td>Weeks 1&#8211;2</td><td>Review all exam domains. Complete relevant Trailhead trails and read official documentation.</td></tr>
      <tr><td>Weeks 3&#8211;4</td><td>Hands-on practice in a Developer Edition org or Trailhead Playground. Build and test real scenarios.</td></tr>
      <tr><td>Weeks 5&#8211;6</td><td>Take practice exams. Aim for 80%+ consistently before scheduling. Review weak areas thoroughly.</td></tr>
    </table>
    <h3>Key Exam Day Tips</h3>
    <ul class="tips-list">
      <li><strong>Study the official exam guide:</strong> Download and read the official Salesforce exam guide for this certification on Trailhead.</li>
      <li><strong>Prioritize by weight:</strong> Spend more time on higher-weighted domains — they appear more frequently.</li>
      <li><strong>Understand &#34;why&#34;:</strong> Don&#39;t memorize answers. Understand the reasoning behind best practices.</li>
      <li><strong>Review Winter &#39;26 release notes:</strong> New features from recent releases often appear in updated exam questions.</li>
      <li><strong>Time management:</strong> Flag difficult questions and return to them — ensure you answer every question before time runs out.</li>
      <li><strong>Practice exam threshold:</strong> Aim for consistently 80%+ on practice tests before sitting the real exam.</li>
    </ul>
  </div>

  <hr class="cert-divider">

  <!-- Back Button -->
  <a class="back-btn" href="{back_url}">{back_text}</a>

</div>"""
    return html


# ── Page definitions ──────────────────────────────────────────────────────────

PAGES = [
    {
        "title": "Salesforce Certified MuleSoft Catalyst Consultant Exam Guide \u2013 Winter \u201926",
        "description": "Certified MuleSoft Catalyst Consultants use MuleSoft Catalyst principles in delivery engagements to achieve business outcomes.",
        "level": "Professional",
        "audience": "Consultants leading MuleSoft delivery engagements",
        "prerequisite": "MuleSoft Developer I recommended",
        "questions": "60 multiple-choice",
        "duration": "105 minutes",
        "passing_score": "68%",
        "fee": "$200",
        "domains": [
            ("Catalyst Framework and Methodology", "25%"),
            ("Discovery and Architecture", "20%"),
            ("Delivery and Implementation", "20%"),
            ("Business Value Realization", "15%"),
            ("Governance and Best Practices", "20%"),
        ],
    },
    {
        "title": "Salesforce Certified MuleSoft Integration Foundations Exam Guide \u2013 Winter \u201926",
        "description": "Designed for individuals with knowledge of core integration and API-led connectivity terminology who can work as an informed member of a MuleSoft project team.",
        "level": "Foundation",
        "audience": "Business analysts, project managers, and team members on MuleSoft projects",
        "prerequisite": "None",
        "questions": "60 multiple-choice",
        "duration": "75 minutes",
        "passing_score": "65%",
        "fee": "$75",
        "domains": [
            ("Integration Fundamentals", "25%"),
            ("API-Led Connectivity", "22%"),
            ("MuleSoft Platform Basics", "20%"),
            ("Data Transformation", "18%"),
            ("Security and Governance", "15%"),
        ],
    },
    {
        "title": "Salesforce Certified Tableau Consultant Exam Guide \u2013 Winter \u201926",
        "description": "Certified Tableau Consultants help customers understand their data and realize business value. They are experts in visual design, performance, scalability, adoption, and governance.",
        "level": "Professional",
        "audience": "Tableau implementation consultants",
        "prerequisite": "None",
        "questions": "60 multiple-choice",
        "duration": "120 minutes",
        "passing_score": "72%",
        "fee": "$250",
        "domains": [
            ("Data Connections and Preparation", "20%"),
            ("Visual Design and Analytics", "25%"),
            ("Performance and Scalability", "18%"),
            ("Governance and Administration", "17%"),
            ("User Adoption and Training", "20%"),
        ],
    },
]


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Creating 3 Missing Salesforce Certification Pages")
    print("=" * 60)

    print("\nAuthenticating with Google Blogger API...")
    service = get_service()
    print("Authenticated successfully.")

    # List existing pages to avoid duplicates
    try:
        existing = service.pages().list(blogId=BLOG_ID).execute()
        existing_titles = {p["title"] for p in existing.get("items", [])}
        print(f"Found {len(existing_titles)} existing pages on blog.")
    except Exception as e:
        print(f"Warning: Could not list existing pages: {e}")
        existing_titles = set()

    created_pages = []

    for i, page_def in enumerate(PAGES, 1):
        title = page_def["title"]
        print(f"\n[{i}/3] Processing: {title[:60]}...")

        if title in existing_titles:
            print(f"  SKIPPED — page already exists.")
            continue

        html_content = build_page_html(
            title=title,
            description=page_def["description"],
            level=page_def["level"],
            audience=page_def["audience"],
            prerequisite=page_def["prerequisite"],
            questions=page_def["questions"],
            duration=page_def["duration"],
            passing_score=page_def["passing_score"],
            fee=page_def["fee"],
            domains=page_def["domains"],
            back_url=BACK_LINK_URL,
            back_text=BACK_LINK_TEXT,
        )

        try:
            result = service.pages().insert(
                blogId=BLOG_ID,
                body={"title": title, "content": html_content},
                isDraft=False,
            ).execute()
            url = result.get("url", "(no URL returned)")
            page_id = result.get("id", "")
            print(f"  CREATED successfully.")
            print(f"  URL: {url}")
            created_pages.append({"title": title, "url": url, "id": page_id})
        except Exception as e:
            print(f"  ERROR creating page: {e}")

    print("\n" + "=" * 60)
    print("DONE — Summary of Created Pages")
    print("=" * 60)
    if created_pages:
        for cp in created_pages:
            print(f"\nTitle : {cp['title']}")
            print(f"URL   : {cp['url']}")
    else:
        print("No new pages were created (all may already exist).")


if __name__ == "__main__":
    main()
