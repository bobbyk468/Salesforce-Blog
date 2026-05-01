# Code review: blog audit and SEO automation scripts

This document summarizes a local run and code review of `analyze_blog_pages.py`, `auto_inject_internal_links.py`, and `manage_outreach.py`, including how it compares to suggestions from an earlier Gemini chat.

## Environment (macOS / Homebrew Python)

- System Python blocked `pip install` (PEP 668). A project virtualenv works:

  ```bash
  cd "/Users/brahmajikatragadda/Downloads/Salesforce Blog"
  python3 -m venv .venv
  .venv/bin/pip install requests beautifulsoup4
  .venv/bin/python analyze_blog_pages.py
  ```

- Consider adding `.venv/` to `.gitignore` if you version-control this folder.

## `analyze_blog_pages.py`

### What works well

- Sitemap URL discovery matches Blogger’s flat `urlset` (no sitemap index indirection for this site).
- Concurrent link checks (`ThreadPoolExecutor`, 20 workers) are appropriate for I/O-bound HTTP work.
- HEAD with GET fallback on `status >= 400` is a reasonable balance of speed and accuracy.

### Limits of the “relevance” check

- It is **keyword overlap**, not semantic relevance. Short titles, heavy sidebar/footer text in `main`/`body`, or important ideas expressed with synonyms can skew results.
- Stopwords are minimal; words like `which`, `first` are scored like content terms (see sample report: “which”, “first” inflate keyword lists).
- `<title>` often includes branding (“– Spring ’26”); those tokens are counted against the body.

**Use the relevance section as a coarse QA signal, not a definitive editorial judgment.**

### Link checking caveats

- Only `http(s)` and root-relative `href` values are checked; `javascript:`, `mailto:`, `#fragments`-only, and scheme-relative URLs are skipped or partially handled.
- Many sites rate-limit or block automated requests; transient failures may show as `Timeout / Invalid` (status `0`).
- A successful status does not prove the target still matches editorial intent (redirects to generic pages, etc.).

### Small fixes applied in your copy

- Removed unused `import time`.
- Safer title extraction via `soup.title.get_text(strip=True)` when `<title>` has nested markup.
- Broken-link lines now report `HTTP <code>` without incorrectly labeling every error as “Not Found”.

### Sample run (`MAX_PAGES_TO_CHECK = 5`)

- Report written to `BLOG_AUDIT_REPORT.md`.
- **Broken link found:** on the Architect certification paths page, `https://trailhead.salesforce.com/credentials/architect` returned **HTTP 404** (worth updating to the current Trailhead credentials URL).
- Other four pages in the sample had no failing link checks in that run.

### Full-site audit

- Set `MAX_PAGES_TO_CHECK = None` in `analyze_blog_pages.py` to process every sitemap URL. Expect a long run and many outbound HTTP requests; run off-peak if you want to be polite to third-party hosts.

## `auto_inject_internal_links.py`

### Relative to Gemini’s notes

- **`shutil` import:** Already at module top; no inline import in the backup loop.
- **Bare `except`:** Replaced with `except Exception` and a clearer warning message when `HTMLParser` hits malformed or unusual markup.

## `manage_outreach.py`

### Relative to Gemini’s notes

- **Date parsing:** `show_status()` and `show_follow_ups()` already wrap `strptime` in `try`/`except ValueError` with sensible fallbacks. No further change was required; the diff snippet in the Gemini message that mixed in stray `DictReader` lines would have been incorrect if applied literally.

## Summary

Your automation direction is sound. The blog audit script is useful for **sitemap-driven coverage** and **HTTP-level link health**, with a **heuristic** relevance column. For a full crawl, use `MAX_PAGES_TO_CHECK = None` inside a venv; fix or verify any URLs flagged in `BLOG_AUDIT_REPORT.md` (starting with the Trailhead 404 found in the smoke test).
