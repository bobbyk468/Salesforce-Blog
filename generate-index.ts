/**
 * Salesforce Certifications Master Index Generator
 *
 * Reads feed.atom, maps every page to its certification track,
 * and outputs certifications-index.html ready to paste into a Blogger page.
 *
 * Run: npm run generate-index
 */

import * as fs from "fs";
import * as path from "path";
import { parseStringPromise } from "xml2js";

const BLOG_URL = "https://salesforcesamples.blogspot.com";
const FEED_PATH = path.join(
  __dirname,
  "Takeout/Blogger/Blogs/Salesforce Certifications Guides/feed.atom"
);
const OUTPUT_PATH = path.join(__dirname, "certifications-index.html");

// ─── Types ────────────────────────────────────────────────────────────────────

interface PageEntry {
  title: string;
  url: string;
  metaDescription: string;
}

interface Certification {
  name: string;           // Display name shown in card
  badge: string;          // emoji badge
  url: string;            // resolved from feed pages
  note?: "coming-soon";   // marks certs with no dedicated page yet
}

interface Track {
  id: string;
  name: string;
  icon: string;
  color: string;          // tailwind-style hex
  description: string;
  certs: Certification[];
}

// ─── Feed Parser ──────────────────────────────────────────────────────────────

async function parsePages(): Promise<Map<string, PageEntry>> {
  const xml = fs.readFileSync(FEED_PATH, "utf-8");
  const parsed = await parseStringPromise(xml, { explicitArray: false });

  const map = new Map<string, PageEntry>();
  const entries = parsed?.feed?.entry ?? [];
  const arr = Array.isArray(entries) ? entries : [entries];

  for (const e of arr) {
    if (e?.["blogger:type"] !== "PAGE" || e?.["blogger:status"] !== "LIVE") continue;
    const filename: string = e?.["blogger:filename"] ?? "";
    const url = filename ? `${BLOG_URL}${filename}` : "";
    const title: string = typeof e?.title === "object" ? e.title?._ ?? "" : e?.title ?? "";
    map.set(title.toLowerCase().trim(), {
      title,
      url,
      metaDescription: e?.["blogger:metaDescription"] ?? "",
    });
  }
  return map;
}

// ─── URL resolver ─────────────────────────────────────────────────────────────
// Fuzzy-matches a certification name to the closest feed page title.

function normalize(s: string): string {
  return s.toLowerCase()
    .replace(/[\u2018\u2019\u02bc]/g, "'") // curly apostrophes → straight
    .replace(/[\u201c\u201d]/g, '"')        // curly quotes → straight
    .replace(/\s+/g, " ")
    .trim();
}

// Normalised page map (built once)
let _normPages: Map<string, string> | null = null;
function normPages(pages: Map<string, PageEntry>): Map<string, string> {
  if (!_normPages) {
    _normPages = new Map();
    for (const [, page] of pages) {
      _normPages.set(normalize(page.title), page.url);
    }
  }
  return _normPages;
}

function resolveUrl(pages: Map<string, PageEntry>, ...hints: string[]): string {
  const norm = normPages(pages);
  for (const hint of hints) {
    const h = normalize(hint);
    // 1. Exact match on normalised key
    if (norm.has(h)) return norm.get(h)!;
    // 2. Feed title contains the hint
    for (const [key, url] of norm) {
      if (key.includes(h)) return url;
    }
    // 3. Hint contains the feed title's main part (before "|")
    for (const [key, url] of norm) {
      const main = key.split("|")[0].trim();
      if (h.includes(main) && main.length > 20) return url;
    }
  }
  return "#";
}

// ─── Certification tracks definition ─────────────────────────────────────────

function buildTracks(pages: Map<string, PageEntry>): Track[] {
  const r = ((...hints: string[]) => resolveUrl(pages, ...hints));

  return [
    {
      id: "associate",
      name: "Associate",
      icon: "🎯",
      color: "#10b981",
      description: "Entry-level credentials — no prerequisites required.",
      certs: [
        // TODO: replace URLs with real Blogger page URLs after publishing each page.
        { name: "AI Associate", badge: "🤖", url: resolveUrl(pages, "salesforce ai associate certification exam guide", "ai associate") },
        { name: "Platform Foundations", badge: "🏗️", url: resolveUrl(pages, "salesforce platform foundations certification exam guide", "platform foundations") },
        { name: "Marketing Cloud Engagement Foundations", badge: "📧", url: resolveUrl(pages, "marketing cloud engagement foundations certification exam guide", "marketing cloud engagement foundations") },
        { name: "MuleSoft Integration Foundations", badge: "🔗", url: resolveUrl(pages, "mulesoft integration foundations certification exam guide", "mulesoft integration foundations") },
      ],
    },
    {
      id: "administrator",
      name: "Administrator",
      icon: "⚙️",
      color: "#3b82f6",
      description: "Manage, configure and maintain Salesforce org environments.",
      certs: [
        { name: "Salesforce Certified Administrator", badge: "👨‍💼", url: r("salesforce administrator certification exam guide") },
        { name: "Advanced Administrator", badge: "🛠️", url: r("advanced administrator exam guide") },
        { name: "Platform App Builder", badge: "🔧", url: r("platform app builder exam guide (crt-402)", "platform app builder certification exam guide") },
        { name: "Agentforce Specialist", badge: "🤖", url: r("agentforce specialist exam guide") },
        { name: "Business Analyst", badge: "📊", url: r("certified business analyst exam guide", "business analyst certification exam guide") },
        { name: "CPQ Specialist", badge: "💰", url: r("cpq specialist certification exam guide") },
        { name: "Marketing Cloud Administrator", badge: "📣", url: r("marketing cloud engagement administrator exam guide", "marketing cloud administrator certification") },
        { name: "Slack Administrator", badge: "💬", url: r("slack administrator certification exam guide") },
      ],
    },
    {
      id: "developer",
      name: "Developer",
      icon: "💻",
      color: "#8b5cf6",
      description: "Build, extend and customise Salesforce with code and APIs.",
      certs: [
        { name: "Platform Developer I", badge: "⚡", url: r("platform developer exam guide – winter") },
        { name: "Platform Developer II", badge: "⚡⚡", url: r("platform developer ii (pdii) exam guide") },
        { name: "JavaScript Developer I", badge: "🟨", url: r("salesforce javascript developer i exam guide") },
        { name: "B2C Commerce Developer", badge: "🛒", url: r("salesforce b2c commerce developer exam guide") },
        { name: "B2B Commerce Developer", badge: "🏢", url: r("b2b commerce developer exam guide") },
        { name: "Industries CPQ Developer", badge: "📦", url: r("industries cpq developer exam guide") },
        { name: "Marketing Cloud Developer", badge: "📩", url: r("marketing cloud engagement developer exam guide") },
        { name: "MuleSoft Developer I", badge: "🔌", url: r("mulesoft developer exam guide (mule-dev-201)") },
        { name: "MuleSoft Developer II", badge: "🔌🔌", url: r("mulesoft developer ii exam guide (mule-dev-301)") },
        { name: "MuleSoft Hyperautomation Developer", badge: "⚙️", url: r("mulesoft hyperautomation developer exam guide") },
        { name: "OmniStudio Developer", badge: "🎨", url: r("omnistudio developer exam guide") },
        { name: "Slack Developer", badge: "🤝", url: r("certified slack developer exam guide") },
      ],
    },
    {
      id: "consultant",
      name: "Consultant",
      icon: "🤝",
      color: "#f59e0b",
      description: "Design and deploy Salesforce solutions for specific business needs.",
      certs: [
        { name: "Sales Cloud Consultant", badge: "📈", url: r("sales cloud consultant certification exam guide") },
        { name: "Service Cloud Consultant", badge: "🎧", url: r("service cloud consultant certification exam guide") },
        { name: "Experience Cloud Consultant", badge: "🌐", url: r("certified experience cloud consultant") },
        { name: "Data Cloud Consultant", badge: "☁️", url: r("certified data cloud consultant") },
        { name: "Field Service Consultant", badge: "🔧", url: r("certified field service consultant") },
        { name: "Account Engagement (Pardot) Consultant", badge: "📋", url: r("salesforce certified account engagement (pardot) consultant") },
        { name: "Account Engagement Consultant", badge: "📋", url: r("marketing cloud account engagement consultant exam guide") },
        { name: "CRM Analytics & Einstein Consultant", badge: "📊", url: r("certified crm analytics and einstein discovery consultant") },
        { name: "Education Cloud Consultant", badge: "🎓", url: r("certified education cloud consultant") },
        { name: "Marketing Cloud Engagement Consultant", badge: "📣", url: r("salesforce marketing cloud engagement consultant exam guide") },
        { name: "Nonprofit Cloud Consultant", badge: "💚", url: r("certified nonprofit cloud consultant") },
        { name: "NPSP Consultant", badge: "🌱", url: r("certified nonprofit success pack consultant") },
        { name: "OmniStudio Consultant", badge: "🎭", url: r("certified omnistudio consultant") },
        { name: "Revenue Cloud Consultant", badge: "💳", url: r("certified revenue cloud consultant") },
        { name: "Slack Consultant", badge: "💬", url: r("slack consultant") },
      ],
    },
    {
      id: "marketer",
      name: "Marketer",
      icon: "📣",
      color: "#ec4899",
      description: "Email, automation, personalisation and account engagement certifications.",
      certs: [
        { name: "Marketing Cloud Email Specialist", badge: "📧", url: r("marketing cloud email specialist exam guide") },
        { name: "Marketing Cloud Admin", badge: "⚙️", url: r("marketing cloud engagement administrator exam guide") },
        { name: "Marketing Cloud Consultant", badge: "🤝", url: r("salesforce certified marketing cloud engagement consultant") },
        { name: "Marketing Cloud Developer", badge: "💻", url: r("marketing cloud developer exam guide (mce-dev-201)") },
        { name: "Account Engagement Specialist", badge: "🎯", url: r("marketing cloud account engagement specialist exam guide") },
        { name: "Account Engagement Consultant", badge: "📋", url: r("marketing cloud account engagement consultant exam guide") },
        { name: "Marketing Cloud Intelligence", badge: "📊", url: r("marketing cloud intelligence accredited professional") },
        { name: "Marketing Cloud Personalization", badge: "🎨", url: r("marketing cloud personalization accredited professional") },
        { name: "MC Advanced Cross-Channel AP", badge: "🔗", url: r("marketing cloud advanced cross-channel accredited professional") },
      ],
    },
    {
      id: "architect",
      name: "Architect",
      icon: "🏛️",
      color: "#ef4444",
      description: "Design complex enterprise-grade Salesforce architectures.",
      certs: [
        { name: "Integration Architect", badge: "🔗", url: r("integration architect exam guide") },
        { name: "Identity & Access Management Architect", badge: "🔐", url: r("identity & access management architect exam guide") },
        { name: "Sharing & Visibility Architect", badge: "👁️", url: r("sharing & visibility architect exam guide") },
        { name: "Platform Data Architect", badge: "🗄️", url: r("certified platform data architect") },
        { name: "Development Lifecycle & Deployment Architect", badge: "🚀", url: r("development lifecycle & deployment architect exam guide") },
        { name: "Heroku Architect", badge: "☁️", url: r("heroku architect exam guide") },
        { name: "B2C Solution Architect", badge: "🛒", url: r("b2c solution architect exam guide") },
        { name: "B2B Solution Architect", badge: "🏢", url: r("b2b solution architect exam guide") },
        { name: "B2C Commerce Architect", badge: "🏗️", url: r("b2c commerce architect exam guide") },
        { name: "Salesforce Technical Architect (CTA)", badge: "🏆", url: r("cta certification path") },
      ],
    },
    {
      id: "sales",
      name: "Sales",
      icon: "💼",
      color: "#06b6d4",
      description: "Salesforce credentials for sales professionals and revenue teams.",
      certs: [
        { name: "Sales Professional Credential", badge: "🏅", url: r("sales professional credential exam guide") },
      ],
    },
    {
      id: "designer",
      name: "Designer",
      icon: "🎨",
      color: "#6366f1",
      description: "UX and strategy design on the Salesforce platform.",
      certs: [
        { name: "UX Designer", badge: "🖌️", url: r("ux designer exam guide – winter") },
        { name: "Platform Strategy Designer", badge: "🗺️", url: r("platform strategy designer exam guide") },
      ],
    },
    {
      id: "ai",
      name: "AI & Agentforce",
      icon: "🤖",
      color: "#0ea5e9",
      description: "Einstein AI, Agentforce and AI-powered automation credentials.",
      certs: [
        { name: "AI Specialist", badge: "🧠", url: r("ai specialist certification exam guide") },
        { name: "Agentforce Specialist", badge: "🤖", url: r("agentforce specialist exam guide") },
      ],
    },
    {
      id: "accredited",
      name: "Accredited Professional",
      icon: "⭐",
      color: "#d97706",
      description: "Hands-on, product-specific credentials for Salesforce clouds and industry solutions.",
      certs: [
        { name: "Advanced Field Service AP", badge: "🔧", url: r("advanced field service accredited professional") },
        { name: "B2B Commerce for Administrators AP", badge: "🏢", url: r("b2b commerce for administrators accredited professional") },
        { name: "B2B Commerce for Developers AP", badge: "💻", url: r("b2b commerce for developers accredited professional") },
        { name: "Communications Cloud AP", badge: "📡", url: r("communications cloud accredited professional") },
        { name: "Consumer Goods Cloud AP", badge: "🛍️", url: r("consumer goods cloud accredited professional exam guide – winter") },
        { name: "Consumer Goods Cloud TPM AP", badge: "📊", url: r("consumer goods cloud: trade promotion management") },
        { name: "Contact Center AP", badge: "📞", url: r("contact center accredited professional") },
        { name: "CPQ and Billing Consultant AP", badge: "💰", url: r("cpq and billing consultant accredited professional") },
        { name: "Energy & Utilities Cloud AP", badge: "⚡", url: r("energy and utilities cloud accredited professional") },
        { name: "Financial Services Cloud AP", badge: "🏦", url: r("financial services cloud accredited professional") },
        { name: "Health Cloud AP", badge: "🏥", url: r("health cloud accredited professional") },
        { name: "Heroku Developer AP", badge: "☁️", url: r("heroku developer accredited professional") },
        { name: "Loyalty Management AP", badge: "🎖️", url: r("loyalty management accredited professional") },
        { name: "Manufacturing Cloud AP", badge: "🏭", url: r("manufacturing cloud accredited professional") },
        { name: "Media Cloud AP", badge: "📺", url: r("media cloud accredited professional") },
        { name: "Net Zero Cloud AP", badge: "🌱", url: r("net zero cloud accredited professional") },
        { name: "Order Management Admin AP", badge: "📦", url: r("order management administrator accredited professional") },
        { name: "Order Management Developer AP", badge: "⚙️", url: r("order management developer accredited professional") },
        { name: "Process Automation AP", badge: "🔄", url: r("process automation accredited professional") },
        { name: "Public Sector Solutions AP", badge: "🏛️", url: r("public sector solutions accredited professional") },
      ],
    },
  ];
}

// ─── HTML Generator ───────────────────────────────────────────────────────────

function generateHtml(tracks: Track[], totalCerts: number): string {
  const trackNav = tracks
    .map(
      (t) =>
        `<a href="#${t.id}" class="nav-btn" data-track="${t.id}" data-color="${t.color}" style="--track-color:${t.color}">${t.icon} ${t.name}</a>`
    )
    .join("\n      ");

  const trackSections = tracks
    .map((t) => {
      const cards = t.certs
        .map((c) =>
          c.note === "coming-soon"
            ? `
          <a href="${c.url}" class="cert-card cert-card--soon" target="_blank" rel="noopener" title="Dedicated page coming soon — links to related guide">
            <span class="cert-badge">${c.badge}</span>
            <span class="cert-name">${c.name} <span class="soon-tag">Soon</span></span>
            <span class="cert-arrow">›</span>
          </a>`
            : `
          <a href="${c.url}" class="cert-card" target="_blank" rel="noopener">
            <span class="cert-badge">${c.badge}</span>
            <span class="cert-name">${c.name}</span>
            <span class="cert-arrow">›</span>
          </a>`
        )
        .join("");

      // hex → rgb for rgba() usage in CSS custom property
      const hex = t.color.replace("#", "");
      const r = parseInt(hex.slice(0,2),16);
      const g = parseInt(hex.slice(2,4),16);
      const b = parseInt(hex.slice(4,6),16);

      return `
    <section id="${t.id}" class="track-section" data-color="${t.color}">
      <div class="track-header" style="border-left:4px solid ${t.color};background:rgba(${r},${g},${b},0.05)">
        <h2 class="track-title" style="color:${t.color}">
          <span class="track-icon">${t.icon}</span>
          ${t.name}
          <span class="track-count" style="background:rgba(${r},${g},${b},0.12);color:${t.color}">${t.certs.length} certs</span>
        </h2>
        <p class="track-desc">${t.description}</p>
      </div>
      <div class="cert-grid">
        ${cards}
      </div>
    </section>`;
    })
    .join("\n");

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Complete guide to all ${totalCerts}+ Salesforce certifications organized by track — Administrator, Developer, Architect, Consultant, Marketer, AI &amp; Accredited Professional.">
  <title>All Salesforce Certifications 2026 | Complete Guide by Track</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    html { scroll-behavior: smooth; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: #f8fafc;
      color: #1e293b;
      line-height: 1.6;
    }

    /* ── Hero ── */
    .hero {
      background: linear-gradient(135deg, #0f2544 0%, #1e4db7 55%, #0891b2 100%);
      color: #fff;
      padding: 64px 24px 52px;
      text-align: center;
      position: relative;
      overflow: hidden;
    }
    .hero::before {
      content: '';
      position: absolute;
      inset: 0;
      background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.04'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
      pointer-events: none;
    }
    .hero-inner { position: relative; }
    .hero-badge {
      display: inline-block;
      background: rgba(255,255,255,0.18);
      border: 1px solid rgba(255,255,255,0.3);
      border-radius: 20px;
      padding: 4px 14px;
      font-size: 0.78rem;
      font-weight: 600;
      letter-spacing: 0.5px;
      text-transform: uppercase;
      margin-bottom: 14px;
    }
    .hero h1 {
      font-size: clamp(1.8rem, 4.5vw, 2.8rem);
      font-weight: 800;
      margin-bottom: 14px;
      letter-spacing: -0.5px;
      text-shadow: 0 2px 12px rgba(0,0,0,0.2);
    }
    .hero p {
      font-size: 1.1rem;
      opacity: 0.88;
      max-width: 600px;
      margin: 0 auto 28px;
    }
    .hero-stats {
      display: inline-flex;
      gap: 16px;
      flex-wrap: wrap;
      justify-content: center;
    }
    .hero-stat {
      background: rgba(255,255,255,0.14);
      border: 1px solid rgba(255,255,255,0.22);
      border-radius: 12px;
      padding: 12px 22px;
      font-size: 0.88rem;
      backdrop-filter: blur(4px);
      transition: background 0.2s;
    }
    .hero-stat:hover { background: rgba(255,255,255,0.22); }
    .hero-stat strong { display: block; font-size: 1.6rem; font-weight: 800; line-height: 1.1; }

    /* ── Sticky nav ── */
    .track-nav {
      background: #fff;
      padding: 12px 20px;
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      justify-content: center;
      border-bottom: 1px solid #e2e8f0;
      position: sticky;
      top: 0;
      z-index: 100;
      box-shadow: 0 2px 12px rgba(0,0,0,.07);
    }
    .nav-btn {
      --track-color: #2563eb;
      padding: 7px 15px;
      border-radius: 20px;
      border: 1.5px solid var(--track-color);
      font-size: 0.81rem;
      font-weight: 600;
      text-decoration: none;
      color: var(--track-color);
      background: transparent;
      transition: background 0.18s, color 0.18s, transform 0.15s, box-shadow 0.18s;
      white-space: nowrap;
      cursor: pointer;
      user-select: none;
    }
    .nav-btn:hover {
      background: var(--track-color);
      color: #fff;
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .nav-btn:active { transform: translateY(0) scale(0.96); }
    .nav-btn.active {
      background: var(--track-color);
      color: #fff;
      box-shadow: 0 3px 10px rgba(0,0,0,0.18);
    }

    /* ── Content wrapper ── */
    .content { max-width: 1100px; margin: 0 auto; padding: 36px 16px 72px; }

    /* ── Track section ── */
    .track-section {
      margin-bottom: 52px;
      scroll-margin-top: 72px;
    }
    .track-header {
      padding: 16px 20px;
      border-radius: 10px;
      margin-bottom: 18px;
    }
    .track-title {
      font-size: 1.3rem;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .track-icon { font-size: 1.25rem; }
    .track-count {
      font-size: 0.74rem;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 12px;
    }
    .track-desc {
      color: #475569;
      font-size: 0.9rem;
      margin-top: 5px;
    }

    /* ── Cert grid ── */
    .cert-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(265px, 1fr));
      gap: 10px;
    }
    .cert-card {
      display: flex;
      align-items: center;
      gap: 12px;
      background: #fff;
      border: 1.5px solid #e2e8f0;
      border-radius: 10px;
      padding: 13px 16px;
      text-decoration: none;
      color: #1e293b;
      font-size: 0.88rem;
      font-weight: 500;
      transition: border-color 0.18s, box-shadow 0.18s, transform 0.18s, color 0.18s;
      box-shadow: 0 1px 3px rgba(0,0,0,.04);
      position: relative;
    }
    .cert-card::after {
      content: '';
      position: absolute;
      inset: 0;
      border-radius: 10px;
      opacity: 0;
      transition: opacity 0.18s;
      pointer-events: none;
    }
    .cert-card:hover {
      box-shadow: 0 6px 20px rgba(0,0,0,.1);
      transform: translateY(-2px);
    }
    .cert-card:active { transform: translateY(0) scale(0.98); }
    .cert-badge { font-size: 1.2rem; flex-shrink: 0; }
    .cert-name { flex: 1; line-height: 1.35; }
    .cert-arrow {
      color: #94a3b8;
      font-size: 1.3rem;
      flex-shrink: 0;
      font-weight: 300;
      transition: transform 0.18s, color 0.18s;
    }
    .cert-card:hover .cert-arrow { transform: translateX(3px); }
    .cert-card--soon { opacity: 0.72; border-style: dashed; }
    .soon-tag {
      display: inline-block;
      font-size: 0.63rem;
      font-weight: 700;
      background: #fef3c7;
      color: #92400e;
      padding: 1px 6px;
      border-radius: 4px;
      vertical-align: middle;
      margin-left: 5px;
      letter-spacing: 0.3px;
    }

    /* ── Back-to-top ── */
    #back-top {
      position: fixed;
      bottom: 28px;
      right: 24px;
      width: 44px;
      height: 44px;
      border-radius: 50%;
      background: #1e4db7;
      color: #fff;
      font-size: 1.2rem;
      display: flex;
      align-items: center;
      justify-content: center;
      text-decoration: none;
      box-shadow: 0 4px 16px rgba(30,77,183,0.4);
      opacity: 0;
      transform: translateY(12px);
      transition: opacity 0.25s, transform 0.25s;
      pointer-events: none;
      z-index: 200;
    }
    #back-top.visible { opacity: 1; transform: translateY(0); pointer-events: auto; }
    #back-top:hover { background: #1e3a8a; }

    /* ── Footer ── */
    .footer {
      text-align: center;
      padding: 32px 16px;
      color: #64748b;
      font-size: 0.88rem;
      border-top: 1px solid #e2e8f0;
    }
    .footer a { color: #2563eb; text-decoration: none; }
    .footer a:hover { text-decoration: underline; }

    @media (max-width: 640px) {
      .cert-grid { grid-template-columns: 1fr; }
      .hero { padding: 40px 16px 36px; }
      .track-nav { padding: 10px 12px; }
    }
  </style>
</head>
<body>

  <!-- Hero -->
  <div class="hero">
    <div class="hero-inner">
      <div class="hero-badge">✦ Winter '26 Edition</div>
      <h1>🏆 All Salesforce Certifications</h1>
      <p>Every certification organized by track — exam guides, study tips, domain breakdowns and practice questions.</p>
      <div class="hero-stats">
        <div class="hero-stat"><strong>${totalCerts}+</strong> Certifications</div>
        <div class="hero-stat"><strong>${tracks.length}</strong> Tracks</div>
        <div class="hero-stat"><strong>Winter '26</strong> Updated</div>
      </div>
    </div>
  </div>

  <!-- Sticky track nav -->
  <nav class="track-nav" id="trackNav">
    ${trackNav}
  </nav>

  <!-- Certification tracks -->
  <div class="content">
    ${trackSections}
  </div>

  <div class="footer">
    <p>Last updated Winter '26 &middot; <a href="https://salesforcesamples.blogspot.com">Salesforce Certifications Guides</a></p>
  </div>

  <!-- Back to top -->
  <a href="#" id="back-top" title="Back to top" aria-label="Back to top">↑</a>

  <script>
    (function () {
      // ── Active nav highlight via IntersectionObserver ──
      var sections = document.querySelectorAll('.track-section');
      var navBtns = document.querySelectorAll('.nav-btn');

      function setActive(id) {
        navBtns.forEach(function (btn) {
          if (btn.dataset.track === id) {
            btn.classList.add('active');
          } else {
            btn.classList.remove('active');
          }
        });
      }

      if ('IntersectionObserver' in window) {
        var observer = new IntersectionObserver(function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              setActive(entry.target.id);
            }
          });
        }, { rootMargin: '-10% 0px -80% 0px', threshold: 0 });

        sections.forEach(function (s) { observer.observe(s); });
      }

      // ── Smooth scroll with offset for sticky nav ──
      navBtns.forEach(function (btn) {
        btn.addEventListener('click', function (e) {
          e.preventDefault();
          var target = document.getElementById(btn.dataset.track);
          if (!target) return;
          var navH = document.getElementById('trackNav').offsetHeight;
          var top = target.getBoundingClientRect().top + window.pageYOffset - navH - 8;
          window.scrollTo({ top: top, behavior: 'smooth' });
          setActive(btn.dataset.track);
        });
      });

      // ── Back-to-top button ──
      var backTop = document.getElementById('back-top');
      window.addEventListener('scroll', function () {
        if (window.pageYOffset > 400) {
          backTop.classList.add('visible');
        } else {
          backTop.classList.remove('visible');
        }
      }, { passive: true });
      backTop.addEventListener('click', function (e) {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    })();
  </script>

</body>
</html>`;
}

// ─── Main ─────────────────────────────────────────────────────────────────────

async function main() {
  console.log("Parsing feed.atom...");
  const pages = await parsePages();
  console.log(`  Found ${pages.size} live pages`);

  const tracks = buildTracks(pages);
  const totalCerts = tracks.reduce((sum, t) => sum + t.certs.length, 0);

  // Report any unresolved URLs
  let unresolved = 0;
  for (const t of tracks) {
    for (const c of t.certs) {
      if (c.url === "#") {
        console.warn(`  [MISSING] ${t.name} → ${c.name}`);
        unresolved++;
      }
    }
  }

  console.log(`\nTracks: ${tracks.length} | Certifications: ${totalCerts} | Unresolved: ${unresolved}`);

  const html = generateHtml(tracks, totalCerts);
  fs.writeFileSync(OUTPUT_PATH, html);

  console.log(`\nOutput saved → ${OUTPUT_PATH}`);
  console.log("\nNext steps:");
  console.log("  1. Open certifications-index.html in a browser to preview");
  console.log("  2. In Blogger → Pages → New Page → Switch to HTML mode");
  console.log("  3. Paste the full HTML content");
  console.log("  4. Set page title: 'All Salesforce Certifications 2025'");
  console.log("  5. Publish");
}

main().catch(console.error);
