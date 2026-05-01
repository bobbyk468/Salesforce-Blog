#!/usr/bin/env python3
"""
Fix broken links and SEO issues in all local HTML files, then re-push to Blogger.

Fixes applied:
1. Broken /2026/04/ post URLs (wrong slugs → correct live slugs)
2. Broken social share URLs (pages whose canonical moved)
3. Broken og:image URLs (3 pages with 404 images)
4. Duplicate meta description: remove <meta name="description"> from SEO hidden div injection
"""

import re
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"

# ─── URL replacements ────────────────────────────────────────────────────────
# Each entry: (old_fragment, new_fragment)
# Applied as plain string replacement across all HTML files (both literal and URL-encoded).
URL_FIXES = [
    # 1. Admin certification exam guide (missing _01497251454 suffix)
    (
        "salesforcesamples.blogspot.com/2026/04/salesforce-administrator-certification.html",
        "salesforcesamples.blogspot.com/2026/04/salesforce-administrator-certification_01497251454.html",
    ),
    # 2. MC Admin: wrong year/month path
    (
        "salesforcesamples.blogspot.com/2026/04/marketing-cloud-administrator.html",
        "salesforcesamples.blogspot.com/2025/11/marketing-cloud-administrator.html",
    ),
    # 3. MC Email Specialist: old slug
    (
        "salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud-email.html",
        "salesforcesamples.blogspot.com/2026/04/marketing-cloud-email-specialist.html",
    ),
    # 4. MC Engagement Foundations: old slug (literal links AND social share self-links)
    (
        "salesforcesamples.blogspot.com/2026/04/marketing-cloud-engagement-foundations.html",
        "salesforcesamples.blogspot.com/2026/04/salesforce-marketing-cloud-engagement_01395526628.html",
    ),
    # 5. Platform App Builder: old slug with wrong suffix
    (
        "salesforcesamples.blogspot.com/2026/04/platform-app-builder-certification-exam_0214125437.html",
        "salesforcesamples.blogspot.com/2026/04/salesforce-platform-app-builder_02133027066.html",
    ),
    # 6. AI Specialist: old slug
    (
        "salesforcesamples.blogspot.com/2026/04/ai-specialist-certification-exam-guide_01791385664.html",
        "salesforcesamples.blogspot.com/2025/11/ai-specialist-certification-2025.html",
    ),
    # 7. CPQ Specialist: old slug
    (
        "salesforcesamples.blogspot.com/2026/04/cpq-specialist-certification-exam-guide_0473566662.html",
        "salesforcesamples.blogspot.com/2025/11/cpq-specialist-certification-2025.html",
    ),
    # 8. Slack Admin: deleted post → admin certifications hub
    (
        "salesforcesamples.blogspot.com/2026/04/slack-administrator-certification-exam.html",
        "salesforcesamples.blogspot.com/2026/04/salesforce-administrator-certifications_0819872810.html",
    ),
    # 9. Platform Foundations: social share self-links → correct canonical
    (
        "salesforcesamples.blogspot.com/2026/04/salesforce-platform-foundations.html",
        "salesforcesamples.blogspot.com/2026/04/salesforce-platform-app-builder_02133027066.html",
    ),
]

# ─── og:image 404 fixes ──────────────────────────────────────────────────────
DEFAULT_OG_IMAGE = "https://salesforcesamples.blogspot.com/img/sf-certifications-guide-og.png"
IMAGE_FIXES = [
    "https://salesforcesamples.blogspot.com/images/mulesoft-integration-foundations-og.png",
    "https://salesforcesamples.blogspot.com/img/platform-foundations-cert-guide.jpg",
    "https://salesforcesamples.blogspot.com/img/ai-associate-cert-guide.jpg",
]


def url_encode_path(fragment: str) -> str:
    """Encode URL fragment the way browsers encode it in social share query strings."""
    return fragment.replace(":", "%3A").replace("/", "%2F")


def fix_content(content: str) -> tuple[str, list[str]]:
    """Apply all fixes to HTML content. Returns (new_content, list_of_changes)."""
    changes = []

    # 1. URL replacements (literal + URL-encoded social share versions)
    for old, new in URL_FIXES:
        if old in content:
            content = content.replace(old, new)
            changes.append(f"URL: .../{old.split('/')[-1]} → .../{new.split('/')[-1]}")
        old_enc = url_encode_path(old)
        new_enc = url_encode_path(new)
        if old_enc in content:
            content = content.replace(old_enc, new_enc)
            changes.append(f"URL-encoded: .../{old.split('/')[-1]}")

    # 2. og:image 404 fixes
    for bad_img in IMAGE_FIXES:
        if bad_img in content:
            content = content.replace(bad_img, DEFAULT_OG_IMAGE)
            changes.append(f"og:image: {bad_img.split('/')[-1]} → default")

    return content, changes


def fix_all_files():
    files = sorted(f for f in BLOG_DIR.glob("*.html") if not f.name.endswith(".backup"))
    changed_files = []
    total_changes = 0

    for fpath in files:
        original = fpath.read_text(encoding="utf-8")
        fixed, changes = fix_content(original)
        if changes:
            fpath.write_text(fixed, encoding="utf-8")
            changed_files.append(fpath)
            total_changes += len(changes)
            print(f"  ✏️  {fpath.name}")
            for c in changes:
                print(f"      {c}")

    print(f"\nFixed {len(changed_files)} files ({total_changes} replacements)")
    return changed_files


# ─── Fix push_all_generated.py: remove meta description from SEO injection ───
def fix_push_script():
    push_script = ROOT_DIR / "push_all_generated.py"
    content = push_script.read_text(encoding="utf-8")

    # Remove the meta description block from extract_seo_head_tags
    old_block = '''    # meta description
    m = re.search(r\'<meta\\\\s+name="description"\\\\s+content="([^"]*)"[^>]*/?>'\',
                  content, re.I)
    if m:
        tags.append(m.group(0))

    # OG meta tags'''

    # Try the actual pattern as it appears in the file
    # Look for the meta description section using a simpler marker
    if '# meta description' in content and 'tags.append(m.group(0))' in content:
        # Use regex to remove the meta description block
        pattern = (
            r'    # meta description\n'
            r'    m = re\.search\(.*?\n'
            r'.*?content, re\.I\)\n'
            r'    if m:\n'
            r'        tags\.append\(m\.group\(0\)\)\n'
            r'\n'
            r'    # OG meta tags'
        )
        new_content = re.sub(pattern, '    # OG meta tags', content, flags=re.DOTALL)
        if new_content != content:
            push_script.write_text(new_content, encoding="utf-8")
            print("Fixed push_all_generated.py: removed meta description from SEO injection")
            return True
        else:
            print("WARNING: Could not auto-patch push_all_generated.py — manual fix needed")
            return False
    else:
        print("push_all_generated.py: meta description injection already removed")
        return False


# ─── Blogger push ────────────────────────────────────────────────────────────
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"


def get_service():
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        print("ERROR: pip3 install google-auth-oauthlib google-api-python-client --break-system-packages")
        sys.exit(1)
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("blogger", "v3", credentials=creds)


def api_retry(fn, label=""):
    delay = 30
    for _ in range(6):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if "429" in msg or "ratelimitexceeded" in msg.lower():
                print(f"  429 — waiting {delay}s... [{label}]")
                time.sleep(delay)
                delay = min(delay * 2, 180)
            elif "500" in msg or "503" in msg:
                time.sleep(20)
            else:
                raise
    raise RuntimeError(f"Failed after retries: {label}")


def normalize_url(url: str) -> str:
    url = url.strip().replace("http://", "https://")
    if "?" in url:
        url = url.split("?", 1)[0]
    if url.endswith("/") and url.count("/") > 2:
        url = url.rstrip("/")
    return url


def fetch_live(service):
    items = {}
    for endpoint, typ in [(service.posts(), "post"), (service.pages(), "page")]:
        token = None
        while True:
            kw = dict(blogId=BLOG_ID, maxResults=500, status="LIVE",
                      fetchBodies=False, fields="items(id,url,title),nextPageToken")
            if token:
                kw["pageToken"] = token
            resp = api_retry(lambda e=endpoint, k=kw: e.list(**k).execute())
            for it in resp.get("items", []):
                u = normalize_url(it.get("url", ""))
                if u:
                    items[u] = {"id": it["id"], "type": typ}
            token = resp.get("nextPageToken")
            if not token:
                break
    return items


def extract_seo_tags_no_desc(content: str) -> str:
    """Inject OG + Twitter + JSON-LD tags as hidden div (NO meta description to avoid duplicates)."""
    tags = []
    for og_tag in re.findall(r'<meta[^>]+property=["\']og:[^"\']+["\'][^>]*/?>',
                              content, re.I | re.DOTALL):
        tags.append(og_tag)
    for tw_tag in re.findall(r'<meta[^>]+name=["\']twitter:[^"\']+["\'][^>]*/?>',
                              content, re.I | re.DOTALL):
        tags.append(tw_tag)
    for jblock in re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>.*?</script>',
        content, re.I | re.DOTALL
    ):
        tags.append(jblock)
    if not tags:
        return ""
    return '<div style="display:none" aria-hidden="true">\n' + "\n".join(tags) + "\n</div>"


def extract_body(fpath: Path) -> str:
    content = fpath.read_text(encoding="utf-8")
    body_m = re.search(r"<body[^>]*>(.*?)</body>", content, re.I | re.DOTALL)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r"<style[^>]*>.*?</style>", content, re.I | re.DOTALL)
    seo = extract_seo_tags_no_desc(content)
    return seo + "\n" + "\n".join(styles) + "\n" + body


def extract_canonical(html: str) -> str:
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', html, re.I)
    return m.group(1).strip() if m else ""


def extract_title(html: str) -> str:
    import html as html_mod
    m = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
    if m:
        return html_mod.unescape(m.group(1).strip())
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if m:
        return html_mod.unescape(re.sub(r"<[^>]+>", " ", m.group(1))).strip()
    return "Salesforce Certifications Guide"


def push_files(files: list[Path]):
    if not files:
        print("No files to push.")
        return

    service = get_service()
    print("Authenticated")

    live = fetch_live(service)
    print(f"Live items on Blogger: {len(live)}")

    updated = skipped = errors = 0
    for i, fpath in enumerate(files, 1):
        html = fpath.read_text(encoding="utf-8")
        canonical = extract_canonical(html)
        if not canonical:
            skipped += 1
            continue
        key = normalize_url(canonical)
        item = live.get(key) or live.get(key.rstrip("/")) or live.get(key + "/")
        if not item:
            print(f"  [{i}/{len(files)}] NOT FOUND on blog: {key}")
            skipped += 1
            continue

        title = extract_title(html)
        body = extract_body(fpath)
        print(f"[{i}/{len(files)}] {item['type']}: {title[:60]}...", end="", flush=True)
        try:
            if item["type"] == "post":
                api_retry(
                    lambda pid=item["id"], t=title, c=body:
                        service.posts().update(blogId=BLOG_ID, postId=pid,
                            body={"title": t, "content": c}, publish=True).execute(),
                    label=key,
                )
            else:
                api_retry(
                    lambda pid=item["id"], t=title, c=body:
                        service.pages().update(blogId=BLOG_ID, pageId=pid,
                            body={"title": t, "content": c}).execute(),
                    label=key,
                )
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            errors += 1

        if updated % 10 == 0 and updated > 0:
            time.sleep(5)
        else:
            time.sleep(0.6)

    print(f"\nPushed: {updated}  |  Skipped: {skipped}  |  Errors: {errors}")


def main():
    print("=" * 60)
    print("Fix broken links + duplicate meta desc + broken og:images")
    print("=" * 60)

    print("\nStep 1: Fix local HTML files")
    changed = fix_all_files()

    print("\nStep 2: Fix push_all_generated.py (remove duplicate meta desc)")
    fix_push_script()

    if not changed:
        print("\nNo files changed — nothing to push.")
        return

    print(f"\nStep 3: Push {len(changed)} changed files to Blogger")
    push_files(changed)

    print("\nDone.")


if __name__ == "__main__":
    main()
