#!/usr/bin/env python3
"""
Creates two new Salesforce certification pages on Blogger:
1. Salesforce Certified Platform Foundations
2. Salesforce Certified Tableau Server Administrator

Uses the Process Automation Accredited Professional page as structural template
(same layout used by all live cert pages on this blog).

Also updates the admin certifications post to point the two placeholder links
to the newly created pages.
"""

import json
import re
import sys
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

BLOG_ID = "2970751047681084253"
TOKEN_PATH = "/Users/brahmajikatragadda/Downloads/Salesforce Blog/token.json"
ADMIN_POST_ID = "2524027714493229216"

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

PLATFORM_FOUNDATIONS_HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="The Salesforce Certified Platform Foundations exam is designed for users with fundamental awareness of how an integrated CRM platform solves business challenges, with up to 6 months of Salesforce user experience.">
  <meta name="keywords" content="Salesforce Platform Foundations, Salesforce Associate certification, Salesforce beginner certification, Salesforce admin basics, Salesforce certification 2026, entry level Salesforce, first Salesforce certification, Winter 26">
  <meta name="author" content="Salesforce Samples">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html">

  <!-- Open Graph / Facebook -->
  <meta property="og:type" content="article">
  <meta property="og:url" content="https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html">
  <meta property="og:title" content="Salesforce Certified Platform Foundations Exam Guide – Winter &#39;26">
  <meta property="og:description" content="The Salesforce Certified Platform Foundations exam is designed for users with fundamental awareness of how an integrated CRM platform solves business challenges, with up to 6 months of Salesforce user experience.">
  <meta property="og:site_name" content="Salesforce Certifications Guides">
  <meta property="article:author" content="Salesforce Samples">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html">
  <meta name="twitter:title" content="Salesforce Certified Platform Foundations Exam Guide – Winter &#39;26">
  <meta name="twitter:description" content="The Salesforce Certified Platform Foundations exam is designed for users with fundamental awareness of how an integrated CRM platform solves business challenges, with up to 6 months of Salesforce user experience.">
  <meta name="twitter:site" content="@salesforce">

  <title>Salesforce Certified Platform Foundations Exam Guide – Winter &#39;26</title>

  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "Salesforce Certified Platform Foundations Exam Guide – Winter &#39;26",
    "description": "The Salesforce Certified Platform Foundations exam is designed for users with fundamental awareness of how an integrated CRM platform solves business challenges, with up to 6 months of Salesforce user experience.",
    "datePublished": "2026-03-13",
    "dateModified": "2026-03-13",
    "author": {"@type": "Person", "name": "Salesforce Samples", "url": "https://salesforcesamples.blogspot.com"},
    "publisher": {"@type": "Organization", "name": "Salesforce Certifications Guides", "url": "https://salesforcesamples.blogspot.com"},
    "mainEntityOfPage": {"@type": "WebPage", "@id": "https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html"}
  }
  </script>

  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://salesforcesamples.blogspot.com"},
      {"@type": "ListItem", "position": 2, "name": "All Certifications", "item": "https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html"},
      {"@type": "ListItem", "position": 3, "name": "Salesforce Certified Platform Foundations", "item": "https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html"}
    ]
  }
  </script>

<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, sans-serif;
    color: #1e293b;
    line-height: 1.7;
    background: #f8fafc;
  }
  .page-wrap { max-width: 960px; margin: 0 auto; padding: 0 20px 60px; }

  /* Breadcrumb */
  .breadcrumb {
    font-size: 0.82rem;
    color: #64748b;
    padding: 14px 0 20px;
  }
  .breadcrumb a { color: #2563eb; text-decoration: none; }
  .breadcrumb a:hover { text-decoration: underline; }
  .breadcrumb span { margin: 0 6px; color: #94a3b8; }

  /* Hero */
  .hero {
    background: linear-gradient(135deg, #0176d3 0%, #032d60 100%);
    color: #fff;
    border-radius: 14px;
    padding: 40px 36px 36px;
    margin-bottom: 32px;
  }
  .hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    color: #e0f0ff;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    margin-bottom: 14px;
    text-transform: uppercase;
  }
  .hero h1 {
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 10px;
  }
  .hero h2 {
    font-size: 1.05rem;
    font-weight: 400;
    opacity: 0.85;
    margin-bottom: 16px;
  }
  .hero p {
    font-size: 0.97rem;
    opacity: 0.9;
    max-width: 720px;
    line-height: 1.65;
  }
  @media (max-width: 600px) {
    .hero { padding: 28px 20px 24px; }
    .hero h1 { font-size: 1.55rem; }
  }

  /* Exam Facts */
  .facts { margin-bottom: 36px; }
  .facts h2 { font-size: 1.35rem; font-weight: 700; margin-bottom: 18px; color: #0176d3; }
  .facts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 14px;
  }
  .facts-cell {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 10px;
    padding: 16px 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  }
  .facts-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748b;
    font-weight: 600;
    margin-bottom: 6px;
  }
  .facts-value {
    font-size: 1.05rem;
    font-weight: 700;
    color: #0f172a;
  }
  .facts-note {
    margin-top: 14px;
    background: #eff6ff;
    border-left: 4px solid #2563eb;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    font-size: 0.88rem;
    color: #1d4ed8;
  }

  /* Section title */
  .section-title {
    font-size: 1.35rem;
    font-weight: 700;
    margin: 36px 0 18px;
    color: #0f172a;
    border-bottom: 2.5px solid #0176d3;
    padding-bottom: 8px;
  }

  /* Domain cards */
  .domain-card {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 12px;
    padding: 22px 24px;
    margin-bottom: 16px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    transition: box-shadow 0.2s;
  }
  .domain-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.10); }
  .domain-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    gap: 12px;
  }
  .domain-title {
    font-size: 1.02rem;
    font-weight: 700;
    color: #0f172a;
  }
  .domain-weight {
    background: #0176d3;
    color: #fff;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.82rem;
    font-weight: 700;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .domain-bar {
    height: 6px;
    background: #e2e8f0;
    border-radius: 4px;
    margin-bottom: 12px;
    overflow: hidden;
  }
  .domain-fill { height: 6px; background: #0176d3; border-radius: 4px; }
  .domain-body { font-size: 0.93rem; color: #334155; }
  .domain-body ul { padding-left: 20px; margin: 8px 0; }
  .domain-body li { margin-bottom: 4px; }
  .domain-note {
    margin-top: 10px;
    font-size: 0.85rem;
    color: #475569;
    font-style: italic;
  }

  /* Sample questions */
  .question-card {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  }
  .question-card h4 {
    font-size: 1rem;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 12px;
  }
  .question-stem { font-size: 0.95rem; color: #1e293b; margin-bottom: 14px; }
  .question-options p { margin: 6px 0; font-size: 0.9rem; color: #475569; }
  .answer-box {
    margin-top: 14px;
    background: #f0fdf4;
    border-left: 4px solid #22c55e;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    font-size: 0.9rem;
  }
  .answer-explanation { margin-top: 6px; color: #166534; font-size: 0.87rem; }

  /* Tips */
  .tips { margin: 36px 0; }
  .tips h3 { font-size: 1.2rem; font-weight: 700; margin-bottom: 18px; color: #0f172a; }
  .tips-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
  .tip-card {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  }
  .tip-card .tip-icon { font-size: 1.6rem; margin-bottom: 10px; }
  .tip-card strong { display: block; font-size: 0.97rem; color: #0f172a; margin-bottom: 6px; }
  .tip-card p { font-size: 0.87rem; color: #475569; line-height: 1.55; }

  /* FAQ */
  .faq { margin: 36px 0; }
  .faq h2 { font-size: 1.35rem; font-weight: 700; margin-bottom: 20px; color: #0f172a; }
  .faq-item {
    border-bottom: 1px solid #e2e8f0;
    padding: 16px 0;
  }
  .faq-item h3 { font-size: 0.97rem; font-weight: 700; color: #0f172a; margin-bottom: 8px; }
  .faq-item p { font-size: 0.9rem; color: #475569; line-height: 1.6; }

  /* Back button */
  .back-btn-wrap { margin: 40px 0 10px; }
  .back-btn {
    display: inline-block;
    background: #0176d3;
    color: #fff;
    text-decoration: none;
    border-radius: 8px;
    padding: 12px 22px;
    font-size: 0.95rem;
    font-weight: 600;
    transition: background 0.2s;
  }
  .back-btn:hover { background: #0154a0; }
</style>

</head>
<body>
<div class="page-wrap">

  <!-- Breadcrumb -->
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="https://salesforcesamples.blogspot.com">Home</a>
    <span>›</span>
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html">All Certifications</a>
    <span>›</span>
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-administrator-certification.html">Administrator Certifications</a>
    <span>›</span>
    Salesforce Certified Platform Foundations
  </nav>

  <!-- Hero -->
  <header class="hero">
    <div class="hero-badge">Foundation / Associate</div>
    <h1>Salesforce Certified Platform Foundations</h1>
    <h2>Exam Guide – Winter &#39;26</h2>
    <p>
      The <strong>Salesforce Certified Platform Foundations</strong> exam is designed for users with fundamental awareness
      of how an integrated CRM platform solves business challenges, with up to 6 months of Salesforce user experience.
    </p>
  </header>

  <!-- Exam Facts -->
  <section class="facts">
    <h2>📊 Exam at a Glance</h2>
    <div class="facts-grid">
      <div class="facts-cell">
        <div class="facts-label">Certification Level</div>
        <div class="facts-value">Foundation / Associate</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Target Audience</div>
        <div class="facts-value" style="font-size:0.92rem;">Salesforce users with up to 6 months experience</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Prerequisite</div>
        <div class="facts-value">None</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Number of Questions</div>
        <div class="facts-value">60 multiple-choice</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Time Limit</div>
        <div class="facts-value">105 minutes</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Passing Score</div>
        <div class="facts-value">65%</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Registration Fee</div>
        <div class="facts-value">$75 USD</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Retake Fee</div>
        <div class="facts-value">$75 USD</div>
      </div>
    </div>
    <div class="facts-note">
      📝 <strong>Note:</strong> Always confirm the latest exam details on the official
      <a href="https://trailhead.salesforce.com/credentials/platformfoundations" target="_blank" rel="noopener" style="color:#1d4ed8;">Salesforce Trailhead credentials page</a>
      before scheduling.
    </div>
  </section>

  <!-- Domains -->
  <h2 class="section-title">Exam Domains &amp; Weightage</h2>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">1. Salesforce Platform Basics</h3>
      <span class="domain-weight">20%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:20%;"></div></div>
    <div class="domain-body">
      <p>Understand the core Salesforce platform, its architecture, and how it supports business processes.</p>
      <ul>
        <li>Salesforce ecosystem overview: clouds, products, and platform capabilities.</li>
        <li>Key concepts: objects, records, fields, and relationships.</li>
        <li>Navigating the Salesforce interface and Lightning Experience.</li>
        <li>Trailhead and the Salesforce learning ecosystem.</li>
        <li>Understanding the role of a Salesforce Administrator.</li>
      </ul>
      <p class="domain-note">Tip: Focus on understanding the big picture of what Salesforce does and how it is organised.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">2. CRM and User Experience</h3>
      <span class="domain-weight">18%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:18%;"></div></div>
    <div class="domain-body">
      <p>Learn how Salesforce manages customer relationships and delivers user-friendly experiences.</p>
      <ul>
        <li>Standard CRM objects: Accounts, Contacts, Leads, Opportunities, and Cases.</li>
        <li>Activity management: Tasks, Events, and Calendar.</li>
        <li>Lightning App Builder and page customisation basics.</li>
        <li>List views, compact layouts, and record page configuration.</li>
        <li>Mobile Salesforce and Lightning Experience considerations.</li>
      </ul>
      <p class="domain-note">Tip: Practice navigating a Salesforce org and customising simple page layouts.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">3. Data Management</h3>
      <span class="domain-weight">17%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:17%;"></div></div>
    <div class="domain-body">
      <p>Understand how data is structured, maintained, and kept clean in Salesforce.</p>
      <ul>
        <li>Data import and export tools: Data Import Wizard and Data Loader.</li>
        <li>Duplicate management and data quality best practices.</li>
        <li>Field types and when to use each.</li>
        <li>Understanding object relationships: lookup, master-detail.</li>
        <li>Considerations for data migration and record ownership.</li>
      </ul>
      <p class="domain-note">Tip: Know the difference between Data Import Wizard and Data Loader and when each is appropriate.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">4. Business Process Automation</h3>
      <span class="domain-weight">15%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:15%;"></div></div>
    <div class="domain-body">
      <p>Get familiar with the tools Salesforce offers to automate repetitive business tasks.</p>
      <ul>
        <li>Introduction to Flow Builder and when to use automation.</li>
        <li>Validation rules: enforcing data quality.</li>
        <li>Approval processes: routing records for review.</li>
        <li>Assignment rules and auto-response rules for Cases and Leads.</li>
        <li>Basic understanding of when to use automation vs custom code.</li>
      </ul>
      <p class="domain-note">Tip: Understand the purpose of each automation tool at a high level for this exam.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">5. Reports and Dashboards</h3>
      <span class="domain-weight">15%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:15%;"></div></div>
    <div class="domain-body">
      <p>Learn how Salesforce enables data-driven decision making through reporting.</p>
      <ul>
        <li>Report types: tabular, summary, matrix, and joined.</li>
        <li>Creating and customising reports with filters and groupings.</li>
        <li>Dashboard components and how they visualise data.</li>
        <li>Sharing and subscribing to reports and dashboards.</li>
        <li>Understanding report folders and access levels.</li>
      </ul>
      <p class="domain-note">Tip: Practice building reports in a Trailhead Playground to get hands-on familiarity.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">6. Security and Access</h3>
      <span class="domain-weight">15%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:15%;"></div></div>
    <div class="domain-body">
      <p>Understand how Salesforce controls who can see and do what within the system.</p>
      <ul>
        <li>Organisation-Wide Defaults (OWD): setting baseline record access.</li>
        <li>Profiles and Permission Sets: controlling feature access.</li>
        <li>Role Hierarchy: how record visibility flows up the hierarchy.</li>
        <li>Sharing rules and manual sharing for extending access.</li>
        <li>Password policies and multi-factor authentication basics.</li>
      </ul>
      <p class="domain-note">Tip: The security model layers (OWD → Role Hierarchy → Sharing Rules → Profiles) is a common exam topic.</p>
    </div>
  </article>

  <!-- Sample Questions -->
  <h2 class="section-title">📝 Sample Platform Foundations Questions</h2>

  <article class="question-card">
    <h4>Question 1 – Understanding the Security Model</h4>
    <p class="question-stem">
      A Salesforce Administrator needs to ensure that all users can see each other&#39;s Account records
      by default, but only the record owner and their manager can edit them.
      <br><br>
      Which combination of settings should they use?
    </p>
    <div class="question-options">
      <p>A) Set OWD for Accounts to Public Read/Write and use Profiles to restrict editing.</p>
      <p>B) Set OWD for Accounts to Public Read Only and use the Role Hierarchy to grant edit access to managers.</p>
      <p>C) Set OWD for Accounts to Private and create Sharing Rules to grant read-only access to all users.</p>
      <p>D) Use Permission Sets to grant read access to all users and manually share records with managers.</p>
    </div>
    <div class="answer-box">
      <p><strong>✓ Correct Answer: B) Set OWD to Public Read Only and use the Role Hierarchy.</strong></p>
      <p class="answer-explanation">
        Public Read Only OWD gives all users read access to Account records. The Role Hierarchy then
        grants managers the same access as their subordinates, including edit access when the owner is below them.
        This is the cleanest, most scalable approach.
      </p>
    </div>
  </article>

  <article class="question-card">
    <h4>Question 2 – Choosing a Data Import Tool</h4>
    <p class="question-stem">
      A sales operations team needs to import 80,000 Contact records from a CSV file into Salesforce.
      They have no custom objects involved and need a simple, GUI-based tool.
      <br><br>
      Which tool should they use?
    </p>
    <div class="question-options">
      <p>A) Data Import Wizard, because it supports Contacts and handles up to 50,000 records.</p>
      <p>B) Data Loader, because it handles larger volumes and supports all standard objects.</p>
      <p>C) Reports, because they can be exported and reimported.</p>
      <p>D) Apex Data Loader CLI, because it is the fastest option for any volume.</p>
    </div>
    <div class="answer-box">
      <p><strong>✓ Correct Answer: B) Data Loader, because the volume exceeds 50,000 records.</strong></p>
      <p class="answer-explanation">
        The Data Import Wizard supports up to 50,000 records. For 80,000 records, Data Loader is required
        as it handles larger volumes and supports all Salesforce standard and custom objects.
      </p>
    </div>
  </article>

  <article class="question-card">
    <h4>Question 3 – Report Types</h4>
    <p class="question-stem">
      A manager wants to see total Opportunity revenue grouped by Stage, with a subtotal for each stage
      and a grand total at the bottom.
      <br><br>
      Which report type should the administrator create?
    </p>
    <div class="question-options">
      <p>A) Tabular Report</p>
      <p>B) Summary Report</p>
      <p>C) Matrix Report</p>
      <p>D) Joined Report</p>
    </div>
    <div class="answer-box">
      <p><strong>✓ Correct Answer: B) Summary Report.</strong></p>
      <p class="answer-explanation">
        Summary Reports allow grouping by a field (Stage) and show subtotals and grand totals for each group.
        Tabular reports show a flat list with no subtotals. Matrix reports group on two axes. Joined reports
        combine multiple report blocks.
      </p>
    </div>
  </article>

  <!-- Tips -->
  <section class="tips">
    <h3>💡 Exam &amp; Study Tips</h3>
    <div class="tips-grid">
      <div class="tip-card">
        <div class="tip-icon">🎯</div>
        <strong>Use a Trailhead Playground</strong>
        <p>Hands-on experience in a free Playground org is the best way to learn navigation, data management, and reports.</p>
      </div>
      <div class="tip-card">
        <div class="tip-icon">📚</div>
        <strong>Complete the Associate Trail</strong>
        <p>Finish the official Salesforce Associate Certification Prep trail on Trailhead. It maps directly to this exam.</p>
      </div>
      <div class="tip-card">
        <div class="tip-icon">🛡️</div>
        <strong>Master the Security Model</strong>
        <p>OWD → Role Hierarchy → Sharing Rules → Profiles is a layered system that appears frequently in exam questions.</p>
      </div>
    </div>
  </section>

  <!-- FAQ -->
  <section class="faq" id="faq">
    <h2>Platform Foundations – FAQ</h2>
    <div class="faq-item">
      <h3>Who should take the Platform Foundations exam?</h3>
      <p>
        This exam is designed for Salesforce users with up to 6 months of experience who want to validate
        their foundational understanding of the Salesforce platform and how it supports business goals.
      </p>
    </div>
    <div class="faq-item">
      <h3>Is there any prerequisite for the Platform Foundations exam?</h3>
      <p>
        No prerequisites are required. This is Salesforce&#39;s entry-level certification, suitable for
        complete beginners, students, and career changers exploring the Salesforce ecosystem.
      </p>
    </div>
    <div class="faq-item">
      <h3>How does Platform Foundations differ from Salesforce Administrator?</h3>
      <p>
        Platform Foundations covers high-level platform awareness, navigation, and basics at a
        foundation level. The Salesforce Administrator certification goes much deeper into the
        security model, automation, data management, and day-to-day org administration.
      </p>
    </div>
    <div class="faq-item">
      <h3>How long does it take to prepare?</h3>
      <p>
        Most candidates with little to no Salesforce experience need 2–4 weeks of daily Trailhead
        study (1–2 hours per day). Complete the Associate Certification Prep trail and take
        a practice exam before booking your seat.
      </p>
    </div>
    <div class="faq-item">
      <h3>What certification should I pursue after Platform Foundations?</h3>
      <p>
        The natural next step is the <strong>Salesforce Certified Administrator</strong> credential —
        the most widely recognised Salesforce certification that opens doors to admin, consultant,
        and project management roles.
      </p>
    </div>
  </section>

  <!-- Back Button -->
  <div class="back-btn-wrap">
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-administrator-certification.html" class="back-btn">
      ← Back to Administrator Certifications
    </a>
  </div>

</div>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Who should take the Salesforce Platform Foundations exam?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "The Platform Foundations exam is designed for Salesforce users with up to 6 months of experience who want to validate their fundamental awareness of how the Salesforce CRM platform solves business challenges."
      }
    },
    {
      "@type": "Question",
      "name": "Is there any prerequisite for the Platform Foundations exam?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "No prerequisites are required. This is Salesforce's entry-level certification, suitable for complete beginners, students, and career changers exploring the Salesforce ecosystem."
      }
    },
    {
      "@type": "Question",
      "name": "How does Platform Foundations differ from the Salesforce Administrator certification?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Platform Foundations covers high-level platform awareness, navigation, and basics. The Salesforce Administrator certification goes deeper into the security model, automation, data management, and day-to-day org administration."
      }
    }
  ]
}
</script>

</body>
</html>
"""

TABLEAU_SERVER_HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Certified Tableau Server Administrators have a comprehensive understanding of Tableau Server functionality in a single-machine environment and approximately 6 months of experience.">
  <meta name="keywords" content="Tableau Server Administrator certification, Tableau Server exam guide, Tableau Server certification 2026, Tableau admin, Tableau Server installation, Tableau security, Winter 26">
  <meta name="author" content="Salesforce Samples">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://salesforcesamples.blogspot.com/p/salesforce-tableau-server-administrator.html">

  <!-- Open Graph / Facebook -->
  <meta property="og:type" content="article">
  <meta property="og:url" content="https://salesforcesamples.blogspot.com/p/salesforce-tableau-server-administrator.html">
  <meta property="og:title" content="Salesforce Certified Tableau Server Administrator Exam Guide – Winter &#39;26">
  <meta property="og:description" content="Certified Tableau Server Administrators have a comprehensive understanding of Tableau Server functionality in a single-machine environment and approximately 6 months of experience.">
  <meta property="og:site_name" content="Salesforce Certifications Guides">
  <meta property="article:author" content="Salesforce Samples">

  <!-- Twitter -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:url" content="https://salesforcesamples.blogspot.com/p/salesforce-tableau-server-administrator.html">
  <meta name="twitter:title" content="Salesforce Certified Tableau Server Administrator Exam Guide – Winter &#39;26">
  <meta name="twitter:description" content="Certified Tableau Server Administrators have a comprehensive understanding of Tableau Server functionality in a single-machine environment and approximately 6 months of experience.">
  <meta name="twitter:site" content="@salesforce">

  <title>Salesforce Certified Tableau Server Administrator Exam Guide – Winter &#39;26</title>

  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "Salesforce Certified Tableau Server Administrator Exam Guide – Winter &#39;26",
    "description": "Certified Tableau Server Administrators have a comprehensive understanding of Tableau Server functionality in a single-machine environment and approximately 6 months of experience.",
    "datePublished": "2026-03-13",
    "dateModified": "2026-03-13",
    "author": {"@type": "Person", "name": "Salesforce Samples", "url": "https://salesforcesamples.blogspot.com"},
    "publisher": {"@type": "Organization", "name": "Salesforce Certifications Guides", "url": "https://salesforcesamples.blogspot.com"},
    "mainEntityOfPage": {"@type": "WebPage", "@id": "https://salesforcesamples.blogspot.com/p/salesforce-tableau-server-administrator.html"}
  }
  </script>

  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://salesforcesamples.blogspot.com"},
      {"@type": "ListItem", "position": 2, "name": "All Certifications", "item": "https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html"},
      {"@type": "ListItem", "position": 3, "name": "Salesforce Certified Tableau Server Administrator", "item": "https://salesforcesamples.blogspot.com/p/salesforce-tableau-server-administrator.html"}
    ]
  }
  </script>

<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, sans-serif;
    color: #1e293b;
    line-height: 1.7;
    background: #f8fafc;
  }
  .page-wrap { max-width: 960px; margin: 0 auto; padding: 0 20px 60px; }

  /* Breadcrumb */
  .breadcrumb {
    font-size: 0.82rem;
    color: #64748b;
    padding: 14px 0 20px;
  }
  .breadcrumb a { color: #2563eb; text-decoration: none; }
  .breadcrumb a:hover { text-decoration: underline; }
  .breadcrumb span { margin: 0 6px; color: #94a3b8; }

  /* Hero */
  .hero {
    background: linear-gradient(135deg, #1a6e3c 0%, #0a3d20 100%);
    color: #fff;
    border-radius: 14px;
    padding: 40px 36px 36px;
    margin-bottom: 32px;
  }
  .hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    color: #d1fae5;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    margin-bottom: 14px;
    text-transform: uppercase;
  }
  .hero h1 {
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 10px;
  }
  .hero h2 {
    font-size: 1.05rem;
    font-weight: 400;
    opacity: 0.85;
    margin-bottom: 16px;
  }
  .hero p {
    font-size: 0.97rem;
    opacity: 0.9;
    max-width: 720px;
    line-height: 1.65;
  }
  @media (max-width: 600px) {
    .hero { padding: 28px 20px 24px; }
    .hero h1 { font-size: 1.55rem; }
  }

  /* Exam Facts */
  .facts { margin-bottom: 36px; }
  .facts h2 { font-size: 1.35rem; font-weight: 700; margin-bottom: 18px; color: #1a6e3c; }
  .facts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 14px;
  }
  .facts-cell {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 10px;
    padding: 16px 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  }
  .facts-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748b;
    font-weight: 600;
    margin-bottom: 6px;
  }
  .facts-value {
    font-size: 1.05rem;
    font-weight: 700;
    color: #0f172a;
  }
  .facts-note {
    margin-top: 14px;
    background: #f0fdf4;
    border-left: 4px solid #22c55e;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    font-size: 0.88rem;
    color: #166534;
  }

  /* Section title */
  .section-title {
    font-size: 1.35rem;
    font-weight: 700;
    margin: 36px 0 18px;
    color: #0f172a;
    border-bottom: 2.5px solid #1a6e3c;
    padding-bottom: 8px;
  }

  /* Domain cards */
  .domain-card {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 12px;
    padding: 22px 24px;
    margin-bottom: 16px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    transition: box-shadow 0.2s;
  }
  .domain-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.10); }
  .domain-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    gap: 12px;
  }
  .domain-title {
    font-size: 1.02rem;
    font-weight: 700;
    color: #0f172a;
  }
  .domain-weight {
    background: #1a6e3c;
    color: #fff;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.82rem;
    font-weight: 700;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .domain-bar {
    height: 6px;
    background: #e2e8f0;
    border-radius: 4px;
    margin-bottom: 12px;
    overflow: hidden;
  }
  .domain-fill { height: 6px; background: #1a6e3c; border-radius: 4px; }
  .domain-body { font-size: 0.93rem; color: #334155; }
  .domain-body ul { padding-left: 20px; margin: 8px 0; }
  .domain-body li { margin-bottom: 4px; }
  .domain-note {
    margin-top: 10px;
    font-size: 0.85rem;
    color: #475569;
    font-style: italic;
  }

  /* Sample questions */
  .question-card {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
  }
  .question-card h4 {
    font-size: 1rem;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 12px;
  }
  .question-stem { font-size: 0.95rem; color: #1e293b; margin-bottom: 14px; }
  .question-options p { margin: 6px 0; font-size: 0.9rem; color: #475569; }
  .answer-box {
    margin-top: 14px;
    background: #f0fdf4;
    border-left: 4px solid #22c55e;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    font-size: 0.9rem;
  }
  .answer-explanation { margin-top: 6px; color: #166534; font-size: 0.87rem; }

  /* Tips */
  .tips { margin: 36px 0; }
  .tips h3 { font-size: 1.2rem; font-weight: 700; margin-bottom: 18px; color: #0f172a; }
  .tips-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
  .tip-card {
    background: #fff;
    border: 1.5px solid #e2e8f0;
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  }
  .tip-card .tip-icon { font-size: 1.6rem; margin-bottom: 10px; }
  .tip-card strong { display: block; font-size: 0.97rem; color: #0f172a; margin-bottom: 6px; }
  .tip-card p { font-size: 0.87rem; color: #475569; line-height: 1.55; }

  /* FAQ */
  .faq { margin: 36px 0; }
  .faq h2 { font-size: 1.35rem; font-weight: 700; margin-bottom: 20px; color: #0f172a; }
  .faq-item {
    border-bottom: 1px solid #e2e8f0;
    padding: 16px 0;
  }
  .faq-item h3 { font-size: 0.97rem; font-weight: 700; color: #0f172a; margin-bottom: 8px; }
  .faq-item p { font-size: 0.9rem; color: #475569; line-height: 1.6; }

  /* Back button */
  .back-btn-wrap { margin: 40px 0 10px; }
  .back-btn {
    display: inline-block;
    background: #1a6e3c;
    color: #fff;
    text-decoration: none;
    border-radius: 8px;
    padding: 12px 22px;
    font-size: 0.95rem;
    font-weight: 600;
    transition: background 0.2s;
  }
  .back-btn:hover { background: #145530; }
</style>

</head>
<body>
<div class="page-wrap">

  <!-- Breadcrumb -->
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="https://salesforcesamples.blogspot.com">Home</a>
    <span>›</span>
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html">All Certifications</a>
    <span>›</span>
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-administrator-certification.html">Administrator Certifications</a>
    <span>›</span>
    Salesforce Certified Tableau Server Administrator
  </nav>

  <!-- Hero -->
  <header class="hero">
    <div class="hero-badge">Professional</div>
    <h1>Salesforce Certified Tableau Server Administrator</h1>
    <h2>Exam Guide – Winter &#39;26</h2>
    <p>
      <strong>Certified Tableau Server Administrators</strong> have a comprehensive understanding of
      Tableau Server functionality in a single-machine environment and approximately 6 months of experience
      installing, configuring, and managing Tableau Server in an enterprise setting.
    </p>
  </header>

  <!-- Exam Facts -->
  <section class="facts">
    <h2>📊 Exam at a Glance</h2>
    <div class="facts-grid">
      <div class="facts-cell">
        <div class="facts-label">Certification Level</div>
        <div class="facts-value">Professional</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Target Audience</div>
        <div class="facts-value" style="font-size:0.92rem;">IT professionals managing Tableau Server environments</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Prerequisite</div>
        <div class="facts-value">None</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Number of Questions</div>
        <div class="facts-value">60 multiple-choice</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Time Limit</div>
        <div class="facts-value">120 minutes</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Passing Score</div>
        <div class="facts-value">70%</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Registration Fee</div>
        <div class="facts-value">$250 USD</div>
      </div>
      <div class="facts-cell">
        <div class="facts-label">Retake Fee</div>
        <div class="facts-value">$250 USD</div>
      </div>
    </div>
    <div class="facts-note">
      📝 <strong>Note:</strong> Always confirm the latest exam details on the official
      <a href="https://www.tableau.com/learn/certification" target="_blank" rel="noopener" style="color:#166534;">Tableau certification page</a>
      before scheduling.
    </div>
  </section>

  <!-- Domains -->
  <h2 class="section-title">Exam Domains &amp; Weightage</h2>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">1. Installation and Configuration</h3>
      <span class="domain-weight">20%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:20%;"></div></div>
    <div class="domain-body">
      <p>Install and configure Tableau Server in a single-machine environment following best practices.</p>
      <ul>
        <li>System requirements: hardware, OS, and networking prerequisites.</li>
        <li>Installing Tableau Server using Tableau Services Manager (TSM).</li>
        <li>Initial configuration: identity store, run-as service account, and ports.</li>
        <li>Configuring SSL/TLS for secure communications.</li>
        <li>Enabling and configuring Tableau Server components and services.</li>
      </ul>
      <p class="domain-note">Tip: Understand the TSM configuration workflow from install to first user login.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">2. Server Management and Maintenance</h3>
      <span class="domain-weight">22%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:22%;"></div></div>
    <div class="domain-body">
      <p>Manage day-to-day Tableau Server operations, upgrades, and ongoing maintenance tasks.</p>
      <ul>
        <li>Managing users, groups, and site roles in Tableau Server.</li>
        <li>Content management: projects, workbooks, data sources, and permissions.</li>
        <li>Upgrading Tableau Server and applying maintenance releases.</li>
        <li>Managing licenses, product keys, and capacity.</li>
        <li>Using the Tableau Server Admin views and Status page for monitoring.</li>
      </ul>
      <p class="domain-note">Tip: Know the difference between Server Admin, Site Admin, and Creator/Explorer/Viewer roles.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">3. Performance Monitoring and Optimization</h3>
      <span class="domain-weight">18%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:18%;"></div></div>
    <div class="domain-body">
      <p>Monitor server performance and tune the environment for optimal responsiveness and throughput.</p>
      <ul>
        <li>Using Tableau Server built-in admin views to identify bottlenecks.</li>
        <li>Configuring extract refresh schedules and managing background jobs.</li>
        <li>Tuning VizQL, backgrounder, and data engine process counts.</li>
        <li>Identifying slow views using the Stats for Load Times admin view.</li>
        <li>Resource Manager and user activity throttling.</li>
      </ul>
      <p class="domain-note">Tip: Understanding which processes handle which tasks (VizQL = rendering, Backgrounder = refreshes) is key.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">4. Security and Authentication</h3>
      <span class="domain-weight">20%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:20%;"></div></div>
    <div class="domain-body">
      <p>Secure Tableau Server and configure authentication for enterprise environments.</p>
      <ul>
        <li>Authentication methods: Local, Active Directory, SAML, OpenID Connect.</li>
        <li>Configuring multi-factor authentication (MFA) with Tableau.</li>
        <li>Managing permissions at project, workbook, and view levels.</li>
        <li>Row-Level Security using user filters and data policies.</li>
        <li>Configuring SSL certificates and securing server communications.</li>
      </ul>
      <p class="domain-note">Tip: SAML and Active Directory integration scenarios appear frequently in exam questions.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">5. Data Connectivity and Publishing</h3>
      <span class="domain-weight">12%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:12%;"></div></div>
    <div class="domain-body">
      <p>Configure data connections, publishing workflows, and data source management.</p>
      <ul>
        <li>Connecting to live data sources vs published extracts.</li>
        <li>Configuring and managing Tableau Bridge for cloud connectivity.</li>
        <li>Publishing workbooks and data sources from Tableau Desktop.</li>
        <li>Managing database drivers and data connections on the server.</li>
        <li>Embedded credentials vs prompting users for database credentials.</li>
      </ul>
      <p class="domain-note">Tip: Understand when to use Tableau Bridge for on-premises data with Tableau Cloud/Server.</p>
    </div>
  </article>

  <article class="domain-card">
    <div class="domain-header">
      <h3 class="domain-title">6. Backup and Recovery</h3>
      <span class="domain-weight">8%</span>
    </div>
    <div class="domain-bar"><div class="domain-fill" style="width:8%;"></div></div>
    <div class="domain-body">
      <p>Implement backup strategies and recover Tableau Server from failures.</p>
      <ul>
        <li>Using <code>tsm maintenance backup</code> to create full backups.</li>
        <li>Restoring from a backup using <code>tsm maintenance restore</code>.</li>
        <li>Backup retention policies and scheduling automated backups.</li>
        <li>Disaster recovery planning: RPO, RTO, and failover considerations.</li>
        <li>Exporting and importing site content for migration.</li>
      </ul>
      <p class="domain-note">Tip: Know the TSM backup and restore commands and what they include (repository + file store).</p>
    </div>
  </article>

  <!-- Sample Questions -->
  <h2 class="section-title">📝 Sample Tableau Server Administrator Questions</h2>

  <article class="question-card">
    <h4>Question 1 – Tableau Server Processes</h4>
    <p class="question-stem">
      Users are reporting that workbook load times have increased significantly after a recent spike
      in concurrent users. Which Tableau Server process handles the rendering of views and is the
      primary bottleneck in this scenario?
    </p>
    <div class="question-options">
      <p>A) Backgrounder</p>
      <p>B) Repository</p>
      <p>C) VizQL Server</p>
      <p>D) Data Engine</p>
    </div>
    <div class="answer-box">
      <p><strong>✓ Correct Answer: C) VizQL Server.</strong></p>
      <p class="answer-explanation">
        VizQL Server processes are responsible for translating queries into visualisations and rendering
        views for users. When concurrent users increase, VizQL Server processes are the primary bottleneck.
        Increasing the VizQL process count can help distribute the load.
      </p>
    </div>
  </article>

  <article class="question-card">
    <h4>Question 2 – Backup and Restore</h4>
    <p class="question-stem">
      A Tableau Server administrator needs to perform a full backup before a major server upgrade.
      <br><br>
      Which command should they use to create a complete backup of the Tableau Server repository
      and file store using Tableau Services Manager?
    </p>
    <div class="question-options">
      <p>A) <code>tsm backup create</code></p>
      <p>B) <code>tsm maintenance backup</code></p>
      <p>C) <code>tsm data backup --full</code></p>
      <p>D) <code>tsm export --all</code></p>
    </div>
    <div class="answer-box">
      <p><strong>✓ Correct Answer: B) <code>tsm maintenance backup</code>.</strong></p>
      <p class="answer-explanation">
        The correct TSM command for creating a Tableau Server backup is <code>tsm maintenance backup</code>.
        This command creates a <code>.tsbak</code> file containing the PostgreSQL repository and the
        file store. It is the recommended and supported way to back up a Tableau Server installation.
      </p>
    </div>
  </article>

  <article class="question-card">
    <h4>Question 3 – Authentication Configuration</h4>
    <p class="question-stem">
      An organisation wants Tableau Server users to log in using their existing corporate Active
      Directory credentials via single sign-on, without needing a separate Tableau password.
      <br><br>
      Which authentication method should the administrator configure?
    </p>
    <div class="question-options">
      <p>A) Local Authentication with AD sync</p>
      <p>B) SAML with an Identity Provider connected to Active Directory</p>
      <p>C) OpenID Connect with a Google account</p>
      <p>D) Kerberos with a personal access token</p>
    </div>
    <div class="answer-box">
      <p><strong>✓ Correct Answer: B) SAML with an Identity Provider connected to Active Directory.</strong></p>
      <p class="answer-explanation">
        Configuring SAML with an Identity Provider (such as ADFS or Azure AD) that is connected to
        the corporate Active Directory enables true Single Sign-On (SSO). Users authenticate using
        their existing AD credentials and are redirected to Tableau Server without needing a separate
        Tableau password.
      </p>
    </div>
  </article>

  <!-- Tips -->
  <section class="tips">
    <h3>💡 Exam &amp; Study Tips</h3>
    <div class="tips-grid">
      <div class="tip-card">
        <div class="tip-icon">🖥️</div>
        <strong>Set Up a Lab Environment</strong>
        <p>Install Tableau Server on a VM or cloud instance. Hands-on experience with TSM commands is essential for this exam.</p>
      </div>
      <div class="tip-card">
        <div class="tip-icon">📖</div>
        <strong>Read the Official Exam Guide</strong>
        <p>The official Tableau Server Administrator exam guide lists every domain and objective. Use it as your study checklist.</p>
      </div>
      <div class="tip-card">
        <div class="tip-icon">🔒</div>
        <strong>Focus on Security and Auth</strong>
        <p>Security and Authentication is 20% of the exam. Understand SAML, AD integration, permissions, and Row-Level Security thoroughly.</p>
      </div>
    </div>
  </section>

  <!-- FAQ -->
  <section class="faq" id="faq">
    <h2>Tableau Server Administrator – FAQ</h2>
    <div class="faq-item">
      <h3>Who should take the Tableau Server Administrator exam?</h3>
      <p>
        This certification is targeted at IT professionals, system administrators, and data engineers
        who are responsible for installing, configuring, managing, and securing Tableau Server
        in an enterprise single-machine environment.
      </p>
    </div>
    <div class="faq-item">
      <h3>Is there any prerequisite for this certification?</h3>
      <p>
        No formal prerequisites are listed. However, Salesforce recommends approximately 6 months
        of hands-on experience with Tableau Server administration before attempting the exam.
      </p>
    </div>
    <div class="faq-item">
      <h3>What is TSM and why is it important for this exam?</h3>
      <p>
        Tableau Services Manager (TSM) is the command-line and web-based management interface for
        Tableau Server. It is used for installation, configuration, backup, restore, and maintenance.
        TSM commands are heavily tested in the exam.
      </p>
    </div>
    <div class="faq-item">
      <h3>How long should I study before taking the exam?</h3>
      <p>
        Most candidates with relevant IT administration experience need 2–3 months of focused study.
        Setting up a Tableau Server lab and practising TSM commands is the most effective preparation
        strategy alongside reviewing the official exam guide.
      </p>
    </div>
    <div class="faq-item">
      <h3>What certification should I pursue after Tableau Server Administrator?</h3>
      <p>
        Consider the <strong>Tableau Desktop Specialist</strong> or <strong>Tableau Certified Data Analyst</strong>
        to broaden your Tableau credential portfolio, or explore Salesforce platform certifications
        for deeper CRM integration knowledge.
      </p>
    </div>
  </section>

  <!-- Back Button -->
  <div class="back-btn-wrap">
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-administrator-certification.html" class="back-btn">
      ← Back to Administrator Certifications
    </a>
  </div>

</div>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Who should take the Tableau Server Administrator exam?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "This certification is for IT professionals and system administrators responsible for installing, configuring, managing, and securing Tableau Server in an enterprise environment."
      }
    },
    {
      "@type": "Question",
      "name": "Is there any prerequisite for the Tableau Server Administrator certification?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "No formal prerequisites are listed. Salesforce recommends approximately 6 months of hands-on Tableau Server administration experience before attempting the exam."
      }
    },
    {
      "@type": "Question",
      "name": "What is TSM in Tableau Server?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Tableau Services Manager (TSM) is the command-line and web-based management interface for Tableau Server used for installation, configuration, backup, restore, and maintenance operations."
      }
    }
  ]
}
</script>

</body>
</html>
"""


def update_admin_post(service, pf_url, ts_url):
    """Update the admin certifications post – replace the two placeholder links."""
    post = service.posts().get(blogId=BLOG_ID, postId=ADMIN_POST_ID).execute()
    content = post.get("content", "")
    original_len = len(content)

    # Replace the link that precedes the Platform Foundations span text
    # The link text contains "Salesforce Certified Platform Foundations"
    old_pf = (
        r'(<a\s[^>]*href="https://salesforcesamples\.blogspot\.com/p/salesforce-certifications-guide-all\.html"'
        r'[^>]*>(?:\s*<span[^>]*>[^<]*</span>\s*)*\s*<span[^>]*>[^<]*Salesforce Certified Platform Foundations[^<]*</span>)'
    )
    new_pf = (
        r'<a href="https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html"'
        r' style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:8px;border:1.5px solid #e2e8f0;text-decoration:none;color:#1e293b;background:#fff;font-size:0.85rem;font-weight:500;transition:all 0.15s;" onmouseover="this.style.borderColor=\'#1e4db7\';this.style.boxShadow=\'0 4px 12px rgba(0,0,0,0.08)\'" onmouseout="this.style.borderColor=\'#e2e8f0\';this.style.boxShadow=\'none\'">'
        r'\1'
    )
    # Simpler targeted replacement: just swap the href for the specific anchor
    content = re.sub(
        r'(<a\s[^>]*)href="https://salesforcesamples\.blogspot\.com/p/salesforce-certifications-guide-all\.html"([^>]*>\s*(?:<span[^>]*>[^<]*</span>\s*)*<span[^>]*>[^<]*Salesforce Certified Platform Foundations[^<]*</span>)',
        r'\1href="https://salesforcesamples.blogspot.com/p/salesforce-platform-foundations.html"\2',
        content,
        count=1,
        flags=re.DOTALL
    )

    # Replace the link for Tableau Server Administrator
    content = re.sub(
        r'(<a\s[^>]*)href="https://salesforcesamples\.blogspot\.com/p/salesforce-certifications-guide-all\.html"([^>]*>\s*(?:<span[^>]*>[^<]*</span>\s*)*<span[^>]*>[^<]*Tableau Server Administrator[^<]*</span>)',
        r'\1href="https://salesforcesamples.blogspot.com/p/salesforce-tableau-server-administrator.html"\2',
        content,
        count=1,
        flags=re.DOTALL
    )

    new_len = len(content)
    print(f"  Admin post content: {original_len} → {new_len} chars")

    # Verify the replacements were made
    if "salesforce-platform-foundations.html" in content:
        print("  ✓ Platform Foundations link updated.")
    else:
        print("  ✗ WARNING: Platform Foundations link NOT updated.")

    if "salesforce-tableau-server-administrator.html" in content:
        print("  ✓ Tableau Server Administrator link updated.")
    else:
        print("  ✗ WARNING: Tableau Server Administrator link NOT updated.")

    post["content"] = content
    result = service.posts().update(blogId=BLOG_ID, postId=ADMIN_POST_ID, body=post).execute()
    return result


def main():
    print("Authenticating with Blogger API...")
    service = get_service()

    # Create Platform Foundations page
    print("\n→ Creating: Salesforce Certified Platform Foundations Exam Guide – Winter '26")
    pf_result = service.pages().insert(
        blogId=BLOG_ID,
        isDraft=False,
        body={
            "title": "Salesforce Certified Platform Foundations Exam Guide – Winter '26",
            "content": PLATFORM_FOUNDATIONS_HTML,
        }
    ).execute()
    pf_url = pf_result.get("url", "")
    pf_id = pf_result.get("id", "")
    print(f"  Created! ID: {pf_id}")
    print(f"  URL: {pf_url}")

    # Create Tableau Server Administrator page
    print("\n→ Creating: Salesforce Certified Tableau Server Administrator Exam Guide – Winter '26")
    ts_result = service.pages().insert(
        blogId=BLOG_ID,
        isDraft=False,
        body={
            "title": "Salesforce Certified Tableau Server Administrator Exam Guide – Winter '26",
            "content": TABLEAU_SERVER_HTML,
        }
    ).execute()
    ts_url = ts_result.get("url", "")
    ts_id = ts_result.get("id", "")
    print(f"  Created! ID: {ts_id}")
    print(f"  URL: {ts_url}")

    # Update admin certifications post
    print(f"\n→ Updating admin certifications post (ID: {ADMIN_POST_ID})...")
    try:
        update_result = update_admin_post(service, pf_url, ts_url)
        print(f"  Post updated: {update_result.get('url', 'N/A')}")
    except Exception as e:
        print(f"  ERROR updating admin post: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("SUCCESS – New pages published:")
    print(f"  1. Platform Foundations:        {pf_url}")
    print(f"  2. Tableau Server Administrator: {ts_url}")
    print("=" * 60)


if __name__ == "__main__":
    main()
