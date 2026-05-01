/**
 * SEO Optimizer — Track Overview Pages Only
 *
 * Processes just the 9 main certification-track overview pages through Claude.
 * Much faster/cheaper than the full 92-page batch — good for testing.
 *
 * Run:  npm run seo-tracks
 * Output: seo-track-pages.json
 */

import Anthropic from "@anthropic-ai/sdk";
import * as fs from "fs";
import * as path from "path";
import { parseStringPromise } from "xml2js";

const client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });

const FEED_PATH = path.join(
  __dirname,
  "Takeout/Blogger/Blogs/Salesforce Certifications Guides/feed.atom"
);
const OUTPUT_PATH = path.join(__dirname, "seo-track-pages.json");
const BLOG_URL = "https://salesforcesamples.blogspot.com";

// The 9 main track overview pages we want to optimise
const TRACK_PAGE_SLUGS = [
  "/p/salesforce-certifications-guide-all.html",
  "/p/salesforce-administrator.html",
  "/p/salesforce-developer-certifications.html",
  "/p/salesforce-consultant-certifications.html",
  "/p/salesforce-marketer-certifications.html",
  "/p/salesforce-architect-certifications.html",
  "/p/salesforce-designer-certifications.html",
  "/p/salesforce-accredited-professional.html",
  "/p/sales-professional-certifications.html",
];

const SEO_SYSTEM_PROMPT = `You are an SEO expert for the Salesforce certification blog at salesforcesamples.blogspot.com.

## Blog Context
- Blog name: Salesforce Certifications Guides
- Audience: Salesforce professionals studying for certifications (admin, developer, architect, consultant)
- Topics: Salesforce certification exam guides, study tips, domain breakdowns, practice questions
- Goal: Rank highly in Google for Salesforce certification-related searches

## Your Task
For each blog page you receive, return a JSON object with exactly these fields:
{
  "meta_description": "string — compelling 140–160 char summary for Google search snippets",
  "keywords": ["array", "of", "10", "targeted", "SEO", "keywords"],
  "og_description": "string — 1–2 sentence description for social sharing (200 chars max)",
  "title_suggestion": "string — SEO-optimised title if current one can be improved, else null",
  "h1_suggestion": "string — better H1 tag if current title is weak, else null"
}

Rules:
- meta_description must be 140–160 characters, end with a call-to-action
- keywords must include the track name + 'Salesforce' + exam-intent terms
- Return ONLY valid JSON, no markdown fences, no explanation`;

function stripHtml(html: string): string {
  return html
    .replace(/<[^>]+>/g, " ")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'").replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ").trim();
}

interface PageData {
  filename: string;
  title: string;
  url: string;
  contentSnippet: string;
}

async function loadTrackPages(): Promise<PageData[]> {
  const xml = fs.readFileSync(FEED_PATH, "utf-8");
  const parsed = await parseStringPromise(xml, { explicitArray: false });
  const entries = parsed?.feed?.entry ?? [];
  const arr = Array.isArray(entries) ? entries : [entries];

  const results: PageData[] = [];
  for (const e of arr) {
    if (e?.["blogger:type"] !== "PAGE" || e?.["blogger:status"] !== "LIVE") continue;
    const filename: string = e?.["blogger:filename"] ?? "";
    if (!TRACK_PAGE_SLUGS.includes(filename)) continue;

    const title: string = typeof e.title === "object" ? e.title?._ ?? "" : e.title ?? "";
    const rawContent = e.content?._  ?? e.content ?? "";
    const contentSnippet = stripHtml(rawContent).slice(0, 2500);
    results.push({ filename, title, url: `${BLOG_URL}${filename}`, contentSnippet });
  }
  return results;
}

interface SeoResult {
  filename: string;
  title: string;
  url: string;
  meta_description: string;
  keywords: string[];
  og_description: string;
  title_suggestion: string | null;
  h1_suggestion: string | null;
}

async function processSingle(page: PageData): Promise<SeoResult> {
  console.log(`  → ${page.title.slice(0, 60)}`);
  const response = await client.messages.create({
    model: "claude-opus-4-6",
    max_tokens: 600,
    cache_control: { type: "ephemeral" },
    system: SEO_SYSTEM_PROMPT,
    messages: [{
      role: "user",
      content: `Title: ${page.title}\nURL: ${page.url}\nType: PAGE (track overview)\n\nContent snippet:\n${page.contentSnippet}`,
    }],
  } as Parameters<typeof client.messages.create>[0]);

  const textBlock = response.content.find(b => b.type === "text");
  const raw = textBlock?.type === "text" ? textBlock.text.trim() : "{}";

  try {
    const parsed = JSON.parse(raw);
    return {
      filename: page.filename,
      title: page.title,
      url: page.url,
      meta_description: parsed.meta_description ?? "",
      keywords: parsed.keywords ?? [],
      og_description: parsed.og_description ?? "",
      title_suggestion: parsed.title_suggestion ?? null,
      h1_suggestion: parsed.h1_suggestion ?? null,
    };
  } catch {
    console.error(`    ⚠ JSON parse failed for ${page.title.slice(0, 40)}`);
    return { filename: page.filename, title: page.title, url: page.url,
      meta_description: "", keywords: [], og_description: "",
      title_suggestion: null, h1_suggestion: null };
  }
}

async function main() {
  console.log("=== SEO Track Pages Processor ===\n");

  const pages = await loadTrackPages();
  if (pages.length === 0) {
    console.error("No matching track pages found in feed.atom. Check TRACK_PAGE_SLUGS.");
    process.exit(1);
  }
  console.log(`Found ${pages.length} track overview pages:\n`);
  pages.forEach(p => console.log(`  • ${p.filename}`));
  console.log("\nProcessing with Claude (prompt caching enabled)...\n");

  const results: SeoResult[] = [];
  for (const page of pages) {
    const result = await processSingle(page);
    results.push(result);

    // Small delay to stay within rate limits
    await new Promise(r => setTimeout(r, 500));
  }

  fs.writeFileSync(OUTPUT_PATH, JSON.stringify(results, null, 2));

  console.log(`\n✓ Done! ${results.length} pages processed.`);
  console.log(`  Output → ${OUTPUT_PATH}\n`);
  console.log("═══════════════════════════════════════════════");
  console.log("SEO RECOMMENDATIONS SUMMARY");
  console.log("═══════════════════════════════════════════════");
  for (const r of results) {
    console.log(`\n▸ ${r.title}`);
    console.log(`  URL: ${r.url}`);
    if (r.title_suggestion) console.log(`  Title → ${r.title_suggestion}`);
    if (r.h1_suggestion)    console.log(`  H1    → ${r.h1_suggestion}`);
    console.log(`  Meta  → ${r.meta_description}`);
    console.log(`  Keys  → ${r.keywords.slice(0, 5).join(", ")}…`);
  }
  console.log("\n═══════════════════════════════════════════════");
  console.log(`Full details in ${OUTPUT_PATH}`);
}

main().catch(console.error);
