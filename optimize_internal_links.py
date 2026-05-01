#!/usr/bin/env python3
"""
Phase 3: Optimize Internal Linking (Hub & Spoke)
Analyzes 126 guides and creates linking strategy
"""

import json
import re
from pathlib import Path
from collections import defaultdict

ROOT_DIR = Path(__file__).parent
BLOG_DIR = ROOT_DIR / 'generated-pages'
STABLE_MAP_FILE = ROOT_DIR / 'stable_url_mapping.json'

def print_header(text):
    print("\n" + "=" * 100)
    print(text.center(100))
    print("=" * 100)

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
        'Architect': ['architect', 'solution-architect'],
        'Business Analyst': ['analyst', 'business-analyst'],
        'Commerce': ['commerce', 'b2b'],
        'Marketing Cloud': ['marketing-cloud', 'email'],
        'Industry Cloud': ['cloud', 'financial', 'manufacturing', 'health', 'public-sector'],
        'Data & AI': ['ai', 'data', 'tableau', 'analytics'],
        'Other': []
    }

    for mapping in mappings:
        filename = mapping.get('current_file', '').lower()
        cert_name = mapping.get('certification_name', '')
        found = False

        for cluster_name, keywords in cert_types.items():
            if cluster_name == 'Other':
                continue
            for keyword in keywords:
                if keyword in filename or keyword in cert_name.lower():
                    clusters[cluster_name].append(mapping)
                    found = True
                    break
            if found:
                break

        if not found:
            clusters['Other'].append(mapping)

    return clusters

def generate_linking_strategy(clusters):
    """Generate internal linking recommendations"""
    print_header("HUB & SPOKE LINKING STRATEGY")

    print("\n📊 CLUSTER BREAKDOWN\n")

    total_guides = sum(len(guides) for guides in clusters.values())

    for cluster_name in sorted(clusters.keys()):
        guides = clusters[cluster_name]
        print(f"\n{cluster_name.upper()} CLUSTER")
        print(f"{'─' * 100}")
        print(f"Size: {len(guides)} guides")

        if guides:
            print(f"\nGuides in cluster:")
            for guide in guides[:5]:
                cert = guide.get('certification_name', 'Unknown')
                stable_url = guide.get('stable_url_path', '#')
                print(f"  • {cert}")
                print(f"    → {stable_url}")

            if len(guides) > 5:
                print(f"  ... and {len(guides) - 5} more")

    print(f"\n{'─' * 100}")
    print(f"Total guides: {total_guides}")

def generate_linking_recommendations():
    """Generate specific linking recommendations"""
    print_header("LINKING RECOMMENDATIONS")

    print("""
For each guide, add 3-5 internal links using this strategy:

1️⃣  HORIZONTAL LINKS (Same Cluster)
   Example (Admin cluster):
   "See our complete [Salesforce Advanced Administrator guide]
    for domain weight breakdowns specific to that certification."

   Strategy:
   • In Platform Developer I guide → link to Platform Developer II
   • In Administrator guide → link to Advanced Administrator
   • In Solution Architect → link to System Architect

2️⃣  CLUSTER LINKS (Related Clusters)
   Example (Developer → Data & AI):
   "If you're interested in data, check our [Salesforce Data Cloud guide]
    for how it integrates with platform development."

3️⃣  HUB LINKS (Back to Hub Pages)
   Example (Any guide):
   "Review our [complete Salesforce certification roadmap]
    to understand how this cert fits in your career path."

4️⃣  REFERENCE LINKS (Contextual)
   Within practice questions:
   "This question relates to concepts covered in our
    [Salesforce Administrator exam guide]."

ANCHOR TEXT RULES:
✅ DO: Use exact-match keywords
   [Salesforce Platform Developer I guide]
   [Advanced Administrator exam]

❌ DON'T: Use generic anchors
   [click here]
   [read more]
   [this guide]

LINK PLACEMENT:
✅ DO: 1 link per 500-800 words
✅ DO: First link within first 500px
✅ DO: Place links contextually (natural reading)
✅ DO: Link to H2-H3 sections when possible

❌ DON'T: More than 5 links per guide
❌ DON'T: Link to every related page
❌ DON'T: Use keywords that don't match content
""")

def print_hub_page_recommendations():
    """Recommend hub pages to create/enhance"""
    print_header("HUB PAGES STRATEGY")

    hubs = {
        "Main Hub": {
            "file": "complete-salesforce-certification-roadmap-2025-master-guide-to-all-87-certificat.html",
            "role": "Links to ALL 126 guides",
            "strategy": "This should be your internal link hub - every guide should link back to this",
            "anchor": "our complete Salesforce certification roadmap"
        },
        "By Role Hub": {
            "create": True,
            "role": "Group by role: Admin, Developer, Architect, Analyst",
            "strategy": "Create 4 cluster pages linking relevant certs",
            "example": "Salesforce Developer Career Path (links to: Prov Dev I, Dev II, JavaScript, Data Cloud)"
        },
        "Exam Prep Hub": {
            "create": True,
            "role": "Exam-focused: practice questions, tips, study guides",
            "strategy": "Create a meta-guide linking to all practice resources",
            "example": "1000+ Salesforce Practice Questions & Exam Tips"
        },
        "What's New Hub": {
            "create": True,
            "role": "Seasonal: Winter '26 → Spring '26 updates",
            "strategy": "Timely content linking to updated guides",
            "example": "Spring '26 Salesforce Updates: What Changed?"
        }
    }

    for hub_name, details in hubs.items():
        print(f"\n{hub_name.upper()}")
        print(f"{'─' * 100}")

        for key, value in details.items():
            if key == "file":
                print(f"📄 File: {value}")
            elif key == "role":
                print(f"🎯 Role: {value}")
            elif key == "strategy":
                print(f"📋 Strategy: {value}")
            elif key == "anchor":
                print(f"🔗 Anchor text: {value}")
            elif key == "create":
                if value:
                    print(f"⚡ NEW: Create this page")
            elif key == "example":
                print(f"📌 Example: {value}")

def main():
    print_header("PHASE 3: INTERNAL LINKING OPTIMIZATION")

    print("""
This script analyzes your 126 guides and creates a strategy for:
1. Organizing guides into clusters
2. Creating hub pages
3. Recommending internal links
4. Maximizing internal link equity flow
""")

    # Load mappings
    print("\n[1/4] Loading stable URL mappings...")
    mappings = load_stable_mapping()
    print(f"✅ Loaded {len(mappings)} guides")

    # Categorize
    print("\n[2/4] Categorizing guides into clusters...")
    clusters = categorize_guides(mappings)
    generate_linking_strategy(clusters)

    # Recommendations
    print("\n[3/4] Generating linking recommendations...")
    generate_linking_recommendations()

    # Hub pages
    print("\n[4/4] Hub page strategy...")
    print_hub_page_recommendations()

    # Summary
    print_header("IMPLEMENTATION CHECKLIST")

    print("""
Phase 3 Tasks:

[ ] 1. Identify Hub Pages (Already exists)
    ✓ Main hub: complete-salesforce-certification-roadmap-2025...
    [ ] By-role hub (NEW - create if time permits)
    [ ] Exam prep hub (NEW - create if time permits)
    [ ] What's new hub (NEW - create if time permits)

[ ] 2. Audit Current Internal Links
    Count existing internal links in each guide
    Identify gaps (guides with 0 internal links)

[ ] 3. Create Link Map
    For each of 126 guides:
    • 2-3 horizontal links (same cluster)
    • 1-2 hub links (back to main/cluster hub)
    • 1 cross-cluster link (if relevant)

[ ] 4. Add Links to Guides
    Update all 126 HTML files with new internal links
    Verify links point to correct stable URLs
    Check anchor text matches content

[ ] 5. Validate Internal Links
    Test all links resolve to 200 OK
    Verify no broken links introduced
    Check link distribution is balanced

PRIORITY: High (20-40% ranking lift per guide)
TIME ESTIMATE: 2-3 weeks for all 126 guides
TOOLS: Text editor + link validation script
""")

if __name__ == "__main__":
    main()
