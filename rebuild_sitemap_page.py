#!/usr/bin/env python3
"""
Rebuild sitemap-page.html with all current canonical URLs,
then push to Blogger.  Also pushes the 4 H1-fixed files.
"""
import re, sys, time, html as html_module
from pathlib import Path
from collections import defaultdict

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"
SITEMAP_PAGE = ROOT_DIR / "sitemap-page.html"
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"
BASE = "https://salesforcesamples.blogspot.com"

TRACK_ORDER = [
    "Hub & Guides",
    "AI & Agentforce",
    "Administrator",
    "Developer",
    "Architect",
    "Consultant",
    "Marketing Cloud",
    "Accredited Professional",
    "Associate & Foundations",
    "Designer",
    "MuleSoft",
    "Other",
]

TRACK_COLORS = {
    "Hub & Guides":          "#0f172a",
    "AI & Agentforce":       "#6d28d9",
    "Administrator":         "#1e4db7",
    "Developer":             "#0369a1",
    "Architect":             "#9d174d",
    "Consultant":            "#065f46",
    "Marketing Cloud":       "#be185d",
    "Accredited Professional":"#92400e",
    "Associate & Foundations":"#0284c7",
    "Designer":              "#7c3aed",
    "MuleSoft":              "#d97706",
    "Other":                 "#475569",
}


def build_page_list():
    seen = set()
    pages = []
    for fpath in sorted(f for f in BLOG_DIR.glob("*.html") if not f.name.endswith(".backup")):
        content = fpath.read_text(encoding="utf-8")
        robots = re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']', content, re.I)
        if robots and "noindex" in robots.group(1).lower():
            continue
        m_c = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', content, re.I)
        if not m_c:
            continue
        canon = m_c.group(1).strip()
        if canon in seen:
            continue
        seen.add(canon)

        m_t = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', content, re.I)
        if not m_t:
            m_t = re.search(r"<title>(.*?)</title>", content, re.I | re.S)
        title = html_module.unescape(m_t.group(1).strip()) if m_t else canon

        track = classify_track(title, canon, fpath.name)
        pages.append((track, title, canon))
    return pages


def classify_track(title, canon, fname):
    t = title.lower()
    if "/p/" in canon or "hub" in t or "roadmap" in t or "all cert" in t or "salary" in t \
            or "study guide" in t or "retake" in t or "glossary" in t \
            or "beginner" in t or "about" in t or "sitemap" in t or "complete" in t:
        return "Hub & Guides"
    if "agentforce" in t or ("ai" in t and ("specialist" in t or "associate" in t)):
        return "AI & Agentforce"
    if "marketing cloud" in t or "mc account" in t or "mc engagement" in t:
        return "Marketing Cloud"
    if "mulesoft" in t:
        return "MuleSoft"
    if "accredited professional" in t or " ap " in title or "ap exam" in t or "ap [" in t.lower() \
            or "accredited" in fname.lower():
        return "Accredited Professional"
    if "advanced administrator" in t:
        return "Administrator"
    if "administrator" in t and "consultant" not in t:
        return "Administrator"
    if "architect" in t:
        return "Architect"
    if "consultant" in t or "b2b solution architect" in t or "b2c solution architect" in t:
        return "Consultant"
    if "developer" in t or "javascript" in t or "omnistudio" in t:
        return "Developer"
    if "app builder" in t or "platform developer" in t or "platform app" in t:
        return "Developer"
    if "ux designer" in t or "strategy designer" in t:
        return "Designer"
    if "associate" in t or "foundations" in t:
        return "Associate & Foundations"
    return "Other"


def build_html_body(pages):
    by_track = defaultdict(list)
    for track, title, canon in pages:
        by_track[track].append((title, canon))

    sections = []
    for track in TRACK_ORDER:
        items = sorted(by_track.get(track, []))
        if not items:
            continue
        color = TRACK_COLORS.get(track, "#475569")
        li_items = "\n".join(
            f'      <li><a href="{canon}">{html_module.escape(title)}</a></li>'
            for title, canon in items
        )
        sections.append(f"""
  <section class="track-section">
    <h2 class="track-heading" style="color:{color};border-left-color:{color}">{track} ({len(items)})</h2>
    <ul class="cert-list">
{li_items}
    </ul>
  </section>""")

    total = sum(len(v) for v in by_track.values())
    return f"""
<style>
  body {{ max-width: 1140px; margin: 0 auto; padding: 24px; }}
  .page-header {{ text-align: center; padding: 48px 24px 32px; border-bottom: 2px solid #e2e8f0; margin-bottom: 40px; }}
  .page-header h1 {{ font-size: 2rem; font-weight: 800; color: #0f172a; margin: 0 0 12px; }}
  .page-header p {{ font-size: 1rem; color: #64748b; margin: 0; }}
  .track-section {{ margin-bottom: 40px; }}
  .track-heading {{ font-size: 1.25rem; font-weight: 700; border-left: 4px solid; padding-left: 12px; margin: 0 0 16px; }}
  .cert-list {{ list-style: none; margin: 0; padding: 0; display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 10px; }}
  .cert-list li {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 8px;
    transition: box-shadow .2s, border-color .2s; }}
  .cert-list li:hover {{ box-shadow: 0 4px 16px rgba(0,0,0,.08); border-color: #93c5fd; }}
  .cert-list a {{ display: block; padding: 12px 16px; color: #1e40af;
    text-decoration: none; font-size: .92rem; font-weight: 500; }}
  .cert-list a:hover {{ color: #1d4ed8; }}
  footer {{ margin-top: 60px; padding-top: 24px; border-top: 2px solid #e2e8f0;
    text-align: center; color: #64748b; font-size: .85rem; }}
</style>

<div class="page-header">
  <h2>Salesforce Certification Sitemap</h2>
  <p>{total} exam guides &amp; study resources — Spring &#x2019;26 Edition</p>
</div>
{"".join(sections)}

<footer>
  <p>&copy; 2026 Salesforce Certifications Guides — Spring &#x2019;26</p>
  <p style="margin-top:6px">
    <a href="/p/salesforce-certifications-guide.html" style="color:#7fc6e8">All Cert Guides</a> &bull;
    <a href="/p/salesforce-certification-salary-guide.html" style="color:#7fc6e8">Salary Guide</a> &bull;
    <a href="/p/salesforce-certification-glossary.html" style="color:#7fc6e8">Glossary</a> &bull;
    <a href="https://salesforcesamples.blogspot.com/2026/04/about-krishnamohan-salesforce.html" style="color:#7fc6e8">About</a>
  </p>
</footer>"""


def get_service():
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
    except ImportError:
        sys.exit(1)
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            from google_auth_oauthlib.flow import InstalledAppFlow
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("blogger", "v3", credentials=creds)


def normalize_url(url):
    url = url.strip().replace("http://", "https://")
    if "?" in url: url = url.split("?", 1)[0]
    if url.endswith("/") and url.count("/") > 2: url = url.rstrip("/")
    return url


def api_retry(fn):
    delay = 30
    for _ in range(6):
        try:
            return fn()
        except Exception as e:
            msg = str(e)
            if "429" in msg or "ratelimitexceeded" in msg.lower():
                print(f"  429 — waiting {delay}s...")
                time.sleep(delay)
                delay = min(delay * 2, 180)
            elif "500" in msg or "503" in msg:
                time.sleep(20)
            else:
                raise
    raise RuntimeError("Failed after retries")


def fetch_live(service):
    items = {}
    for endpoint, typ in [(service.posts(), "post"), (service.pages(), "page")]:
        token = None
        while True:
            kw = dict(blogId=BLOG_ID, maxResults=500, status="LIVE",
                      fetchBodies=False, fields="items(id,url,title),nextPageToken")
            if token: kw["pageToken"] = token
            resp = api_retry(lambda e=endpoint, k=kw: e.list(**k).execute())
            for it in resp.get("items", []):
                u = normalize_url(it.get("url", ""))
                if u: items[u] = {"id": it["id"], "type": typ}
            token = resp.get("nextPageToken")
            if not token: break
    return items


def extract_body(fpath):
    content = fpath.read_text(encoding="utf-8")
    body_m = re.search(r"<body[^>]*>(.*?)</body>", content, re.I | re.DOTALL)
    body = body_m.group(1).strip() if body_m else content
    styles = re.findall(r"<style[^>]*>.*?</style>", content, re.I | re.DOTALL)

    def extract_seo_head(c):
        tags = []
        m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"[^>]*/?>',c, re.I)
        if m: tags.append(m.group(0))
        for t in re.findall(r'<meta[^>]+property=["\']og:[^"\']+["\'][^>]*/?>',c,re.I|re.DOTALL): tags.append(t)
        for t in re.findall(r'<meta[^>]+name=["\']twitter:[^"\']+["\'][^>]*/?>',c,re.I|re.DOTALL): tags.append(t)
        for t in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>.*?</script>',c,re.I|re.DOTALL): tags.append(t)
        if not tags: return ""
        return '<div style="display:none" aria-hidden="true">\n' + "\n".join(tags) + "\n</div>"

    seo = extract_seo_head(content)
    return seo + "\n" + "\n".join(styles) + "\n" + body


def main():
    print("=" * 60)
    print("Rebuild sitemap page + push H1-fixed files")
    print("=" * 60)

    # Step 1: Rebuild HTML sitemap body
    pages = build_page_list()
    new_body = build_html_body(pages)
    print(f"\nBuilt sitemap with {len(pages)} URLs")

    # Update local sitemap-page.html
    content = SITEMAP_PAGE.read_text(encoding="utf-8")
    body_m = re.search(r"(<body[^>]*>)(.*?)(</body>)", content, re.I | re.DOTALL)
    if body_m:
        new_content = content[:body_m.start(2)] + new_body + content[body_m.end(2):]
        SITEMAP_PAGE.write_text(new_content, encoding="utf-8")
        print("Updated sitemap-page.html locally")
    else:
        print("ERROR: Could not find <body> in sitemap-page.html")

    # Files to push: sitemap page + 4 H1-fixed files
    H1_FIXED = [
        "about-krishnamohan-salesforce.html",
        "complete-salesforce-certification-roadmap-2025-master-guide-to-all-87-certificat.html",
        "salesforce-certification-failed-retake.html",
        "salesforce-certifications-guide-all-certification-tracks.html",
    ]

    service = get_service()
    print("Authenticated")

    live = fetch_live(service)
    print(f"Live items: {len(live)}")

    def push_file(fpath, label):
        content = fpath.read_text(encoding="utf-8")
        m_c = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', content, re.I)
        canonical = m_c.group(1).strip() if m_c else ""
        key = normalize_url(canonical) if canonical else ""
        item = live.get(key) or live.get(key.rstrip("/")) or live.get(key + "/")

        # For sitemap page, also try /p/ lookup
        if not item and "sitemap" in fpath.name:
            for u, v in live.items():
                if "sitemap" in u.lower():
                    item = v
                    break

        if not item:
            print(f"  NOT FOUND: {key}")
            return False

        m_t = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', content, re.I)
        if not m_t:
            m_t = re.search(r"<title>(.*?)</title>", content, re.I | re.S)
        title = html_module.unescape(m_t.group(1).strip()) if m_t else label

        body = extract_body(fpath)
        print(f"  Updating {item['type']}: {title[:55]}...", end="", flush=True)
        try:
            if item["type"] == "post":
                api_retry(lambda pid=item["id"], t=title, c=body:
                    service.posts().update(blogId=BLOG_ID, postId=pid,
                        body={"title": t, "content": c}, publish=True).execute())
            else:
                api_retry(lambda pid=item["id"], t=title, c=body:
                    service.pages().update(blogId=BLOG_ID, pageId=pid,
                        body={"title": t, "content": c}).execute())
            print(" ✅")
            return True
        except Exception as e:
            print(f" ❌ {e}")
            return False

    # Push sitemap page
    print("\nPushing sitemap page...")
    push_file(SITEMAP_PAGE, "Salesforce Certification Sitemap")
    time.sleep(2)

    # Push H1-fixed files
    print("\nPushing H1-fixed files...")
    for fname in H1_FIXED:
        fpath = BLOG_DIR / fname
        if fpath.exists():
            push_file(fpath, fname)
            time.sleep(2)
        else:
            print(f"  NOT FOUND locally: {fname}")

    print("\nDone.")


if __name__ == "__main__":
    main()
