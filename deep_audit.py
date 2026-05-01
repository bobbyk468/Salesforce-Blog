"""
Deep audit of all individual cert pages:
1. Standard SEO signals (breadcrumb, author, FAQ, internal links, meta, title)
2. Duplicate content detection — flag pages that share large identical text blocks
3. Content uniqueness scoring per page
"""
import re, time, hashlib
from collections import defaultdict
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

HUB_SLUGS = {
    'salesforce-administrator.html',
    'salesforce-developer-certifications.html',
    'salesforce-architect-certifications.html',
    'salesforce-consultant-certifications.html',
    'salesforce-marketer-certifications.html',
    'salesforce-designer-certifications.html',
    'salesforce-accredited-professional.html',
    'salesforce-sales-professional.html',
    'salesforce-certifications-guide-all.html',
    'salesforce-certification-salary-guide.html',
    'which-salesforce-certification-should-i.html',
    'how-long-does-it-take-to-get-salesforce.html',
    'salesforce-certification-failed-retake.html',
    'salesforce-certification-glossary-2025.html',
    'salesforce-certification-sitemap-all.html',
    'about-krishnamohan-salesforce.html',
    'llms.html',
    'llmstxt-salesforce-certifications-guide.html',
    'salesforce-certified-marketing-cloud_01694014658.html',
    'salesforce-certified-platform.html',
    'salesforce-certified-sales-foundations.html',
    'salesforce-cta-certification-path-how.html',
}

print("Fetching all static pages...")
all_pages = service.pages().list(
    blogId=BLOG_ID, maxResults=500, status='LIVE',
    fields='items(id,title,url)'
).execute().get('items', [])

cert_pages = [p for p in all_pages if p['url'].split('/')[-1] not in HUB_SLUGS]
print(f"Cert pages to audit: {len(cert_pages)}\n")

def strip_html(html):
    """Remove tags, collapse whitespace."""
    text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.I)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.I)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_paragraphs(text, min_len=120):
    """Split on sentence boundaries, return chunks ≥ min_len chars."""
    chunks = re.split(r'(?<=[.!?])\s+', text)
    return [c.strip() for c in chunks if len(c.strip()) >= min_len]

def shingle(text, k=8):
    """Return set of k-word shingles for similarity detection."""
    words = text.lower().split()
    return set(' '.join(words[i:i+k]) for i in range(len(words)-k+1))

# ── Fetch all pages ──────────────────────────────────────────
pages_data = []
issues_summary = defaultdict(list)

print(f"{'#':<4} {'Slug':<55} {'BC':^4} {'Auth':^4} {'FAQ':^4} {'IL':^4} {'Meta':^8} {'Chars':>7}  Title")
print("-"*130)

for idx, pg in enumerate(cert_pages, 1):
    time.sleep(0.15)
    try:
        full = service.pages().get(
            blogId=BLOG_ID, pageId=pg['id'],
            fields='id,title,content,url'
        ).execute()
    except Exception as e:
        print(f"{idx:<4} ERROR fetching {pg['url']}: {e}")
        continue

    content = full['content']
    title   = full['title']
    slug    = full['url'].split('/')[-1]
    plain   = strip_html(content)

    checks = {}
    checks['bc']   = '✅' if ('Breadcrumb' in content or 'breadcrumb' in content.lower()) else '❌'
    checks['auth'] = '✅' if 'KrishnaMohan' in content else '❌'
    checks['faq']  = '✅' if ('FAQPage' in content or 'faqPage' in content) else '❌'
    checks['il']   = '✅' if ('Related Cert' in content or 'Related Salesforce' in content or 'related-cert' in content.lower()) else '❌'

    meta_m = re.search(r'(?:name=["\']description["\'][^>]*content="|content=")([^"]{20,})"', content, re.I)
    if meta_m:
        mv = meta_m.group(1)
        checks['meta'] = '⚠️2025' if '2025' in mv else ('✅2026' if '2026' in mv else '—yr')
    else:
        checks['meta'] = '⚠️none'

    checks['chars'] = len(content)
    title_flag = '⚠️2025' if '2025' in title else ('✅2026' if '2026' in title else '—')

    for key, val in checks.items():
        if key == 'chars': continue
        if val.startswith('❌') or val.startswith('⚠️'):
            issues_summary[key].append(slug)

    print(f"{idx:<4} {slug:<55} {checks['bc']:^4} {checks['auth']:^4} {checks['faq']:^4} {checks['il']:^4} {checks['meta']:^8} {checks['chars']:>7}  {title_flag}")

    pages_data.append({
        'slug': slug, 'title': title, 'content': content,
        'plain': plain, 'chars': len(content),
        'shingles': shingle(plain),
        'paragraphs': extract_paragraphs(plain),
        'checks': checks, 'title_flag': title_flag
    })

# ── Duplicate content detection ──────────────────────────────
print("\n" + "="*80)
print("DUPLICATE CONTENT ANALYSIS")
print("="*80)

SIMILARITY_THRESHOLD = 0.35   # flag if >35% shingle overlap (Jaccard)
BLOCK_MATCH_THRESHOLD = 180    # flag if identical text block ≥ 180 chars found in 3+ pages

# 1. Shingle-based similarity (Jaccard)
print("\n── Pairwise similarity > 35% (potential duplicate pages) ──")
dup_pairs = []
n = len(pages_data)
for i in range(n):
    for j in range(i+1, n):
        a, b = pages_data[i], pages_data[j]
        if not a['shingles'] or not b['shingles']:
            continue
        inter = len(a['shingles'] & b['shingles'])
        union = len(a['shingles'] | b['shingles'])
        jac = inter / union if union else 0
        if jac > SIMILARITY_THRESHOLD:
            dup_pairs.append((jac, a['slug'], b['slug']))

if dup_pairs:
    dup_pairs.sort(reverse=True)
    for jac, s1, s2 in dup_pairs[:20]:
        print(f"  {jac:.0%}  {s1}  ↔  {s2}")
else:
    print("  ✅ No suspiciously similar page pairs found")

# 2. Boilerplate detection — blocks that appear verbatim on many pages
print("\n── Boilerplate block detection (identical paragraphs on 5+ pages) ──")
block_counts = defaultdict(list)
for pd in pages_data:
    for para in pd['paragraphs']:
        # Use first 200 chars as key
        key = para[:200]
        block_counts[key].append(pd['slug'])

boilerplate_blocks = {k: v for k, v in block_counts.items() if len(v) >= 5}
if boilerplate_blocks:
    print(f"  Found {len(boilerplate_blocks)} boilerplate blocks (shared across 5+ pages):")
    for block, slugs in sorted(boilerplate_blocks.items(), key=lambda x: -len(x[1]))[:15]:
        print(f"\n  [{len(slugs)} pages] \"{block[:120]}...\"")
        print(f"  Sample pages: {', '.join(slugs[:3])}")
else:
    print("  ✅ No widespread boilerplate blocks detected")

# 3. Uniqueness score per page — % of shingles unique to that page
print("\n── Per-page uniqueness score (% shingles not shared with any other page) ──")
all_shingles_flat = defaultdict(int)
for pd in pages_data:
    for s in pd['shingles']:
        all_shingles_flat[s] += 1

low_uniqueness = []
for pd in pages_data:
    if not pd['shingles']:
        continue
    unique = sum(1 for s in pd['shingles'] if all_shingles_flat[s] == 1)
    score = unique / len(pd['shingles']) * 100
    pd['uniqueness'] = score
    if score < 40:
        low_uniqueness.append((score, pd['slug'], pd['chars']))

if low_uniqueness:
    low_uniqueness.sort()
    print(f"\n  Pages with uniqueness < 40% (high boilerplate ratio):")
    print(f"  {'Score':>7}  {'Chars':>7}  Slug")
    print(f"  {'-'*60}")
    for score, slug, chars in low_uniqueness:
        print(f"  {score:>6.1f}%  {chars:>7,}  {slug}")
else:
    print("  ✅ All pages have ≥40% unique content")

# ── SEO Signal Summary ───────────────────────────────────────
total = len(pages_data)
print("\n" + "="*80)
print("SEO SIGNAL SUMMARY")
print("="*80)
print(f"\nTotal cert pages audited: {total}")
print(f"\n{'Signal':<30} {'Pass':>6}  {'Fail':>6}  {'Pass%':>8}")
print("-"*55)

signal_map = {
    'Breadcrumb': 'bc', 'Author Bio': 'auth', 'FAQ Schema': 'faq',
    'Internal Links': 'il', 'Meta Description': 'meta', 'Title Year': None
}
for label, key in signal_map.items():
    if key is None:
        passes = sum(1 for pd in pages_data if pd['title_flag'] == '✅2026')
        fails  = total - passes
    else:
        passes = sum(1 for pd in pages_data if pd['checks'].get(key,'') == '✅')
        fails  = total - passes
    flag = '🟢' if fails == 0 else ('🟡' if fails <= 3 else '🔴')
    print(f"{flag} {label:<28} {passes:>6}  {fails:>6}  {passes/total*100:>7.1f}%")

# Detail any fails
print("\n── Remaining issues ──")
any_issue = False
for label, key in signal_map.items():
    if key is None:
        fails = [pd['slug'] for pd in pages_data if pd['title_flag'] != '✅2026']
    else:
        fails = [pd['slug'] for pd in pages_data if pd['checks'].get(key,'') != '✅']
    if fails:
        any_issue = True
        print(f"\n  {label} ({len(fails)} pages):")
        for s in fails:
            print(f"    {s}")
if not any_issue:
    print("  ✅ No SEO signal issues found!")

print("\n" + "="*80)
print("DEEP AUDIT COMPLETE")
print("="*80)
