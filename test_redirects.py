#!/usr/bin/env python3
"""
Test and diagnose redirect chains
Helps identify broken redirects causing GSC errors
"""

import subprocess
import sys
from pathlib import Path

def test_redirect(url):
    """Test a single URL for redirect issues"""
    try:
        # Use curl to follow redirects and show all responses
        result = subprocess.run(
            ["curl", "-I", "-L", "-v", url],
            capture_output=True,
            text=True,
            timeout=10
        )

        # Parse response
        lines = result.stderr.split('\n')

        redirects = []
        final_status = None
        final_url = url

        for line in lines:
            if line.startswith('< HTTP'):
                status = line.split()[1]
                if status.startswith('30'):  # 301, 302, 303, 307, 308
                    redirects.append(status)
                else:
                    final_status = status

            if 'Location:' in line:
                final_url = line.split('Location:', 1)[1].strip()

        return {
            "status": "success",
            "url": url,
            "redirects": len(redirects),
            "redirect_codes": redirects,
            "final_status": final_status,
            "final_url": final_url,
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "url": url,
            "error": "Request timed out"
        }
    except Exception as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e)
        }

def print_header(text):
    print("\n" + "=" * 100)
    print(text.center(100))
    print("=" * 100)

def main():
    print_header("REDIRECT CHAIN TESTER")

    print("\n📋 INSTRUCTIONS:")
    print("""
This tool tests URLs for redirect chain issues.

To use:
1. Get list of redirect error URLs from GSC:
   → Coverage → "Redirect error" → Export URLs

2. Create a file: gsc_redirect_errors.txt (one URL per line)

3. Run this script: python3 test_redirects.py

Or test a single URL:
   python3 test_redirects.py https://salesforcesamples.blogspot.com/p/page.html
""")

    # Check if URL provided as argument
    if len(sys.argv) > 1:
        url = sys.argv[1]
        print(f"\n🔍 Testing: {url}")
        result = test_redirect(url)
        print_result(result)
        return

    # Check for redirect error file
    redirect_file = Path("gsc_redirect_errors.txt")
    if not redirect_file.exists():
        print("\n❌ gsc_redirect_errors.txt not found!")
        print("Please create this file with one URL per line")
        print("\nOr test a single URL:")
        print("  python3 test_redirects.py https://example.com/page")
        return

    print(f"\n📂 Found: gsc_redirect_errors.txt")

    with open(redirect_file) as f:
        urls = [line.strip() for line in f if line.strip()]

    print(f"📊 Testing {len(urls)} URLs...\n")

    results = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] {url[:60]}...", end=" ", flush=True)
        result = test_redirect(url)
        results.append(result)

        if result["status"] == "success":
            print(f"✅ {result['final_status']}")
        else:
            print(f"❌ {result['status']}")

    # Summary
    print_header("RESULTS SUMMARY")

    successes = [r for r in results if r["status"] == "success"]
    errors = [r for r in results if r["status"] != "success"]

    print(f"\n✅ Successful: {len(successes)}")
    print(f"❌ Errors: {len(errors)}")

    if errors:
        print(f"\n❌ URLs with errors:")
        for error in errors:
            print(f"   • {error['url']}")
            print(f"     Error: {error.get('error', 'Unknown')}")

    # Redirect chains
    chains = [r for r in successes if r["redirects"] > 1]
    if chains:
        print(f"\n⚠️  Redirect chains detected ({len(chains)} URLs):")
        for chain in chains:
            print(f"   • {chain['url']}")
            print(f"     Redirects: {chain['redirects']} hops")
            print(f"     Final: {chain['final_url']}")

    # 4xx responses
    four_xx = [r for r in successes if r["final_status"] and r["final_status"].startswith('4')]
    if four_xx:
        print(f"\n⚠️  4xx responses ({len(four_xx)} URLs):")
        for page in four_xx:
            print(f"   • {page['url']}")
            print(f"     Final response: {page['final_status']}")
            print(f"     Final URL: {page['final_url']}")

    print(f"\n{'='*100}\n")

def print_result(result):
    """Print a single result nicely"""
    if result["status"] != "success":
        print(f"❌ Error: {result.get('error', 'Unknown')}")
        return

    print(f"\nURL: {result['url']}")
    print(f"Redirect count: {result['redirects']}")
    print(f"Redirect codes: {', '.join(result['redirect_codes']) if result['redirect_codes'] else 'None'}")
    print(f"Final status: {result['final_status']}")
    print(f"Final URL: {result['final_url']}")

    if result['redirects'] > 1:
        print("\n⚠️  WARNING: Redirect chain detected (multiple hops)")
        print("   This may cause GSC redirect error")

    if result['final_status'] and result['final_status'].startswith('4'):
        print(f"\n🔴 ERROR: Final URL returns {result['final_status']}")
        print("   This is likely causing the GSC redirect error")

if __name__ == "__main__":
    main()
