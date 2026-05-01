# Cleanup Strategy for Extra 55 Pages

## What Are These 55 Pages?

1. **Archive pages** (~20 pages)
   - /2026/04/, /2026/03/, /2026/02/, etc
   - Blogger auto-generates monthly archives

2. **Feed/RSS pages** (~10 pages)
   - /feeds/posts/default
   - /feeds/posts/default?alt=atom
   - /feeds/comments/default
   - etc

3. **Label pages** (~15 pages)
   - /search/label/certifications
   - /search/label/salesforce
   - etc

4. **Old cached URLs** (~10 pages)
   - Old 2026/04/ URLs that are no longer main posts
   - Duplicates from before we deleted

## Removal Strategy (3 Steps)

### STEP 1: Block from Crawling (robots.txt)
Create robots.txt to prevent Google from crawling these pages going forward

### STEP 2: Remove from Google Index (Search Console)
Use Search Console's removal tool to request removal of old URLs

### STEP 3: Disable in Blogger (Optional)
Turn off archive and feed features in Blogger settings

---

## Implementation
