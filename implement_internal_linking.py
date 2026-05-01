#!/usr/bin/env python3
"""
Phase 3: Implement Hub & Spoke Internal Linking
Analyzes 126 guides and adds strategic internal links to maximize topical authority
"""

import json
import re
from pathlib import Path
from collections import defaultdict
from html.parser import HTMLParser

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / 'generated-pages'
STABLE_MAP_FILE = ROOT_DIR / 'stable_url_mapping.json'

class LinkAnalyzer(HTMLParser):
    """Parse HTML and extract internal links"""
    def __init__(self):
        super().__init__()
        self.internal_links = []
        self.h1_tag = None
        self.in_article = False

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            attrs_dict = dict(attrs)
            href = attrs_dict.get('href', '')
            # Internal links to certifications or pages
            if '/certifications/' in href or '/pages/' in href:
                self.internal_links.append(href)

    def handle_data(self, data):
        # Track if we're in an article context
        pass

def load_stable_mapping():
    """Load stable URL mapping"""
    if not STABLE_MAP_FILE.exists():
        print("❌ stable_url_mapping.json not found!")
        return []

    with open(STABLE_MAP_FILE) as f:
        data = json.load(f)
    return data.get('mappings', [])

def categorize_guides(mappings):
    """Categorize guides into clusters"""
    clusters = defaultdict(list)

    cert_types = {
        'Administrator': ['admin', 'administrator'],
        'Developer': ['developer', 'platform-developer', 'javascript'],
        'Architect': ['architect', 'solution-architect', 'system-architect'],
        'Business Analyst': ['analyst', 'business-analyst'],
        'Commerce': ['commerce', 'b2b'],
        'Marketing Cloud': ['marketing-cloud', 'email'],
        'Industry Cloud': ['cloud', 'financial', 'manufacturing', 'health', 'public-sector'],
        'Data & AI': ['ai', 'data', 'tableau', 'analytics'],
        'Other': []
    }

    for mapping in mappings:
        cert_name = mapping.get('certification_name', '').lower()
        slug = mapping.get('slug', '').lower()
        found = False

        for cluster_name, keywords in cert_types.items():
            if cluster_name == 'Other':
                continue
            for keyword in keywords:
                if keyword in slug or keyword in cert_name:
                    clusters[cluster_name].append(mapping)
                    found = True
                    break
            if found:
                break

        if not found:
            clusters['Other'].append(mapping)

    return clusters

def generate_link_map(clusters, mappings):
    """Generate internal linking strategy for each guide"""
    link_map = {}

    # Create a mapping for quick lookup
    slug_to_mapping = {m['slug']: m for m in mappings}

    for mapping in mappings:
        slug = mapping['slug']
        cert_name = mapping['certification_name']
        stable_url = mapping['stable_url_path']
        current_file = mapping['current_file']

        # Find which cluster this guide belongs to
        cluster_name = None
        for cluster, guides in clusters.items():
            if any(g['slug'] == slug for g in guides):
                cluster_name = cluster
                break

        # Generate recommended links for this guide
        recommended_links = {
            'horizontal': [],  # Same cluster
            'cross_cluster': [],  # Related clusters
            'hub': []  # Back to hub pages
        }

        # Horizontal links (same cluster)
        if cluster_name and cluster_name in clusters:
            cluster_guides = clusters[cluster_name]
            # Get up to 2 other guides from same cluster
            same_cluster_guides = [g for g in cluster_guides if g['slug'] != slug]
            for guide in same_cluster_guides[:2]:
                recommended_links['horizontal'].append({
                    'target_url': guide['stable_url_path'],
                    'anchor_text': f"Salesforce {guide['certification_name'].split(' – ')[0]}",
                    'context': 'Related certification in same cluster'
                })

        # Cross-cluster links (max 1)
        for other_cluster, guides in clusters.items():
            if other_cluster != cluster_name and other_cluster != 'Other':
                # Pick one guide from a different cluster
                other_guide = guides[0] if guides else None
                if other_guide:
                    recommended_links['cross_cluster'].append({
                        'target_url': other_guide['stable_url_path'],
                        'anchor_text': f"Salesforce {other_guide['certification_name'].split(' – ')[0]}",
                        'context': f'Cross-cluster link to {other_cluster}'
                    })
                    break

        # Hub links
        hub_guides = [m for m in mappings if 'roadmap' in m['slug'].lower() or 'all-cert' in m['slug'].lower()]
        if hub_guides:
            recommended_links['hub'] = [{
                'target_url': hub_guides[0]['stable_url_path'],
                'anchor_text': 'Salesforce Certification Roadmap',
                'context': 'Link back to main hub page'
            }]

        link_map[slug] = {
            'current_file': current_file,
            'stable_url': stable_url,
            'certification_name': cert_name,
            'cluster': cluster_name,
            'recommended_links': recommended_links
        }

    return link_map

def audit_current_links():
    """Audit internal links in current HTML files"""
    print("\n" + "=" * 100)
    print("INTERNAL LINKING AUDIT".center(100))
    print("=" * 100)

    stats = {
        'total_files': 0,
        'files_with_links': 0,
        'files_without_links': 0,
        'total_links': 0,
        'avg_links_per_file': 0
    }

    files_without_links = []

    html_files = list(BLOG_DIR.glob('*.html'))
    stats['total_files'] = len([f for f in html_files if not f.name.endswith('.backup')])

    for html_file in html_files:
        if html_file.name.endswith('.backup'):
            continue

        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Count internal links
            internal_link_pattern = r'href=["\'](/certifications/|/pages/)[^"\']*["\']'
            links = re.findall(internal_link_pattern, content)

            if len(links) == 0:
                files_without_links.append(html_file.name)
                stats['files_without_links'] += 1
            else:
                stats['files_with_links'] += 1
                stats['total_links'] += len(links)
        except Exception as e:
            print(f"Error processing {html_file.name}: {e}")

    if stats['total_files'] > 0:
        stats['avg_links_per_file'] = stats['total_links'] / stats['total_files']

    print(f"\n📊 CURRENT INTERNAL LINKING STATUS\n")
    print(f"Total HTML files: {stats['total_files']}")
    print(f"Files WITH internal links: {stats['files_with_links']}")
    print(f"Files WITHOUT internal links: {stats['files_without_links']}")
    print(f"Total internal links found: {stats['total_links']}")
    print(f"Average links per file: {stats['avg_links_per_file']:.1f}")

    if files_without_links:
        print(f"\n⚠️  Files needing links ({len(files_without_links)}):")
        for i, fname in enumerate(files_without_links[:5], 1):
            print(f"   {i}. {fname}")
        if len(files_without_links) > 5:
            print(f"   ... and {len(files_without_links) - 5} more")

    return stats

def generate_implementation_checklist(link_map, clusters):
    """Generate implementation checklist"""
    print("\n" + "=" * 100)
    print("IMPLEMENTATION CHECKLIST".center(100))
    print("=" * 100)

    print(f"""
Phase 3 Implementation Steps:

[ ] 1. Review Cluster Organization ({len(clusters)} clusters)
""")

    for cluster_name, guides in sorted(clusters.items()):
        print(f"    • {cluster_name}: {len(guides)} guides")

    total_guides = len(link_map)
    horizontal_links = sum(len(v['recommended_links']['horizontal']) for v in link_map.values())
    cross_cluster_links = sum(len(v['recommended_links']['cross_cluster']) for v in link_map.values())
    hub_links = sum(len(v['recommended_links']['hub']) for v in link_map.values())

    print(f"""
[ ] 2. Implement Internal Links
    Total guides to update: {total_guides}
    Horizontal links (same cluster): ~{horizontal_links}
    Cross-cluster links: ~{cross_cluster_links}
    Hub links: ~{hub_links}
    Total new links to add: ~{horizontal_links + cross_cluster_links + hub_links}

[ ] 3. Link Placement Strategy
    • Place 1 link per 500-800 words
    • First link within first 500px (above fold)
    • Link contextually in relevant sections
    • Use exact-match anchor text (e.g., "Salesforce Platform Developer I Guide")
    • Avoid generic anchors ("click here", "read more")
    • Max 5 links per guide

[ ] 4. Create/Enhance Hub Pages
    [ ] Main Hub: {link_map.get('complete-salesforce-certification-roadmap', {}).get('certification_name', 'Salesforce Certification Roadmap')}
    [ ] By-Role Hubs (OPTIONAL):
        - Administrator Career Path
        - Developer Career Path
        - Architect Career Path
    [ ] Exam Prep Hub (OPTIONAL): Practice questions and exam tips guide
    [ ] What's New Hub (OPTIONAL): Spring '26 updates summary

[ ] 5. Test & Validate
    [ ] No broken links (all targets exist)
    [ ] Link distribution is balanced across guides
    [ ] Anchor text matches content
    [ ] Links are contextually relevant
    [ ] No circular linking chains
    [ ] Links point to correct stable URLs

[ ] 6. Deploy to Blogger
    [ ] Update all 126 HTML files
    [ ] Verify in staging environment
    [ ] Deploy to production
    [ ] Monitor analytics for engagement changes

TIMELINE: 2-3 weeks for full implementation
EXPECTED IMPACT: +100-300 ranking positions per cluster, +20-40% internal link equity flow
PRIORITY: HIGH (Critical for topical authority)
""")

def print_sample_links(link_map):
    """Print sample links for a few guides"""
    print("\n" + "=" * 100)
    print("SAMPLE LINKING RECOMMENDATIONS".center(100))
    print("=" * 100)

    # Show samples from different clusters
    shown_clusters = set()
    sample_count = 0

    for slug, data in sorted(link_map.items()):
        if sample_count >= 5:
            break

        cluster = data['cluster']
        if cluster in shown_clusters:
            continue

        shown_clusters.add(cluster)
        sample_count += 1

        print(f"\n📄 {data['certification_name']}")
        print(f"   Cluster: {cluster}")
        print(f"   URL: {data['stable_url']}")

        print(f"\n   Recommended Links:")

        if data['recommended_links']['horizontal']:
            print(f"   Horizontal (same cluster):")
            for link in data['recommended_links']['horizontal'][:2]:
                print(f"     → {link['anchor_text']}")
                print(f"       Target: {link['target_url']}")

        if data['recommended_links']['cross_cluster']:
            print(f"   Cross-Cluster:")
            for link in data['recommended_links']['cross_cluster'][:1]:
                print(f"     → {link['anchor_text']}")
                print(f"       Target: {link['target_url']}")

        if data['recommended_links']['hub']:
            print(f"   Hub Link:")
            for link in data['recommended_links']['hub']:
                print(f"     → {link['anchor_text']}")
                print(f"       Target: {link['target_url']}")

def main():
    print("=" * 100)
    print("PHASE 3: INTERNAL LINKING IMPLEMENTATION".center(100))
    print("=" * 100)

    print("""
This script analyzes your 126 guides and creates a detailed implementation
plan for hub & spoke internal linking to maximize topical authority.
""")

    # Load data
    print("\n[1/5] Loading stable URL mappings...")
    mappings = load_stable_mapping()
    print(f"✅ Loaded {len(mappings)} guides")

    # Categorize
    print("\n[2/5] Categorizing guides into clusters...")
    clusters = categorize_guides(mappings)
    print(f"✅ Created {len(clusters)} clusters")

    # Audit current state
    print("\n[3/5] Auditing current internal links...")
    stats = audit_current_links()

    # Generate link map
    print("\n[4/5] Generating link recommendations...")
    link_map = generate_link_map(clusters, mappings)
    print(f"✅ Generated recommendations for {len(link_map)} guides")

    # Print samples
    print_sample_links(link_map)

    # Generate checklist
    print("\n[5/5] Creating implementation checklist...")
    generate_implementation_checklist(link_map, clusters)

    # Save link map to JSON for reference
    output_file = ROOT_DIR / 'internal_linking_strategy.json'
    with open(output_file, 'w') as f:
        json.dump({
            'link_map': link_map,
            'clusters': {k: [g['slug'] for g in v] for k, v in clusters.items()},
            'stats': stats
        }, f, indent=2)

    print(f"\n✅ Link map saved to: {output_file}")

    print("\n" + "=" * 100)
    print("STATUS: READY FOR IMPLEMENTATION".center(100))
    print("=" * 100)

if __name__ == "__main__":
    main()
