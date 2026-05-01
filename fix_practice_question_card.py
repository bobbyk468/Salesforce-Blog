#!/usr/bin/env python3
"""
Two jobs in one pass:
  1. REPLACE the generic practice-question-card (same filler on every page)
     with the first cert-specific q-block question from that same page.
  2. INJECT a practice-question-card on the 32 pages that never got one
     (they have q-block questions but the card was never added).

Strategy:
  - Each page has 5 cert-specific q-block questions (A/B/C/D options + explanation).
  - Pull question #1 → rebuild the card with that cert-specific content.
  - Inject after the engagement-hook-section div (mirrors original injection point).
  - Keep the same HTML class structure so existing CSS/JS still applies.

Run: python3 fix_practice_question_card.py
"""

import re
import shutil
from pathlib import Path

BLOG_DIR  = Path(__file__).parent / 'generated-pages'
BACKUP_DIR = Path(__file__).parent / 'generated-pages.backup-before-pqcard-fix'

GENERIC_MARKER = 'Which approach is most critical for passing this certification exam on your first attempt?'

OPTION_LETTERS = ['A', 'B', 'C', 'D', 'E']

# ─── Parsers ──────────────────────────────────────────────────────────────────

def extract_first_qblock(content):
    """
    Return (question_text, options_list, correct_idx, explanation) from the
    first .q-block found in the page, or None if not found.
    """
    # Locate first q-block div
    m = re.search(r'<div class="q-block"[^>]*data-q="0"[^>]*>(.*?)</div>\s*(?=<div class="q-block"|<!--)', content, re.DOTALL)
    if not m:
        # Fallback: grab everything from first q-block open tag to the next q-block
        m = re.search(r'<div class="q-block"[^>]*>(.*?)(?=<div class="q-block"|\Z)', content, re.DOTALL)
    if not m:
        return None

    block = m.group(1)

    # Question text
    qt = re.search(r'<p class="q-text"[^>]*>(.*?)</p>', block, re.DOTALL)
    if not qt:
        return None
    question_text = qt.group(1).strip()

    # Options
    opts = re.findall(r'<li class="q-opt"[^>]*data-idx="(\d+)"[^>]*>(.*?)</li>', block, re.DOTALL)
    if not opts:
        return None
    options = [(int(idx), re.sub(r'<[^>]+>', '', text).strip()) for idx, text in opts]
    options.sort(key=lambda x: x[0])

    # Correct index
    ca = re.search(r'<div class="q-answer"[^>]*data-correct="(\d+)"', block)
    correct_idx = int(ca.group(1)) if ca else 0

    # Explanation
    exp = re.search(r'<p class="q-exp"[^>]*>(.*?)</p>', block, re.DOTALL)
    explanation = exp.group(1).strip() if exp else ''

    return question_text, options, correct_idx, explanation


def build_practice_card(question_text, options, correct_idx, explanation):
    """Rebuild the practice-question-card HTML with cert-specific content."""

    correct_letter = OPTION_LETTERS[correct_idx] if correct_idx < len(OPTION_LETTERS) else 'B'

    option_buttons = '\n    '.join(
        f'<button class="question-option-btn">{OPTION_LETTERS[i]}) {text}</button>'
        for i, (_, text) in enumerate(options)
    )

    # Strip the leading letter prefix if the option text already starts with "A. " etc.
    clean_options = []
    for i, (_, text) in enumerate(options):
        cleaned = re.sub(r'^[A-E][.)]\s*', '', text).strip()
        clean_options.append(f'<button class="question-option-btn">{OPTION_LETTERS[i]}) {cleaned}</button>')

    option_buttons = '\n    '.join(clean_options)

    card = f'''<div class="practice-question-card">
  <h3>📝 Try This Question (Before Reading)</h3>
  <div class="question-text-box">
    <p>{question_text}</p>
  </div>
  <div class="question-options">
    {option_buttons}
  </div>
  <details class="question-answer-details">
    <summary>Show Answer &amp; Explanation</summary>
    <div class="answer-content">
      <p>Correct Answer: {correct_letter}</p>
      <p>{explanation}</p>
    </div>
  </details>
  <p class="question-meta">✓ This type of question appears on the actual exam • ~40% of test-takers get it wrong</p>
</div>'''

    return card


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))
    print(f'Found {len(html_files)} HTML files\n')

    # One-time backup
    if not BACKUP_DIR.exists():
        BACKUP_DIR.mkdir(parents=True)
        for f in html_files:
            shutil.copy2(f, BACKUP_DIR / f.name)
        print(f'✅ Backup created: {BACKUP_DIR}\n')
    else:
        print(f'✅ Backup already exists — skipping\n')

    replaced = injected = skipped_already_specific = skipped_no_qblock = parse_errors = 0

    for html_file in html_files:
        content = html_file.read_text(encoding='utf-8')

        has_generic = GENERIC_MARKER in content
        has_card    = '<div class="practice-question-card">' in content
        has_qblocks = 'class="q-block"' in content

        # Skip if no q-block questions at all (non-cert pages, about, etc.)
        if not has_qblocks:
            skipped_no_qblock += 1
            continue

        # Skip if already cert-specific (card exists, no generic marker)
        if has_card and not has_generic:
            skipped_already_specific += 1
            continue

        # Extract first q-block question
        result = extract_first_qblock(content)
        if result is None:
            parse_errors += 1
            print(f'  ⚠️  Could not parse q-block: {html_file.name}')
            continue

        question_text, options, correct_idx, explanation = result
        if not options or not question_text:
            parse_errors += 1
            print(f'  ⚠️  Empty question/options: {html_file.name}')
            continue

        new_card = build_practice_card(question_text, options, correct_idx, explanation)

        # ── Case A: Replace existing generic card ───────────────────────────
        if has_card and has_generic:
            new_content, n = re.subn(
                r'<div class="practice-question-card">[\s\S]*?</div>(?=\s*\n\s*<div|\s*\n\s*<!--)',
                new_card,
                content,
                count=1
            )
            if n == 0:
                # Final fallback — replace up to value-proposition-section
                new_content, n = re.subn(
                    r'<div class="practice-question-card">[\s\S]*?(?=<div class="value-proposition)',
                    new_card + '\n\n',
                    content,
                    count=1
                )
            if n:
                html_file.write_text(new_content, encoding='utf-8')
                replaced += 1
            else:
                parse_errors += 1
                print(f'  ⚠️  Replace failed: {html_file.name}')

        # ── Case B: Inject card (never had one) ─────────────────────────────
        elif not has_card:
            # Inject right after the engagement-hook-section closing </div>
            hook_pat = r'(</div>)(\s*\n)(?=\s*\n)'
            hook_start = content.find('<div class="engagement-hook-section">')
            if hook_start != -1:
                segment = content[hook_start:]
                m = re.search(hook_pat, segment)
                if m:
                    inject_at = hook_start + m.end()
                    new_content = (content[:inject_at]
                                   + f'\n\n{new_card}\n\n'
                                   + content[inject_at:])
                    html_file.write_text(new_content, encoding='utf-8')
                    injected += 1
                    continue

            # Fallback: inject before first q-block section heading
            new_content, n = re.subn(
                r'(<h2[^>]*id="practice-questions")',
                new_card + '\n\n\\1',
                content,
                count=1
            )
            if n:
                html_file.write_text(new_content, encoding='utf-8')
                injected += 1
            else:
                parse_errors += 1
                print(f'  ⚠️  Inject failed: {html_file.name}')

    print(f'\n✅ Generic cards replaced with cert-specific  : {replaced}')
    print(f'✅ Cards injected (pages that had none)       : {injected}')
    print(f'   Skipped (already cert-specific)           : {skipped_already_specific}')
    print(f'   Skipped (no q-block / non-cert page)      : {skipped_no_qblock}')
    print(f'   Parse/replacement errors                  : {parse_errors}')
    print(f'\nTotal pages updated: {replaced + injected}')
    print(f'\nDone. Run blogger_upload.py to redeploy.')


if __name__ == '__main__':
    main()
