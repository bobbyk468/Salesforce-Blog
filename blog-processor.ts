/**
 * Salesforce Blog Content Processor
 *
 * Reads all posts + pages from the Google Takeout feed.atom and processes
 * them through Claude using:
 * - Prompt caching  → system prompt cached after first request (~90% savings)
 * - Batches API     → async processing at 50% of standard token prices
 *
 * Output: seo-report.json  — meta descriptions + keywords for every entry
 */

import Anthropic from "@anthropic-ai/sdk";
import { MessageCreateParamsNonStreaming } from "@anthropic-ai/sdk/resources/messages/messages";
import { Request } from "@anthropic-ai/sdk/resources/messages/batches";
import * as fs from "fs";
import * as path from "path";
import { parseStringPromise } from "xml2js";

const client = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY });

const FEED_PATH = path.join(
  __dirname,
  "Takeout/Blogger/Blogs/Salesforce Certifications Guides/feed.atom"
);
const REPORT_PATH = path.join(__dirname, "seo-report.json");
const BATCH_STATE_PATH = path.join(__dirname, ".batch-state.json");

// ─── Shared blog context (cached after first call) ────────────────────────────

const BLOG_SYSTEM_PROMPT = `You are an SEO expert for the Salesforce certification blog at salesforcesamples.blogspot.com.

## Blog Context
- Blog name: Salesforce Certifications Guides
- Audience: Salesforce professionals studying for certifications (admin, developer, architect, consultant)
- Topics: Salesforce certification exam guides, study tips, domain breakdowns, practice questions
- Goal: Rank highly in Google for Salesforce certification-related searches

## Your Task
For each blog post or page you receive, return a JSON object with exactly these fields:
{
  "meta_description": "string — compelling 140–160 char summary for Google search snippets",
  "keywords": ["array", "of", "10", "targeted", "SEO", "keywords"],
  "og_description": "string — 1–2 sentence description for social sharing (200 chars max)",
  "title_suggestion": "string — SEO-optimised title if current one can be improved, else null"
}

Rules:
- meta_description must be 140–160 characters, end with a call-to-action
- keywords must include the specific certification name + 'Salesforce' + exam-intent terms
- Return ONLY valid JSON, no markdown fences, no explanation`;

// ─── Types ────────────────────────────────────────────────────────────────────

interface FeedEntry {
  id: string;
  type: "POST" | "PAGE";
  status: string;
  title: string;
  url: string;
  contentSnippet: string; // first 2000 chars of HTML-stripped content
}

interface SeoResult {
  id: string;
  title: string;
  url: string;
  type: string;
  meta_description: string;
  keywords: string[];
  og_description: string;
  title_suggestion: string | null;
}

// ─── Feed Parser ──────────────────────────────────────────────────────────────

const BLOG_BASE = "https://salesforcesamples.blogspot.com";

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

/** Extract canonical URL from entity-encoded HTML content */
function extractCanonical(encodedContent: string): string {
  const decoded = encodedContent
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#39;/g, "'");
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
    const id = e.id?.[0] ?? "";

    const rawContent = e.content?.[0]?._ ?? e.content?.[0] ?? "";

    // URL: extract from canonical link in HTML content, fall back to blogger:filename
    let url = extractCanonical(rawContent);
    if (!url) {
      const filename = e["blogger:filename"]?.[0] ?? "";
      url = filename ? `${BLOG_BASE}${filename}` : "";
    }

    // Get a text snippet from the content (first 2000 chars stripped of HTML)
    const contentSnippet = stripHtml(rawContent).slice(0, 2000);

    entries.push({
      id: id.replace(/.*\.post-/, ""),
      type: btype as "POST" | "PAGE",
      status,
      title,
      url,
      contentSnippet,
    });
  }

  return entries;
}

// ─── Batch submission ─────────────────────────────────────────────────────────

async function submitSeoBatch(entries: FeedEntry[]): Promise<string> {
  const requests: Request[] = entries.map((entry) => ({
    custom_id: entry.id,
    params: {
      model: "claude-opus-4-6",
      max_tokens: 512,
      // Prompt caching: system prompt is cached after the first request.
      // All 121 requests share the same cached system prompt → ~90% savings on input.
      cache_control: { type: "ephemeral" },
      system: BLOG_SYSTEM_PROMPT,
      messages: [
        {
          role: "user",
          content: `Title: ${entry.title}\nURL: ${entry.url}\nType: ${entry.type}\n\nContent snippet:\n${entry.contentSnippet}`,
        },
      ],
    } as MessageCreateParamsNonStreaming,
  }));

  const batch = await client.messages.batches.create({ requests });
  console.log(`\nBatch submitted: ${batch.id}`);
  console.log(`Entries: ${entries.length} | Status: ${batch.processing_status}`);
  console.log(`Estimated completion: within 1 hour`);

  // Save batch ID so you can resume polling if the process is interrupted
  fs.writeFileSync(BATCH_STATE_PATH, JSON.stringify({ batchId: batch.id, submittedAt: new Date().toISOString() }));

  return batch.id;
}

// ─── Polling ──────────────────────────────────────────────────────────────────

async function pollUntilDone(batchId: string): Promise<void> {
  console.log(`\nPolling ${batchId}...`);

  while (true) {
    const batch = await client.messages.batches.retrieve(batchId);

    if (batch.processing_status === "ended") {
      console.log(`\nDone! Succeeded: ${batch.request_counts.succeeded} | Errored: ${batch.request_counts.errored}`);
      return;
    }

    process.stdout.write(
      `\r  Status: ${batch.processing_status} — ${batch.request_counts.processing} processing, ${batch.request_counts.succeeded} done...`
    );
    await new Promise((r) => setTimeout(r, 20_000));
  }
}

// ─── Result collection ────────────────────────────────────────────────────────

async function collectResults(
  batchId: string,
  entries: FeedEntry[]
): Promise<void> {
  const entryMap = new Map(entries.map((e) => [e.id, e]));
  const report: SeoResult[] = [];
  let errors = 0;

  for await (const result of await client.messages.batches.results(batchId)) {
    const entry = entryMap.get(result.custom_id);
    if (!entry) continue;

    if (result.result.type === "succeeded") {
      const textBlock = result.result.message.content.find((b) => b.type === "text");
      const raw = textBlock?.type === "text" ? textBlock.text.trim() : "";
      try {
        const parsed = JSON.parse(raw);
        report.push({
          id: entry.id,
          title: entry.title,
          url: entry.url,
          type: entry.type,
          meta_description: parsed.meta_description ?? "",
          keywords: parsed.keywords ?? [],
          og_description: parsed.og_description ?? "",
          title_suggestion: parsed.title_suggestion ?? null,
        });
      } catch {
        console.error(`\n[${entry.title.slice(0, 50)}] JSON parse failed`);
        errors++;
      }
    } else {
      console.error(`\n[${result.custom_id}] ${result.result.type}: ${(result.result as any).error?.type ?? ""}`);
      errors++;
    }
  }

  // Sort: POSTs first, then PAGEs, both alphabetical by title
  report.sort((a, b) => {
    if (a.type !== b.type) return a.type === "POST" ? -1 : 1;
    return a.title.localeCompare(b.title);
  });

  fs.writeFileSync(REPORT_PATH, JSON.stringify(report, null, 2));
  console.log(`\nReport saved → ${REPORT_PATH}`);
  console.log(`  ${report.length} entries processed, ${errors} errors`);
}

// ─── Single-entry preview (with prompt caching) ──────────────────────────────
// Useful for quickly checking output on one entry before running the full batch.

async function previewSingle(entry: FeedEntry): Promise<void> {
  console.log(`\nPreview: "${entry.title.slice(0, 60)}..."`);

  const response = await client.messages.create({
    model: "claude-opus-4-6",
    max_tokens: 512,
    cache_control: { type: "ephemeral" },
    system: BLOG_SYSTEM_PROMPT,
    messages: [
      {
        role: "user",
        content: `Title: ${entry.title}\nURL: ${entry.url}\nType: ${entry.type}\n\nContent snippet:\n${entry.contentSnippet}`,
      },
    ],
  });

  const textBlock = response.content.find((b) => b.type === "text");
  const raw = textBlock?.type === "text" ? textBlock.text : "";

  const usage = response.usage as Anthropic.Usage & {
    cache_creation_input_tokens?: number;
    cache_read_input_tokens?: number;
  };
  console.log(`Tokens — input: ${usage.input_tokens}, output: ${usage.output_tokens}`);
  if (usage.cache_creation_input_tokens) console.log(`Cache created: ${usage.cache_creation_input_tokens}`);
  if (usage.cache_read_input_tokens) console.log(`Cache hit: ${usage.cache_read_input_tokens} tokens saved`);

  try {
    const result = JSON.parse(raw);
    console.log("\nResult:", JSON.stringify(result, null, 2));
  } catch {
    console.log("\nRaw output:", raw);
  }
}

// ─── Main ─────────────────────────────────────────────────────────────────────

async function main() {
  const args = process.argv.slice(2);
  const command = args[0] ?? "run";

  console.log("=== Salesforce Blog SEO Processor ===");

  // If a batch was already submitted, resume polling from saved state
  if (command === "poll") {
    const state = JSON.parse(fs.readFileSync(BATCH_STATE_PATH, "utf-8"));
    const entries = await parseFeed();
    await pollUntilDone(state.batchId);
    await collectResults(state.batchId, entries);
    return;
  }

  // Parse feed.atom
  const entries = await parseFeed();
  console.log(`\nParsed feed: ${entries.length} live entries`);
  console.log(`  POSTs: ${entries.filter((e) => e.type === "POST").length}`);
  console.log(`  PAGEs: ${entries.filter((e) => e.type === "PAGE").length}`);

  if (command === "preview") {
    // Quick preview on the first post
    const first = entries.find((e) => e.type === "POST")!;
    await previewSingle(first);
    return;
  }

  // Full run: submit batch → poll → collect results
  const batchId = await submitSeoBatch(entries);
  await pollUntilDone(batchId);
  await collectResults(batchId, entries);
}

main().catch(console.error);
