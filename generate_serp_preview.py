#!/usr/bin/env python3
"""
Generate a SERP preview TSV from all generated-pages/*.html files.
Open docs/serp-preview.tsv in Google Sheets (File → Import, tab-separated)
to review what Google sees for every page's title and description.
"""

import glob
import re
import html as html_lib
import os

PAGES_DIR = 'generated-pages'
OUT_FILE = 'docs/serp-preview.tsv'

TITLE_MAX = 60
DESC_MAX = 160


def decode(s):
    return html_lib.unescape(s)


def strip_html(s):
    return re.sub(r'<[^>]+>', '', s)


def get_title(content):
    m = re.search(r'<title[^>]*>(.*?)</title>', content, re.DOTALL)
    if not m:
        return ''
    return ' '.join(decode(strip_html(m.group(1))).split())


def get_desc(content):
    for line in content.split('\n'):
        if 'name="description"' in line and 'content="' in line:
            m = re.search(r'content="', line)
            if m:
                closing = line.rfind('">')
                if closing > m.end():
                    raw = line[m.end():closing]
                    return ' '.join(decode(strip_html(raw)).split())
    return ''


def get_canonical(content):
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', content)
    return m.group(1) if m else ''


def status(length, max_len):
    if length == 0:
        return 'MISSING'
    if length > max_len:
        return f'TOO_LONG ({length})'
    return f'OK ({length})'


def main():
    os.makedirs('docs', exist_ok=True)
    files = sorted(glob.glob(f'{PAGES_DIR}/*.html'))

    rows = []
    for filepath in files:
        fname = filepath.split('/')[-1]
        with open(filepath, encoding='utf-8') as f:
            content = f.read()

        title = get_title(content)
        desc  = get_desc(content)
        canon = get_canonical(content) or fname

        rows.append({
            'file':    fname,
            'url':     canon,
            'title':   title,
            'tlen':    len(title),
            'tstatus': status(len(title), TITLE_MAX),
            'desc':    desc,
            'dlen':    len(desc),
            'dstatus': status(len(desc), DESC_MAX),
        })

    # Sort by title length desc so violations appear first
    rows.sort(key=lambda r: -r['tlen'])

    headers = ['File', 'URL/Canonical', 'Title', 'Title Length', 'Title Status',
               'Description', 'Desc Length', 'Desc Status']

    lines = ['\t'.join(headers)]
    for r in rows:
        lines.append('\t'.join([
            r['file'], r['url'], r['title'], str(r['tlen']), r['tstatus'],
            r['desc'],          str(r['dlen']), r['dstatus'],
        ]))

    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    violations = sum(1 for r in rows if 'TOO_LONG' in r['tstatus'] or 'TOO_LONG' in r['dstatus']
                                        or 'MISSING'  in r['tstatus'] or 'MISSING'  in r['dstatus'])

    print(f'Written {len(rows)} pages to {OUT_FILE}')
    print(f'Violations in preview: {violations}')
    print('Open in Google Sheets: File → Import → Upload → Tab separated.')


if __name__ == '__main__':
    main()
