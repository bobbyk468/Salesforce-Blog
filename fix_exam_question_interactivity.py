#!/usr/bin/env python3
"""
Inject interactive JavaScript into all pages that have .q-block exam questions.
Adds:
  - "Question X of Y" badge per block
  - Click-to-reveal correct/wrong answer highlighting
  - Explanation panel shown on answer selection
"""

import shutil
from pathlib import Path

BLOG_DIR = Path(__file__).parent / 'generated-pages'
BACKUP_DIR = Path(__file__).parent / 'generated-pages.backup-before-qjs'

# JS snippet injected before </body>
QUESTION_JS = '''<script>
(function(){
  document.addEventListener('DOMContentLoaded',function(){
    var blocks = document.querySelectorAll('.q-block');
    var total = blocks.length;
    blocks.forEach(function(block, idx){
      // Question number badge
      var badge = document.createElement('div');
      badge.className = 'q-num-badge';
      badge.textContent = 'Question ' + (idx+1) + ' of ' + total;
      block.insertBefore(badge, block.firstChild);

      // Click hint
      var hint = document.createElement('p');
      hint.className = 'q-hint';
      hint.textContent = '👆 Select an option to reveal the answer';
      block.appendChild(hint);

      var ansDiv = block.querySelector('.q-answer');
      var correctIdx = ansDiv ? parseInt(ansDiv.getAttribute('data-correct'), 10) : -1;
      var opts = block.querySelectorAll('.q-opt');

      opts.forEach(function(opt){
        opt.addEventListener('click', function(){
          if (block.classList.contains('q-answered')) return;
          block.classList.add('q-answered');
          var clicked = parseInt(this.getAttribute('data-idx'), 10);
          opts.forEach(function(o){
            o.classList.add('q-revealed');
            if (parseInt(o.getAttribute('data-idx'), 10) === correctIdx){
              o.classList.add('q-correct');
            }
          });
          if (clicked !== correctIdx) this.classList.add('q-wrong');
          if (ansDiv) ansDiv.style.display = 'block';
          hint.style.display = 'none';
        });
      });
    });
  });
})();
</script>'''


def already_has_js(content):
    return 'q-num-badge' in content or 'q-answered' in content


def main():
    html_files = sorted(f for f in BLOG_DIR.glob('*.html') if not f.name.endswith('.backup'))
    candidates = [f for f in html_files if 'class="q-block"' in f.read_text(encoding='utf-8')]
    print(f"Found {len(candidates)} pages with .q-block questions\n")

    # Backup
    if not BACKUP_DIR.exists():
        BACKUP_DIR.mkdir(parents=True)
        for f in candidates:
            shutil.copy2(f, BACKUP_DIR / f.name)
        print(f"Backup created: {BACKUP_DIR}\n")
    else:
        print(f"Backup already exists: {BACKUP_DIR}\n")

    fixed = 0
    skipped = 0

    for html_file in candidates:
        content = html_file.read_text(encoding='utf-8')

        if already_has_js(content):
            skipped += 1
            continue

        # Inject JS before </body>
        if '</body>' in content.lower():
            idx = content.lower().rfind('</body>')
            content = content[:idx] + QUESTION_JS + '\n' + content[idx:]
        else:
            content += '\n' + QUESTION_JS

        html_file.write_text(content, encoding='utf-8')
        fixed += 1

    print(f"Fixed:   {fixed} files")
    print(f"Skipped: {skipped} (already had JS)")
    print(f"\nDone. Run blogger_upload.py to redeploy.")


if __name__ == '__main__':
    main()
