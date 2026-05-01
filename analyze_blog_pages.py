import argparse
import requests
from bs4 import BeautifulSoup
import concurrent.futures
from urllib.parse import urljoin
import xml.etree.ElementTree as ET
import re

SITEMAP_URL = "https://salesforcesamples.blogspot.com/sitemap.xml"
OUTPUT_FILE = "BLOG_AUDIT_REPORT.md"
# Default quick-test size when neither --all nor --limit is passed from CLI.
DEFAULT_LIMIT = 5

def get_urls_from_sitemap(url):
    print(f"Fetching sitemap: {url}")
    try:
        response = requests.get(url, timeout=10)
        root = ET.fromstring(response.content)
        urls = []
        
        # Sitemaps typically use XML namespaces
        for loc in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
            urls.append(loc.text)
            
        # Fallback if no namespace is used
        if not urls:
            for loc in root.findall('.//loc'):
                urls.append(loc.text)
                
        return urls
    except Exception as e:
        print(f"Failed to fetch sitemap: {e}")
        return []

def check_relevance(title, text):
    """
    Basic NLP heuristic: Checks if the core words in the title actually
    appear frequently in the content body.
    """
    stopwords = {'how', 'to', 'and', 'the', 'a', 'for', 'on', 'in', 'of', 'with', 'is', 'your', 'top', 'guide', 'part', 'what'}
    words = re.findall(r'\b[a-zA-Z]{3,}\b', title.lower())
    keywords = [w for w in words if w not in stopwords]
    
    if not keywords:
        return "Unable to determine (no clear keywords in title)", {}
        
    text_lower = text.lower()
    matches = {kw: text_lower.count(kw) for kw in keywords}
    
    # Score based on how many title keywords appear prominently (> 2 times) in the content
    score = sum(1 for count in matches.values() if count >= 2) / len(keywords)
    
    if score >= 0.7:
        feedback = "✅ Highly Relevant: Main title topics are well-represented in the content."
    elif score >= 0.4:
        feedback = "🟡 Somewhat Relevant: Some title topics appear, but content might drift."
    else:
        feedback = "🔴 Low Relevance: The content barely mentions the keywords in the title! Review needed."
        
    return feedback, matches

def check_link(url):
    try:
        # Use a short timeout and HEAD request for speed
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        res = requests.head(url, headers=headers, timeout=5, allow_redirects=True)
        if res.status_code >= 400:
            # Sometimes servers reject HEAD requests. Fallback to GET to be sure.
            res = requests.get(url, headers=headers, timeout=5, stream=True)
        return url, res.status_code
    except requests.RequestException:
        return url, 0  # 0 indicates connection error / timeout

def analyze_page(page_url):
    print(f"Analyzing: {page_url}")
    try:
        html = requests.get(page_url, timeout=10).text
        soup = BeautifulSoup(html, 'html.parser')
        
        title = (
            soup.title.get_text(strip=True)
            if soup.title
            else "No Title"
        )
        
        # Try to extract just the main article content, ignoring sidebars/footers
        main_content = soup.find('main') or soup.find('div', class_='post-body') or soup.body
        text = main_content.get_text(separator=' ', strip=True) if main_content else ""
        
        relevance_feedback, kw_matches = check_relevance(title, text)
        
        # Find all <a> tags
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            if href.startswith('http'):
                links.append(href)
            elif href.startswith('/'):
                links.append(urljoin(page_url, href))
                
        links = list(set(links)) # Remove duplicates
        
        broken_links = []
        # Speed up link checking using concurrency with more workers for I/O bound tasks
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            results = executor.map(check_link, links)
            for url, status in results:
                if status >= 400 or status == 0:
                    broken_links.append((url, status))
                    
        return {
            'url': page_url,
            'title': title,
            'relevance': relevance_feedback,
            'kw_matches': kw_matches,
            'total_links': len(links),
            'broken_links': broken_links
        }
    except Exception as e:
        print(f"Error analyzing {page_url}: {e}")
        return None

def generate_report(results):
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("# Blog Content & Link Audit Report\n\n")
        f.write(f"**Total Pages Analyzed**: {len(results)}\n\n")
        
        for res in results:
            if not res: continue
            f.write(f"## 📄 Page: {res['title']}\n")
            f.write(f"**URL**: {res['url']}\n\n")
            
            f.write(f"### Content Relevance\n")
            f.write(f"- **Status**: {res['relevance']}\n")
            f.write(f"- **Keyword Density Match**: {res['kw_matches']}\n\n")
            
            f.write(f"### Link Health\n")
            f.write(f"- **Total Links Found**: {res['total_links']}\n")
            if res['broken_links']:
                f.write("- **🔴 Broken Links Found**:\n")
                for link, status in res['broken_links']:
                    reason = "Timeout / Invalid" if status == 0 else f"HTTP {status}"
                    f.write(f"  - `{link}` -> **{reason}**\n")
            else:
                f.write("- **✅ All internal and external links are working.**\n")
            f.write("\n---\n\n")
    print(f"\n✅ Report successfully generated and saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Audit blog pages from sitemap: title/body keyword overlap + link HTTP checks.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Analyze every URL in the sitemap (no limit).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        metavar="N",
        help=f"Analyze at most N pages (default without --all: {DEFAULT_LIMIT}).",
    )
    args = parser.parse_args()

    urls = get_urls_from_sitemap(SITEMAP_URL)
    if args.all:
        pass  # use full list
    elif args.limit is not None:
        urls = urls[: max(0, args.limit)]
    else:
        urls = urls[:DEFAULT_LIMIT]

    print(f"Pages to analyze: {len(urls)}")
    results = [analyze_page(url) for url in urls]
    generate_report(results)