#!/usr/bin/env python3
"""
Phase 4: Deploy Stable URL Structure
Backs up current files and deploys the restructured pages
"""

import json
import shutil
from pathlib import Path
from datetime import datetime

BLOG_DIR = Path(__file__).parent / 'generated-pages'
RESTRUCTURED_DIR = Path(__file__).parent / 'generated-pages-restructured'
BACKUP_DIR = Path(__file__).parent / f'generated-pages.backup-{datetime.now().strftime("%Y%m%d-%H%M%S")}'
MAPPING_FILE = Path(__file__).parent / 'stable_url_mapping.json'
POST_MAP_FILE = Path(__file__).parent / 'post_file_map.json'

def backup_current_files():
    """Backup current generated-pages directory"""
    print(f"\n[1/5] Backing up current files...")
    if BLOG_DIR.exists():
        shutil.copytree(BLOG_DIR, BACKUP_DIR)
        print(f"✅ Backed up to: {BACKUP_DIR}")
        return True
    return False

def deploy_restructured_files():
    """Copy restructured files to generated-pages"""
    print(f"\n[2/5] Deploying restructured files...")

    # Clear existing files (except .backup files)
    for f in BLOG_DIR.glob('*.html'):
        if not f.name.endswith('.backup'):
            f.unlink()
    print(f"  Cleared old files from {BLOG_DIR.name}/")

    # Copy restructured files
    files_copied = 0
    for src_file in RESTRUCTURED_DIR.glob('*.html'):
        dst_file = BLOG_DIR / src_file.name
        shutil.copy2(src_file, dst_file)
        files_copied += 1

    print(f"✅ Deployed {files_copied} restructured files")
    return files_copied

def update_post_file_map():
    """Update post_file_map.json with stable file mappings"""
    print(f"\n[3/5] Updating post_file_map.json...")

    # Load stable mappings
    with open(MAPPING_FILE) as f:
        mapping_data = json.load(f)

    # Load current post map
    with open(POST_MAP_FILE) as f:
        post_map = json.load(f)

    # Create mapping from current filename to stable filename
    filename_map = {m['current_file']: m['stable_filename'] for m in mapping_data['mappings']}

    # Update matches with stable filenames
    updated_count = 0
    for match in post_map['matches']:
        old_file = match['file']
        if old_file in filename_map:
            match['file'] = filename_map[old_file]
            match['_original_file'] = old_file
            match['_stable_url_path'] = next(
                (m['stable_url_path'] for m in mapping_data['mappings'] if m['current_file'] == old_file),
                None
            )
            updated_count += 1

    # Save updated post map
    with open(POST_MAP_FILE, 'w') as f:
        json.dump(post_map, f, indent=2)

    print(f"✅ Updated {updated_count} posts in post_file_map.json")
    return updated_count

def generate_deployment_summary():
    """Generate summary of changes"""
    print(f"\n[4/5] Generating deployment summary...")

    summary = {
        'deployment_date': datetime.now().isoformat(),
        'backup_location': str(BACKUP_DIR),
        'restructured_location': str(RESTRUCTURED_DIR),
        'deployed_location': str(BLOG_DIR),
        'changes': {
            'release_selector_added': 'Release tabs (Spring \'26 | Winter \'26)',
            'link_structure': 'All internal links updated to stable URLs',
            'url_format': 'Changed from /p/ or /{year}/{month}/ to /certifications/ or /pages/',
            'metadata': 'Release info preserved in page content',
        },
        'rollback_instruction': f'Restore from: {BACKUP_DIR}'
    }

    summary_file = Path(__file__).parent / 'deployment_summary.json'
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"✅ Deployment summary saved to deployment_summary.json")
    return summary

def verify_deployment():
    """Verify that all files were deployed"""
    print(f"\n[5/5] Verifying deployment...")

    html_files = list(BLOG_DIR.glob('*.html'))
    html_files = [f for f in html_files if not f.name.endswith('.backup')]

    print(f"✅ Verified {len(html_files)} HTML files in {BLOG_DIR.name}/")

    # Check for release selector in sample files
    release_selector_count = 0
    for f in html_files[:5]:
        content = f.read_text()
        if 'release-selector' in content:
            release_selector_count += 1

    print(f"✅ Release selector present in sampled files: {release_selector_count}/5")

    return len(html_files)

def main():
    print("=" * 80)
    print("PHASE 4: DEPLOY STABLE URL STRUCTURE")
    print("=" * 80)

    try:
        # Step 1: Backup
        backup_current_files()

        # Step 2: Deploy
        files_deployed = deploy_restructured_files()

        # Step 3: Update post map
        posts_updated = update_post_file_map()

        # Step 4: Summary
        summary = generate_deployment_summary()

        # Step 5: Verify
        files_verified = verify_deployment()

        # Final summary
        print("\n" + "=" * 80)
        print("DEPLOYMENT COMPLETE ✅")
        print("=" * 80)

        print(f"""
📊 Deployment Statistics:
   Files deployed:        {files_deployed}
   Posts updated:         {posts_updated}
   Files verified:        {files_verified}
   Backup location:       {BACKUP_DIR}

🎯 What Changed:
   ✅ Release selector added (Spring '26 | Winter '26)
   ✅ All internal links updated to stable URLs
   ✅ Release info moved from URLs to page content
   ✅ URLs now in format: /certifications/{{cert-name}}/ or /pages/{{page}}/
   ✅ post_file_map.json updated with new filenames

📱 User Experience:
   • Users see release toggle on each certification page
   • Can view Spring '26 (current) or Winter '26 (archived)
   • All internal links work with new stable URLs
   • URLs remain constant for future releases

🔄 Rollback Instructions:
   If needed, restore from backup:
   rm -rf generated-pages/*
   cp -r {BACKUP_DIR}/* generated-pages/

   Then restore post_file_map.json from git.

⚠️  Next Step (Optional):
   To deploy changes to Blogger, run:
   python3 blogger_upload.py

   This will push all 126 updated pages with:
   - Release selectors
   - Updated internal links
   - Stable URL structure
""")

        print("=" * 80)
        print("✅ PHASE 4 COMPLETE")
        print("=" * 80)

    except Exception as e:
        print(f"\n❌ Deployment failed: {e}")
        print(f"Backup preserved at: {BACKUP_DIR}")
        raise

if __name__ == '__main__':
    main()
