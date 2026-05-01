#!/usr/bin/env python3
"""
Validate robots.txt format compliance
"""

import sys
from pathlib import Path

def validate_robots_txt(filepath):
    """Validate robots.txt format"""
    print(f"\n{'='*80}")
    print(f"VALIDATING: {filepath.name}")
    print(f"{'='*80}\n")

    if not filepath.exists():
        print(f"❌ File not found: {filepath}")
        return False

    with open(filepath, 'r') as f:
        lines = f.readlines()

    issues = []
    warnings = []

    # Check format rules
    current_user_agent = None
    in_user_agent_block = False
    line_num = 0

    for line_num, line in enumerate(lines, 1):
        # Strip whitespace
        stripped = line.strip()

        # Skip empty lines and comments
        if not stripped or stripped.startswith('#'):
            continue

        # Check for proper format
        if ':' not in line:
            issues.append(f"Line {line_num}: Missing ':' in directive: {stripped}")
            continue

        directive, value = stripped.split(':', 1)
        directive = directive.strip().lower()
        value = value.strip()

        # Validate directives
        valid_directives = [
            'user-agent', 'disallow', 'allow',
            'crawl-delay', 'request-rate', 'sitemap'
        ]

        if directive not in valid_directives:
            warnings.append(f"Line {line_num}: Unknown directive: {directive}")
            continue

        # Track user-agent blocks
        if directive == 'user-agent':
            current_user_agent = value
            in_user_agent_block = True

        # Validate paths
        if directive in ['disallow', 'allow']:
            if not value.startswith('/'):
                issues.append(f"Line {line_num}: Path must start with '/': {value}")

        # Validate numeric values
        if directive in ['crawl-delay', 'request-rate']:
            try:
                # Try to parse as number
                if directive == 'crawl-delay':
                    float(value)
            except ValueError:
                issues.append(f"Line {line_num}: {directive} must be numeric: {value}")

    # Report results
    print(f"📋 File Analysis:")
    print(f"   Total lines: {len(lines)}")
    print(f"   Non-empty/non-comment lines: {sum(1 for l in lines if l.strip() and not l.strip().startswith('#'))}")
    print()

    if not issues and not warnings:
        print("✅ FORMAT VALID")
        print("   • All directives are correctly formatted")
        print("   • All paths start with /")
        print("   • No format violations detected")
        return True

    if issues:
        print(f"❌ {len(issues)} FORMAT ISSUE(S) FOUND:")
        for issue in issues:
            print(f"   • {issue}")

    if warnings:
        print(f"⚠️  {len(warnings)} WARNING(S):")
        for warning in warnings:
            print(f"   • {warning}")

    print(f"\n{'='*80}\n")
    return len(issues) == 0

def main():
    root_dir = Path(__file__).parent

    # Validate both versions
    robots_main = root_dir / 'robots.txt'
    robots_strict = root_dir / 'robots_strict.txt'

    main_valid = validate_robots_txt(robots_main)
    strict_valid = validate_robots_txt(robots_strict)

    print(f"{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    print(f"robots.txt (with Allow):    {'✅ VALID' if main_valid else '❌ INVALID'}")
    print(f"robots_strict.txt (Disallow only): {'✅ VALID' if strict_valid else '❌ INVALID'}")
    print(f"{'='*80}\n")

    if main_valid:
        print("📝 RECOMMENDATION:")
        print("   Use robots.txt (with Allow directive)")
        print("   • Supports Google's Allow directive")
        print("   • Allows specific paths while blocking everything else")
        print("   • Better for your use case")
    else:
        print("📝 RECOMMENDATION:")
        print("   Use robots_strict.txt (Disallow only)")
        print("   • Uses only universally-supported directives")
        print("   • Compatible with all robots.txt parsers")
        print("   • Slightly less efficient but more compatible")

    return 0 if (main_valid or strict_valid) else 1

if __name__ == '__main__':
    sys.exit(main())
