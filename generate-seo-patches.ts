/**
 * Salesforce Blog SEO Patch Generator
 *
 * Reads feed.atom + seo-report.json and generates a Blogger-ready <head>
 * HTML block for every published post/page, with:
 *  - Optimised <meta name="description"> (from Claude-generated seo-report)
 *  - <meta name="keywords"> (from seo-report)
 *  - <link rel="canonical">
 *  - Open Graph tags (og:title, og:description, og:url, og:type, og:image, og:site_name)
 *  - Twitter card meta
 *  - Article JSON-LD schema (with dateModified = today)
 *  - BreadcrumbList JSON-LD schema (Home → All Certs → This Page)
 *
 * Usage:
 *   1. npm run start          → generates seo-report.json (runs Batches API, ~1 hr)
 *   2. npm run generate-seo-patches → generates seo-patches/ folder
 *
 * Each seo-patches/<slug>.html contains ONLY the <head> block to paste into
 * Blogger's "Edit HTML" → Theme → head section for that specific page.
 *
 * A summary file seo-patches/00-summary.md is also generated.
 *
 * Run: npx tsx generate-seo-patches.ts
 */

import * as fs from "fs";
import * as path from "path";
import { parseStringPromise } from "xml2js";

const FEED_PATH = path.join(
  __dirname,
  "Takeout/Blogger/Blogs/Salesforce Certifications Guides/feed.atom"
);
const SEO_REPORT_PATH = path.join(__dirname, "seo-report.json");
const OUTPUT_DIR = path.join(__dirname, "seo-patches");

const BLOG_NAME = "Salesforce Certifications Guides";
const BLOG_URL = "https://salesforcesamples.blogspot.com";
const ALL_CERTS_URL = `${BLOG_URL}/p/salesforce-certifications-guide.html`;
const DATE_MODIFIED = "2026-03-09";
const DEFAULT_OG_IMAGE = `${BLOG_URL}/images/sf-certifications-og.png`;

// ─── Types ─────────────────────────────────────────────────────────────────────

interface FeedEntry {
  id: string;
  type: "POST" | "PAGE";
  title: string;
  url: string;
  published: string;
  existingMetaDesc: string; // from blogger:metaDescription in feed
  contentSnippet: string;
}

interface SeoResult {
  id: string;
  title: string;
  url: string;
  meta_description: string;
  keywords: string[];
  og_description: string;
  title_suggestion: string | null;
}

// ─── Helpers ───────────────────────────────────────────────────────────────────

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

/** Convert a page title or URL segment to a filesystem-safe slug */
function toSlug(title: string): string {
  return title
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}

/** Derive a fallback meta description — prefer existing feed meta, else generate from content */
function fallbackDescription(title: string, existingMeta: string, snippet: string): string {
  if (existingMeta && existingMeta.length >= 80) return existingMeta.slice(0, 160);
  // Build a generic one from the content snippet
  const clean = snippet.replace(/\s+/g, " ").trim();
  const certName = title.replace(/Exam Guide.*|Certification Exam.*|Study Guide.*/i, "").trim();
  return `Master the ${certName} exam with our complete guide. Covers all domains, sample questions, study tips and Winter '26 updates.`.slice(0, 160);
}

/** Escape a string for use inside a JSON-LD string value */
function jsonStr(s: string): string {
  return s.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
}

// ─── Feed Parser ───────────────────────────────────────────────────────────────

/** Decode common HTML entities in the entity-encoded feed content */
function decodeEntities(s: string): string {
  return s
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'").replace(/&apos;/g, "'");
}

/** Extract the canonical URL from HTML-encoded page content */
function extractCanonical(encodedContent: string): string {
  // The content is HTML-entity encoded; find the canonical link
  // Pattern: &lt;link rel="canonical" href="..."&gt; (or single-quoted)
  const decoded = decodeEntities(encodedContent);
  const m = decoded.match(/<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']+)["']/i)
         ?? decoded.match(/<link[^>]+href=["']([^"']+)["'][^>]+rel=["']canonical["']/i);
  return m?.[1] ?? "";
}

async function parseFeed(): Promise<FeedEntry[]> {
  const xml = fs.readFileSync(FEED_PATH, "utf-8");
  const parsed = await parseStringPromise(xml, { explicitArray: true });

  const entries: FeedEntry[] = [];
  const rawEntries = parsed?.feed?.entry ?? [];

  for (const e of rawEntries) {
    const btype = e["blogger:type"]?.[0] ?? "";
    const status = e["blogger:status"]?.[0] ?? "";
    if (!["POST", "PAGE"].includes(btype)) continue;
    if (status !== "LIVE") continue;

    const title = e.title?.[0]?._ ?? e.title?.[0] ?? "";
    const id = (e.id?.[0] ?? "").replace(/.*\.post-/, "");
    const published = (e.published?.[0] ?? "2026-01-01T00:00:00Z").split("T")[0];

    const rawContent = e.content?.[0]?._ ?? e.content?.[0] ?? "";

    // URL: prefer canonical extracted from page content; fall back to blogger:filename
    let url = extractCanonical(rawContent);
    if (!url) {
      const filename = e["blogger:filename"]?.[0] ?? "";
      url = filename ? `${BLOG_URL}${filename}` : "";
    }
    if (!url) continue;

    const existingMetaDesc = e["blogger:metaDescription"]?.[0] ?? "";
    const contentSnippet = stripHtml(rawContent).slice(0, 1500);

    entries.push({ id, type: btype as "POST" | "PAGE", title, url, published, existingMetaDesc, contentSnippet });
  }

  return entries;
}

// ─── SEO Report loader ─────────────────────────────────────────────────────────

function loadSeoReport(): Map<string, SeoResult> {
  const map = new Map<string, SeoResult>();
  if (!fs.existsSync(SEO_REPORT_PATH)) {
    console.warn("⚠️  seo-report.json not found — run 'npm run start' first to generate AI meta descriptions.");
    console.warn("   Continuing with auto-generated fallback descriptions.\n");
    return map;
  }
  const results: SeoResult[] = JSON.parse(fs.readFileSync(SEO_REPORT_PATH, "utf-8"));
  for (const r of results) {
    map.set(r.id, r);
    map.set(r.url, r); // also index by URL for easy lookup
  }
  console.log(`✓ Loaded ${results.length} entries from seo-report.json`);
  return map;
}

// ─── Head HTML Generator ───────────────────────────────────────────────────────

function buildHeadHtml(entry: FeedEntry, seo: SeoResult | undefined): string {
  const title = seo?.title_suggestion ?? entry.title;
  const metaDesc = (seo?.meta_description ?? fallbackDescription(entry.title, entry.existingMetaDesc, entry.contentSnippet)).slice(0, 160);
  const ogDesc = (seo?.og_description ?? metaDesc).slice(0, 200);
  const keywords = (seo?.keywords ?? []).join(", ");
  const pageUrl = entry.url;

  // BreadcrumbList: Home → All Certs → This Page
  const breadcrumb = JSON.stringify([
    { "@type": "ListItem", "position": 1, "name": "Home", "item": BLOG_URL },
    { "@type": "ListItem", "position": 2, "name": "All Certifications", "item": ALL_CERTS_URL },
    { "@type": "ListItem", "position": 3, "name": entry.title, "item": pageUrl },
  ]);

  // Article schema
  const articleSchema = {
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": jsonStr(title),
    "description": jsonStr(metaDesc),
    "datePublished": entry.published.split("T")[0],
    "dateModified": DATE_MODIFIED,
    "mainEntityOfPage": { "@type": "WebPage", "@id": pageUrl },
    "author": { "@type": "Organization", "name": BLOG_NAME },
    "publisher": { "@type": "Organization", "name": BLOG_NAME, "url": BLOG_URL },
  };

  const breadcrumbSchema = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": JSON.parse(breadcrumb),
  };

  return `<!-- ═══════════════════════════════════════════════════
  SEO HEAD PATCH for: ${entry.title}
  URL: ${pageUrl}
  Generated: ${DATE_MODIFIED}
  Paste this into Blogger: Theme → Edit HTML → inside <head>
═══════════════════════════════════════════════════ -->

  <!-- Primary Meta -->
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="${metaDesc.replace(/"/g, "&quot;")}">
${keywords ? `  <meta name="keywords" content="${keywords.replace(/"/g, "&quot;")}">` : ""}
  <meta name="author" content="${BLOG_NAME}">
  <link rel="canonical" href="${pageUrl}">

  <!-- Open Graph -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="${BLOG_NAME}">
  <meta property="og:title" content="${title.replace(/"/g, "&quot;")}">
  <meta property="og:description" content="${ogDesc.replace(/"/g, "&quot;")}">
  <meta property="og:url" content="${pageUrl}">
  <meta property="og:image" content="${DEFAULT_OG_IMAGE}">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${title.replace(/"/g, "&quot;")}">
  <meta name="twitter:description" content="${ogDesc.replace(/"/g, "&quot;")}">
  <meta name="twitter:image" content="${DEFAULT_OG_IMAGE}">

  <!-- Structured Data: Article + BreadcrumbList -->
  <script type="application/ld+json">
  [
    ${JSON.stringify(articleSchema, null, 2).replace(/^/gm, "    ").trim()},
    ${JSON.stringify(breadcrumbSchema, null, 2).replace(/^/gm, "    ").trim()}
  ]
  </script>

<!-- ═══════════════════════════════════════════════════ End SEO Patch ═══ -->`;
}

// ─── Main ──────────────────────────────────────────────────────────────────────

async function main() {
  console.log("🔍 Salesforce Blog SEO Patch Generator\n");

  // Ensure output dir exists
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });

  // Load feed
  console.log("📖 Parsing feed.atom...");
  const entries = await parseFeed();
  console.log(`   Found ${entries.length} live posts/pages\n`);

  // Load seo-report (optional)
  const seoMap = loadSeoReport();

  // Generate patches
  const summaryRows: string[] = [
    `# SEO Patch Summary`,
    `Generated: ${DATE_MODIFIED} | Pages: ${entries.length}`,
    ``,
    `## How to Apply`,
    `1. Open a page in Blogger → Theme → Edit HTML`,
    `2. Find the existing <head> section`,
    `3. Replace / insert the tags from the matching patch file`,
    `4. Save — no JavaScript changes needed, just the <head> meta tags and JSON-LD`,
    ``,
    `## Pages`,
    `| # | Title | URL | Has AI Description | Patch File |`,
    `|---|-------|-----|-------------------|------------|`,
  ];

  let count = 0;
  for (const entry of entries) {
    count++;
    const seo = seoMap.get(entry.id) ?? seoMap.get(entry.url);
    const slug = toSlug(entry.title);
    const patchFile = `${String(count).padStart(3, "0")}-${slug}.html`;
    const patchPath = path.join(OUTPUT_DIR, patchFile);

    const html = buildHeadHtml(entry, seo);
    fs.writeFileSync(patchPath, html, "utf-8");

    const hasAI = seo ? "✅" : "⚠️  fallback";
    const shortUrl = entry.url.replace("https://salesforcesamples.blogspot.com", "");
    summaryRows.push(`| ${count} | ${entry.title.slice(0, 60)} | [link](${entry.url}) | ${hasAI} | \`${patchFile}\` |`);

    process.stdout.write(`  ✓ [${count}/${entries.length}] ${entry.title.slice(0, 65)}\n`);
  }

  // Write summary
  const summaryPath = path.join(OUTPUT_DIR, "00-summary.md");
  fs.writeFileSync(summaryPath, summaryRows.join("\n"), "utf-8");

  console.log(`\n✅ Done!`);
  console.log(`   ${count} patch files → ${OUTPUT_DIR}/`);
  console.log(`   Summary → ${summaryPath}`);
  console.log(`\n💡 Next steps:`);
  console.log(`   1. Open each .html file in seo-patches/`);
  console.log(`   2. Copy the content into Blogger's "Edit HTML" <head> section for that page`);
  console.log(`   3. Or run 'npm run start' first to generate AI meta descriptions in seo-report.json\n`);
}

main().catch((err) => {
  console.error("Error:", err);
  process.exit(1);
});
