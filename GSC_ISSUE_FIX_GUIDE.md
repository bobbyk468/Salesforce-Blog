# Google Search Console Issue Fix Guide

**Last Updated:** April 20, 2026  
**Total Issues:** 102 pages  
**Critical Issues:** 65 pages

---

## 🎯 Priority 1: CRITICAL (Fix Today)

### Issue #1: Redirect Error (64 pages) 🔴

**What it means:**
- URLs that have broken redirect chains or loops
- Example: URL A redirects to URL B, which doesn't exist or loops back

**Root cause (likely):**
- Old release-dependent URLs (/p/, /2025/11/) → point to removed posts
- post_file_map.json mappings are incorrect
- Blogger post IDs changed after migration

**How to fix:**

#### Step 1: Identify the 64 problematic URLs
```
1. Go to: https://search.google.com/search-console
2. Select: salesforcesamples.blogspot.com
3. Click: Coverage (left sidebar)
4. Filter: "Redirect error"
5. Export list of 64 URLs
6. Save as: gsc_redirect_errors.csv
```

#### Step 2: Test the redirects
```bash
# For each URL from GSC, test:
curl -I https://salesforcesamples.blogspot.com/2025/11/platform-developer-i.html

# Check the response:
# - HTTP 301/302 = redirect (check destination)
# - HTTP 404 = page not found
# - HTTP 200 = page exists
```

#### Step 3: Analyze post_file_map.json
```bash
# Check if old URLs in post_file_map.json point to existing posts
# Old URLs that don't have valid mappings = redirect errors
python3 analyze_redirect_errors.py
```

#### Step 4: Fix the redirects
- Option A: Update post_file_map.json with correct Blogger post IDs
- Option B: Create 301 redirects from old URLs to new stable URLs
- Option C: Remove unmapped posts from our tracking

---

### Issue #2: Not Found (404) (1 page) 🔴

**What it means:**
- One page Google tried to access returns 404 (Not Found)

**How to fix:**

#### Step 1: Identify which page
```
1. Go to GSC → Coverage → "Not found (404)"
2. Note the URL
3. Test it: curl -I [URL]
```

#### Step 2: Check if it should exist
```
# Check if page is in your generated-pages/
ls generated-pages/ | grep [page-name]

# Check post_file_map.json
grep -i "[page-name]" post_file_map.json
```

#### Step 3: Fix it
**If page should exist:**
- Verify it was deployed to Blogger
- Check Blogger blog for the post
- Ensure post_file_map.json has correct mapping

**If page was deleted:**
- Remove URL from sitemap.xml
- Tell Google in GSC: Coverage → Mark as "Fixed"

---

## 🟡 Priority 2: MEDIUM (Fix This Week)

### Issue #3: Page with Redirect (14 pages)

**What it means:**
- Pages that redirect to another URL (expected with URL migration)

**Status:** ✅ EXPECTED - No immediate action

**What to do:**
- These are old URLs redirecting to new stable URLs
- Wait 1-2 weeks for Google to process
- Then check GSC again - count should decrease

**If still present after 2 weeks:**
- Check if redirect destination is valid
- Verify internal links point to new stable URLs instead

---

### Issue #4: Crawled - Currently Not Indexed (5 pages)

**What it means:**
- Google crawled these pages but didn't add them to index
- Possible reasons: low quality, thin content, noindex tag, soft 404

**What to do:**
1. Check if pages have good content (not thin/duplicate)
2. Check for noindex meta tag: `<meta name="robots" content="noindex">`
3. Verify pages are in sitemap.xml
4. Monitor - may index naturally over time
5. After 1 week, check GSC again

---

## ✅ Priority 3: NO ACTION (Already Correct)

### Issue #5: Blocked by robots.txt (5 pages) ✅

**Status:** EXPECTED AND CORRECT
- These are pages we intentionally blocked with robots.txt
- They will appear in GSC as "Excluded"
- This is the desired behavior

**Verification:**
```
# Verify these are pages we want to block:
# Should match: /2024/, /2025/, /202*, /*/*/, /feeds/, /search/, /admin/
```

---

### Issue #6: Alternate page with proper canonical tag (3 pages) ✅

**Status:** EXPECTED AND CORRECT
- These are duplicate pages with proper canonical tags
- Google is handling them correctly
- No action needed

---

### Issue #7: Discovered - Currently Not Indexed (10 pages) ⏳

**Status:** WAIT (Will happen naturally)
- Google found these pages but hasn't crawled them yet
- They will be crawled and indexed naturally over 1-2 weeks
- No action needed right now

**Optional action:**
- Request crawl in GSC: Coverage → select pages → Request indexing

---

## 📊 Summary Dashboard

```
Status Overview:
┌────────────────────────────────────┐
│ 🔴 CRITICAL (Fix Now)    : 65      │
│ 🟡 MEDIUM (This Week)    : 19      │
│ 🟢 NO ACTION NEEDED      : 18      │
│ TOTAL ISSUES             : 102     │
└────────────────────────────────────┘

Quick Priority List:
1. Redirect errors (64)    → FIX ASAP
2. 404 error (1)           → FIX ASAP
3. Page redirects (14)     → MONITOR
4. Crawled not indexed (5) → MONITOR
5. Blocked/Canonical (8)   → NO ACTION ✅
6. Discovered (10)         → WAIT ⏳
```

---

## 🔧 Tools Available

1. **gsc_issue_analyzer.py** - Analyze all GSC issues
2. **analyze_redirect_errors.py** - Deep dive into redirect problems
3. **fix_redirect_chain.py** - Automated redirect fixer (once we know the URLs)

---

## Next Steps

1. ✅ **TODAY:** Export GSC Coverage data (redirect errors & 404s)
2. ✅ **TODAY:** Run diagnosis on the URLs
3. ✅ **TOMORROW:** Implement fixes
4. ⏳ **NEXT WEEK:** Monitor progress in GSC
5. ⏳ **2 WEEKS:** Verify all issues resolved

---

## Questions?

- **What's a redirect error?** → Old URL redirects to broken destination
- **Why 64 pages?** → Likely from URL migration, old filenames pointing nowhere
- **How to check GSC?** → https://search.google.com/search-console/coverage
- **How long to fix?** → 64 redirects could take 1-2 hours to identify and fix

**Ready to diagnose?** Get your GSC data and we'll fix these! 🚀
