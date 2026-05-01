"""
Patches Blogger theme XML for SEO + Accessibility:
  1. <title> — use pageName only for posts/pages (removes "Blog Name: " prefix)
  2. H1 → H2  in header widget (3 occurrences)
  3. CSS .Header h1 → .Header h2  (base skin + custom overrides)
  4. CSS Variable selector .header h1 → .header h2

Run after saving theme from Blogger > Theme > Edit HTML → copy-all → theme.xml
"""

import re, sys

INFILE  = 'theme.xml'
OUTFILE = 'theme_patched.xml'

try:
    with open(INFILE, encoding='utf-8') as f:
        src = f.read()
except FileNotFoundError:
    sys.exit(f"❌  {INFILE} not found — paste your theme XML there first.")

original = src
changes = []

# ── 1. Title tag ─────────────────────────────────────────────────────────────
OLD_TITLE = '<title><data:blog.pageTitle/></title>'
NEW_TITLE = (
    "<b:if cond='data:blog.pageType == &quot;item&quot; "
    "or data:blog.pageType == &quot;static_page&quot;'>\n"
    "      <title><data:blog.pageName/></title>\n"
    "    <b:else/>\n"
    "      <title><data:blog.pageTitle/></title>\n"
    "    </b:if>"
)
if OLD_TITLE in src:
    src = src.replace(OLD_TITLE, NEW_TITLE, 1)
    changes.append("✅ Title tag — pages now show pageName only")
else:
    changes.append("⚠️  Title tag pattern not found — skipped")

# ── 2. Header widget H1 → H2 (three distinct occurrences) ───────────────────

# 2a. No-image path (most common)
OLD_H1_PLAIN = (
    "<h1 class='title'>\n"
    "          <b:include name='title'/>\n"
    "        </h1>"
)
NEW_H1_PLAIN = (
    "<h2 class='title'>\n"
    "          <b:include name='title'/>\n"
    "        </h2>"
)
if OLD_H1_PLAIN in src:
    src = src.replace(OLD_H1_PLAIN, NEW_H1_PLAIN)
    changes.append("✅ H1→H2 (no-image header path)")
else:
    changes.append("⚠️  H1 no-image pattern not found — skipped")

# 2b. BEHIND-image path (with inline style, appears twice — mobile + desktop)
OLD_H1_IMG = (
    "<h1 class='title' style='background: transparent; border-width: 0px'>\n"
    "              <b:include name='title'/>\n"
    "            </h1>"
)
NEW_H1_IMG = (
    "<h2 class='title' style='background: transparent; border-width: 0px'>\n"
    "              <b:include name='title'/>\n"
    "            </h2>"
)
count = src.count(OLD_H1_IMG)
if count:
    src = src.replace(OLD_H1_IMG, NEW_H1_IMG)
    changes.append(f"✅ H1→H2 (image-behind header path, {count} occurrence(s))")
else:
    changes.append("⚠️  H1 image-behind pattern not found — skipped")

# ── 3. CSS: .Header h1 → .Header h2 (base skin) ─────────────────────────────
OLD_CSS_H1 = ".Header h1 {"
NEW_CSS_H1 = ".Header h2 {"
if OLD_CSS_H1 in src:
    src = src.replace(OLD_CSS_H1, NEW_CSS_H1)
    changes.append("✅ CSS .Header h1 → .Header h2 (base skin)")
else:
    changes.append("⚠️  CSS .Header h1 base rule not found — skipped")

OLD_CSS_H1A = ".Header h1 a {"
NEW_CSS_H1A = ".Header h2 a {"
if OLD_CSS_H1A in src:
    src = src.replace(OLD_CSS_H1A, NEW_CSS_H1A)
    changes.append("✅ CSS .Header h1 a → .Header h2 a (base skin)")
else:
    changes.append("⚠️  CSS .Header h1 a base rule not found — skipped")

# ── 4. CSS: custom override block .Header h1 → .Header h2 ───────────────────
OLD_CUSTOM = ".Header h1,\n.Header h1 a {"
NEW_CUSTOM = ".Header h2,\n.Header h2 a {"
if OLD_CUSTOM in src:
    src = src.replace(OLD_CUSTOM, NEW_CUSTOM)
    changes.append("✅ CSS .Header h1/.Header h1 a custom override → h2")
else:
    # Try alternate spacing
    OLD_CUSTOM2 = ".Header h1,\n    .Header h1 a {"
    NEW_CUSTOM2 = ".Header h2,\n    .Header h2 a {"
    if OLD_CUSTOM2 in src:
        src = src.replace(OLD_CUSTOM2, NEW_CUSTOM2)
        changes.append("✅ CSS custom override (alt spacing) → h2")
    else:
        changes.append("⚠️  CSS custom .Header h1 override not found — check manually")

# ── 5. Variable selector (cosmetic, affects Blogger UI only) ─────────────────
OLD_VAR = 'selector=".header h1"'
NEW_VAR = 'selector=".header h2"'
if OLD_VAR in src:
    src = src.replace(OLD_VAR, NEW_VAR)
    changes.append("✅ Variable selector .header h1 → .header h2")

# ── Report ───────────────────────────────────────────────────────────────────
print("\n".join(changes))

if src == original:
    print("\n⚠️  No changes applied — check patterns above.")
else:
    with open(OUTFILE, 'w', encoding='utf-8') as f:
        f.write(src)
    delta = len(src) - len(original)
    print(f"\n✅ Saved {OUTFILE}  (delta: {delta:+d} chars)")
    print("→ Paste contents of theme_patched.xml into Blogger > Theme > Edit HTML > Save")
