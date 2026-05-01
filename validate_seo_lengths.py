#!/usr/bin/env python3
"""
Validate SEO title and description lengths across all generated-pages/*.html files.
Exits with code 1 if any violations are found.

Checks:
  - Title present and <= 60 chars
  - Meta description present and <= 160 chars
  - No HTML tags inside meta description
"""

import glob
import re
import html as html_lib
import sys

TITLE_MAX = 60
DESC_MAX = 160
PAGES_DIR = 'generated-pages'


def decode(s):
    return html_lib.unescape(s)


def extract_desc_content(line):
    """Extract full description value (handles inner HTML with double-quoted attributes)."""
    m = re.search(r'content="', line)
    if not m:
        return None
    val_start = m.end()
    closing = line.rfind('">')
    if closing <= val_start:
        return None
    return line[val_start:closing]


def check_file(filepath):
    fname = filepath.split('/')[-1]
    issues = []

    with open(filepath, encoding='utf-8') as f:
        content = f.read()

    # Title (handles plain text and HTML-embedded titles)
    tm = re.search(r'<title[^>]*>(.*?)</title>', content, re.DOTALL)
    if not tm:
        issues.append('MISSING_TITLE')
        title_len = 0
    else:
        title = ' '.join(decode(re.sub(r'<[^>]+>', '', tm.group(1))).split())
        title_len = len(title)
        if title_len == 0:
            issues.append('MISSING_TITLE')
        elif title_len > TITLE_MAX:
            issues.append(f'TITLE_TOO_LONG({title_len}): {title[:70]}')

    # Description — find line containing the meta description
    desc_raw = None
    desc_len = 0
    for line in content.split('\n'):
        if 'name="description"' in line and 'content="' in line:
            desc_raw = extract_desc_content(line)
            break

    if desc_raw is None:
        issues.append('MISSING_DESC')
    else:
        if '<' in desc_raw:
            issues.append(f'DESC_HAS_HTML: {desc_raw[:60]}')
        plain = ' '.join(decode(re.sub(r'<[^>]+>', '', desc_raw)).split())
        desc_len = len(plain)
        if desc_len > DESC_MAX:
            issues.append(f'DESC_TOO_LONG({desc_len}): {plain[:80]}')

    return fname, issues, title_len, desc_len


def main():
    files = sorted(glob.glob(f'{PAGES_DIR}/*.html'))
    if not files:
        print(f'No HTML files found in {PAGES_DIR}/')
        sys.exit(1)

    violations = 0
    checked = 0

    for filepath in files:
        fname, issues, title_len, desc_len = check_file(filepath)
        checked += 1
        if issues:
            violations += len(issues)
            print(f'\nVIOLATION: {fname}')
            for issue in issues:
                print(f'  {issue}')

    print(f'\nChecked {checked} pages. Violations: {violations}')
    if violations == 0:
        print(f'All titles ≤{TITLE_MAX} chars and descriptions ≤{DESC_MAX} chars, no embedded HTML. ✓')
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
