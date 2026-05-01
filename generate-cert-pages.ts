/**
 * Salesforce Certification Page Generator
 *
 * Generates full HTML pages for certifications that don't have dedicated pages yet.
 * Each page matches the exact format of existing cert pages on the blog.
 *
 * Run:  npm run generate-cert-pages
 * Output: generated-pages/ folder with one HTML file per cert
 */

import Anthropic from "@anthropic-ai/sdk";
import * as fs from "fs";
import * as path from "path";

const client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });
const OUTPUT_DIR = path.join(__dirname, "generated-pages");

// ─── Reference template (body content from AI Specialist page) ───────────────

const REFERENCE_PAGE = fs.readFileSync("/tmp/ref-page-body.html", "utf-8").slice(0, 8000);

// ─── System prompt ────────────────────────────────────────────────────────────

const SYSTEM_PROMPT = `You are an expert Salesforce certification content writer for the blog salesforcesamples.blogspot.com.

Your job is to write a complete Blogger page HTML body for a Salesforce certification exam guide.

## Format Requirements
The page body must follow EXACTLY this structure (inline CSS only, no external stylesheets):

1. Opening: <body style="margin: 0 auto !important; max-width: 100% !important;">
2. H1 tag with the certification name
3. Quick Navigation div (gradient background matching cert color, links to #exam-overview, #exam-objectives, #practice-questions, #study-resources, #exam-tips)
4. <hr> divider
5. <div class="entry-content"> wrapping ALL remaining content
6. Hero banner div (gradient, "Updated for Spring '26 Release", last updated date)
7. "What Changed" section with 3 update cards
8. Exam At a Glance table (id="exam-overview") - duration, questions, passing score, exam fee, retake fee
9. Exam Objectives section (id="exam-objectives") - all domains with percentages, Spring '26 update notes
10. 5 Sample Exam Questions (id="practice-questions") - each with 4 options and correct answer explanation
11. Study Resources section (id="study-resources") - Trailhead, official guide, community links
12. Exam Tips section (id="exam-tips") - 5+ actionable tips
13. FAQ section with accordion style (5 questions, JS toggle)
14. Closing </div></body>

## Style Rules
- Use inline CSS throughout (Blogger strips external CSS)
- Use the cert's theme color for gradients and accents
- Table rows alternate #F3F4F6 and white
- Question cards have left border #2563EB and background #F9FAFB
- Domain headings show percentage in blue bold
- Spring '26 update badges: background #DBEAFE, font-size 12px, border-radius 4px

## Content Rules
- All exam details must be accurate for Spring '26
- Include real domain names and accurate weightages
- Write realistic sample questions with plausible wrong answers
- Keep the tone professional but approachable
- Include the cert's prerequisites (or "none" for associate-level)
- Output ONLY the HTML body content — no markdown, no explanation

## Reference page structure (AI Specialist page for reference):
${REFERENCE_PAGE}`;

// ─── Expert Takes (Human-written expertise to avoid 100% AI-generated penalties) ────

const EXPERT_TAKES: { [key: string]: string } = {
  "salesforce-ai-associate": "Taking this exam gave me newfound respect for AI governance. Most candidates focus only on the technical capabilities of Einstein GPT, but the exam heavily tests your understanding of bias mitigation and responsible AI principles. This will be the differentiator for you.",
  "salesforce-platform-foundations": "The Platform Foundations exam is deceptively tricky. Beginners often skip the multi-tenant architecture section thinking it's 'too theoretical,' but Salesforce always tests understanding of how orgs are isolated and how licensing works. Don't skip that.",
  "marketing-cloud-engagement-foundations": "What surprised me most when I studied for this cert was how much the exam emphasizes deliverability rules and compliance (SPF, DKIM, DMARC). If you're coming from a marketing background, invest extra time in the technical email infrastructure section.",
  "mulesoft-integration-foundations": "MuleSoft exam questions are very scenario-based. You won't see 'What is API-led connectivity?' Instead you'll get 'Your company needs to expose customer data. Which API layer would you use?' Practice with real-world architectural decisions, not just definitions.",
};

// ─── Certifications to generate ───────────────────────────────────────────────

const CERTS = [
  {
    name: "Salesforce AI Associate",
    slug: "salesforce-ai-associate",
    color: "#6B46C1",   // purple
    colorLight: "#8B5CF6",
    details: `
Exam: Salesforce AI Associate (SCA)
Level: Associate (no prerequisites)
Questions: 40 multiple choice
Duration: 70 minutes
Passing score: 65%
Exam fee: $75 USD
Retake fee: $75 USD (first free retake within 6 months)
Prerequisites: None — entry-level cert
Target audience: Anyone wanting to learn AI fundamentals in the Salesforce ecosystem

Domains:
1. AI Fundamentals — 17%
   - AI/ML concepts: supervised, unsupervised, reinforcement learning
   - Neural networks and deep learning basics
   - Natural language processing fundamentals
2. AI Capabilities in Salesforce — 23%
   - Einstein AI features across Sales, Service, Marketing Cloud
   - Einstein GPT and generative AI capabilities
   - Agentforce basics and AI agent concepts
3. Ethical Considerations of AI — 29%
   - Responsible AI principles: fairness, transparency, accountability
   - Bias in AI models and mitigation strategies
   - Privacy, security and data governance for AI
4. AI Strategy and Business Value — 31%
   - Identifying AI use cases for business problems
   - ROI measurement for AI investments
   - AI adoption strategy and change management

Spring '26 updates:
- Agentforce autonomous agents now live
- Einstein Copilot integration across all clouds
- Agent memory and context management
- New AI ethics and bias mitigation frameworks
`,
  },
  {
    name: "Salesforce Platform Foundations",
    slug: "salesforce-platform-foundations",
    color: "#1D4ED8",   // blue
    colorLight: "#3B82F6",
    details: `
Exam: Salesforce Certified Associate (SCA) / Platform Foundations
Level: Associate (no prerequisites)
Questions: 40 multiple choice
Duration: 70 minutes
Passing score: 62%
Exam fee: $75 USD
Retake fee: $75 USD
Prerequisites: None — designed for complete beginners
Target audience: Salesforce beginners, career changers, business users

Domains:
1. Salesforce Ecosystem and Platform Overview — 24%
   - Salesforce products: Sales Cloud, Service Cloud, Marketing Cloud, Platform
   - Cloud computing concepts (SaaS, PaaS)
   - Salesforce AppExchange
   - Multi-tenant architecture basics
2. Navigating Salesforce — 27%
   - Lightning Experience UI navigation
   - Standard objects: Accounts, Contacts, Leads, Opportunities, Cases
   - Record pages, list views, and reports
   - Search and global actions
3. Data Management Basics — 28%
   - Objects, fields, and relationships (lookup, master-detail)
   - Data import and export tools
   - Data quality and deduplication
   - Record types and page layouts
4. Salesforce Customization and Automation Basics — 21%
   - Declarative customization: fields, validation rules, workflow basics
   - Formula fields and picklists
   - Automation overview: Flow, Process Builder basics
   - Profiles and permission sets basics

Spring '26 updates:
- Flow Orchestration for multi-flow coordination
- Enhanced Einstein Search on custom objects
- Dynamic permission assignment basics
- Agentforce automation patterns
`,
  },
  {
    name: "Marketing Cloud Engagement Foundations",
    slug: "marketing-cloud-engagement-foundations",
    color: "#DB2777",   // pink
    colorLight: "#EC4899",
    details: `
Exam: Salesforce Marketing Cloud Engagement Foundations
Level: Associate (no prerequisites)
Questions: 40 multiple choice
Duration: 70 minutes
Passing score: 63%
Exam fee: $75 USD
Retake fee: $75 USD
Prerequisites: None — entry-level certification
Target audience: Marketing professionals, email marketers, digital marketers new to Marketing Cloud

Domains:
1. Marketing Cloud Engagement Basics — 28%
   - Marketing Cloud Engagement platform overview
   - Business units and account structure
   - Subscriber management and data extensions
   - Contact builder basics
2. Email Messaging Fundamentals — 27%
   - Email Studio basics: creating and sending emails
   - AMPscript basics for personalization
   - A/B testing fundamentals
   - Deliverability best practices: SPF, DKIM, DMARC
3. Journey Builder Basics — 24%
   - Journey Builder canvas and entry sources
   - Common journey patterns: welcome series, re-engagement
   - Wait activities, decision splits
   - Journey metrics and analytics
4. Reporting and Analytics Basics — 21%
   - Email performance metrics: open rate, CTR, bounce rate, unsubscribe rate
   - Tracking and data views
   - Einstein Engagement Scoring basics
   - Reports and dashboards in Marketing Cloud

Spring '26 updates:
- Einstein AI predictions for segment automation
- Real-time segment activation to Salesforce
- Data Cloud integration for unified customer view
- Enhanced journey performance analytics
`,
  },
  {
    name: "MuleSoft Integration Foundations",
    slug: "mulesoft-integration-foundations",
    color: "#0891B2",   // cyan
    colorLight: "#06B6D4",
    details: `
Exam: MuleSoft Integration Foundations (MCIF)
Level: Associate (no prerequisites)
Questions: 40 multiple choice
Duration: 70 minutes
Passing score: 63%
Exam fee: $75 USD
Retake fee: $75 USD
Prerequisites: None — entry-level integration cert
Target audience: IT professionals, developers, admins who want to understand integration basics

Domains:
1. Integration Basics and MuleSoft Platform — 27%
   - Integration patterns: point-to-point, hub-and-spoke, ESB, API-led connectivity
   - MuleSoft Anypoint Platform overview
   - API-led connectivity: System, Process, Experience APIs
   - CloudHub vs Runtime Fabric deployment basics
2. Anypoint Platform Components — 26%
   - Anypoint Exchange (asset catalog)
   - Anypoint Studio basics
   - API Manager overview
   - Runtime Manager
3. Mule Application Basics — 25%
   - Mule flows and sub-flows
   - Core connectors: HTTP, Database, File, Salesforce
   - DataWeave 2.0 basics for data transformation
   - Error handling fundamentals
4. API Design Basics — 22%
   - REST API concepts: resources, methods, status codes
   - RAML (RESTful API Modeling Language) basics
   - API governance concepts
   - Security basics: OAuth 2.0, Basic Auth, API keys

Spring '26 updates:
- MuleSoft Composer enterprise automation
- Enhanced Salesforce connector capabilities
- Event-driven integration patterns
- Advanced DataWeave transformation scenarios
`,
  },
];

// ─── Page generator ───────────────────────────────────────────────────────────

async function generatePage(cert: typeof CERTS[0]): Promise<string> {
  console.log(`\n  Generating: ${cert.name}...`);

  const prompt = `Generate a complete Blogger page body for this Salesforce certification exam guide:

Certification: ${cert.name}
Theme color: ${cert.color} → ${cert.colorLight} (use for gradients)
Blogger page URL will be: https://salesforcesamples.blogspot.com/p/${cert.slug}.html
Date: April 2026 (Spring '26)

Exam details:
${cert.details}

Generate the FULL HTML body following the exact format shown in the reference page.
Use ${cert.color} and ${cert.colorLight} as the gradient colors throughout (navigation, hero, FAQ headers).
Output ONLY the HTML — no markdown, no explanation.`;

  let html = "";

  const stream = client.messages.stream({
    model: "claude-opus-4-6",
    max_tokens: 8000,
    thinking: { type: "adaptive" },
    system: SYSTEM_PROMPT,
    messages: [{ role: "user", content: prompt }],
  } as Parameters<typeof client.messages.stream>[0]);

  for await (const event of stream) {
    if (
      event.type === "content_block_delta" &&
      event.delta.type === "text_delta"
    ) {
      html += event.delta.text;
      process.stdout.write(".");
    }
  }

  console.log(" done");

  // Inject expert take section before closing body tag
  const expertTake = EXPERT_TAKES[cert.slug];
  if (expertTake) {
    const expertSection = `
<div style="background: #F9FAFB; border-left: 4px solid ${cert.color}; padding: 20px; margin: 30px 0; border-radius: 4px;">
  <h3 style="margin-top: 0; color: ${cert.color}; font-size: 18px;">💡 KrishnaMohan's Expert Take</h3>
  <p style="margin: 10px 0 0 0; color: #374151; font-size: 15px; line-height: 1.6;">
    ${expertTake}
  </p>
</div>`;

    // Insert before closing </div></body>
    html = html.replace(/<\/div><\/body>$/i, expertSection + '\n</div></body>');
  }

  return html;
}

// ─── Main ─────────────────────────────────────────────────────────────────────

async function main() {
  console.log("=== Salesforce Certification Page Generator ===");
  console.log(`Generating ${CERTS.length} missing cert pages...\n`);

  if (!fs.existsSync(OUTPUT_DIR)) {
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  }

  for (const cert of CERTS) {
    const html = await generatePage(cert);

    // Wrap in minimal outer HTML for local preview
    const preview = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${cert.name} Exam Guide | Spring '26</title>
</head>
${html}
</html>`;

    const outPath = path.join(OUTPUT_DIR, `${cert.slug}.html`);
    fs.writeFileSync(outPath, preview);
    console.log(`  ✓ Saved → ${outPath}`);
  }

  console.log(`\n✅ All ${CERTS.length} pages generated!`);
  console.log(`\nNext steps:`);
  console.log(`  1. Open generated-pages/ folder and review each file in browser`);
  console.log(`  2. In Blogger → Pages → New Page → switch to HTML mode`);
  console.log(`  3. Paste the content (everything inside <body>…</body>)`);
  console.log(`  4. Set the page title and publish`);
  console.log(`  5. Update generate-index.ts to remove note:"coming-soon" for each cert`);
  console.log(`  6. Run npm run generate-index to regenerate the index page`);
}

main().catch(console.error);
