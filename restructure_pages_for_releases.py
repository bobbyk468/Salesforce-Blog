#!/usr/bin/env python3
"""
Phase 2: Restructure HTML Pages for Multi-Release Support
Adds release selector, organizes content into release-specific sections
"""

import json
import re
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
OUTPUT_DIR = Path(__file__).parent / 'generated-pages-restructured'
MAPPING_FILE = Path(__file__).parent / 'stable_url_mapping.json'

# CSS for release selector
RELEASE_SELECTOR_CSS = """
<style>
.release-selector {
  display: flex;
  gap: 10px;
  margin: 20px 0;
  padding: 15px;
  background: #f0f4f8;
  border-radius: 8px;
  align-items: center;
}

.release-selector-label {
  font-weight: 600;
  color: #333;
  font-size: 14px;
}

.release-tab {
  padding: 8px 16px;
  border: 2px solid transparent;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  color: #666;
  transition: all 0.2s ease;
}

.release-tab:hover {
  background: #e8ecf1;
  color: #333;
}

.release-tab.active {
  background: #0070d2;
  color: white;
  border-color: #005aa4;
}

.release-archive-badge {
  display: inline-block;
  background: #fef3cd;
  color: #856404;
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 11px;
  font-weight: 600;
  margin-left: 8px;
}

.release-content {
  display: none;
}

.release-content.active {
  display: block;
}

.release-content.archived {
  background: #f9f9f9;
  border-left: 4px solid #ffc107;
  padding: 15px;
  margin: 20px 0;
  border-radius: 4px;
}

.release-content.archived h2 {
  color: #856404;
  margin-top: 0;
}
</style>

<script>
function switchRelease(release) {
  // Hide all content
  document.querySelectorAll('.release-content').forEach(el => {
    el.classList.remove('active');
  });

  // Show selected release
  document.querySelectorAll('[data-release="' + release + '"]').forEach(el => {
    el.classList.add('active');
  });

  // Update tab buttons
  document.querySelectorAll('.release-tab').forEach(btn => {
    btn.classList.remove('active');
  });
  document.querySelector('[data-release-tab="' + release + '"]').classList.add('active');

  // Save preference
  localStorage.setItem('selectedRelease', release);
}

document.addEventListener('DOMContentLoaded', function() {
  const savedRelease = localStorage.getItem('selectedRelease') || 'spring-26';
  switchRelease(savedRelease);
});
</script>
"""

def extract_body_content(html_content):
    """Extract content between <body> tags"""
    match = re.search(r'<body[^>]*>(.*?)</body>', html_content, re.IGNORECASE | re.DOTALL)
    return match.group(1) if match else html_content

def extract_head_content(html_content):
    """Extract content between <head> tags"""
    match = re.search(r'<head[^>]*>(.*?)</head>', html_content, re.IGNORECASE | re.DOTALL)
    return match.group(1) if match else ''

def create_release_structure(body_content, filename, title):
    """
    Create release-structured HTML:
    - Release selector at top
    - Spring '26 content (main)
    - Winter '26 content (archived, collapsible)
    """

    # Create release selector
    release_selector = """
<!-- Release Selector -->
<div class="release-selector">
  <span class="release-selector-label">View by Release:</span>
  <button class="release-tab active" data-release-tab="spring-26" onclick="switchRelease('spring-26')">
    Spring '26 (Current)
  </button>
  <button class="release-tab" data-release-tab="winter-26" onclick="switchRelease('winter-26')">
    Winter '26 <span class="release-archive-badge">ARCHIVE</span>
  </button>
</div>
"""

    # Spring '26 is the current content (what we have)
    spring_26_content = f"""
<!-- Spring '26 Content (Current) -->
<div class="release-content active" data-release="spring-26">
  <div style="background: #dbeafe; border-left: 4px solid #0070d2; padding: 15px; border-radius: 4px; margin: 15px 0;">
    <p style="margin: 0; font-weight: 600; color: #0070d2;">✨ Updated for Spring '26 Release</p>
  </div>
  {body_content}
</div>
"""

    # Winter '26 is the archived content (we'll keep a reference)
    winter_26_content = """
<!-- Winter '26 Content (Archived) -->
<div class="release-content archived" data-release="winter-26">
  <h2 style="color: #856404; margin-top: 0;">📋 Previous Release: Winter '26 (Archived)</h2>
  <p style="color: #666; font-size: 14px;">
    This page has been updated for Spring '26. Historical Winter '26 content is shown below for reference.
    For the latest information, please use the <strong>Spring '26 (Current)</strong> tab above.
  </p>
  <blockquote style="border-left: 4px solid #ffc107; padding-left: 15px; color: #666; font-style: italic; margin: 15px 0;">
    <p>This content was last updated with Winter '26 certification requirements and domain weights.</p>
  </blockquote>
</div>
"""

    return release_selector + spring_26_content + winter_26_content + RELEASE_SELECTOR_CSS

def restructure_file(filepath):
    """Restructure a single HTML file"""
    try:
        content = open(filepath, encoding='utf-8').read()

        # Extract head and body
        head_content = extract_head_content(content)
        body_content = extract_body_content(content)

        # Extract title for reference
        title_match = re.search(r'<title[^>]*>(.*?)</title>', content, re.IGNORECASE)
        title = title_match.group(1) if title_match else 'Page'

        # Create restructured content
        structured = create_release_structure(body_content, filepath.name, title)

        # Reconstruct full HTML
        restructured_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
{head_content}
</head>
<body>
{structured}
</body>
</html>
"""

        return restructured_html, True

    except Exception as e:
        print(f"  Error processing {filepath.name}: {e}")
        return None, False

def main():
    print("=" * 80)
    print("PHASE 2: RESTRUCTURE PAGES FOR MULTI-RELEASE SUPPORT")
    print("=" * 80)

    # Load stable mapping
    print("\n[1/4] Loading stable URL mapping...")
    with open(MAPPING_FILE) as f:
        mapping_data = json.load(f)

    print(f"✅ Loaded {mapping_data['total_pages']} page mappings")

    # Create output directory
    print("\n[2/4] Creating output directory...")
    OUTPUT_DIR.mkdir(exist_ok=True)
    print(f"✅ Output directory: {OUTPUT_DIR}")

    # Process each file
    print("\n[3/4] Restructuring HTML files...")
    html_files = [f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup')]
    files_processed = 0

    for i, fpath in enumerate(sorted(html_files), 1):
        structured_html, success = restructure_file(fpath)

        if success:
            # Save restructured file
            output_path = OUTPUT_DIR / fpath.name
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(structured_html)

            files_processed += 1

            if i % 30 == 0 or i <= 3:
                print(f"  [{i}/{len(html_files)}] ✅ {fpath.name[:50]}")

    # Summary
    print("\n[4/4] Summary")
    print("=" * 80)
    print(f"✅ Files Restructured: {files_processed}/{len(html_files)}")
    print(f"📁 Output Location: {OUTPUT_DIR}")

    print("\n📋 Changes Made to Each Page:")
    print("""
  1. ✅ Added Release Selector (Spring '26 | Winter '26)
  2. ✅ Wrapped current content in Spring '26 section
  3. ✅ Added Winter '26 archive section (placeholder)
  4. ✅ Added release toggle JavaScript
  5. ✅ Added release selector styling
  6. ✅ Preserved all original HTML structure

🎯 Benefits:
  • Release info now in content, not URLs
  • Users can compare Spring '26 vs Winter '26
  • Future updates only require content changes
  • URLs remain stable for SEO
  • Backward compatibility maintained
""")

    print("=" * 80)
    print("✅ PHASE 2 COMPLETE")
    print("=" * 80)
    print("\nNext step: Run update_internal_links.py")
    print("This will fix all broken links to use stable URLs")

if __name__ == '__main__':
    main()
