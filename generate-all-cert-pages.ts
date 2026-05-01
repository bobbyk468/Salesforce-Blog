/**
 * Salesforce Blog – Upgrade All Cert Pages to Mobile Template
 *
 * Architecture:
 *   tbprep-data.json → structured source (domains, tips, questions, exam details)
 *   Claude API  → ONLY rewrites prose (hero, FAQs, descriptions, domain text)
 *                 as structured JSON — ensures fresh, SEO-unique language
 *   TypeScript  → injects that JSON into the hardcoded HTML template
 *
 * Usage:
 *   npx tsx generate-all-cert-pages.ts preview  # dry-run: list all 120 pages
 *   npx tsx generate-all-cert-pages.ts test     # generate first 3 pages immediately
 *   npx tsx generate-all-cert-pages.ts          # submit full 120-page batch + poll
 *   npx tsx generate-all-cert-pages.ts poll     # resume polling if interrupted
 */

import Anthropic from "@anthropic-ai/sdk";
import type { MessageCreateParamsNonStreaming } from "@anthropic-ai/sdk/resources/messages";
import type { Request as BatchRequest } from "@anthropic-ai/sdk/resources/messages/batches";
import * as fs from "fs";
import * as path from "path";
import { parseStringPromise } from "xml2js";

// ─── Config ───────────────────────────────────────────────────────────────────

const client = new Anthropic();
const FEED_PATH = path.join(
  __dirname,
  "Takeout/Blogger/Blogs/Salesforce Certifications Guides/feed.atom"
);
const OUTPUT_DIR = path.join(__dirname, "generated-pages");
const STATE_FILE = path.join(__dirname, "all-cert-pages-batch.json");
const DATE_MODIFIED = "2026-03-09";
const BLOG_URL = "https://salesforcesamples.blogspot.com";
const ALL_CERTS_URL = `${BLOG_URL}/p/salesforce-certifications-guide.html`;
const BLOG_NAME = "Salesforce Certifications Guides";

// ─── TBPrep Data ───────────────────────────────────────────────────────────────

interface TBPrepDomain { name: string; pct: number; }
interface TBPrepQuestion {
  question: string;
  options: string[];
  correctAnswer: number; // 0-based index
  explanation: string;
}
interface TBPrepExamDetails {
  questions?: string;
  passingScore?: string;
  duration?: string;
  cost?: string;
}
interface TBPrepEntry {
  domains: TBPrepDomain[];
  tips: string[];
  prerequisites: string[];
  focusAreas: string[];
  studyStrategy: string;
  questions: TBPrepQuestion[] | null;
  examDetails: TBPrepExamDetails | null;
}

const TBPREP_DATA: Record<string, TBPrepEntry> = JSON.parse(
  fs.readFileSync(path.join(__dirname, "tbprep-data.json"), "utf-8")
);

// ─── Slug map: Blogger title regex → tbprep slug ──────────────────────────────

const SLUG_MAP: [RegExp, string][] = [
  // APs — most specific first
  [/communications.cloud.accredited/i, "communications-cloud-ap"],
  [/advanced.field.service/i, "advanced-field-service-ap"],
  [/b2b.commerce.*admin.*accredited|b2b.*admin.*accredited.professional/i, "b2b-commerce-admin-ap"],
  [/b2b.commerce.for.developers.accredited|b2b.*develop.*accredited.professional/i, "b2b-commerce-developer-ap"],
  [/trade.promotion.management|consumer.goods.cloud.*trade/i, "consumer-goods-tpm-ap"],
  [/consumer.goods.cloud.accredited/i, "consumer-goods-cloud-ap"],
  [/contact.center.accredited/i, "contact-center-ap"],
  [/cpq.and.billing|cpq.*billing/i, "cpq-billing-ap"],
  [/energy.and.utilities|energy.*utilities/i, "energy-utilities-ap"],
  [/financial.services.cloud.accredited/i, "financial-services-cloud-ap"],
  [/health.cloud.accredited/i, "health-cloud-ap"],
  [/heroku.developer.accredited/i, "heroku-developer-ap"],
  [/industries.cpq.developer/i, "industries-cpq-developer"],
  [/loyalty.management.accredited/i, "loyalty-management-ap"],
  [/manufacturing.cloud.accredited/i, "manufacturing-cloud-ap"],
  [/marketing.cloud.advanced.cross.channel/i, "marketing-cloud-advanced-cross-channel-ap"],
  [/marketing.cloud.*intelligence/i, "marketing-cloud-intelligence-ap"],
  [/marketing.cloud.*personalization/i, "marketing-cloud-personalization-ap"],
  [/media.cloud.accredited/i, "media-cloud-ap"],
  [/net.zero.cloud/i, "net-zero-cloud-ap"],
  [/order.management.*admin.*accredited|order.management.*administrator/i, "order-management-admin-ap"],
  [/order.management.*developer.accredited/i, "order-management-developer-ap"],
  [/process.automation.accredited/i, "process-automation-ap"],
  [/public.sector.solutions/i, "public-sector-solutions-ap"],
  // Architects
  [/b2b.solution.architect/i, "b2b-solution-architect"],
  [/b2c.commerce.architect/i, "b2c-commerce-architect"],
  [/b2c.solution.architect/i, "b2c-solution-architect"],
  [/platform.data.architect|certified.platform.data.architect|data.architect/i, "data-architect"],
  [/dev.*lifecycle.*deployment|development.lifecycle.*architect/i, "dev-lifecycle-deployment-architect"],
  [/heroku.architect/i, "heroku-architect"],
  [/identity.*access.management.architect/i, "identity-access-management-architect"],
  [/integration.architect.*exam|integration.architect.*guide/i, "integration-architect"],
  [/sharing.*visibility.architect/i, "sharing-visibility-architect"],
  [/technical.architect.review.board/i, "technical-architect-review-board"],
  [/technical.architect.evaluation/i, "technical-architect-evaluation"],
  [/certified.technical.architect|cta.certification/i, "technical-architect"],
  [/application.architect/i, "application-architect"],
  [/system.architect.*exam|system.architect.*guide/i, "system-architect"],
  [/tableau.architect/i, "tableau-architect"],
  // Developers
  [/javascript.developer.*js-dev-101|javascript.developer.i.exam|js-dev-101/i, "javascript-developer-i"],
  [/mulesoft.*hyperautomation|mule-dev-202/i, "mulesoft-hyperautomation-developer"],
  [/mulesoft.developer.*mule-dev-301|mulesoft.developer.ii/i, "mulesoft-developer-ii"],
  [/mulesoft.developer.*mule-dev-201|mulesoft.developer.exam|mulesoft.developer.i\b/i, "mulesoft-developer-i"],
  [/mulesoft.*integration.foundations/i, "mulesoft-integration-foundations"],
  [/mulesoft.*integration.architect/i, "mulesoft-integration-architect"],
  [/mulesoft.platform.architect/i, "mulesoft-platform-architect"],
  [/mulesoft.catalyst/i, "mulesoft-catalyst-consultant"],
  [/omnistudio.developer|plat-dev-210/i, "omnistudio-developer"],
  [/platform.developer.*ii|pdii|developer.ii|pd-ii/i, "developer-2"],
  [/b2c.commerce.*developer.*ccd-101|b2c.commerce.*developer.*sfra|b2c.commerce.cloud.developer|b2c.commerce.developer/i, "b2c-commerce-developer"],
  [/platform.developer.*i\b.*path|platform.developer.i.*2025|developer.i.*certification.*your.path/i, "developer-1"],
  [/platform.developer.exam.guide|platform.developer.*syllabus/i, "developer-1"],
  [/slack.developer/i, "slack-developer"],
  // Platform
  [/platform.app.builder.exam.guide.*crt-402|platform.app.builder.exam.guide/i, "app-builder"],
  [/platform.app.builder.certification.exam.guide/i, "app-builder"],
  [/platform.app.builder.*2025|app.builder.certification.2025/i, "app-builder"],
  [/platform.foundations/i, "platform-foundations"],
  [/strategy.designer|platform.strategy.designer/i, "strategy-designer"],
  [/ux.designer/i, "ux-designer"],
  // Marketing Cloud — specific combos first
  [/marketing.cloud.account.engagement.consultant|pardot.consultant|account.engagement.*consultant/i, "pardot-consultant"],
  [/marketing.cloud.account.engagement.specialist|pardot.specialist|account.engagement.*specialist/i, "pardot-specialist"],
  [/marketing.cloud.*engagement.administrator|marketing.cloud.*administrator.*exam|marketing.cloud.administrator.certification.exam/i, "marketing-cloud-engagement-admin"],
  [/marketing.cloud.*engagement.developer|marketing.cloud.developer.*mce-dev-201|marketing.cloud.developer.*ampscript|mc.*engagement.developer/i, "marketing-cloud-engagement-developer"],
  [/marketing.cloud.*engagement.foundations|mc.engagement.*foundations/i, "marketing-cloud-engagement-foundations"],
  [/marketing.cloud.*engagement.consultant|marketing.cloud.engagement.consultant|marketing.cloud.consultant/i, "marketing-cloud-consultant"],
  [/marketing.cloud.email.specialist|email.specialist/i, "email-specialist"],
  [/marketing.cloud.administrator.*2025|marketing.cloud.administrator.*career/i, "marketing-cloud-engagement-admin"],
  // AI / Agentforce
  [/agentforce.specialist/i, "agentforce-specialist"],
  [/ai.specialist/i, "agentforce-specialist"],
  [/ai.associate/i, "ai-associate"],
  // Data Cloud & Analytics
  [/crm.analytics.*einstein|einstein.discovery.consultant/i, "crm-analytics-einstein-discovery-consultant"],
  [/data.cloud.consultant/i, "data-cloud-consultant"],
  // Tableau
  [/tableau.consultant/i, "tableau-consultant"],
  [/tableau.data.analyst/i, "tableau-data-analyst"],
  [/tableau.desktop.foundations/i, "tableau-desktop-foundations"],
  [/tableau.server.administrator/i, "tableau-server-administrator"],
  // Service / Sales / Cloud Consultants
  [/revenue.cloud.consultant/i, "revenue-cloud-consultant"],
  [/cpq.specialist.*exam|cpq.specialist.certification/i, "cpq-administrator"],
  [/cpq.administrator/i, "cpq-administrator"],
  [/sales.cloud.consultant/i, "sales-cloud"],
  [/service.cloud.consultant/i, "service-cloud"],
  [/field.service.consultant/i, "field-service"],
  [/experience.cloud.consultant/i, "experience-cloud"],
  // Slack
  [/slack.administrator/i, "slack-administrator"],
  [/slack.consultant/i, "slack-consultant"],
  // Business Analyst
  [/business.analyst/i, "business-analyst"],
  // Nonprofit / Education
  [/nonprofit.success.pack/i, "nonprofit-success-pack-consultant"],
  [/nonprofit.cloud.consultant|nonprofit.cloud/i, "nonprofit-cloud"],
  [/education.cloud.consultant/i, "education-cloud-consultant"],
  // OmniStudio
  [/omnistudio.consultant/i, "omnistudio-consultant"],
  // B2B Commerce Developer (after admin check above)
  [/b2b.commerce.developer/i, "b2b-commerce-developer-ap"],
  // Foundations / Associate
  [/sales.foundations|sales.professional.credential.exam/i, "sales-foundations"],
  // Admin (broad — last resort)
  [/advanced.administrator/i, "advanced-administrator"],
  [/administrator.certification.exam.guide|complete.salesforce.administrator.certification/i, "administrator"],
  [/salesforce.administrator.certification\b|administrator.exam.guide\b/i, "administrator"],
];

function mapToTBPrepSlug(title: string): string | null {
  for (const [re, slug] of SLUG_MAP) {
    if (re.test(title)) {
      return TBPREP_DATA[slug] ? slug : null;
    }
  }
  return null;
}

// ─── Types ────────────────────────────────────────────────────────────────────

interface PageEntry {
  id: string;
  title: string;
  url: string;
  published: string;
  contentText: string;
}

interface Domain {
  name: string;
  pct: number;
  description: string;
  winter_update: string;
}

interface Question {
  q: string;
  options: string[];
  correct_letter: string;
  explanation: string;
}

interface PageData {
  title_tag: string;
  meta_description: string;
  keywords: string[];
  og_description: string;
  hero_intro: string;
  whats_new: { icon: string; heading: string; text: string }[];
  exam: {
    cert_name: string;
    level: string;
    prerequisites: string;
    questions: string;
    duration: string;
    passing_score: string;
    exam_fee: string;
    retake_fee: string;
    delivery: string;
  };
  domains: Domain[];
  questions: Question[];
  tips: string[];
  faqs: { q: string; a: string }[];
  trailhead_url: string;
  whats_next: string[];
}

// ─── Feed helpers ──────────────────────────────────────────────────────────────

function decodeEntities(s: string): string {
  return s
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'").replace(/&apos;/g, "'");
}

function extractCanonical(encodedContent: string): string {
  const decoded = decodeEntities(encodedContent);
  const m =
    decoded.match(/<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']+)["']/i) ??
    decoded.match(/<link[^>]+href=["']([^"']+)["'][^>]+rel=["']canonical["']/i);
  return m?.[1] ?? "";
}

function stripHtml(html: string): string {
  return html
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'").replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ").trim();
}

function toSlug(title: string): string {
  return title
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}

function escHtml(s: string): string {
  return s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

async function parseFeed(): Promise<PageEntry[]> {
  const xml = fs.readFileSync(FEED_PATH, "utf-8");
  const parsed = await parseStringPromise(xml, { explicitArray: true });
  const entries: PageEntry[] = [];

  for (const e of (parsed?.feed?.entry ?? [])) {
    const btype = e["blogger:type"]?.[0] ?? "";
    const status = e["blogger:status"]?.[0] ?? "";
    if (!["POST", "PAGE"].includes(btype)) continue;
    if (status !== "LIVE") continue;

    const title = e.title?.[0]?._ ?? e.title?.[0] ?? "";
    const id = (e.id?.[0] ?? "").replace(/.*\.post-/, "");
    const published = (e.published?.[0] ?? "2026-01-01T00:00:00Z").split("T")[0];
    const rawContent = e.content?.[0]?._ ?? e.content?.[0] ?? "";

    let url = extractCanonical(rawContent);
    if (!url) {
      const filename = e["blogger:filename"]?.[0] ?? "";
      url = filename ? `${BLOG_URL}${filename}` : "";
    }
    if (!url) continue;

    const contentText = stripHtml(decodeEntities(rawContent)).slice(0, 4000);
    entries.push({ id, title, url, published, contentText });
  }
  return entries;
}

// ─── Color map ────────────────────────────────────────────────────────────────

interface Colors {
  primary: string; light: string;
  hoverBg: string; hoverText: string;
  bgLight: string; borderColor: string; borderLight: string;
  darker: string;
}

function certColors(title: string): Colors {
  const t = title.toLowerCase();
  if (t.includes("ai specialist"))
    return { primary: "#7C3AED", light: "#8B5CF6", hoverBg: "#EDE9FE", hoverText: "#6B46C1", bgLight: "#F8F0FF", borderColor: "#7C3AED", borderLight: "#DDD6FE", darker: "#4C1D95" };
  if (t.includes("ai associate"))
    return { primary: "#6B46C1", light: "#8B5CF6", hoverBg: "#EDE9FE", hoverText: "#6B46C1", bgLight: "#F8F0FF", borderColor: "#7C3AED", borderLight: "#DDD6FE", darker: "#4C1D95" };
  if (t.includes("marketing cloud") && (t.includes("account") || t.includes("pardot")))
    return { primary: "#D97706", light: "#F59E0B", hoverBg: "#FEF3C7", hoverText: "#D97706", bgLight: "#FFFBEB", borderColor: "#F59E0B", borderLight: "#FDE68A", darker: "#92400E" };
  if (t.includes("marketing cloud") || t.includes("engagement foundations") || t.includes("mc engagement"))
    return { primary: "#BE185D", light: "#EC4899", hoverBg: "#FCE7F3", hoverText: "#BE185D", bgLight: "#FDF2F8", borderColor: "#EC4899", borderLight: "#FBCFE8", darker: "#831843" };
  if (t.includes("mulesoft") || t.includes("integration foundations") || t.includes("hyperautomation"))
    return { primary: "#0E7490", light: "#06B6D4", hoverBg: "#CFFAFE", hoverText: "#0E7490", bgLight: "#ECFEFF", borderColor: "#06B6D4", borderLight: "#A5F3FC", darker: "#164E63" };
  if (t.includes("revenue cloud") || t.includes("cpq"))
    return { primary: "#0F766E", light: "#14B8A6", hoverBg: "#CCFBF1", hoverText: "#0F766E", bgLight: "#F0FDFA", borderColor: "#14B8A6", borderLight: "#99F6E4", darker: "#134E4A" };
  if (t.includes("commerce") || t.includes("b2c") || t.includes("b2b commerce"))
    return { primary: "#059669", light: "#10B981", hoverBg: "#D1FAE5", hoverText: "#059669", bgLight: "#F0FDF4", borderColor: "#10B981", borderLight: "#6EE7B7", darker: "#064E3B" };
  if (t.includes("field service"))
    return { primary: "#0369A1", light: "#0EA5E9", hoverBg: "#E0F2FE", hoverText: "#0369A1", bgLight: "#F0F9FF", borderColor: "#0EA5E9", borderLight: "#BAE6FD", darker: "#0C4A6E" };
  if (t.includes("service cloud") || t.includes("service consultant"))
    return { primary: "#0284C7", light: "#38BDF8", hoverBg: "#E0F2FE", hoverText: "#0284C7", bgLight: "#F0F9FF", borderColor: "#38BDF8", borderLight: "#BAE6FD", darker: "#0C4A6E" };
  if (t.includes("experience cloud") || t.includes("community"))
    return { primary: "#7C3AED", light: "#A78BFA", hoverBg: "#EDE9FE", hoverText: "#7C3AED", bgLight: "#F5F3FF", borderColor: "#A78BFA", borderLight: "#DDD6FE", darker: "#4C1D95" };
  if (t.includes("tableau"))
    return { primary: "#0F4C81", light: "#1D6FAB", hoverBg: "#DBEAFE", hoverText: "#0F4C81", bgLight: "#EFF6FF", borderColor: "#1D6FAB", borderLight: "#BFDBFE", darker: "#1E3A5F" };
  if (t.includes("data cloud") || t.includes("cdp"))
    return { primary: "#6D28D9", light: "#7C3AED", hoverBg: "#EDE9FE", hoverText: "#6D28D9", bgLight: "#F5F3FF", borderColor: "#7C3AED", borderLight: "#DDD6FE", darker: "#4C1D95" };
  if (t.includes("nonprofit") || t.includes("education"))
    return { primary: "#15803D", light: "#22C55E", hoverBg: "#DCFCE7", hoverText: "#15803D", bgLight: "#F0FDF4", borderColor: "#22C55E", borderLight: "#86EFAC", darker: "#14532D" };
  if (t.includes("architect") || t.includes("technical architect"))
    return { primary: "#7C2D12", light: "#EA580C", hoverBg: "#FFEDD5", hoverText: "#C2410C", bgLight: "#FFF7ED", borderColor: "#EA580C", borderLight: "#FED7AA", darker: "#431407" };
  if (t.includes("developer") || t.includes("platform developer"))
    return { primary: "#1E40AF", light: "#2563EB", hoverBg: "#DBEAFE", hoverText: "#1E40AF", bgLight: "#EFF6FF", borderColor: "#2563EB", borderLight: "#BFDBFE", darker: "#1e3a8a" };
  if (t.includes("sales cloud") || t.includes("sales consultant"))
    return { primary: "#1D4ED8", light: "#3B82F6", hoverBg: "#DBEAFE", hoverText: "#1D4ED8", bgLight: "#EFF6FF", borderColor: "#3B82F6", borderLight: "#BFDBFE", darker: "#1e3a8a" };
  if (t.includes("app builder") || t.includes("platform app builder"))
    return { primary: "#2563EB", light: "#60A5FA", hoverBg: "#DBEAFE", hoverText: "#2563EB", bgLight: "#EFF6FF", borderColor: "#60A5FA", borderLight: "#BFDBFE", darker: "#1e40af" };
  return { primary: "#1D4ED8", light: "#3B82F6", hoverBg: "#DBEAFE", hoverText: "#1D4ED8", bgLight: "#EFF6FF", borderColor: "#3B82F6", borderLight: "#BFDBFE", darker: "#1e3a8a" };
}

// ─── System prompts ────────────────────────────────────────────────────────────

const SYSTEM_PROMPT_STRUCTURED = `You are a Salesforce certification content specialist. You create certification guides in fresh, SEO-unique language using provided structured exam data as your factual source.

Return ONLY a single valid JSON object — no markdown, no explanation, no code fences.

JSON schema:
{
  "title_tag": "Cert Name Certification Exam Guide – Winter '26",
  "meta_description": "150-160 char SEO meta description (fresh, keyword-rich)",
  "keywords": ["kw1","kw2","kw3","kw4","kw5","kw6","kw7","kw8"],
  "og_description": "under 120 chars for Open Graph",
  "hero_intro": "2-3 sentences: what this cert validates, who it's for, key prerequisites",
  "whats_new": [
    {"icon":"🤖","heading":"Short heading","text":"1 sentence about a Winter 26 update"},
    {"icon":"🛡️","heading":"Short heading","text":"1 sentence about a Winter 26 update"},
    {"icon":"✨","heading":"Short heading","text":"1 sentence about a Winter 26 update"}
  ],
  "exam": {
    "cert_name": "Full official certification name",
    "level": "e.g. Administrator / Associate / Consultant / Architect",
    "prerequisites": "e.g. None, or required certs",
    "questions": "e.g. 60 multiple-choice",
    "duration": "e.g. 105 minutes",
    "passing_score": "e.g. 65%",
    "exam_fee": "e.g. $200 USD",
    "retake_fee": "e.g. $100 USD",
    "delivery": "Proctored online or at a testing center"
  },
  "domains": [
    {
      "name": "Domain Name",
      "pct": 25,
      "description": "2 sentences — fresh language, covering what this domain tests",
      "winter_update": "One-sentence Winter 26 update, or empty string"
    }
  ],
  "questions": [
    {
      "q": "Full question text",
      "options": ["A) option","B) option","C) option","D) option"],
      "correct_letter": "A",
      "explanation": "2-3 sentences explaining why the answer is correct"
    }
  ],
  "tips": [
    "Actionable tip 1 (mention domain name and % if relevant)",
    "Actionable tip 2",
    "Actionable tip 3",
    "Actionable tip 4",
    "Actionable tip 5"
  ],
  "faqs": [
    {"q":"Question?","a":"Answer in 2-4 sentences, fresh phrasing."},
    {"q":"Question?","a":"Answer."},
    {"q":"Question?","a":"Answer."},
    {"q":"Question?","a":"Answer."},
    {"q":"Question?","a":"Answer."}
  ],
  "trailhead_url": "https://trailhead.salesforce.com/credentials/...",
  "whats_next": ["→ Cert Name","→ Another Cert","→ Third Cert"]
}

Rules:
- Use the provided domain names and percentages EXACTLY — do not change them
- Rewrite ALL prose in fresh language — never copy source phrasing verbatim
- For questions: use the source content but format as A)/B)/C)/D) and rephrase explanations
- "domains" must include ALL domains from the source data
- "questions" must contain EXACTLY 5 items
- "faqs" must contain EXACTLY 5 items
- "whats_new" must contain EXACTLY 3 items
- "whats_next" must contain EXACTLY 3 items (suggest related Salesforce certs)
- Output must be valid JSON — escape all quotes inside strings`;

const SYSTEM_PROMPT_FALLBACK = `You are a Salesforce certification content specialist. You rewrite certification guide content in fresh, SEO-unique language to avoid duplicate-content penalties.

Given the existing text content of a Salesforce cert page, extract the key facts and rewrite all prose in your own words. Return ONLY a single valid JSON object — no markdown, no explanation, no code fences.

JSON schema:
{
  "title_tag": "Cert Name Certification Exam Guide – Winter '26",
  "meta_description": "150-160 char SEO meta description (fresh, keyword-rich, unique phrasing)",
  "keywords": ["kw1","kw2","kw3","kw4","kw5","kw6","kw7","kw8"],
  "og_description": "under 120 chars for Open Graph",
  "hero_intro": "2-3 sentence intro: what this cert validates, who it's for, prerequisites, exam fee",
  "whats_new": [
    {"icon":"🤖","heading":"Short heading","text":"1 sentence about a Winter 26 update"},
    {"icon":"🛡️","heading":"Short heading","text":"1 sentence about a Winter 26 update"},
    {"icon":"✨","heading":"Short heading","text":"1 sentence about a Winter 26 update"}
  ],
  "exam": {
    "cert_name": "Full official certification name",
    "level": "e.g. Administrator / Associate / Consultant / Architect",
    "prerequisites": "e.g. None, or list required certs",
    "questions": "e.g. 60 multiple-choice / multiple-select",
    "duration": "e.g. 105 minutes",
    "passing_score": "e.g. 65%",
    "exam_fee": "e.g. $200 USD",
    "retake_fee": "e.g. $100 USD",
    "delivery": "Proctored online or at a testing center"
  },
  "domains": [
    {
      "name": "Domain Name",
      "pct": 25,
      "description": "2 sentences — rewritten in fresh language",
      "winter_update": "One-sentence Winter 26 update, or empty string"
    }
  ],
  "questions": [
    {
      "q": "Full question text",
      "options": ["A) option","B) option","C) option","D) option"],
      "correct_letter": "A",
      "explanation": "2-3 sentence explanation, rewritten from scratch"
    }
  ],
  "tips": [
    "Actionable tip 1",
    "Actionable tip 2",
    "Actionable tip 3",
    "Actionable tip 4",
    "Actionable tip 5"
  ],
  "faqs": [
    {"q":"Question?","a":"Answer in 2-4 sentences, fresh phrasing."},
    {"q":"Question?","a":"Answer."},
    {"q":"Question?","a":"Answer."},
    {"q":"Question?","a":"Answer."},
    {"q":"Question?","a":"Answer."}
  ],
  "trailhead_url": "https://trailhead.salesforce.com/credentials/...",
  "whats_next": ["→ Next Cert Name","→ Another Cert","→ Third Cert"]
}

Rules:
- "domains" must include ALL domains found (usually 3-6 for overview pages)
- "questions" must contain EXACTLY 5 items
- "faqs" must contain EXACTLY 5 items
- "whats_new" must contain EXACTLY 3 items
- "whats_next" must contain EXACTLY 3 items
- All prose must be rewritten — never copy original phrasing verbatim
- Preserve all factual data: percentages, question counts, durations, fees
- If info is missing, use your Salesforce certification knowledge
- Output must be valid JSON — escape all quotes inside strings`;

// ─── Prompt builders ────────────────────────────────────────────────────────────

const LETTERS = ["A", "B", "C", "D", "E"];

function buildStructuredPrompt(entry: PageEntry, tbSlug: string): { system: string; user: string } {
  const tb = TBPREP_DATA[tbSlug];
  const ed = tb.examDetails;

  const domainsText = tb.domains
    .map(d => `  • ${d.name}: ${d.pct}%`)
    .join("\n");

  const tipsText = tb.tips.slice(0, 6)
    .map((t, i) => `  ${i + 1}. ${t}`)
    .join("\n");

  const prereqText = tb.prerequisites.slice(0, 3).join("; ") || "None listed";
  const stratText = tb.studyStrategy ? `\n\nSTUDY STRATEGY NOTES (rephrase these):\n${tb.studyStrategy.slice(0, 400)}` : "";

  let questionsText = "";
  if (tb.questions && tb.questions.length > 0) {
    questionsText = "\n\nSAMPLE QUESTIONS (use these, format options as A)/B)/C)/D), rephrase explanations):\n" +
      tb.questions.slice(0, 5).map((q, i) => {
        const correctLetter = LETTERS[q.correctAnswer] ?? "A";
        const opts = q.options.map((o, oi) => `  ${LETTERS[oi]}) ${o}`).join("\n");
        return `Q${i + 1}: ${q.question}\n${opts}\n  Correct: ${correctLetter}\n  Explanation: ${q.explanation}`;
      }).join("\n\n");
  }

  const user = `Create a complete certification guide for this Salesforce cert page.

CERT TITLE: ${entry.title}
PAGE URL: ${entry.url}

EXAM DETAILS (use exactly):
  • Questions: ${ed?.questions ?? "Use your knowledge"}
  • Passing Score: ${ed?.passingScore ?? "Use your knowledge"}
  • Duration: ${ed?.duration ?? "Use your knowledge"}
  • Exam Fee: ${ed?.cost ?? "Use your knowledge"}
  • Prerequisites: ${prereqText}

EXAM DOMAINS (use EXACT names and percentages):
${domainsText}

STUDY TIPS (rewrite in fresh language, keep the substance):
${tipsText}${stratText}${questionsText}

Return ONLY the JSON object. No markdown, no explanation.`;

  return { system: SYSTEM_PROMPT_STRUCTURED, user };
}

function buildFallbackPrompt(entry: PageEntry): { system: string; user: string } {
  const user = `Extract and rewrite content for this Salesforce certification page.

CERT TITLE: ${entry.title}
PAGE URL: ${entry.url}
PUBLISHED DATE: ${entry.published}

EXISTING PAGE CONTENT:
${entry.contentText}

Return ONLY the JSON object as described in the system prompt. No markdown, no explanation.`;

  return { system: SYSTEM_PROMPT_FALLBACK, user };
}

// ─── HTML builder (pure TypeScript — no API) ───────────────────────────────────

function buildPage(data: PageData, colors: Colors, pageUrl: string, published: string): string {
  const c = colors;
  const esc = escHtml;

  const articleSchema = {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": data.title_tag,
    "description": data.meta_description,
    "datePublished": published,
    "dateModified": DATE_MODIFIED,
    "author": { "@type": "Organization", "name": BLOG_NAME, "url": BLOG_URL },
    "publisher": { "@type": "Organization", "name": BLOG_NAME, "url": BLOG_URL },
    "mainEntityOfPage": { "@type": "WebPage", "@id": pageUrl },
  };

  const faqSchema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": data.faqs.map(f => ({
      "@type": "Question",
      "name": f.q,
      "acceptedAnswer": { "@type": "Answer", "text": f.a },
    })),
  };

  const breadcrumbSchema = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      { "@type": "ListItem", "position": 1, "name": "Home", "item": BLOG_URL },
      { "@type": "ListItem", "position": 2, "name": "All Certifications", "item": ALL_CERTS_URL },
      { "@type": "ListItem", "position": 3, "name": data.exam.cert_name, "item": pageUrl },
    ],
  };

  const jsonLd = JSON.stringify([articleSchema, faqSchema, breadcrumbSchema]);

  const domainCards = data.domains.map((d, i) => `
    <div style="background:${c.bgLight};padding:18px 20px;border-radius:10px;border-left:4px solid ${c.borderColor};margin-bottom:14px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:4px;">
        <h3 style="margin:0;color:${c.primary};font-size:0.97rem;font-weight:700;">${i + 1}. ${esc(d.name)}</h3>
        <span style="color:${c.primary};font-weight:800;font-size:1rem;">${d.pct}%</span>
      </div>
      <div class="cert-bar"><div class="cert-fill" style="width:${d.pct}%;background:${c.borderColor};"></div></div>
      <p style="margin:8px 0 0;font-size:0.9rem;">${esc(d.description)}</p>
      ${d.winter_update ? `<p style="margin:8px 0 0;font-size:0.88rem;"><span style="background:#DBEAFE;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:700;">🆕 Winter '26:</span> ${esc(d.winter_update)}</p>` : ""}
    </div>`).join("");

  const questionCards = data.questions.map((q, i) => {
    const isLast = i === data.questions.length - 1;
    const optionHtml = q.options.map(opt => {
      const letter = opt.charAt(0);
      const isCorrect = letter === q.correct_letter;
      return `<div class="cert-ans-item${isCorrect ? " cert-ans-correct" : ""}">${esc(opt)}${isCorrect ? " ✓ — CORRECT" : ""}</div>`;
    }).join("\n        ");

    return `
    <div style="background:#F9FAFB;padding:20px;${isLast ? "margin-bottom:28px" : "margin-bottom:14px"};border-left:4px solid ${c.borderColor};border-radius:8px;">
      <p style="margin:0 0 8px;font-weight:700;font-size:0.95rem;">Q${i + 1}. ${esc(q.q)}</p>
      <div class="cert-ans">
        ${optionHtml}
      </div>
      <p style="background:${c.bgLight};padding:10px 14px;border-radius:6px;margin:12px 0 0;font-size:0.88rem;"><strong>Explanation:</strong> ${esc(q.explanation)}</p>
    </div>`;
  }).join("");

  const tipItems = data.tips.map(t => `<li>${esc(t)}</li>`).join("\n        ");

  const faqItems = data.faqs.map(f => `
      <div style="background:#fff;border-radius:8px;margin-bottom:10px;box-shadow:0 2px 8px rgba(0,0,0,0.07);overflow:hidden;">
        <div onclick="var a=this.nextElementSibling;a.style.display=a.style.display==='block'?'none':'block';this.querySelector('.fi').textContent=a.style.display==='block'?'−':'+';" style="background:linear-gradient(135deg,${c.primary},${c.light});color:#fff;padding:15px 20px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;font-weight:600;font-size:0.93rem;">
          ${esc(f.q)}
          <span class="fi" style="font-size:1.2rem;font-weight:700;flex-shrink:0;margin-left:14px;">+</span>
        </div>
        <div style="display:none;padding:16px 20px;color:#475569;line-height:1.75;font-size:0.92rem;">${esc(f.a)}</div>
      </div>`).join("");

  const newBgColors = ["#EDE9FE", "#F0FDE4", "#FEF3C7"];
  const newBorderColors = [c.borderColor, "#22C55E", "#F59E0B"];
  const newTextColors = [c.primary, "#15803D", "#B45309"];
  const whatsNewCards = data.whats_new.map((n, i) => `
      <div style="background:${newBgColors[i] ?? c.bgLight};padding:18px;border-radius:10px;border-left:4px solid ${newBorderColors[i] ?? c.borderColor};">
        <h3 style="margin:0 0 8px;color:${newTextColors[i] ?? c.primary};font-size:0.97rem;">${n.icon} ${esc(n.heading)}</h3>
        <p style="margin:0;font-size:0.88rem;">${esc(n.text)}</p>
      </div>`).join("");

  const examRows = [
    ["Certification Name", data.exam.cert_name],
    ["Level", data.exam.level],
    ["Prerequisites", data.exam.prerequisites],
    ["Number of Questions", data.exam.questions],
    ["Duration", data.exam.duration],
    ["Passing Score", data.exam.passing_score],
    ["Exam Fee", data.exam.exam_fee],
    ["Retake Fee", data.exam.retake_fee],
    ["Delivery", data.exam.delivery],
  ].map((r, i) => `<tr${i % 2 === 0 ? "" : ""}><td>${esc(r[0])}</td><td>${esc(r[1])}</td></tr>`).join("\n        ");

  const whatsNextItems = data.whats_next.map(n => `<span>${esc(n)}</span>`).join("\n        ");
  const keywordsMeta = data.keywords.join(", ");

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="${esc(data.meta_description)}">
  <meta name="keywords" content="${esc(keywordsMeta)}">
  <meta name="author" content="${BLOG_NAME}">
  <link rel="canonical" href="${pageUrl}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="${esc(data.title_tag)}">
  <meta property="og:description" content="${esc(data.og_description)}">
  <meta property="og:site_name" content="${BLOG_NAME}">
  <meta property="og:url" content="${pageUrl}">
  <meta property="og:image" content="${BLOG_URL}/images/sf-certifications-og.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${esc(data.title_tag)}">
  <meta name="twitter:description" content="${esc(data.og_description)}">
  <title>${esc(data.title_tag)} | ${BLOG_NAME}</title>
  <script type="application/ld+json">${jsonLd}</script>
</head>
<body style="margin:0 auto !important;max-width:100% !important;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#1e293b;line-height:1.6;">

<style>
.cert-wrap{display:grid;grid-template-columns:1fr 272px;gap:28px;align-items:start;max-width:1140px;padding:0 24px 48px;}
.cert-sidebar{position:sticky;top:72px;}
.cert-tbl-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin-bottom:28px;border-radius:8px;}
.cert-tbl{width:100%;border-collapse:collapse;min-width:380px;}
.cert-tbl td{padding:12px 16px;border:1px solid #D1D5DB;}
.cert-tbl tr:nth-child(odd){background:#F3F4F6;}
.cert-tbl td:first-child{font-weight:700;width:42%;}
.cert-ans{display:flex;flex-direction:column;gap:6px;margin:10px 0 0;}
.cert-ans-item{padding:9px 14px;border-radius:6px;background:#F1F5F9;font-size:0.9rem;line-height:1.4;}
.cert-ans-correct{background:#D1FAE5 !important;font-weight:700;color:#065F46;}
.cert-res-card{transition:box-shadow .2s,transform .2s;}
.cert-res-card:hover{box-shadow:0 6px 20px rgba(0,0,0,0.12) !important;transform:translateY(-2px);}
.cert-bar{background:#E5E7EB;border-radius:4px;height:7px;margin:8px 0 4px;overflow:hidden;}
.cert-fill{height:7px;border-radius:4px;}
.cert-slink{display:block;padding:8px 12px;border-radius:6px;color:#475569;text-decoration:none;font-size:0.88rem;transition:background .15s,color .15s;}
.cert-slink:hover{background:${c.hoverBg};color:${c.hoverText};}
@media(max-width:960px){
  .cert-wrap{display:block !important;padding:0 16px 36px;}
  .cert-sidebar{display:none !important;}
}
@media(max-width:600px){
  .cert-h1{font-size:1.45rem !important;padding:16px 16px 0 !important;}
  .cert-nav{padding:18px 14px !important;margin:14px !important;}
  .cert-hero{padding:22px 18px !important;}
  .cert-tbl td{padding:8px 10px !important;font-size:0.82rem !important;}
  .cert-wrap{padding:0 12px 28px !important;}
}
</style>

<h1 class="cert-h1" style="font-size:2rem;font-weight:800;padding:24px 24px 0;margin:0;">${esc(data.exam.cert_name)} Certification Exam Guide</h1>

<!-- Quick Nav -->
<div class="cert-nav" style="background:linear-gradient(135deg,${c.primary} 0%,${c.light} 100%);padding:26px 24px;margin:24px;border-radius:12px;color:#fff;box-shadow:0 4px 14px rgba(0,0,0,0.25);">
  <h2 style="color:#fff;margin:0 0 16px;font-size:1.2rem;text-align:center;font-weight:700;">📋 Quick Navigation</h2>
  <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
    <a href="#exam-overview" style="background:rgba(255,255,255,0.2);color:#fff;padding:8px 15px;border-radius:6px;text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.55);">📊 Exam Overview</a>
    <a href="#exam-objectives" style="background:rgba(255,255,255,0.2);color:#fff;padding:8px 15px;border-radius:6px;text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.55);">🎯 Domains</a>
    <a href="#practice-questions" style="background:rgba(255,255,255,0.2);color:#fff;padding:8px 15px;border-radius:6px;text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.55);">❓ Practice Qs</a>
    <a href="#study-resources" style="background:rgba(255,255,255,0.2);color:#fff;padding:8px 15px;border-radius:6px;text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.55);">📚 Resources</a>
    <a href="#exam-tips" style="background:rgba(255,255,255,0.2);color:#fff;padding:8px 15px;border-radius:6px;text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.55);">💡 Tips</a>
    <a href="#faq" style="background:rgba(255,255,255,0.2);color:#fff;padding:8px 15px;border-radius:6px;text-decoration:none;font-weight:600;font-size:0.85rem;border:1.5px solid rgba(255,255,255,0.55);">🙋 FAQs</a>
  </div>
</div>

<div class="cert-wrap">

  <div><!-- main -->

    <!-- Hero -->
    <div class="cert-hero" style="background:linear-gradient(135deg,${c.primary} 0%,${c.light} 100%);padding:36px;border-radius:12px;margin-bottom:28px;color:#fff;">
      <div style="display:flex;align-items:center;gap:10px;margin-bottom:12px;flex-wrap:wrap;">
        <span style="background:#FF4500;color:#fff;padding:4px 12px;border-radius:20px;font-weight:700;font-size:11px;letter-spacing:0.05em;">UPDATED</span>
        <h2 style="margin:0;font-size:1.5rem;color:#fff;font-weight:700;">Winter '26 Edition</h2>
      </div>
      <p style="margin:8px 0 0;font-size:0.9rem;opacity:0.85;"><strong style="opacity:1;">Last Updated:</strong> March 2026 &nbsp;|&nbsp; <strong style="opacity:1;">Exam Version:</strong> Winter '26</p>
      <p style="margin:14px 0 0;font-size:0.97rem;">${esc(data.hero_intro)}</p>
    </div>

    <!-- What's New -->
    <h2 style="margin:0 0 14px;display:flex;align-items:center;gap:8px;font-size:1.25rem;">⚡ What's New in Winter '26</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin-bottom:32px;">
      ${whatsNewCards}
    </div>

    <!-- Exam At a Glance -->
    <h2 id="exam-overview" style="margin:0 0 14px;font-size:1.25rem;">📊 Exam At a Glance</h2>
    <div class="cert-tbl-wrap">
      <table class="cert-tbl">
        ${examRows}
      </table>
    </div>

    <!-- Domains -->
    <h2 id="exam-objectives" style="margin:0 0 16px;font-size:1.25rem;">🎯 Exam Domains &amp; Weightings</h2>
    ${domainCards}

    <!-- Practice Questions -->
    <h2 id="practice-questions" style="margin:0 0 16px;font-size:1.25rem;">❓ Sample Exam Questions</h2>
    ${questionCards}

    <!-- Study Resources -->
    <h2 id="study-resources" style="margin:0 0 16px;font-size:1.25rem;">📚 Study Resources</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin-bottom:32px;">
      <div class="cert-res-card" style="background:#fff;border:1px solid #E2E8F0;border-radius:10px;padding:18px;box-shadow:0 1px 4px rgba(0,0,0,0.06);">
        <h3 style="margin:0 0 8px;color:${c.primary};font-size:0.97rem;">🏃 Trailhead</h3>
        <p style="margin:0 0 12px;font-size:0.88rem;">Complete the official Certification Prep trail — free, covers all exam domains, and is updated each release.</p>
        <a href="https://trailhead.salesforce.com" target="_blank" rel="noopener" style="color:${c.primary};font-weight:600;font-size:0.88rem;">Go to Trailhead →</a>
      </div>
      <div class="cert-res-card" style="background:#fff;border:1px solid #E2E8F0;border-radius:10px;padding:18px;box-shadow:0 1px 4px rgba(0,0,0,0.06);">
        <h3 style="margin:0 0 8px;color:${c.primary};font-size:0.97rem;">📄 Official Exam Guide</h3>
        <p style="margin:0 0 12px;font-size:0.88rem;">Download the official exam guide from Trailhead for the exact domain weightings and topic list for Winter '26.</p>
        <a href="${data.trailhead_url}" target="_blank" rel="noopener noreferrer" style="color:${c.primary};font-weight:600;font-size:0.88rem;">Official Guide →</a>
      </div>
      <div class="cert-res-card" style="background:#fff;border:1px solid #E2E8F0;border-radius:10px;padding:18px;box-shadow:0 1px 4px rgba(0,0,0,0.06);">
        <h3 style="margin:0 0 8px;color:${c.primary};font-size:0.97rem;">💬 Trailblazer Community</h3>
        <p style="margin:0 0 12px;font-size:0.88rem;">Join the study group on the Trailblazer Community to share tips, ask questions, and connect with other candidates.</p>
        <a href="https://trailhead.salesforce.com/trailblazer-community" target="_blank" rel="noopener" style="color:${c.primary};font-weight:600;font-size:0.88rem;">Join Community →</a>
      </div>
    </div>

    <!-- Exam Tips -->
    <h2 id="exam-tips" style="margin:0 0 16px;font-size:1.25rem;">💡 Top Exam Tips</h2>
    <div style="background:${c.bgLight};border-radius:12px;padding:24px;margin-bottom:28px;">
      <ol style="margin:0;padding-left:22px;display:flex;flex-direction:column;gap:10px;">
        ${tipItems}
      </ol>
    </div>

    <!-- FAQ -->
    <h2 id="faq" style="margin:0 0 16px;font-size:1.25rem;">🙋 Frequently Asked Questions</h2>
    <div>
      ${faqItems}
    </div>

    <!-- CTA -->
    <div style="background:linear-gradient(135deg,${c.primary},${c.light});color:#fff;padding:32px;border-radius:12px;text-align:center;margin-top:32px;">
      <h2 style="margin:0 0 10px;color:#fff;font-size:1.45rem;">Ready to Get Certified?</h2>
      <p style="margin:0 0 22px;opacity:0.9;font-size:0.95rem;">Start with Trailhead and book your exam when you're consistently scoring 80%+ on practice questions.</p>
      <a href="https://www.webassessor.com/salesforce" target="_blank" rel="noopener noreferrer" style="background:#fff;color:${c.primary};padding:13px 30px;border-radius:8px;text-decoration:none;font-weight:700;display:inline-block;font-size:0.97rem;">Book the Exam →</a>
    </div>

  </div><!-- end main -->

  <!-- Sidebar -->
  <aside class="cert-sidebar">
    <div style="background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:20px;box-shadow:0 2px 10px rgba(0,0,0,0.07);margin-bottom:16px;">
      <h3 style="margin:0 0 14px;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.09em;color:#64748B;font-weight:700;">📋 In This Guide</h3>
      <nav style="display:flex;flex-direction:column;gap:2px;">
        <a class="cert-slink" href="#exam-overview">📊 Exam Overview</a>
        <a class="cert-slink" href="#exam-objectives">🎯 Exam Domains</a>
        <a class="cert-slink" href="#practice-questions">❓ Practice Questions</a>
        <a class="cert-slink" href="#study-resources">📚 Study Resources</a>
        <a class="cert-slink" href="#exam-tips">💡 Exam Tips</a>
        <a class="cert-slink" href="#faq">🙋 FAQs</a>
      </nav>
    </div>
    <div style="background:linear-gradient(135deg,${c.primary},${c.light});color:#fff;border-radius:12px;padding:20px;margin-bottom:16px;">
      <h3 style="margin:0 0 14px;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.09em;opacity:0.8;font-weight:700;">⚡ Quick Stats</h3>
      <div style="display:flex;flex-direction:column;gap:9px;font-size:0.9rem;">
        <div>📝 <strong>${esc(data.exam.questions)}</strong></div>
        <div>⏱️ <strong>${esc(data.exam.duration)}</strong></div>
        <div>✅ <strong>${esc(data.exam.passing_score)} to pass</strong></div>
        <div>💰 <strong>${esc(data.exam.exam_fee)}</strong></div>
        <div>🎯 <strong>${esc(data.exam.prerequisites)}</strong></div>
      </div>
      <a href="https://www.webassessor.com/salesforce" target="_blank" rel="noopener noreferrer" style="display:block;background:rgba(255,255,255,0.2);color:#fff;text-align:center;padding:10px;border-radius:7px;text-decoration:none;font-weight:700;margin-top:16px;border:2px solid rgba(255,255,255,0.45);font-size:0.88rem;">Book Exam →</a>
    </div>
    <div style="background:${c.bgLight};border:1px solid ${c.borderLight};border-radius:12px;padding:18px;">
      <h3 style="margin:0 0 10px;font-size:0.82rem;color:${c.primary};font-weight:700;">🏆 What's Next?</h3>
      <div style="display:flex;flex-direction:column;gap:7px;font-size:0.87rem;color:${c.darker};">
        ${whatsNextItems}
      </div>
    </div>
  </aside>

</div><!-- end cert-wrap -->
</body>
</html>`;
}

// ─── Batch request builder ──────────────────────────────────────────────────────

function buildBatchRequest(entry: PageEntry): BatchRequest {
  const slug = toSlug(entry.title);
  const tbSlug = mapToTBPrepSlug(entry.title);
  const { system, user } = tbSlug
    ? buildStructuredPrompt(entry, tbSlug)
    : buildFallbackPrompt(entry);

  return {
    custom_id: `cert-${slug.slice(0, 40)}-${entry.id.slice(-6)}`,
    params: {
      model: "claude-haiku-4-5",
      max_tokens: 4000,
      system,
      messages: [{ role: "user", content: user }],
    } as MessageCreateParamsNonStreaming,
  };
}

// ─── State management ──────────────────────────────────────────────────────────

interface BatchState {
  batchId: string;
  submittedAt: string;
  entries: { customId: string; slug: string; title: string; url: string; published: string }[];
}

function saveState(state: BatchState) {
  fs.writeFileSync(STATE_FILE, JSON.stringify(state, null, 2));
}
function loadState(): BatchState | null {
  if (!fs.existsSync(STATE_FILE)) return null;
  return JSON.parse(fs.readFileSync(STATE_FILE, "utf-8"));
}

// ─── Poll + save ────────────────────────────────────────────────────────────────

async function pollAndSave(batchId: string, infoMap: Map<string, { slug: string; title: string; url: string; published: string }>) {
  console.log(`\n⏳ Polling batch ${batchId}...`);

  while (true) {
    const batch = await client.messages.batches.retrieve(batchId);
    const { processing, succeeded, errored } = batch.request_counts;
    process.stdout.write(`\r  [${new Date().toLocaleTimeString()}] ${batch.processing_status} | ✓${succeeded} ✗${errored} ⏳${processing}   `);

    if (batch.processing_status === "ended") { console.log("\n"); break; }
    await new Promise(r => setTimeout(r, 30_000));
  }

  console.log("📥 Saving results...\n");
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  let saved = 0; let errors = 0;

  for await (const result of await client.messages.batches.results(batchId)) {
    const info = infoMap.get(result.custom_id);
    if (!info) continue;

    if (result.result.type === "succeeded") {
      const textBlock = result.result.message.content.find(b => b.type === "text");
      if (textBlock?.type === "text") {
        try {
          let raw = textBlock.text.trim().replace(/^```json\s*/i, "").replace(/```\s*$/, "").trim();
          const jsonStart = raw.indexOf("{");
          if (jsonStart > 0) raw = raw.slice(jsonStart);
          const data: PageData = JSON.parse(raw);
          const colors = certColors(info.title);
          const html = buildPage(data, colors, info.url, info.published);
          fs.writeFileSync(path.join(OUTPUT_DIR, `${info.slug}.html`), html, "utf-8");
          saved++;
          console.log(`  ✓ [${saved}] ${info.title.slice(0, 70)}`);
        } catch (e) {
          errors++;
          console.warn(`  ✗ JSON parse failed: ${info.title.slice(0, 60)} — ${(e as Error).message}`);
          if (textBlock?.type === "text") {
            fs.writeFileSync(path.join(OUTPUT_DIR, `_raw_${info.slug}.txt`), textBlock.text, "utf-8");
          }
        }
      }
    } else {
      errors++;
      console.warn(`  ✗ ${result.custom_id}: ${result.result.type}`);
    }
  }

  console.log(`\n✅ Done! ${saved} pages saved → ${OUTPUT_DIR}/`);
  if (errors > 0) console.warn(`   ⚠️  ${errors} errors`);
  if (fs.existsSync(STATE_FILE)) fs.unlinkSync(STATE_FILE);
}

// ─── Main ──────────────────────────────────────────────────────────────────────

async function main() {
  const mode = process.argv[2] ?? "run";
  console.log("🚀 Salesforce Blog – Upgrade All Cert Pages\n");

  // ── POLL mode ──
  if (mode === "poll") {
    const state = loadState();
    if (!state) { console.error("❌ No batch state file found. Run without 'poll' first."); process.exit(1); }
    const infoMap = new Map(state.entries.map(e => [e.customId, e]));
    await pollAndSave(state.batchId, infoMap);
    return;
  }

  // ── Parse feed ──
  console.log("📖 Parsing feed.atom...");
  const entries = await parseFeed();
  console.log(`   Found ${entries.length} live pages\n`);
  if (entries.length === 0) { console.error("❌ No live pages found."); process.exit(1); }

  // ── PREVIEW mode ──
  if (mode === "preview") {
    let mapped = 0;
    entries.forEach((e, i) => {
      const tbSlug = mapToTBPrepSlug(e.title);
      const tag = tbSlug ? `[TB:${tbSlug}]` : "[fallback]";
      if (tbSlug) mapped++;
      console.log(`  ${String(i + 1).padStart(3)}. ${tag} ${e.title.slice(0, 65)}`);
    });
    console.log(`\nTotal: ${entries.length} pages | ${mapped} with tbprep data | ${entries.length - mapped} fallback`);
    return;
  }

  // ── TEST mode: first 3 pages, synchronous ──
  if (mode === "test") {
    console.log("🧪 Test mode — 3 pages synchronously (tbprep data → JSON → HTML)\n");
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });

    for (const entry of entries.slice(0, 3)) {
      const slug = toSlug(entry.title);
      const tbSlug = mapToTBPrepSlug(entry.title);
      console.log(`  → ${entry.title.slice(0, 70)} ${tbSlug ? `[TB:${tbSlug}]` : "[fallback]"}`);

      const { system, user } = tbSlug
        ? buildStructuredPrompt(entry, tbSlug)
        : buildFallbackPrompt(entry);

      let raw = "";
      const stream = client.messages.stream({
        model: "claude-haiku-4-5",
        max_tokens: 4000,
        system,
        messages: [{ role: "user", content: user }],
      });

      for await (const ev of stream) {
        if (ev.type === "content_block_delta" && ev.delta.type === "text_delta") {
          raw += ev.delta.text;
          process.stdout.write(".");
        }
      }
      console.log(" done");

      try {
        raw = raw.trim().replace(/^```json\s*/i, "").replace(/```\s*$/, "").trim();
        const jsonStart = raw.indexOf("{");
        if (jsonStart > 0) raw = raw.slice(jsonStart);
        const data: PageData = JSON.parse(raw);
        const colors = certColors(entry.title);
        const html = buildPage(data, colors, entry.url, entry.published);
        const outPath = path.join(OUTPUT_DIR, `${slug}.html`);
        fs.writeFileSync(outPath, html, "utf-8");
        console.log(`  ✓ Saved → ${outPath}\n`);
      } catch (e) {
        console.error(`  ✗ JSON parse error: ${(e as Error).message}`);
        fs.writeFileSync(path.join(OUTPUT_DIR, `_raw_${slug}.txt`), raw, "utf-8");
        console.log(`    Raw response saved to _raw_${slug}.txt\n`);
      }
    }

    console.log("✅ Test complete! Open generated-pages/ in browser to review.");
    console.log("   Then run: npm run upgrade-all-pages");
    return;
  }

  // ── RUN mode: full batch ──
  console.log("🔨 Building batch requests...");
  const requests = entries.map(buildBatchRequest);
  const infoMap = new Map(
    entries.map((e, i) => [requests[i].custom_id, {
      slug: toSlug(e.title), title: e.title, url: e.url, published: e.published,
      customId: requests[i].custom_id,
    }])
  );

  const mappedCount = entries.filter(e => mapToTBPrepSlug(e.title)).length;
  console.log(`   ${requests.length} requests ready (${mappedCount} with tbprep data, ${requests.length - mappedCount} fallback)`);
  console.log("\n💰 Estimated cost (Haiku + 50% batch discount):");
  console.log("   Input:  ~2K tokens × 120 = 240K → ~$0.12");
  console.log("   Output: ~3K tokens × 120 = 360K → ~$0.90");
  console.log("   Total:  ~$1.00\n");

  console.log("📤 Submitting to Batches API...");
  const batch = await client.messages.batches.create({ requests });
  console.log(`   Batch ID: ${batch.id}`);

  const state: BatchState = {
    batchId: batch.id,
    submittedAt: new Date().toISOString(),
    entries: [...infoMap.values()],
  };
  saveState(state);
  console.log(`💾 State saved → ${STATE_FILE}`);
  console.log("   (If interrupted: npm run upgrade-all-pages-poll)\n");

  await pollAndSave(batch.id, infoMap);
}

main().catch(err => { console.error("\n❌ Fatal:", err); process.exit(1); });
