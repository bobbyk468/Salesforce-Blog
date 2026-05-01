# SEO audit remediation: start → implementation → pending

This document records the blog technical SEO work that began with a sitemap-based Python audit, continued with a Gemini-style prioritized review, and ended with automated fixes in this repo. Use it as a handoff for “what changed” and “what is left.”

---

## 1. Where we started

- **Goal:** Assess all live blog URLs from the sitemap for (a) crude title/body keyword overlap and (b) outbound link HTTP health; capture broken links and thin or misaligned pages.
- **Existing asset:** `analyze_blog_pages.py` — fetches `https://salesforcesamples.blogspot.com/sitemap.xml`, parses each page, scores relevance with a keyword heuristic, and checks links with `HEAD` + `GET` fallback.
- **First runs:** Sample runs (`--limit` / default 5) and a **full crawl** of **181** sitemap URLs, producing `BLOG_AUDIT_REPORT.md` and a Gemini handoff bundle `GEMINI_REVIEW_PACKAGE.md`.
- **Main findings (high level):**
  - Many **Trailhead** links used old or hyphenated `/credentials/...` paths that return **404**.
  - Some **internal** URLs were wrong on the live site (legacy `/p/...`, or malformed paths like `…/04/…` missing `2026`).
  - Two **November 2025** posts were flagged as **thin / title–URL misaligned** (“low relevance” in the heuristic); Spring ’26 guides were the intended canonical content.
  - **Twitter/X** `intent/tweet` URLs often fail automated checks (400/timeout) — treated as **false positives** for crawlers, not necessarily broken for users.

Related notes from the same period: `CODE_REVIEW_BLOG_SCRIPTS.md` (script limits and how to run in a venv).

---

## 2. What we implemented

### 2.1 Bulk link repair on static HTML

- **New script:** `apply_seo_audit_link_fixes.py`
  - Walks **`generated-pages/*.html`** (skips `*.backup`).
  - Applies a **replacement map**: malformed Blogger base paths, legacy `/p/...` URLs from the audit, and **Trailhead** URL rewrites to slugs that return HTTP 200 where verified.
  - Sorts replacements **longest key first** to reduce risk of partial substring collisions.
  - **Last recorded run:** 73 files updated, 93 substring replacements (exact counts will change if you re-run after regenerating HTML).

### 2.2 Thin / legacy post targets (same mapping in two places)

- **Updated:** `fix_old_url_links.py` — `OLD_TO_NEW` so generated HTML no longer points at the thin 2025 URLs for:
  - `…/2025/11/complete-salesforce-administrator.html` → `…/2026/04/salesforce-administrator-certification.html`
  - `…/2025/11/salesforce-marketing-cloud-cpq.html` → `…/2026/04/marketing-cloud-email-specialist.html`
- **Updated:** `fix_old_posts_redirect.py` — **same** `OLD_TO_NEW` entries so the Blogger API script can replace the **live** post bodies with redirect HTML (`window.location.replace(...)` + fallback link) for those URLs.

### 2.3 Audit script ergonomics

- **Updated:** `analyze_blog_pages.py` — **argparse**:
  - `--all` — every sitemap URL
  - `--limit N` — cap at N pages
  - Default without flags: quick sample (**5** pages)

### 2.4 Earlier small code hygiene (same initiative)

- `analyze_blog_pages.py`: safer `<title>` extraction, clearer broken-link labels, removed unused import.
- `auto_inject_internal_links.py`: `except Exception` instead of bare `except` around HTML parsing.

---

## 3. What changed (file-level summary)

| Artifact / file | Role |
|-----------------|------|
| `apply_seo_audit_link_fixes.py` | **New** — apply audit-driven URL replacements to `generated-pages/`. |
| `fix_old_url_links.py` | **Changed** — Spring ’26 targets for two thin 2025 URLs. |
| `fix_old_posts_redirect.py` | **Changed** — same targets for live Blogger redirects. |
| `analyze_blog_pages.py` | **Changed** — CLI flags; minor robustness/report wording. |
| `auto_inject_internal_links.py` | **Changed** — narrower exception handling. |
| `generated-pages/*.html` | **Changed** — bulk replacements when `apply_seo_audit_link_fixes.py` was run (re-run after any full HTML regen if needed). |
| `BLOG_AUDIT_REPORT.md` | **Regenerated** by `analyze_blog_pages.py` (not hand-edited). |
| `GEMINI_REVIEW_PACKAGE.md` | **Generated** once for external LLM review (prompt + summary + full report). |
| `CODE_REVIEW_BLOG_SCRIPTS.md` | **Added** — environment and script caveats. |

---

## 4. What is pending

Do these in order for a clean live site:

1. **Blogger API redirects** — Run `python3 fix_old_posts_redirect.py` (valid `token.json` / `credentials.json`) so the two **2025/11** posts still on Blogger serve redirect HTML to the Spring ’26 URLs.
2. **Publish HTML** — Deploy the current **`generated-pages/`** (or your usual upload path) so Trailhead and internal fixes are on the live blog.
3. **Re-audit** — From repo root with venv:  
   `.venv/bin/python analyze_blog_pages.py --all`  
   Compare the new `BLOG_AUDIT_REPORT.md` to the previous run; expect far fewer Trailhead/internal 404s.
4. **Refine Trailhead fallbacks** — Several Accredited Professional (and similar) links were pointed at **`/credentials/accreditedprofessionaloverview`** when no stable credential slug was confirmed. Replace those with exact credential URLs when you verify them on Trailhead.
5. **Engagement Administrator link** — `marketingcloudengagementadministrator` was mapped to **`marketingcloudadministrator`** to clear 404s; confirm this matches the cert you intend to cite or swap to the correct page if Salesforce publishes a distinct slug.
6. **Twitter intent URLs** — Optionally teach `analyze_blog_pages.py` to skip `twitter.com/intent/` so reports are less noisy; functionally they are often fine in-browser.
7. **Optional consistency** — Some internal links still use alternate admin post URLs (e.g. `salesforce-administrator-certification_01497251454.html` vs `salesforce-administrator-certification.html`). Both may be valid; normalize only if you want a single canonical URL everywhere.
8. **Regeneration workflow** — If you rebuild HTML from templates, **re-run** `apply_seo_audit_link_fixes.py` (or merge the same rules into the generator) so fixes are not lost.

---

## 5. Quick commands

```bash
cd "/Users/brahmajikatragadda/Downloads/Salesforce Blog"

# Repair generated HTML after audit/regen
python3 apply_seo_audit_link_fixes.py

# Full link + relevance audit (use project venv if system Python blocks pip)
.venv/bin/python analyze_blog_pages.py --all

# Live Blogger redirects for OLD_TO_NEW entries
python3 fix_old_posts_redirect.py
```

---

*Last aligned with repo state: remediation scripts and redirect map updates described above; live Blogger and a fresh `--all` audit are the remaining verification steps.*
