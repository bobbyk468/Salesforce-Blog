"""
Fetch the rendered HTML of both pages and compare their layout structure
to find what causes the full-width vs contained-width difference.
"""
import re
import urllib.request

PAGES = {
    'administrator':         'https://salesforcesamples.blogspot.com/p/salesforce-administrator.html',
    'sales-professional':    'https://salesforcesamples.blogspot.com/p/sales-professional-certifications.html',
}

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode('utf-8', errors='replace')

htmls = {}
for name, url in PAGES.items():
    print(f'Fetching {name}...')
    htmls[name] = fetch(url)
    print(f'  {len(htmls[name])} chars')

print()

# ── 1. Compare outer-wrapper / content-outer classes and widths ───────────────
for name, html in htmls.items():
    print(f'── {name} ──')

    # Find content-outer width
    for pat, label in [
        (r'class=["\'][^"\']*content-outer[^"\']*["\']', 'content-outer'),
        (r'class=["\'][^"\']*outer-wrapper[^"\']*["\']', 'outer-wrapper'),
        (r'class=["\'][^"\']*content-inner[^"\']*["\']', 'content-inner'),
        (r'<body[^>]*>', 'body tag'),
        (r'id=["\']layout["\']', 'layout div'),
    ]:
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            start = max(0, m.start() - 10)
            end = min(len(html), m.end() + 60)
            print(f'  {label}: {html[start:end].replace(chr(10)," ")}')

    print()

# ── 2. Find the layout/template body class (Blogger adds layout info here) ───
for name, html in htmls.items():
    m = re.search(r'<body[^>]*class=["\']([^"\']*)["\']', html, re.IGNORECASE)
    if m:
        print(f'{name} body class: {m.group(1)}')

print()

# ── 3. Compare the sidebar presence ─────────────────────────────────────────
for name, html in htmls.items():
    sidebar = re.findall(r'class=["\'][^"\']*sidebar[^"\']*["\']', html, re.IGNORECASE)
    right_col = re.findall(r'class=["\'][^"\']*right[^"\']*["\']', html, re.IGNORECASE)
    print(f'{name}: sidebar classes={len(sidebar)}, right-col classes={len(right_col)}')

print()

# ── 4. Look for any max-width or width:100% override near content wrappers ───
for name, html in htmls.items():
    print(f'── {name} width-related CSS in page ──')
    for m in re.finditer(r'(max-width|min-width)\s*:\s*[\d%a-z]+', html, re.IGNORECASE):
        start = max(0, m.start()-60)
        end = min(len(html), m.end()+30)
        print(f'  {html[start:end].replace(chr(10)," ")}')
    print()
