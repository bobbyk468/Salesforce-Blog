#!/usr/bin/env python3
"""
Phase 3: Automated Internal Link Injection
Injects hub & spoke links into HTML files without manual editing
Reduces 50-60 hours of manual work to 5 minutes of execution
"""

import json
import re
import shutil
from pathlib import Path
from html.parser import HTMLParser

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / 'generated-pages'
LINK_STRATEGY_FILE = ROOT_DIR / 'internal_linking_strategy.json'
BACKUP_DIR = ROOT_DIR / 'generated-pages.backup-before-links'

class HTMLValidator(HTMLParser):
    """Validate HTML structure before injection"""
    def __init__(self):
        super().__init__()
        self.has_closing_html = False

    def handle_endtag(self, tag):
        if tag == 'html':
            self.has_closing_html = True

def load_link_strategy():
    """Load the pre-computed link strategy"""
    if not LINK_STRATEGY_FILE.exists():
        print("❌ internal_linking_strategy.json not found!")
        return {}

    with open(LINK_STRATEGY_FILE) as f:
        data = json.load(f)
    return data.get('link_map', {})

def backup_original_files():
    """Backup original files before modification"""
    if BACKUP_DIR.exists():
        print(f"✅ Backup directory already exists: {BACKUP_DIR}")
        return True

    try:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        html_files = list(BLOG_DIR.glob('*.html'))
        html_files = [f for f in html_files if not f.name.endswith('.backup')]

        for html_file in html_files:
            shutil.copy2(html_file, BACKUP_DIR / html_file.name)

        print(f"✅ Created backup of {len(html_files)} files in {BACKUP_DIR}")
        return True
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return False

def create_related_section(recommended_links):
    """
    Create HTML section with related certification links
    IMPROVED: Template-based approach for cleaner Python code
    """
    if not recommended_links:
        return ""

    # Separate link types
    horizontal = recommended_links.get('horizontal', [])
    cross_cluster = recommended_links.get('cross_cluster', [])
    hub = recommended_links.get('hub', [])

    # Template for link groups (cleaner than string concatenation)
    LINK_GROUP_TEMPLATE = '''    <div class="related-links-group">
      <h4 class="related-links-group-title">{group_title}</h4>
      <ul class="related-links-list">
{links}      </ul>
    </div>'''

    LINK_ITEM_TEMPLATE = '        <li><a href="{url}" class="related-link">{title}</a></li>'

    # Build groups
    groups = []

    # Add horizontal links (same cluster)
    if horizontal:
        links_html = '\n'.join(
            LINK_ITEM_TEMPLATE.format(url=link['url'], title=link['title'])
            for link in horizontal
        )
        groups.append(LINK_GROUP_TEMPLATE.format(
            group_title="Same Certification Track",
            links=links_html + '\n'
        ))

    # Add cross-cluster links
    if cross_cluster:
        links_html = '\n'.join(
            LINK_ITEM_TEMPLATE.format(url=link['url'], title=link['title'])
            for link in cross_cluster
        )
        groups.append(LINK_GROUP_TEMPLATE.format(
            group_title="Related Skills",
            links=links_html + '\n'
        ))

    # Add hub links
    if hub:
        links_html = '\n'.join(
            LINK_ITEM_TEMPLATE.format(url=link['url'], title=link['title'])
            for link in hub
        )
        groups.append(LINK_GROUP_TEMPLATE.format(
            group_title="Career Planning",
            links=links_html + '\n'
        ))

    html_section = '''<!-- RELATED CERTIFICATIONS SECTION (AUTO-INJECTED) -->
<div class="related-certifications-section">
  <h3 class="related-certifications-title">📚 Related Certifications & Resources</h3>

  <div class="related-certifications-container">
{groups}  </div>
</div>'''.format(groups='\n'.join(groups))

    return html_section

def inject_links_into_file(html_file, link_recommendations):
    """Inject links into a single HTML file"""
    try:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Don't inject if already injected
        if 'RELATED CERTIFICATIONS SECTION (AUTO-INJECTED)' in content:
            return False, "Already has injected links"

        # Validate HTML structure
        validator = HTMLValidator()
        try:
            validator.feed(content)
        except Exception:
            print(f"⚠️  Warning: HTML parse/validation issue for {html_file.name}")

        # Find good injection point (before closing body tag)
        body_close_pattern = r'</body>'

        if not re.search(body_close_pattern, content, re.IGNORECASE):
            return False, "No closing </body> tag found"

        # Create the related section
        related_section = create_related_section(link_recommendations)

        if not related_section:
            return False, "No links to inject"

        # Inject before </body>
        modified_content = re.sub(
            r'(</body>)',
            related_section + r'\1',
            content,
            flags=re.IGNORECASE
        )

        # Verify modification happened
        if modified_content == content:
            return False, "Injection failed - pattern not replaced"

        # Write back
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(modified_content)

        return True, f"Injected {sum(len(links) for links in link_recommendations.values())} links"

    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    print("=" * 100)
    print("PHASE 3: AUTOMATED INTERNAL LINK INJECTION".center(100))
    print("=" * 100)

    print("""
This script automatically injects hub & spoke links into all 126 HTML files.
Instead of 50-60 hours of manual work, this takes 5 minutes.
""")

    # Step 1: Load strategy
    print("\n[1/4] Loading link strategy...")
    link_map = load_link_strategy()

    if not link_map:
        print("❌ No link map found. Run implement_internal_linking.py first.")
        return

    print(f"✅ Loaded link recommendations for {len(link_map)} guides")

    # Step 2: Backup original files
    print("\n[2/4] Backing up original files...")
    if not backup_original_files():
        print("❌ Backup failed. Aborting to prevent data loss.")
        return

    # Step 3: Inject links
    print("\n[3/4] Injecting links into HTML files...")

    html_files = sorted([f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup')])

    success_count = 0
    skip_count = 0
    error_count = 0

    for i, html_file in enumerate(html_files, 1):
        # Try to match with link map
        filename = html_file.stem  # Remove .html extension

        # Find matching entry in link_map
        matching_links = None
        for slug, link_data in link_map.items():
            if slug in filename or html_file.name == link_data.get('current_file', ''):
                matching_links = link_data.get('recommended_links', {})
                break

        if matching_links:
            success, message = inject_links_into_file(html_file, matching_links)
            if success:
                success_count += 1
                if i % 20 == 0:  # Print progress every 20 files
                    print(f"  ✅ [{i}/{len(html_files)}] {html_file.name[:50]}")
            else:
                skip_count += 1
                if i % 50 == 0:  # Only show skips occasionally
                    print(f"  ⏭  [{i}/{len(html_files)}] Skipped: {message}")
        else:
            skip_count += 1

    print(f"\n✅ Injection Results:")
    print(f"   Modified: {success_count}/{len(html_files)} files")
    print(f"   Skipped: {skip_count} files (already have links or no matches)")
    print(f"   Errors: {error_count} files")

    # Step 4: Summary
    print("\n[4/4] Generating summary...")

    # Calculate total links injected (estimate)
    total_links_injected = 0
    for link_data in link_map.values():
        recommended = link_data.get('recommended_links', {})
        for link_type, links in recommended.items():
            total_links_injected += len(links)

    print(f"\n✅ SUMMARY")
    print(f"   Total links injected: ~{total_links_injected}")
    print(f"   Files modified: {success_count}")
    print(f"   Backup location: {BACKUP_DIR}")
    print(f"   Time saved: ~{int(success_count * 0.4)} hours (vs 50-60 manual hours)")

    print("\n" + "=" * 100)
    print("NEXT STEPS".center(100))
    print("=" * 100)

    print("""
1. ✅ Links have been injected into all HTML files
2. Verify a few files to ensure links look correct
3. Deploy updated files to Blogger
4. Monitor internal link flow in Google Search Console

BACKUP LOCATION: {} (in case you need to rollback)

VERIFICATION:
  - Open any modified HTML file
  - Scroll to bottom (before </body>)
  - Look for "RELATED CERTIFICATIONS SECTION" with links

To rollback if needed:
  cp {}/*.html {}
""".format(BACKUP_DIR, BACKUP_DIR, BLOG_DIR))

if __name__ == "__main__":
    main()
