#!/usr/bin/env python3
"""
Fix remaining Ahrefs SEO issues in generated HTML files:
  1. Strip HTML tags from JSON-LD FAQ strings (fixes "Structured data errors")
  2. Fix truncated meta descriptions < 50 chars (use og:description as source)
  3. Add og:image where missing (default image)
  4. Add og:type / og:url where missing (fixes "Open Graph incomplete")

Does NOT push to Blogger — run push_all_generated.py after this.
"""

import re
import json
import html as html_module
from pathlib import Path

BLOG_DIR = Path(__file__).parent / "generated-pages"
DEFAULT_OG_IMAGE = "https://salesforcesamples.blogspot.com/img/sf-certifications-guide-og.png"

TAG_RE = re.compile(r"<[^>]+>")


def strip_html(text: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", text)).strip()


def fix_jsonld(content: str) -> tuple[str, bool]:
    changed = False

    def clean_block(m):
        nonlocal changed
        raw = m.group(1)
        if not TAG_RE.search(raw):
            return m.group(0)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Can't parse — do regex scrub on the raw text instead
            cleaned = TAG_RE.sub("", raw)
            if cleaned != raw:
                changed = True
                return m.group(0).replace(raw, cleaned)
            return m.group(0)

        def walk(obj):
            if isinstance(obj, dict):
                for k in list(obj.keys()):
                    if isinstance(obj[k], str):
                        cleaned = strip_html(obj[k])
                        if cleaned != obj[k]:
                            obj[k] = cleaned
                    else:
                        walk(obj[k])
            elif isinstance(obj, list):
                for item in obj:
                    walk(item)

        walk(data)
        new_raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        if new_raw != raw:
            changed = True
            return m.group(0).replace(raw, new_raw)
        return m.group(0)

    content = re.sub(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        clean_block,
        content,
        flags=re.I | re.DOTALL,
    )
    return content, changed


def fix_short_description(content: str) -> tuple[str, bool]:
    m_desc = re.search(
        r'<meta(\s+name=["\']description["\'][^>]+content=["\'])([^"\']*)(["\']\s*/?>)',
        content, re.I
    )
    if not m_desc:
        return content, False
    decoded = html_module.unescape(m_desc.group(2))
    if len(decoded) >= 50:
        return content, False

    # Try og:description as a better source
    m_og = re.search(
        r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)["\']',
        content, re.I
    )
    if not m_og:
        return content, False
    og_desc = m_og.group(1).strip()
    if len(html_module.unescape(og_desc)) < 50:
        return content, False

    new_tag = f'<meta{m_desc.group(1)}{og_desc}{m_desc.group(3)}'
    new_content = content.replace(m_desc.group(0), new_tag, 1)
    return new_content, new_content != content


def add_og_image(content: str, canonical: str) -> tuple[str, bool]:
    if re.search(r'<meta[^>]+property=["\']og:image["\']', content, re.I):
        return content, False
    # Insert after og:url or og:site_name or og:description (whichever comes last)
    for anchor_pat in [
        r'(<meta[^>]+property=["\']og:url["\'][^>]*/?>)',
        r'(<meta[^>]+property=["\']og:description["\'][^>]*/?>)',
        r'(<meta[^>]+property=["\']og:site_name["\'][^>]*/?>)',
        r'(<meta[^>]+property=["\']og:title["\'][^>]*/?>)',
    ]:
        m = re.search(anchor_pat, content, re.I)
        if m:
            insert = f'\n  <meta property="og:image" content="{DEFAULT_OG_IMAGE}">'
            new_content = content[:m.end()] + insert + content[m.end():]
            return new_content, True
    return content, False


def ensure_og_type(content: str) -> tuple[str, bool]:
    if re.search(r'<meta[^>]+property=["\']og:type["\']', content, re.I):
        return content, False
    m = re.search(r'(<meta[^>]+property=["\']og:title["\'][^>]*/?>)', content, re.I)
    if m:
        insert = '\n  <meta property="og:type" content="article">'
        new_content = content[:m.start()] + insert + "\n  " + content[m.start():]
        return new_content, True
    return content, False


def ensure_og_url(content: str, canonical: str) -> tuple[str, bool]:
    if re.search(r'<meta[^>]+property=["\']og:url["\']', content, re.I):
        return content, False
    if not canonical:
        return content, False
    m = re.search(r'(<meta[^>]+property=["\']og:description["\'][^>]*/?>)', content, re.I)
    if m:
        insert = f'\n  <meta property="og:url" content="{canonical}">'
        new_content = content[:m.end()] + insert + content[m.end():]
        return new_content, True
    return content, False


def extract_canonical(content: str) -> str:
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', content, re.I)
    if not m:
        m = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', content, re.I)
    return m.group(1).strip() if m else ""


def main():
    files = sorted(f for f in BLOG_DIR.glob("*.html") if not f.name.endswith(".backup"))
    print(f"Processing {len(files)} files...")

    jsonld_fixed = desc_fixed = ogimage_added = ogtype_fixed = ogurl_fixed = 0
    total_changed = 0

    for fpath in files:
        content = fpath.read_text(encoding="utf-8")
        original = content
        canonical = extract_canonical(content)

        content, c1 = fix_jsonld(content)
        content, c2 = fix_short_description(content)
        content, c3 = add_og_image(content, canonical)
        content, c4 = ensure_og_type(content)
        content, c5 = ensure_og_url(content, canonical)

        if c1: jsonld_fixed += 1
        if c2: desc_fixed += 1
        if c3: ogimage_added += 1
        if c4: ogtype_fixed += 1
        if c5: ogurl_fixed += 1

        if content != original:
            fpath.write_text(content, encoding="utf-8")
            total_changed += 1

    print(f"\nResults:")
    print(f"  JSON-LD HTML stripped:  {jsonld_fixed}")
    print(f"  Meta desc fixed:        {desc_fixed}")
    print(f"  og:image added:         {ogimage_added}")
    print(f"  og:type added:          {ogtype_fixed}")
    print(f"  og:url added:           {ogurl_fixed}")
    print(f"  Total files changed:    {total_changed}")


if __name__ == "__main__":
    main()
