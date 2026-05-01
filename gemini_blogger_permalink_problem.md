# Blogger Dirty URL Problem — Need Permanent Programmatic Solution

## Platform
Google Blogger (Blogspot) — using Blogger API v3

## The Problem
Three blog posts have "dirty" URLs with auto-generated hash suffixes that Blogger appends when a slug collision occurs:

- `/2026/04/salesforce-ux-designer-certification_0970605127.html`
- `/2026/04/salesforce-communications-cloud_01452573288.html`
- `/2026/04/salesforce-business-analyst_01474954947.html`

The desired clean URLs are:
- `/2026/04/salesforce-ux-designer-certification.html`
- `/2026/04/salesforce-communications-cloud.html`
- `/2026/04/salesforce-business-analyst.html`

---

## What Has Already Been Tried (All Failed)

### Attempt 1: Revert to Draft + Republish
- Reverted the dirty post to draft status via `posts().revert()`
- Republished via `posts().publish()`
- **Result:** URL stays the same — Blogger keeps the original dirty URL

### Attempt 2: Delete + Recreate with Same Title
- Saved content from dirty post
- Deleted the post via `posts().delete()`
- Waited 10 seconds
- Created a brand new post via `posts().insert()` with the SAME title
- **Result:** Blogger still assigned a NEW dirty URL with a different hash suffix (e.g. `_0970605127` instead of `_02069968005`). The slug `salesforce-ux-designer-certification` is permanently reserved in Blogger's database, even after deletion.

### Attempt 3: Revert to Draft Only (Not Delete)
- Reverted to draft so the post is not live
- Created new post with same title
- **Result:** Same dirty URL again — Blogger's slug reservation is not release-dependent

### Attempt 4: Custom Redirects (Blogger Dashboard)
- We know this works as a workaround
- **Problem:** Requires manual entry in Blogger dashboard UI — not permanent, and not programmatic

### Attempt 5: Blogger API `url` field
- The Blogger API v3 `posts` resource has a `url` field
- This field is **read-only** — attempting to PATCH it has no effect
- The API does not expose any `permalink` or `slug` field that can be written

---

## What DOES Work (Manual Only)
In the Blogger web UI (blogger.com):
1. Edit the post
2. In the right sidebar, find "Permalink"
3. Click "Custom permalink"
4. Enter the clean slug (e.g. `salesforce-ux-designer-certification`)
5. Save

This works because Blogger allows overriding the auto-generated slug via the UI's "Custom permalink" feature. But **this feature is not exposed in the Blogger API v3**.

---

## Technical Context

### Blogger API v3 Post Object (relevant fields)
```json
{
  "id": "4060540706360373183",
  "title": "Salesforce UX Designer Certification Exam Guide",
  "url": "https://salesforcesamples.blogspot.com/2026/04/salesforce-ux-designer-certification_0970605127.html",
  "status": "LIVE",
  "content": "...(HTML content)..."
}
```
The `url` field cannot be set via API. Only `title`, `content`, `labels`, `customMetaData` are writable.

### Blogger API v3 Available Methods for Posts
- `posts.get` — retrieve a post
- `posts.list` — list posts
- `posts.insert` — create a new post (URL auto-generated from title)
- `posts.update` — full update (URL still auto-generated, cannot set)
- `posts.patch` — partial update (same limitation)
- `posts.delete` — delete a post (moves to trash)
- `posts.publish` — publish a draft
- `posts.revert` — revert published post to draft
- `posts.search` — search posts
- **No method to set custom permalink**

### Blogger API v3 Undocumented Endpoints
Are there any undocumented Blogger API v3 endpoints that allow setting a custom permalink? For example:
- A `customPermalink` field in the post body?
- A separate API call to manage permalinks?
- An internal Blogger API (different base URL) that supports this?

---

## What We Are Looking For

A **programmatic solution** (Python script using requests/API calls) that achieves one of the following:

### Option A: Set Custom Permalink via API
A way to programmatically set the custom permalink for a Blogger post — equivalent to what the Blogger UI does when you click "Custom permalink" and type a slug.

If there is an undocumented API endpoint or a hidden parameter in the Blogger API v3 that supports this, please share it.

### Option B: Force Clean Slug at Post Creation
A way to force Blogger to use a specific slug when creating a new post via `posts().insert()`, bypassing its auto-generation and de-duplication logic.

For example: is there a `customPermalink`, `slug`, or `path` parameter that can be passed to `posts().insert()`?

### Option C: Blogger Internal API
Blogger's web UI must be calling some internal API to set custom permalinks. If you know the internal API endpoint that the Blogger dashboard uses when saving a custom permalink, we could replicate that call in Python using an authenticated session (OAuth2 token we already have).

### Option D: Alternative Workaround
If none of the above is possible, suggest the cleanest workaround that:
1. Does NOT require manual Blogger dashboard interaction
2. Does NOT use Blogger custom redirects (dashboard-only)
3. Makes the clean URLs work correctly for SEO (canonical tags, user experience)

---

## Additional Context

- **Authentication:** We have a valid OAuth2 token for the Blogger API with `https://www.googleapis.com/auth/blogger` scope
- **Blog ID:** `2970751047681084253`
- **Domain:** `salesforcesamples.blogspot.com` (custom domain not yet connected)
- **Python libraries available:** `google-auth`, `google-auth-oauthlib`, `requests`, `google-api-python-client`
- **Goal:** These 3 posts need clean URLs for SEO — dirty hash suffixes look unprofessional and hurt CTR in search results
- **Scale:** This is a one-time fix for 3 specific posts, not a recurring need
