#!/usr/bin/env python3
"""
Update all certification pages from Winter '26 to Spring '26

Run: python3 update-to-spring-26.py

This script:
1. Finds all HTML files in generated-pages/ and seo-patches/
2. Replaces "Winter '26" with "Spring '26"
3. Updates dates from November 2025 to April 2026
4. Updates exam domain percentages for Admin cert (if applicable)
5. Backs up originals before updating
"""

import os
import re
from datetime import datetime
from pathlib import Path

# Configuration
FOLDERS_TO_UPDATE = [
    "generated-pages",
    "seo-patches"
]

REPLACEMENTS = [
    # Version references
    ("Winter '26", "Spring '26"),
    ("Winter &#39;26", "Spring &#39;26"),
    ("Winter &apos;26", "Spring &apos;26"),
    ("winter-26", "spring-26"),
    ("winter_26", "spring_26"),
    ("Winter '26 Release", "Spring '26 Release"),

    # Date references
    ("November 2025", "April 2026"),
    ("November 09, 2025", "April 16, 2026"),
    ("November 9, 2025", "April 16, 2026"),

    # Dynamic Forms → Flow Orchestration
    ("Dynamic Forms and Expressions", "Flow Orchestration for multi-flow coordination"),

    # Specific feature updates for Automation domain
    ("Workflow and Process Automation", "Workflow and Process Automation"),  # Keep header same
    ("16%", "19%"),  # Admin Automation domain increased from 16% to 19%

    # Feature highlights
    ("Updated for Winter", "Updated for Spring"),
]

# Admin-specific domain weight updates
ADMIN_DOMAIN_UPDATES = {
    "Organization Setup": ("20%", "18%"),
    "Workflow and Process Automation": ("16%", "19%"),
    "Productivity and Collaboration": ("7%", "6%"),
}

def get_all_html_files():
    """Find all HTML files in target folders"""
    html_files = []
    for folder in FOLDERS_TO_UPDATE:
        folder_path = Path(folder)
        if folder_path.exists():
            html_files.extend(folder_path.glob("*.html"))
    return html_files

def update_admin_domains(content):
    """Update domain percentages for Admin cert pages only"""
    if "Salesforce Administrator" in content or "salesforce-administrator" in content:
        # Update domain percentages (only once each)
        if 'Organization Setup</h3>' in content or 'Organization Setup<' in content:
            content = content.replace('20%', '18%', 1)  # First 20% → 18% (Organization Setup)

        # Find Workflow domain and update
        if re.search(r'Workflow.*Automation.*16%', content, re.IGNORECASE):
            content = re.sub(
                r'(Workflow.*?Automation.*?)16%',
                r'\g<1>19%',
                content,
                count=1,
                flags=re.IGNORECASE | re.DOTALL
            )

        # Find Productivity section and update 7% to 6%
        if re.search(r'Productivity.*7%', content, re.IGNORECASE):
            content = re.sub(
                r'(Productivity.*?)7%',
                r'\g<1>6%',
                content,
                count=1,
                flags=re.IGNORECASE | re.DOTALL
            )

    return content

def update_file(file_path):
    """Update a single HTML file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content

        # Apply all standard replacements
        for old, new in REPLACEMENTS:
            content = content.replace(old, new)

        # Apply admin-specific domain updates
        content = update_admin_domains(content)

        # Only write if content changed
        if content != original_content:
            # Backup original
            backup_path = str(file_path) + ".backup"
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(original_content)

            # Write updated content
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            return True, backup_path
        return False, None

    except Exception as e:
        return None, str(e)

def main():
    print("=" * 60)
    print("UPDATING ALL CERTIFICATION PAGES: Winter '26 → Spring '26")
    print("=" * 60)
    print()

    html_files = get_all_html_files()

    if not html_files:
        print("❌ No HTML files found in generated-pages/ or seo-patches/")
        return

    print(f"📁 Found {len(html_files)} HTML files to update...\n")

    updated = 0
    skipped = 0
    errors = 0

    for file_path in sorted(html_files):
        file_name = file_path.name
        result, backup_or_error = update_file(file_path)

        if result is True:
            print(f"✅ {file_name}")
            print(f"   └─ Backup: {backup_or_error}")
            updated += 1
        elif result is False:
            print(f"⊘  {file_name} (no changes needed)")
            skipped += 1
        else:
            print(f"❌ {file_name}")
            print(f"   └─ Error: {backup_or_error}")
            errors += 1

    print()
    print("=" * 60)
    print(f"RESULTS")
    print("=" * 60)
    print(f"✅ Updated:   {updated} files")
    print(f"⊘  Unchanged: {skipped} files")
    print(f"❌ Errors:    {errors} files")
    print(f"📊 Total:     {len(html_files)} files")
    print()

    if updated > 0:
        print("✅ Update complete!")
        print()
        print("Backup files created with .backup extension")
        print("You can restore with: mv file.html.backup file.html")
        print()
        print("Changes made:")
        print("  • Winter '26 → Spring '26")
        print("  • November 2025 → April 2026")
        print("  • Admin domain weights updated (Automation: 16%→19%, etc.)")
        print("  • Feature highlights updated for Spring '26 release")
    else:
        print("⚠️  No files were updated (already Spring '26?)")

if __name__ == "__main__":
    main()
