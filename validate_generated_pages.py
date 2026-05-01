#!/usr/bin/env python3
"""
validate_generated_pages.py

Guards against GSC "Page with redirect" / duplicate-signal issues from our HTML:
- Exactly one <link rel="canonical">
- Canonical has no query string (?m=1, UTM, etc.)
- og:url matches canonical when both are present

Note: We do NOT strictly parse JSON-LD here — many pages embed <a href> inside
FAQ strings, which is invalid JSON but pre-existed; fixing that is a separate effort.

Usage:
  python3 validate_generated_pages.py
  python3 validate_generated_pages.py --strict   # exit 1 on any error
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
GEN = ROOT / "generated-pages"
BASE = "https://salesforcesamples.blogspot.com"


def extract_canonical(html: str) -> str | None:
    m = re.search(
        r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']',
        html,
        re.I,
    )
    if not m:
        m = re.search(
            r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']',
            html,
            re.I,
        )
    return m.group(1).strip() if m else None


def extract_og_url(html: str) -> str | None:
    m = re.search(
        r'<meta\s+property=["\']og:url["\']\s+content=["\']([^"\']+)["\']',
        html,
        re.I,
    )
    return m.group(1).strip() if m else None


def strip_q(u: str) -> str:
    return u.split("?", 1)[0].split("#", 1)[0].rstrip("/")


def count_canonical_link_tags(html: str) -> int:
    return len(
        re.findall(r"<link[^>]+rel=[\"\']canonical[\"\'][^>]*>", html, re.I)
    )


def validate_file(path: Path) -> list[str]:
    errs: list[str] = []
    html = path.read_text(encoding="utf-8")

    canon = extract_canonical(html)
    if not canon:
        errs.append("missing <link rel=canonical>")
        return errs

    n_links = count_canonical_link_tags(html)
    if n_links > 1:
        errs.append(f"multiple canonical <link> tags ({n_links})")

    if "?" in canon:
        errs.append(f"canonical must not include query string: {canon[:90]}")

    if "#" in canon:
        errs.append("canonical must not include fragment")

    if not canon.startswith(BASE):
        errs.append(f"canonical not under blog domain: {canon[:100]}")

    og = extract_og_url(html)
    if og and strip_q(og) != strip_q(canon):
        errs.append(
            "og:url != canonical\n"
            f"  canonical: {canon}\n"
            f"  og:url:    {og}"
        )

    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--strict",
        action="store_true",
        help="exit with code 1 if any file has errors",
    )
    args = ap.parse_args()

    if not GEN.is_dir():
        print(f"ERROR: {GEN} not found", file=sys.stderr)
        return 1

    files = sorted(GEN.glob("*.html"))
    bad: list[tuple[str, list[str]]] = []

    for f in files:
        e = validate_file(f)
        if e:
            bad.append((f.name, e))

    print(f"Checked {len(files)} files — canonical / og:url consistency (redirect-safe).")
    if not bad:
        print("OK — no issues.")
        return 0

    total = sum(len(x[1]) for x in bad)
    print(f"\n{len(bad)} file(s) with issues ({total} total):\n")
    for name, e in bad:
        print(f"  {name}")
        for line in e:
            print(f"    - {line}")
        print()

    return 1 if args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
