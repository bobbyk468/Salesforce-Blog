#!/usr/bin/env python3
"""
Build proper per-track hub pages and push them as the content of the
9 /p/ pages we already created. Each hub page shows all certifications
in that track, extracted from the all-certs guide.
"""

import re
import sys
import time
import html as html_mod
from pathlib import Path

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / "generated-pages"
TOKEN_FILE = ROOT_DIR / "token.json"
CREDENTIALS_FILE = ROOT_DIR / "credentials.json"
SCOPES = ["https://www.googleapis.com/auth/blogger"]
BLOG_ID = "2970751047681084253"
BASE = "https://salesforcesamples.blogspot.com"
ALL_CERTS_URL = f"{BASE}/2026/03/salesforce-certifications-guide-all.html"

# (section_id_in_all_certs, p_page_slug_fragment, track_label, track_color)
TRACKS = [
    ("administrator", "salesforce-admin-hub",                  "Administrator",          "#3b82f6"),
    ("developer",     "salesforce-developer-hub",              "Developer",              "#0369a1"),
    ("consultant",    "salesforce-consultant-hub",             "Consultant",             "#065f46"),
    ("marketer",      "salesforce-marketer-hub",               "Marketer",               "#be185d"),
    ("designer",      "salesforce-designer-hub",               "Designer",               "#7c3aed"),
    ("architect",     "salesforce-architect-hub",              "Architect",              "#9d174d"),
    ("accredited",    "salesforce-accredited-professional-hub","Accredited Professional","#92400e"),
    ("sales",         "salesforce-sales-professional-hub",     "Sales Professional",     "#065f46"),
]


def load_all_certs():
    fpath = BLOG_DIR / "salesforce-certifications-guide-all-certification-tracks.html"
    return fpath.read_text(encoding="utf-8")


def extract_styles(content: str) -> str:
    blocks = re.findall(r"<style[^>]*>(.*?)</style>", content, re.DOTALL)
    return "\n".join(blocks)


def extract_section(content: str, section_id: str) -> str:
    m = re.search(
        rf'(<section[^>]*\bid="{section_id}".*?</section>)',
        content, re.DOTALL
    )
    return m.group(1).strip() if m else ""


def build_hub_page(section_html: str, styles: str, label: str, color: str) -> str:
    return f"""<style>
{styles}

/* Hub page overrides */
body {{ background: #f8fafc; }}
.hub-header {{
  background: linear-gradient(135deg, #0f2544 0%, {color} 100%);
  color: #fff; padding: 48px 24px 36px; text-align: center;
}}
.hub-header h1 {{ font-size: 1.9rem; font-weight: 800; margin: 0 0 10px; }}
.hub-header p {{ font-size: 1rem; opacity: 0.88; margin: 0; }}
.hub-body {{ max-width: 1100px; margin: 0 auto; padding: 36px 20px; }}
.back-link {{
  display: inline-flex; align-items: center; gap: 6px;
  color: {color}; font-size: 0.88rem; font-weight: 600;
  text-decoration: none; margin-bottom: 28px;
  padding: 6px 14px; border: 1.5px solid {color};
  border-radius: 20px; transition: background .2s;
}}
.back-link:hover {{ background: rgba(0,0,0,0.05); }}
/* Remove section-level margin since we're showing one section */
.track-section {{ background: #fff; border-radius: 12px; padding: 24px; box-shadow: 0 1px 4px rgba(0,0,0,.06); }}
</style>

<div class="hub-header">
  <h1>Salesforce {html_mod.escape(label)} Certifications</h1>
  <p>All certification exams in the {html_mod.escape(label)} track — Spring &#x2019;26</p>
</div>

<div class="hub-body">
  <a href="{ALL_CERTS_URL}" class="back-link">&#8592; All Certification Tracks</a>
  {section_html}
</div>"""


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


def fetch_live_pages(service):
    pages = {}
    token = None
    while True:
        kw = dict(blogId=BLOG_ID, maxResults=500, status="LIVE",
                  fetchBodies=False, fields="items(id,url,title),nextPageToken")
        if token:
            kw["pageToken"] = token
        resp = api_retry(lambda k=kw: service.pages().list(**k).execute())
        for it in resp.get("items", []):
            url = it.get("url", "")
            if url:
                pages[url] = {"id": it["id"], "title": it.get("title", "")}
        token = resp.get("nextPageToken")
        if not token:
            break
    return pages


def main():
    print("=" * 60)
    print("Build per-track hub pages from all-certs guide sections")
    print("=" * 60)

    all_certs = load_all_certs()
    styles = extract_styles(all_certs)
    print(f"Loaded all-certs guide, {len(styles)} chars of CSS\n")

    service = get_service()
    print("Authenticated")
    live = fetch_live_pages(service)
    print(f"Live pages: {len(live)}\n")

    updated = 0
    failed = 0

    for section_id, slug, label, color in TRACKS:
        section_html = extract_section(all_certs, section_id)
        if not section_html:
            print(f"  ⚠️  [{label}] section '{section_id}' not found in all-certs guide")
            failed += 1
            continue

        # Count certs in this section
        cert_count = len(re.findall(r'class="cert-card"', section_html))
        content = build_hub_page(section_html, styles, label, color)

        # Find the /p/ page by slug
        page_id = None
        page_url = None
        for url, info in live.items():
            if slug in url:
                page_id = info["id"]
                page_url = url
                break

        if not page_id:
            print(f"  ❌ [{label}] /p/ page not found (slug: {slug})")
            failed += 1
            continue

        title = f"Salesforce {label} Certifications – All {cert_count} Exams [Spring '26]"
        print(f"  [{label}] {cert_count} certs → {page_url}", end="", flush=True)
        try:
            api_retry(
                lambda pid=page_id, t=title, c=content:
                    service.pages().update(
                        blogId=BLOG_ID,
                        pageId=pid,
                        body={"title": t, "content": c},
                    ).execute(),
                label=label,
            )
            print(" ✅")
            updated += 1
        except Exception as e:
            print(f" ❌ {e}")
            failed += 1
        time.sleep(1.5)

    print(f"\n✅ Updated: {updated}  ❌ Failed: {failed}")
    print("\nEach nav tab now shows a dedicated track page with all certs in that track.")


if __name__ == "__main__":
    main()
