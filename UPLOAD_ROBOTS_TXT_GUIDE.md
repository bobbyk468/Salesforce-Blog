# Upload robots.txt to Blogger - Step by Step Guide

## Status
✅ robots.txt content is ready to upload  
📋 Follow the steps below to complete the upload

---

## Step-by-Step Instructions

### Step 1: Go to Blogger Settings
1. Open https://www.blogger.com/ in your browser
2. Sign in with your Google account (if not already logged in)
3. Click on your blog: **"Salesforce Certifications Guides"**

### Step 2: Navigate to Search Preferences
1. In the left sidebar, click **Settings**
2. Scroll down and find **"Search preferences"** section
3. Look for the **"Custom robots.txt"** area (might be under "Crawlers and Indexing")

### Step 3: Edit Custom robots.txt
1. Click the **Edit** button next to "Custom robots.txt"
2. A text area will appear with a cursor

### Step 4: Copy robots.txt Content
The complete robots.txt content to paste is:

```
# Robots.txt for salesforcesamples.blogspot.com
# Purpose: Block archive, feed, and label pages to keep index clean
# Allow only direct certification and guide pages

User-agent: *

# Allow our main content
Allow: /certifications/
Allow: /pages/
Allow: /index.html
Allow: /sitemap.xml

# Block archive pages (monthly archives)
Disallow: /*/
Disallow: /201*/
Disallow: /202*/

# Block feed/RSS pages
Disallow: /feeds/
Disallow: /feed.xml

# Block search/label pages
Disallow: /search/

# Block Blogger admin pages
Disallow: /admin/
Disallow: /blogger-admin/

# Allow Googlebot to crawl everything (Google will respect sitemap anyway)
User-agent: Googlebot
Allow: /

# Crawl delay
Crawl-delay: 1
```

### Step 5: Paste into Blogger
1. Select all the text above (Ctrl+A / Cmd+A)
2. Copy it (Ctrl+C / Cmd+C)
3. Click inside the Blogger text area
4. Paste the content (Ctrl+V / Cmd+V)

### Step 6: Save
1. Click the **Save** button
2. You should see a confirmation message: "Settings saved"
3. ✅ Upload complete!

---

## What This Does

**Allowed (Will be indexed):**
- `/certifications/*` - All certification pages
- `/pages/*` - All guide pages
- `/index.html` - Home page
- `/sitemap.xml` - Sitemap

**Blocked (Won't be indexed):**
- `/**/` - Monthly archives (Dec 2025, Jan 2026, etc.)
- `/2025/`, `/2024/`, `/2023/` - Old yearly archives
- `/2026/`, etc. - Future yearly archives
- `/feeds/` - RSS/Atom feeds
- `/feed.xml` - Feed file
- `/search/` - Search results pages
- `/admin/`, `/blogger-admin/` - Admin pages

**Special:** Googlebot is allowed to crawl everything (Google respects sitemap anyway)

---

## Timeline

After uploading, Google will take **1-2 weeks** to:
1. **Days 0-1:** No change (cached pages still indexed)
2. **Days 3-4:** Slight decrease in indexed count
3. **Days 7-10:** Significant exclusion begins
4. **Days 10-14:** Complete cleanup (126 indexed, 30 excluded)

---

## Monitor Progress

Once uploaded, track the cleanup progress:

```bash
# Check current status
python3 monitor_robots_txt_cleanup.py --status

# Log weekly checks (run once per week)
python3 monitor_robots_txt_cleanup.py --log [indexed_count] [excluded_count]
```

Example:
```bash
python3 monitor_robots_txt_cleanup.py --log 155 31
```

---

## Troubleshooting

### Q: I don't see "Custom robots.txt" in Settings
**A:** It might be under a different name like:
- "Crawlers and Indexing" → "Custom robots.txt"
- "Search preferences" → scroll down to find it
- If still not found, check Blogger's help: https://support.google.com/blogger/answer/2506946

### Q: The text area won't save
**A:** 
- Try refreshing the page and retrying
- Check that you're signed in with the correct account
- Clear browser cache and try again
- Use a different browser (Chrome, Firefox, Safari)

### Q: When will Google exclude these pages?
**A:** Google respects robots.txt but takes time to re-crawl and process:
- Usually 1-2 weeks for complete exclusion
- You can see progress in Google Search Console → Coverage

---

## File Locations

The following files are ready for use:

- `robots.txt` - The robots.txt file to upload (already created)
- `robots_txt_to_upload.txt` - Copy-paste friendly version
- `monitor_robots_txt_cleanup.py` - Monitor progress script
- `robots_cleanup_tracking.json` - Tracks cleanup progress

---

## Next Steps After Upload

1. ✅ Upload robots.txt to Blogger (this guide)
2. ⏳ Wait 1-2 weeks for Google to exclude blocked pages
3. 📊 Monitor progress weekly using the monitoring script
4. ✅ Verify results in Google Search Console

---

## Questions?

If you encounter any issues:
1. Check the Blogger help: https://support.google.com/blogger
2. Verify robots.txt is correctly formatted
3. Check that you're signed in to the correct Google account
