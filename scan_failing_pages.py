"""
Targeted scan: fetch the 36 still-failing pages/posts from Blogger
and find every text color that fails 4.5:1 on white.
"""
import re, math
from collections import Counter, defaultdict
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BLOG_ID = '2970751047681084253'
creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)

# Pages/posts still flagged with contrast failures in round 8 audit
FAILING_TITLES = {
    'Salesforce Tableau Consultant Exam Guide 2026',
    'Salesforce MuleSoft Integration Foundations Exam Guide 2026',
    'Salesforce MuleSoft Catalyst Consultant Exam Guide 2026',
    'Salesforce Certification Salary Guide 2026',
    'Salesforce Certification Glossary 2026: 60+ Key Terms',
    'Salesforce Exam Retake Policy & Recovery Plan 2026',
    'How Long Does It Take to Get a Salesforce Certification? (2026 Data)',
    'Which Salesforce Certification to Get First? 2026',
    'Salesforce Marketing Cloud Email Specialist Exam Guide 2026',
    'Salesforce MC Account Engagement Specialist 2026',
    'Salesforce MC Account Engagement Consultant 2026',
    'Salesforce Agentforce Specialist Exam Guide 2026',
    'Salesforce Slack Developer Exam Guide 2026',
    'Salesforce B2B Commerce Developer Exam Guide 2026',
    'Salesforce Industries CPQ Developer Exam Guide 2026',
    'Salesforce JavaScript Developer I Exam Guide 2026',
    'Salesforce OmniStudio Developer Exam Guide 2026',
    'Salesforce MC Developer Exam Guide 2026 (MCE-Dev-201)',
    'Salesforce Platform App Builder Exam Guide 2026 (CRT-402)',
    'Salesforce B2C Commerce Cloud Developer Exam 2026',
    'Salesforce Platform Developer II Exam Guide 2026 (PDII)',
    'Salesforce Platform Developer I Exam Guide 2026',
    'Salesforce Slack Administrator Certification Exam Guide 2026',
    'Salesforce Experience Cloud Consultant Exam Guide 2026',
    'Salesforce Marketing Cloud Administrator Exam Guide 2026',
    'Salesforce Advanced Administrator Exam Guide 2026',
    'All Salesforce Certifications 2026',
    'Salesforce MC Admin Certification Exam Guide 2026',
    "Salesforce AI Specialist Certification Exam Guide \u2013 Winter '26",
    "Salesforce CPQ Specialist Certification Exam Guide \u2013 Winter '26",
    "Salesforce Platform App Builder Certification Exam Guide \u2013 Winter '26",
    'Salesforce Industry & Data Cloud Certifications 2025',
    'Salesforce AI Specialist & Agentforce Certification Guide \u2013 Winter',
    'Salesforce Architect Certifications 2025 \u2013 Mastery Guide & Exam Pr',
    'Salesforce MC & CPQ Certifications 2025 Study Guide',
    'Salesforce Certification Guide 2025',
}


def linearize(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(r, g, b):
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_on_white(hex_color):
    h = hex_color.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None
    L = luminance(r, g, b)
    return 1.05 / (L + 0.05)


# Match text color only (not background-color or border-color)
TEXT_COLOR_RE = re.compile(r'(?<![a-z-])color\s*:\s*(#[0-9a-fA-F]{3,6})', re.IGNORECASE)
# Also match background-color to detect colored backgrounds paired with white text
BG_COLOR_RE = re.compile(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})', re.IGNORECASE)
STYLE_ATTR_RE = re.compile(r'style\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)
STYLE_BLOCK_RE = re.compile(r'<style[^>]*>(.*?)</style>', re.DOTALL | re.IGNORECASE)


def fetch_all(method, **kwargs):
    items, token = [], None
    while True:
        resp = method.list(blogId=BLOG_ID, fields='items(id,title,content),nextPageToken',
                           maxResults=50, pageToken=token, **kwargs).execute()
        items.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token:
            break
    return items


print('Fetching pages...')
pages = fetch_all(service.pages())
print('Fetching posts...')
posts = fetch_all(service.posts(), status='LIVE')

all_items = pages + posts

fg_counter = Counter()
bg_counter = Counter()
color_titles = defaultdict(set)
# Also store (bg, fg) pairs found in same style block
paired_styles = []  # list of (title, bg, fg)

for item in all_items:
    title = item.get('title', '')
    # Normalize title for matching (handle HTML entities)
    norm_title = title.replace('&amp;', '&').replace('&#39;', "'")

    # Check if this is one of the failing pages
    match = (title in FAILING_TITLES or norm_title in FAILING_TITLES or
             any(ft in title or title in ft for ft in FAILING_TITLES))
    if not match:
        continue

    content = item.get('content', '')

    def scan_css(css_text):
        fg_colors = TEXT_COLOR_RE.findall(css_text)
        bg_colors = BG_COLOR_RE.findall(css_text)
        for c in fg_colors:
            c = c.lower()
            fg_counter[c] += 1
            color_titles[c].add(title[:60])
        for c in bg_colors:
            c = c.lower()
            bg_counter[c] += 1
        # Pair detection
        if fg_colors and bg_colors:
            for fg in fg_colors:
                for bg in bg_colors:
                    paired_styles.append((title[:50], bg.lower(), fg.lower()))

    for style_val in STYLE_ATTR_RE.findall(content):
        scan_css(style_val)
    for block in STYLE_BLOCK_RE.findall(content):
        scan_css(block)

print(f'\n=== ALL TEXT COLORS IN FAILING PAGES (failing < 4.5:1 on white) ===')
all_failing = []
for color, count in fg_counter.most_common(100):
    ratio = contrast_on_white(color)
    if ratio is None:
        continue
    if ratio < 4.5:
        all_failing.append((color, ratio, count))

all_failing.sort(key=lambda x: x[2], reverse=True)
for color, ratio, count in all_failing:
    titles_s = '; '.join(list(color_titles[color])[:2])
    print(f'  {color:20s}  ratio={ratio:.2f}  {count:4d}x  {titles_s}')

print(f'\nTotal unique failing text colors: {len(all_failing)}')

print(f'\n=== WHITE TEXT (#fff/#ffffff) WITH PAIRED BACKGROUNDS ===')
white_pairs = [(title, bg, fg) for title, bg, fg in paired_styles
               if fg in ('#fff', '#ffffff')]
# Show unique bg colors paired with white text
from collections import Counter as Ctr
white_bg = Ctr(bg for _, bg, _ in white_pairs)
for bg, count in white_bg.most_common(20):
    ratio_bg_on_white = contrast_on_white(bg)  # contrast of bg color vs white
    ratio_white_on_bg = None
    h = bg.lstrip('#')
    if len(h) == 6:
        try:
            r2, g2, b2 = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            L_bg = luminance(r2, g2, b2)
            ratio_white_on_bg = (1.05) / (L_bg + 0.05)  # white on this bg
        except:
            pass
    print(f'  bg={bg:15s}  white-on-bg={ratio_white_on_bg:.2f if ratio_white_on_bg else "???"}  {count}x')
