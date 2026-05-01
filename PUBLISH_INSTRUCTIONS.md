# How to Publish Everything to Blogger (Automated)

## What this does
The script `blogger_upload.py` automatically:
- Updates all 120 existing posts with new SEO-optimized HTML
- Creates 5 new pages (About, Beginner Guide, Study Time, Retake Policy, Glossary)
- Updates the certifications index page

Total time once set up: ~15 minutes unattended

---

## Step 1: Get Google API Credentials (One-Time Setup, ~5 minutes)

1. Open your browser and go to: **https://console.cloud.google.com/**

2. Click the project dropdown at the top → **"New Project"**
   - Name: `Blogger Upload` (anything works)
   - Click **Create**

3. In the search bar at top, search: **"Blogger API"**
   - Click "Blogger API v3" → Click **"Enable"**

4. Go to **APIs & Services → Credentials** (left sidebar)

5. Click **"+ Create Credentials"** → **"OAuth 2.0 Client ID"**
   - If prompted for consent screen: choose "External" → fill in App name (anything) → Save
   - Application type: **Desktop app**
   - Name: `Blogger Upload`
   - Click **Create**

6. Click the **⬇ Download** icon on the newly created credential
   - This downloads a file like `client_secret_xxxx.json`
   - **Rename it to `credentials.json`**
   - **Move it to this folder**: `/Users/brahmajikatragadda/Downloads/Salesforce Blog/`

---

## Step 2: Run the Upload Script

Open Terminal and run:

```bash
cd "/Users/brahmajikatragadda/Downloads/Salesforce Blog"
python3 blogger_upload.py
```

**What happens:**
1. Your browser opens automatically for Google sign-in
2. Sign in with **km.krishnamohan25@gmail.com** (the blog owner account)
3. Click "Allow" to grant access
4. Browser shows "The authentication flow has completed" — close it
5. Terminal shows live progress updating each post

---

## Step 3: Publish llms.txt (For AI Systems)

Blogger doesn't host arbitrary files. Options:

**Option A (easiest):** Create a Blogger page titled "llms" at URL `/p/llms.html`
with the content of `llms.txt` wrapped in `<pre>` tags.
Google/AI crawlers will find it at `/p/llms.html`.

**Option B:** Host on GitHub Pages for free:
1. Create GitHub repo: `salesforce-cert-guide`
2. Upload `llms.txt` to the repo
3. Enable GitHub Pages
4. Link from your Blogger blog

---

## Step 4: Submit to Google Search Console

1. Go to **https://search.google.com/search-console/**
2. Add property: `https://salesforcesamples.blogspot.com`
3. Verify via Google Analytics (already linked via your AdSense account)
4. Go to **Sitemaps** → Submit: `https://salesforcesamples.blogspot.com/sitemap.xml`
5. Go to **URL Inspection** → Test these URLs:
   - `https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide.html`
   - `https://salesforcesamples.blogspot.com/p/about.html`

---

## Step 5: Submit to Bing Webmaster Tools (For Perplexity AI)

Perplexity AI uses Bing's index. Getting on Bing = getting suggested by Perplexity.

1. Go to **https://www.bing.com/webmasters/**
2. Sign in with Microsoft account
3. Add site: `https://salesforcesamples.blogspot.com`
4. Submit sitemap: `https://salesforcesamples.blogspot.com/sitemap.xml`

---

## What Gets Published

| Item | Where | Status |
|---|---|---|
| 120 existing posts | Updated in-place | Auto by script |
| About page (KrishnaMohan) | `/p/about.html` | Auto by script |
| Beginner guide | `/p/salesforce-certification-for-beginners.html` | Auto by script |
| Study time guide | `/p/salesforce-certification-study-time.html` | Auto by script |
| Retake policy | `/p/salesforce-certification-retake-policy.html` | Auto by script |
| Glossary | `/p/salesforce-certification-glossary.html` | Auto by script |
| Certifications index | `/p/salesforce-certifications-guide.html` | Auto by script |
| Salary guide | Manual paste into Blogger page | See below |
| Sitemap page | Manual paste into Blogger page | See below |
| llms.txt | Manual (GitHub Pages or Blogger page) | See Step 3 |

### Manual pages (2 items):
For `salesforce-certification-salary-guide.html` and `sitemap-page.html`:
1. In Blogger: **Pages → New page**
2. Switch to HTML view (click the `< >` icon)
3. Paste everything between `<body>` and `</body>` from the file
4. Set URL: Pages → URL → type the slug
5. Publish

---

## Troubleshooting

**"Access blocked" during login:**
- In Google Cloud Console → OAuth consent screen → Add test users → Add km.krishnamohan25@gmail.com

**Rate limit error (429):**
- Run the script again — it will skip already-updated posts
- Or wait 1 hour and re-run

**Post not found (404):**
- That post may have been deleted from Blogger
- Check the `errors` output — those posts need manual creation
