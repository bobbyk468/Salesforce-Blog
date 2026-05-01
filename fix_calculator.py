#!/usr/bin/env python3
"""
Fix the broken Per-Domain Score Calculator across all posts.

Root cause: onclick attribute contained JS with double-quoted HTML strings
(innerHTML = '<div style="background:...">' broke the onclick attribute boundary).

Fix: replace inline onclick JS with a <script> tag using addEventListener
and createElement — no HTML strings in JS at all.

Usage:
  python3 fix_calculator.py --limit 5   # test first
  python3 fix_calculator.py             # run all
  python3 fix_calculator.py --resume    # skip already done
"""

import re, json, time, argparse
from pathlib import Path
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

TOKEN_FILE = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/blogger_token.json')
BLOG_ID    = '2970751047681084253'
DONE_FILE  = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/fix_calc_done.json')


def extract_domains_from_table(content):
    """Extract domain name → weight from the difficulty table already in the post."""
    table = re.search(r'class="domain-difficulty".*?</table>', content, re.DOTALL)
    if not table:
        return []
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', table.group(), re.DOTALL)
    result = []
    seen = set()
    for row in rows:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
        if len(cells) >= 2:
            name   = re.sub(r'<[^>]+>', '', cells[0]).strip()
            weight = re.sub(r'<[^>]+>', '', cells[1]).strip().rstrip('%')
            try:
                w = int(weight)
                if 4 < w < 45 and name and name not in seen:
                    result.append({'n': name, 'w': w})
                    seen.add(name)
            except:
                pass
    return result


def detect_passing_score(content):
    """Try to detect the passing score from the post content."""
    m = re.search(r'Passing Score.*?(\d{2,3})%', content, re.DOTALL)
    if m:
        val = int(m.group(1))
        if 50 <= val <= 85:
            return val
    return 65


def build_fixed_calculator(domains, passing_pct):
    """Build a clean calculator with script tag — no HTML in JS strings."""
    domain_json = json.dumps(domains, separators=(',', ':'))

    # Build domain input rows
    inputs_html = ''
    for d in domains:
        safe_id = re.sub(r'[^a-z0-9]', '-', d['n'].lower())[:30]
        inputs_html += (
            f'<div style="display:flex;align-items:center;gap:10px;margin:6px 0;">'
            f'<label style="flex:1;font-size:0.81rem;color:#374151;">{d["n"]}'
            f' <span style="color:#94a3b8;">({d["w"]}%)</span></label>'
            f'<input id="dom-{safe_id}" type="number" min="0" max="100" value="65" '
            f'style="width:70px;padding:4px 8px;border:1px solid #CBD5E1;'
            f'border-radius:6px;font-size:0.88rem;text-align:center;">'
            f'<span style="font-size:0.79rem;color:#64748b;">%</span>'
            f'</div>\n'
        )

    # JavaScript — uses createElement, no HTML strings, Unicode escapes for emoji
    # All comparison operators (>=, <=) are fine inside <script> tags
    script = f"""
<script>
(function(){{
  var btn=document.getElementById('dom-calc-btn');
  if(!btn)return;
  btn.addEventListener('click',function(){{
    var calc=document.getElementById('score-calc');
    var ds=JSON.parse(calc.getAttribute('data-domains'));
    var ps=+(document.getElementById('dom-passing-score').value)||{passing_pct};
    var weighted=0,total=0,weak=[],rowData=[];
    ds.forEach(function(d){{
      var elId='dom-'+d.n.toLowerCase().replace(/[^a-z0-9]/g,'-').slice(0,30);
      var el=document.getElementById(elId);
      if(!el)return;
      var s=Math.min(100,Math.max(0,parseFloat(el.value)||0));
      weighted+=s/100*d.w;total+=d.w;
      if(s<ps)weak.push(d.n+' ('+Math.round(s)+'%)');
      rowData.push({{name:d.n,score:Math.round(s),pass:s>=ps}});
    }});
    var ov=total>0?Math.round(weighted/total*100):0;
    var ok=ov>=ps;
    var res=document.getElementById('dom-calc-result');
    res.innerHTML='';
    res.style.cssText='background:'+(ok?'#F0FDF4':'#FFF1F2')+';border:1.5px solid '+(ok?'#86EFAC':'#FCA5A5')+';border-radius:8px;padding:14px;margin-top:12px;';

    var h=document.createElement('div');
    h.style.cssText='font-size:1.1rem;font-weight:700;color:'+(ok?'#16A34A':'#DC2626');
    h.textContent=(ok?'✅ Likely to PASS — ':'❌ Not ready — ')+ov+'% overall'+(ok?'':' (need '+ps+'%)');
    res.appendChild(h);

    if(weak.length){{
      var wd=document.createElement('div');
      wd.style.cssText='margin:10px 0 6px;font-size:0.83rem;font-weight:600;color:#374151;';
      wd.textContent='⚠️ Domains needing more study:';
      res.appendChild(wd);
      var ul=document.createElement('ul');
      ul.style.cssText='margin:0;padding-left:18px;font-size:0.82rem;color:#DC2626;';
      weak.forEach(function(w){{
        var li=document.createElement('li');
        li.textContent=w;
        ul.appendChild(li);
      }});
      res.appendChild(ul);
    }}

    var bh=document.createElement('div');
    bh.style.cssText='margin:10px 0 0;font-size:0.79rem;color:#475569;border-top:1px solid #E2E8F0;padding-top:8px;';
    bh.textContent='Per-domain breakdown:';
    res.appendChild(bh);

    rowData.forEach(function(r){{
      var row=document.createElement('div');
      row.style.cssText='display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px solid #F1F5F9;';
      var nm=document.createElement('span');
      nm.textContent=r.name;
      var sc=document.createElement('span');
      sc.style.cssText='font-weight:700;color:'+(r.pass?'#16A34A':'#DC2626');
      sc.textContent=r.score+'% '+(r.pass?'✓':'✗');
      row.appendChild(nm);
      row.appendChild(sc);
      res.appendChild(row);
    }});
  }});
}})();
</script>"""

    calculator_html = f"""
<div id="score-calc" data-domains='{domain_json}' data-passing="{passing_pct}"
     style="background:#F0F9FF;border:1.5px solid #BAE6FD;border-radius:10px;padding:20px 24px;margin:28px 0;">
  <h3 style="margin:0 0 6px;font-size:1.05rem;color:#0369A1;">&#x1F4CA; Per-Domain Score Calculator</h3>
  <p style="margin:0 0 14px;font-size:0.83rem;color:#475569;">Enter your expected score in each domain to see <em>where</em> you need to focus.</p>
  <div style="max-height:280px;overflow-y:auto;padding-right:4px;">
{inputs_html}  </div>
  <div style="margin-top:10px;display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
    <label style="font-size:0.82rem;color:#334155;">Passing score (%):
      <input id="dom-passing-score" type="number" value="{passing_pct}" min="50" max="80"
             style="width:60px;padding:4px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.88rem;margin-left:6px;">
    </label>
    <button id="dom-calc-btn" type="button"
            style="background:#0369A1;color:#fff;border:none;border-radius:6px;padding:8px 20px;font-size:0.88rem;font-weight:600;cursor:pointer;">
      Calculate
    </button>
  </div>
  <div id="dom-calc-result" style="margin-top:4px;"></div>
</div>
{script}"""

    return calculator_html


def build_simple_fixed_calculator(passing_pct=65):
    """Simple fallback calculator (no domain data available)."""
    script = f"""
<script>
(function(){{
  var btn=document.getElementById('simple-calc-btn');
  if(!btn)return;
  btn.addEventListener('click',function(){{
    var c=+(document.getElementById('sc-correct').value)||0;
    var t=+(document.getElementById('sc-total').value)||60;
    var p=+(document.getElementById('sc-pass').value)||{passing_pct};
    var s=Math.round(c/t*100);
    var ok=s>=p;
    var res=document.getElementById('sc-result');
    res.innerHTML='';
    res.style.cssText='margin-top:10px;font-size:0.9rem;min-height:24px;';
    var span=document.createElement('strong');
    span.style.color=ok?'#16A34A':'#DC2626';
    span.textContent=s+'% — '+(ok?'✅ PASS':'❌ Need '+p+'%');
    var note=document.createElement('small');
    note.style.cssText='display:block;color:#64748b;margin-top:4px;';
    note.textContent=ok?'Keep practising to maintain confidence.':'Need '+(Math.ceil(p/100*t)-c)+' more correct answers.';
    res.appendChild(span);
    res.appendChild(note);
  }});
}})();
</script>"""

    return f"""
<div id="score-calc" style="background:#F0F9FF;border:1.5px solid #BAE6FD;border-radius:10px;padding:20px 24px;margin:28px 0;">
  <h3 style="margin:0 0 6px;font-size:1.05rem;color:#0369A1;">&#x1F4CA; Passing Score Calculator</h3>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px;">
    <label style="font-size:0.82rem;color:#334155;">Questions correct
      <input id="sc-correct" type="number" min="0" max="120" value="42"
             style="width:100%;margin-top:4px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.9rem;"></label>
    <label style="font-size:0.82rem;color:#334155;">Total questions
      <input id="sc-total" type="number" min="1" max="120" value="60"
             style="width:100%;margin-top:4px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.9rem;"></label>
  </div>
  <label style="font-size:0.82rem;color:#334155;">Passing score (%)
    <input id="sc-pass" type="number" value="{passing_pct}" min="50" max="80"
           style="width:80px;margin:4px 0 0 8px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.9rem;">
  </label><br>
  <button id="simple-calc-btn" type="button"
          style="margin-top:12px;background:#0369A1;color:#fff;border:none;border-radius:6px;padding:8px 20px;font-size:0.88rem;font-weight:600;cursor:pointer;">
    Calculate
  </button>
  <div id="sc-result"></div>
</div>
{script}"""


def fix_post_calculator(content):
    """Replace broken calculator with fixed version."""
    domains   = extract_domains_from_table(content)
    passing   = detect_passing_score(content)

    if domains:
        new_calc = build_fixed_calculator(domains, passing)
    else:
        new_calc = build_simple_fixed_calculator(passing)

    # Replace old score-calc div + any following script related to it
    # Pattern: the score-calc div (possibly followed by dom-calc-result closing divs)
    replaced = re.sub(
        r'<div id=["\']score-calc["\'].*?</div>\s*</div>\s*</div>',
        new_calc.strip(),
        content,
        count=1,
        flags=re.DOTALL
    )
    if replaced == content:
        # Try broader pattern
        replaced = re.sub(
            r'<div id=["\']score-calc["\'].*?dom-calc-result[^<]*</div>\s*</div>',
            new_calc.strip(),
            content,
            count=1,
            flags=re.DOTALL
        )

    return replaced, replaced != content


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit',  type=int, default=0)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json())
    svc = build('blogger', 'v3', credentials=creds)

    done = set(json.loads(DONE_FILE.read_text())) if (args.resume and DONE_FILE.exists()) else set()

    all_posts, token = [], None
    while True:
        resp = svc.posts().list(blogId=BLOG_ID, status='LIVE', maxResults=50, pageToken=token).execute()
        all_posts.extend(resp.get('items', []))
        token = resp.get('nextPageToken')
        if not token: break

    # Only fix canonical posts (skip redirect stubs)
    posts = [p for p in all_posts
             if len(p.get('content','')) > 5000
             and p['id'] not in done
             and 'score-calc' in p.get('content','')]
    if args.limit:
        posts = posts[:args.limit]

    print(f"Posts with calculator to fix: {len(posts)} ({len(done)} already done)\n")

    ok = fail = 0
    for i, p in enumerate(posts, 1):
        post_id = p['id']
        slug    = p.get('url','').split('/')[-1].replace('.html','')
        content = p.get('content','')

        new_content, changed = fix_post_calculator(content)
        domains_count = len(extract_domains_from_table(content))

        print(f"  [{i:03d}/{len(posts)}] {slug[:52]:<52}", end=' ', flush=True)

        if not changed:
            print('⚪ no calc found')
            done.add(post_id)
            ok += 1
            continue

        for attempt in range(3):
            try:
                svc.posts().patch(blogId=BLOG_ID, postId=post_id,
                                  body={'content': new_content}).execute()
                print(f'✅  ({domains_count}d)')
                done.add(post_id)
                ok += 1
                break
            except Exception as e:
                if attempt < 2:
                    time.sleep(3)
                else:
                    print(f'❌ {str(e)[:50]}')
                    fail += 1

        if i % 10 == 0:
            DONE_FILE.write_text(json.dumps(list(done)))
        time.sleep(0.8)

    DONE_FILE.write_text(json.dumps(list(done)))
    print(f"\n{'='*60}")
    print(f"✅ Fixed: {ok}   ❌ Failed: {fail}")


if __name__ == '__main__':
    main()
