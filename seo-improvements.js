#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const PAGES_DIR = '/Users/brahmajikatragadda/Downloads/Salesforce Blog/generated-pages';
const SITEMAP_OUT = '/Users/brahmajikatragadda/Downloads/Salesforce Blog/sitemap-page.html';

const MONTH_NAMES = [
  'January','February','March','April','May','June',
  'July','August','September','October','November','December'
];

function formatDate(isoString) {
  // e.g. "2025-11-09T00:00:00+00:00"
  const match = isoString.match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (!match) return isoString;
  const year = match[1];
  const month = parseInt(match[2], 10);
  const day = match[3];
  return `${MONTH_NAMES[month - 1]} ${day}, ${year}`;
}

function stripTags(html) {
  return html.replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
}

function wordCount(html) {
  const text = stripTags(html);
  const words = text.trim().split(/\s+/).filter(w => w.length > 0);
  return words.length;
}

function readingTime(wc) {
  return Math.ceil(wc / 200);
}

function extractMeta(html, property) {
  const re = new RegExp(`<meta\\s+property=["']${property}["']\\s+content=["']([^"']+)["']`, 'i');
  const m = html.match(re);
  if (m) return m[1];
  // also try reversed attr order
  const re2 = new RegExp(`<meta\\s+content=["']([^"']+)["']\\s+property=["']${property}["']`, 'i');
  const m2 = html.match(re2);
  return m2 ? m2[1] : null;
}

function extractMetaName(html, name) {
  const re = new RegExp(`<meta\\s+name=["']${name}["']\\s+content=["']([^"']+)["']`, 'i');
  const m = html.match(re);
  if (m) return m[1];
  const re2 = new RegExp(`<meta\\s+content=["']([^"']+)["']\\s+name=["']${name}["']`, 'i');
  const m2 = html.match(re2);
  return m2 ? m2[1] : null;
}

function extractCanonical(html) {
  const m = html.match(/<link\s+rel=["']canonical["']\s+href=["']([^"']+)["']/i);
  if (m) return m[1];
  const m2 = html.match(/<link\s+href=["']([^"']+)["']\s+rel=["']canonical["']/i);
  return m2 ? m2[1] : null;
}

function cleanTitle(ogTitle) {
  if (!ogTitle) return '';
  return ogTitle
    // Remove "– Spring '26", "— Spring '26", "- Spring '26" (any dash variant)
    .replace(/\s*[\u2013\u2014-]\s*Spring\s*['\u2019]?\d*/gi, '')
    // Remove "| Salesforce Certifications Guides"
    .replace(/\s*\|\s*Salesforce Certifications Guides/gi, '')
    // Remove "– Salesforce Certifications Guides"
    .replace(/\s*[\u2013\u2014-]\s*Salesforce Certifications Guides/gi, '')
    .trim();
}

// ─── TASK 1 ───────────────────────────────────────────────────────────────────

function task1_authorBar(html, filename) {
  if (html.includes('author-bar')) return { html, changed: false, reason: 'already present' };

  // Find the publish date
  const pubTimeRaw = extractMeta(html, 'article:published_time');
  if (!pubTimeRaw) return { html, changed: false, reason: 'no publish time' };

  const publishDate = formatDate(pubTimeRaw);
  const wc = wordCount(html);
  const rt = readingTime(wc);

  const authorBarHtml = `<div class="author-bar" style="max-width:1140px;margin:0 auto;padding:6px 24px 0;display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
  <div style="display:flex;align-items:center;gap:8px;">
    <div style="width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#1e4db7,#0891b2);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:0.9rem;flex-shrink:0;">SF</div>
    <div>
      <div style="font-size:0.78rem;font-weight:700;color:#1e293b;">Salesforce Certifications Guides</div>
      <div style="font-size:0.72rem;color:#64748b;">Certified experts • Spring '26 updated</div>
    </div>
  </div>
  <div style="display:flex;gap:12px;margin-left:auto;font-size:0.72rem;color:#64748b;flex-wrap:wrap;align-items:center;">
    <span>📅 Published: ${publishDate}</span>
    <span>🔄 Updated: April 2026</span>
    <span>⏱ ${rt} min read</span>
  </div>
</div>`;

  // Inject after </nav> of breadcrumb-nav and before <h1 class="cert-h1"
  // Strategy: find </nav> that is followed (eventually) by <h1 class="cert-h1"
  // The breadcrumb nav closes with </nav> — inject after that
  const navCloseIdx = html.indexOf('</nav>');
  if (navCloseIdx === -1) return { html, changed: false, reason: 'no </nav>' };

  const h1Idx = html.indexOf('<h1 class="cert-h1"', navCloseIdx);
  if (h1Idx === -1) return { html, changed: false, reason: 'no <h1 class="cert-h1"' };

  // Insert after the </nav>
  const insertPoint = navCloseIdx + '</nav>'.length;
  const newHtml = html.slice(0, insertPoint) + '\n' + authorBarHtml + '\n' + html.slice(insertPoint);
  return { html: newHtml, changed: true };
}

// ─── Cert-specific HowTo steps (to avoid boilerplate schema penalties) ────────

const HOWTO_STEPS_MAP = {
  // Admin-type certs: focus on hands-on org work
  admin: [
    { position: 1, name: "Set Up a Developer Edition Org", text: "Create a free Developer Edition org. This is where you'll practice configurations, customizations, and automation without affecting production." },
    { position: 2, name: "Study Exam Domains Methodically", text: "Work through each domain in the official exam guide. For each topic, practice the feature in your Dev org before moving to the next domain." },
    { position: 3, name: "Master Key Features Hands-On", text: "Practice building workflows, validation rules, process builder, flows, and permission sets. Hands-on experience is critical for admin exams." },
    { position: 4, name: "Take Targeted Practice Exams", text: "Use practice exams to identify weak domains. Focus extra study on areas where you score below 75%." },
    { position: 5, name: "Exam Day Strategy", text: "Manage your time carefully. Read questions twice to catch 'trick' answers. Trust your hands-on experience when choosing between close answers." }
  ],

  // Developer-type certs: emphasize coding and debugging
  developer: [
    { position: 1, name: "Master Apex Fundamentals", text: "Study Apex syntax, data types, loops, conditionals, and SOQL/SOSL. Practice writing small scripts in your Dev org." },
    { position: 2, name: "Build a Developer Edition Org", text: "Create custom objects, fields, and apex triggers. Build a mini project that uses triggers, classes, and test coverage to reinforce concepts." },
    { position: 3, name: "Write Test Classes", text: "Understand code coverage requirements. Write test classes that achieve 75%+ coverage. This is heavily tested and hands-on practice is essential." },
    { position: 4, name: "Study Advanced Topics", text: "Cover asynchronous Apex, batch processing, scheduled actions, and integration patterns relevant to your exam level." },
    { position: 5, name: "Practice Coding Scenarios", text: "Do timed coding challenges and practice exams. Review error messages and understand why solutions fail or pass." }
  ],

  // Consultant-type certs: scenario-based and architecture
  consultant: [
    { position: 1, name: "Understand Your Cloud Deeply", text: "Study the specific cloud (Sales, Service, etc.) including standard objects, processes, and best practices. Read Trailhead modules and official guides." },
    { position: 2, name: "Learn Implementation Patterns", text: "Study common implementation scenarios: org structures, data models, automation strategies, and integration approaches." },
    { position: 3, name: "Analyze Business Requirements", text: "Practice translating business problems into Salesforce solutions. Understand trade-offs between different approaches." },
    { position: 4, name: "Study Governance and Security", text: "Review permission models, sharing rules, data encryption, audit trails, and compliance considerations for your cloud." },
    { position: 5, name: "Practice with Scenario Questions", text: "Complete practice exams with complex, multi-part scenarios. Understand the rationale behind 'best practice' answers." }
  ],

  // Associate-level certs: foundational and broad
  associate: [
    { position: 1, name: "Understand Salesforce Basics", text: "Learn foundational concepts: multi-tenancy, standard objects, records, fields, relationships, and the data model." },
    { position: 2, name: "Navigate and Use Salesforce", text: "Get hands-on experience in a free org or sandbox. Practice creating records, using views, running reports, and basic configuration." },
    { position: 3, name: "Study Each Exam Domain", text: "Go through each domain in the exam guide. For entry-level exams, breadth matters more than depth. Understand concepts across the platform." },
    { position: 4, name: "Complete Trailhead Learning Paths", text: "Finish the recommended Trailhead modules for your certification. These provide both conceptual understanding and hands-on practice." },
    { position: 5, name: "Take Practice Exams", text: "Complete full-length timed practice exams. Review wrong answers to solidify your understanding of key concepts." }
  ],

  // Default fallback
  default: [
    { position: 1, name: "Review Official Exam Guide", text: "Download the official Salesforce exam guide and carefully study each domain and its weightage." },
    { position: 2, name: "Complete Trailhead Modules", text: "Finish all recommended Trailhead trails for your certification. Hands-on practice is essential." },
    { position: 3, name: "Take Practice Exams", text: "Complete at least 3 full-length timed practice exams. Track your scores by domain." },
    { position: 4, name: "Focus on Weak Areas", text: "Identify your lowest-scoring domains after practice exams and dedicate extra study time to those." },
    { position: 5, name: "Schedule Your Exam", text: "When consistently scoring 75%+ on practice exams, schedule your exam through Webassessor and take the test confidently." }
  ]
};

function getCertType(certName) {
  // Determine cert type from the certification name
  const lower = certName.toLowerCase();
  if (lower.includes('administrator') || lower.includes('admin')) return 'admin';
  if (lower.includes('developer') || lower.includes('developer') || lower.includes('apex')) return 'developer';
  if (lower.includes('consultant') || lower.includes('architect')) return 'consultant';
  if (lower.includes('associate') || lower.includes('foundations')) return 'associate';
  return 'default';
}

// ─── TASK 2 ───────────────────────────────────────────────────────────────────

function task2_howToSchema(html, filename) {
  if (html.includes('"HowTo"')) return { html, changed: false, reason: 'already present' };
  if (!html.includes('"FAQPage"')) return { html, changed: false, reason: 'no FAQPage' };

  const ogTitle = extractMeta(html, 'og:title');
  const certName = cleanTitle(ogTitle);
  const certType = getCertType(certName);
  const steps = HOWTO_STEPS_MAP[certType] || HOWTO_STEPS_MAP.default;

  const howTo = {
    "@context": "https://schema.org",
    "@type": "HowTo",
    "name": `How to Pass the ${certName} Exam`,
    "description": `Step-by-step guide to preparing for and passing the ${certName} Salesforce certification exam.`,
    "totalTime": "PT90D",
    "estimatedCost": { "@type": "MonetaryAmount", "currency": "USD", "value": "200" },
    "step": steps.map(s => ({
      "@type": "HowToStep",
      "position": s.position,
      "name": s.name,
      "text": s.text
    }))
  };

  const scriptTag = `\n<script type="application/ld+json">${JSON.stringify(howTo, null, 2)}</script>`;
  const headClose = html.indexOf('</head>');
  if (headClose === -1) return { html, changed: false, reason: 'no </head>' };

  const newHtml = html.slice(0, headClose) + scriptTag + '\n' + html.slice(headClose);
  return { html: newHtml, changed: true };
}

// ─── TASK 3 ───────────────────────────────────────────────────────────────────

function task3_shareBar(html, filename) {
  if (html.includes('share-bar')) return { html, changed: false, reason: 'already present' };

  // Only cert pages with cert-nav
  if (!html.includes('class="cert-nav"') && !html.includes("class='cert-nav'")) {
    return { html, changed: false, reason: 'no cert-nav' };
  }

  const canonical = extractCanonical(html);
  if (!canonical) return { html, changed: false, reason: 'no canonical' };

  const ogTitle = extractMeta(html, 'og:title');
  const certName = cleanTitle(ogTitle);
  const encodedUrl = encodeURIComponent(canonical);
  const encodedTitle = encodeURIComponent(certName);

  const wc = wordCount(html);
  const rt = readingTime(wc);

  const shareBarHtml = `<div class="share-bar" style="max-width:1140px;margin:0 auto;padding:8px 24px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;font-size:0.78rem;color:#64748b;border-bottom:1px solid #f1f5f9;">
  <div style="display:flex;gap:16px;align-items:center;">
    <span>⏱ ${rt} min read</span>
    <span>📊 ${wc} words</span>
    <span style="color:#16a34a;font-weight:600;">✓ Spring '26 verified</span>
  </div>
  <div style="display:flex;gap:10px;align-items:center;">
    <span style="font-weight:600;color:#475569;">Share:</span>
    <a href="https://www.linkedin.com/sharing/share-offsite/?url=${encodedUrl}" rel="noopener" target="_blank" style="color:#0077b5;text-decoration:none;font-weight:600;padding:4px 10px;border:1px solid #0077b5;border-radius:4px;font-size:0.72rem;">LinkedIn</a>
    <a href="https://twitter.com/intent/tweet?url=${encodedUrl}&text=${encodedTitle}" rel="noopener" target="_blank" style="color:#1da1f2;text-decoration:none;font-weight:600;padding:4px 10px;border:1px solid #1da1f2;border-radius:4px;font-size:0.72rem;">Twitter</a>
    <a href="https://www.reddit.com/submit?url=${encodedUrl}&title=${encodedTitle}" rel="noopener" target="_blank" style="color:#ff4500;text-decoration:none;font-weight:600;padding:4px 10px;border:1px solid #ff4500;border-radius:4px;font-size:0.72rem;">Reddit</a>
  </div>
</div>`;

  // Inject between closing </div> of cert-nav and <div class="cert-wrap">
  // The cert-nav is a div; we need to find its closing tag
  // Pattern: find cert-nav div, then find </div> after it, then inject before cert-wrap
  const certWrapIdx = html.indexOf('<div class="cert-wrap">');
  if (certWrapIdx === -1) return { html, changed: false, reason: 'no cert-wrap' };

  // Find the last </div> before cert-wrap (which closes cert-nav area or figure)
  // We'll insert just before <div class="cert-wrap">
  const newHtml = html.slice(0, certWrapIdx) + shareBarHtml + '\n' + html.slice(certWrapIdx);
  return { html: newHtml, changed: true };
}

// ─── TASK 4 ───────────────────────────────────────────────────────────────────

// Track assignment logic based on keywords in title/filename
function assignTrack(title, filename) {
  const t = (title + ' ' + filename).toLowerCase();
  if (t.includes('mulesoft') || t.includes('mule-soft') || t.includes('integration-architect')) return 'MuleSoft';
  if (t.includes('marketing cloud') || t.includes('marketing-cloud') || t.includes('pardot') || t.includes('account-engagement')) return 'Marketing Cloud';
  if (t.includes('data analyst') || t.includes('data architect') || t.includes('tableau') || t.includes('bi-specialist') || t.includes('crm analytics') || t.includes('intelligence') || t.includes('data-cloud') || t.includes('data cloud')) return 'Data & Analytics';
  if (t.includes('financial services') || t.includes('health cloud') || t.includes('public sector') || t.includes('education') || t.includes('media cloud') || t.includes('energy') || t.includes('nonprofit') || t.includes('manufacturing') || t.includes('net zero') || t.includes('industries')) return 'Industries & AP';
  if (t.includes('architect') || t.includes('integration-architect') || t.includes('system-architect') || t.includes('application-architect') || t.includes('b2c-solution') || t.includes('b2c solution')) return 'Architect';
  if (t.includes('developer') || t.includes('javascript') || t.includes('platform-developer') || t.includes('commerce')) return 'Developer';
  if (t.includes('consultant') || t.includes('sales-cloud') || t.includes('service-cloud') || t.includes('field-service') || t.includes('cpq') || t.includes('revenue') || t.includes('experience-cloud') || t.includes('nonprofit') || t.includes('education') || t.includes('b2b-solution')) return 'Consultant';
  if (t.includes('administrator') || t.includes('advanced-administrator') || t.includes('ai-specialist') || t.includes('business analyst') || t.includes('business-analyst')) return 'Administrator';
  if (t.includes('foundation') || t.includes('free salesforce') || t.includes('no-cost')) return 'Foundations';
  if (t.includes('roadmap') || t.includes('complete-salesforce-cert') || t.includes('sitemap') || t.includes('mainpage') || t.includes('overview') || t.includes('all-87') || t.includes('complete guide')) return 'Overview/Guides';
  return 'Overview/Guides';
}

const TRACK_ORDER = [
  'Administrator',
  'Developer',
  'Consultant',
  'Architect',
  'Marketing Cloud',
  'Data & Analytics',
  'Industries & AP',
  'MuleSoft',
  'Foundations',
  'Overview/Guides'
];

function task4_sitemap(pages) {
  // Build track groups
  const groups = {};
  TRACK_ORDER.forEach(t => groups[t] = []);

  const navItems = pages.map(p => ({
    "@type": "SiteNavigationElement",
    "name": p.title,
    "url": p.canonical
  }));

  for (const p of pages) {
    const track = assignTrack(p.title, p.filename);
    if (!groups[track]) groups[track] = [];
    groups[track].push(p);
  }

  // Sort within each track alphabetically
  for (const t of TRACK_ORDER) {
    groups[t].sort((a, b) => a.title.localeCompare(b.title));
  }

  let totalLinks = 0;
  let groupHtml = '';
  for (const track of TRACK_ORDER) {
    const items = groups[track];
    if (!items || items.length === 0) continue;
    totalLinks += items.length;
    groupHtml += `
    <section class="track-section">
      <h2 class="track-heading">${track}</h2>
      <ul class="cert-list">
        ${items.map(p => `<li><a href="${p.canonical}" rel="noopener">${p.title}</a></li>`).join('\n        ')}
      </ul>
    </section>`;
  }

  const jsonLd = JSON.stringify({
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "WebPage",
        "@id": "https://salesforcesamples.blogspot.com/p/salesforce-sitemap.html",
        "name": "Salesforce Certification Sitemap – All Exam Guides",
        "description": "Complete sitemap of all Salesforce certification exam guides grouped by track. Find Administrator, Developer, Consultant, Architect, Marketing Cloud and more.",
        "url": "https://salesforcesamples.blogspot.com/p/salesforce-sitemap.html",
        "publisher": {
          "@type": "Organization",
          "name": "Salesforce Certifications Guides",
          "url": "https://salesforcesamples.blogspot.com"
        }
      },
      {
        "@type": "ItemList",
        "name": "All Salesforce Certification Guides",
        "numberOfItems": totalLinks,
        "itemListElement": navItems.map((item, i) => ({
          "@type": "ListItem",
          "position": i + 1,
          "name": item.name,
          "url": item.url
        }))
      }
    ]
  }, null, 2);

  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Complete sitemap of all Salesforce certification exam guides grouped by track — Administrator, Developer, Consultant, Architect, Marketing Cloud, and more. Spring '26 updated.">
  <meta name="keywords" content="Salesforce Certification Sitemap, Salesforce Exam Guides, Salesforce Certifications List, Salesforce Certification Tracks">
  <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
  <meta name="author" content="Salesforce Certifications Guides">
  <link rel="canonical" href="https://salesforcesamples.blogspot.com/p/salesforce-sitemap.html">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Salesforce Certification Sitemap – All Exam Guides | Salesforce Certifications Guides">
  <meta property="og:description" content="Complete sitemap of all Salesforce certification exam guides grouped by track. Spring '26 updated.">
  <meta property="og:site_name" content="Salesforce Certifications Guides">
  <meta property="og:url" content="https://salesforcesamples.blogspot.com/p/salesforce-sitemap.html">
  <meta property="og:image" content="https://salesforcesamples.blogspot.com/images/sf-certifications-og.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Salesforce Certification Sitemap – All Exam Guides">
  <meta name="twitter:description" content="Complete sitemap of all Salesforce certification exam guides grouped by track. Spring '26 updated.">
  <title>Salesforce Certification Sitemap – All Exam Guides | Salesforce Certifications Guides</title>
  <script type="application/ld+json">${jsonLd}</script>
</head>
<body style="margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#1e293b;line-height:1.6;background:#f8fafc;">

<style>
  body { max-width: 1140px; margin: 0 auto; padding: 24px; }
  .page-header { text-align: center; padding: 48px 24px 32px; border-bottom: 2px solid #e2e8f0; margin-bottom: 40px; }
  .page-header h1 { font-size: 2rem; font-weight: 800; color: #0f172a; margin: 0 0 12px; }
  .page-header p { font-size: 1rem; color: #64748b; margin: 0; }
  .track-section { margin-bottom: 40px; }
  .track-heading { font-size: 1.25rem; font-weight: 700; color: #1e4db7; border-left: 4px solid #1e4db7; padding-left: 12px; margin: 0 0 16px; }
  .cert-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 10px; }
  .cert-list li { background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; transition: box-shadow .2s, border-color .2s; }
  .cert-list li:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.1); border-color: #1e4db7; }
  .cert-list a { display: block; padding: 12px 16px; color: #1e293b; text-decoration: none; font-size: 0.88rem; font-weight: 500; }
  .cert-list a:hover { color: #1e4db7; }
  .footer { text-align: center; padding: 32px 24px; border-top: 1px solid #e2e8f0; color: #94a3b8; font-size: 0.82rem; margin-top: 40px; }
  .stats-bar { display: flex; gap: 24px; justify-content: center; flex-wrap: wrap; padding: 16px; background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; margin-bottom: 40px; font-size: 0.85rem; color: #475569; }
  .stats-bar strong { color: #1e293b; }
  @media(max-width:600px) { .cert-list { grid-template-columns: 1fr; } body { padding: 16px; } .page-header h1 { font-size: 1.45rem; } }
</style>

<nav aria-label="Breadcrumb" style="font-size:0.8rem;padding:10px 0;margin-bottom:16px;">
  <ol style="list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;align-items:center;gap:2px;">
    <li style="display:inline;"><a href="https://salesforcesamples.blogspot.com" style="color:#2563eb;text-decoration:none;font-weight:500;">Home</a><span aria-hidden="true" style="margin:0 6px;color:#94a3b8;">›</span></li>
    <li style="display:inline;" aria-current="page"><span style="color:#475569;font-weight:600;">Sitemap</span></li>
  </ol>
</nav>

<div class="page-header">
  <h1>Salesforce Certification Exam Guides – Complete Sitemap</h1>
  <p>All ${totalLinks} certification exam guides organized by track. Spring '26 updated. Find your certification below.</p>
</div>

<div class="stats-bar">
  <div><strong>${totalLinks}</strong> Total Guides</div>
  <div><strong>${TRACK_ORDER.filter(t => groups[t] && groups[t].length > 0).length}</strong> Certification Tracks</div>
  <div><strong>Spring '26</strong> – Last Updated April 2026</div>
</div>

<main>
${groupHtml}
</main>

<div class="footer">
  <p>© 2026 Salesforce Certifications Guides. All certification names are trademarks of Salesforce, Inc.</p>
  <p><a href="https://salesforcesamples.blogspot.com" style="color:#2563eb;">Home</a> &nbsp;·&nbsp; <a href="https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide.html" style="color:#2563eb;">All Certifications</a></p>
</div>

</body>
</html>`;

  return { html, totalLinks };
}

// ─── MAIN ─────────────────────────────────────────────────────────────────────

function main() {
  const files = fs.readdirSync(PAGES_DIR).filter(f => f.endsWith('.html'));
  console.log(`Found ${files.length} HTML files.`);

  const stats = {
    task1: { done: 0, skipped: 0, errors: 0, reasons: {} },
    task2: { done: 0, skipped: 0, errors: 0 },
    task3: { done: 0, skipped: 0, errors: 0 },
  };

  const sitemapPages = [];
  const errors = [];

  for (const file of files) {
    const filepath = path.join(PAGES_DIR, file);
    let html;
    try {
      html = fs.readFileSync(filepath, 'utf8');
    } catch (e) {
      errors.push(`Read error ${file}: ${e.message}`);
      continue;
    }

    // Collect sitemap data
    const ogTitle = extractMeta(html, 'og:title');
    const canonical = extractCanonical(html);
    if (ogTitle && canonical) {
      sitemapPages.push({
        filename: file,
        title: cleanTitle(ogTitle),
        canonical,
        ogTitle
      });
    }

    // Task 1
    try {
      const r1 = task1_authorBar(html, file);
      if (r1.changed) {
        html = r1.html;
        stats.task1.done++;
      } else {
        stats.task1.skipped++;
        const k = r1.reason;
        stats.task1.reasons[k] = (stats.task1.reasons[k] || 0) + 1;
      }
    } catch (e) {
      stats.task1.errors++;
      errors.push(`Task1 error ${file}: ${e.message}`);
    }

    // Task 2
    try {
      const r2 = task2_howToSchema(html, file);
      if (r2.changed) {
        html = r2.html;
        stats.task2.done++;
      } else {
        stats.task2.skipped++;
      }
    } catch (e) {
      stats.task2.errors++;
      errors.push(`Task2 error ${file}: ${e.message}`);
    }

    // Task 3
    try {
      const r3 = task3_shareBar(html, file);
      if (r3.changed) {
        html = r3.html;
        stats.task3.done++;
      } else {
        stats.task3.skipped++;
      }
    } catch (e) {
      stats.task3.errors++;
      errors.push(`Task3 error ${file}: ${e.message}`);
    }

    // Write back
    try {
      fs.writeFileSync(filepath, html, 'utf8');
    } catch (e) {
      errors.push(`Write error ${file}: ${e.message}`);
    }
  }

  // Task 4: sitemap
  const { html: sitemapHtml, totalLinks } = task4_sitemap(sitemapPages);
  try {
    fs.writeFileSync(SITEMAP_OUT, sitemapHtml, 'utf8');
    console.log(`Sitemap written: ${SITEMAP_OUT}`);
  } catch (e) {
    errors.push(`Sitemap write error: ${e.message}`);
  }

  // Task 5: Report
  console.log('\n========== SEO IMPROVEMENTS SUMMARY ==========');
  console.log(`Task 1 – Author bar:       ${stats.task1.done}/124 pages updated  (skipped: ${stats.task1.skipped}, errors: ${stats.task1.errors})`);
  if (Object.keys(stats.task1.reasons).length) {
    for (const [reason, count] of Object.entries(stats.task1.reasons)) {
      console.log(`           Skip reason: "${reason}" × ${count}`);
    }
  }
  console.log(`Task 2 – HowTo schema:     ${stats.task2.done}/124 pages updated  (skipped: ${stats.task2.skipped}, errors: ${stats.task2.errors})`);
  console.log(`Task 3 – Share/info bar:   ${stats.task3.done}/124 pages updated  (skipped: ${stats.task3.skipped}, errors: ${stats.task3.errors})`);
  console.log(`Task 4 – Sitemap HTML:     Created at sitemap-page.html (${totalLinks} links)`);

  if (errors.length) {
    console.log(`\nErrors (${errors.length}):`);
    errors.forEach(e => console.log('  ' + e));
  } else {
    console.log('\nNo errors encountered.');
  }
  console.log('===============================================');
}

main();
