#!/usr/bin/env python3
"""
Round 6 — Gemini recommendations:
  1. Publisher Organization @id in Course schema (entity anchoring)
  2. Trailblazer + LinkedIn in Person schema sameAs
  3. Calculator Risk Assessment upgrade (domain-level warnings)

Usage:
  python3 round6_enhancements.py --limit 5
  python3 round6_enhancements.py
  python3 round6_enhancements.py --resume
"""

import re, json, time, argparse
from pathlib import Path
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

TOKEN_FILE  = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/blogger_token.json')
BLOG_ID     = '2970751047681084253'
BLOG_URL    = 'https://salesforcesamples.blogspot.com'
DONE_FILE   = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/round6_done.json')

AUTHOR_ID   = f'{BLOG_URL}/p/about-krishnamohan-salesforce_01882250926.html#author'
ORG_ID      = f'{BLOG_URL}/#organization'
TBLAZER_URL = 'https://trailblazer.salesforce.com/profileView?u=brahmaji'
LINKEDIN_URL= 'https://www.linkedin.com/in/krishnamohan-brahmaji'

# Organization schema block — added once per post
ORG_SCHEMA = {
    "@context": "https://schema.org",
    "@type":    "Organization",
    "@id":      ORG_ID,
    "name":     "Salesforce Certification Guides",
    "url":      BLOG_URL,
    "description": "Free Salesforce certification exam guides, domain breakdowns, practice questions and Spring '26 updates for all 87+ Salesforce certifications.",
    "sameAs":   [BLOG_URL]
}

# High-risk domain keywords → shown as risk warnings in calculator
HIGH_RISK_KEYWORDS = [
    'security', 'sharing', 'visibility', 'access', 'permission',
    'architecture', 'integration', 'deployment', 'testing', 'apex',
    'soql', 'governor', 'data model', 'data architect',
    'mulesoft', 'dataweave', 'analytics', 'einstein',
]

def patch_course_schema(content, url):
    """Add publisher @id to Course schema and fix Person schema."""
    changed = False

    def patch_schema_block(m):
        nonlocal changed
        raw = m.group(1).strip()
        try:
            d = json.loads(raw)
        except:
            return m.group(0)

        modified = False

        # Course: add publisher and fix educationalCredentialAwarded @id reference
        if d.get('@type') == 'Course':
            if 'publisher' not in d:
                d['publisher'] = {'@id': ORG_ID}
                modified = True
            if '@id' not in d:
                d['@id'] = url + '#course'
                modified = True
            # Ensure educationalCredentialAwarded uses @id
            if isinstance(d.get('educationalCredentialAwarded'), str):
                d['educationalCredentialAwarded'] = {'@id': url + '#credential'}
                modified = True
            if 'author' not in d:
                d['author'] = {'@id': AUTHOR_ID}
                modified = True

        # Person: add Trailblazer + LinkedIn to sameAs
        if d.get('@type') == 'Person':
            same_as = d.get('sameAs', [])
            if isinstance(same_as, str):
                same_as = [same_as]
            needs = [TBLAZER_URL, LINKEDIN_URL,
                     f'{BLOG_URL}/p/about-krishnamohan-salesforce_01882250926.html']
            new_same = list(dict.fromkeys(same_as + [x for x in needs if x not in same_as]))
            if new_same != same_as:
                d['sameAs'] = new_same
                modified = True
            if d.get('url') != TBLAZER_URL:
                d['url'] = TBLAZER_URL
                modified = True

        if modified:
            changed = True
            return f'<script type="application/ld+json">{json.dumps(d, separators=(",",":"))}</script>'
        return m.group(0)

    content = re.sub(
        r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',
        patch_schema_block,
        content,
        flags=re.DOTALL
    )

    # Add Organization schema if not present
    if ORG_ID not in content:
        org_block = f'\n<script type="application/ld+json">{json.dumps(ORG_SCHEMA, separators=(",",":"))}</script>\n'
        content   = org_block + content
        changed   = True

    return content, changed


def upgrade_calculator_risk(content):
    """Upgrade the script-tag calculator to include Risk Assessment output."""
    if 'dom-calc-btn' not in content or 'Risk' in content:
        return content, False

    # Find the existing calculator script
    script_match = re.search(
        r'<script>\s*\(function\(\)\{.*?dom-calc-btn.*?\}\)\(\);\s*</script>',
        content, re.DOTALL
    )
    if not script_match:
        return content, False

    # Build risk keyword list from domain names in the post
    domain_table = re.search(r'class="domain-difficulty".*?</table>', content, re.DOTALL)
    risk_domains = []
    if domain_table:
        rows = re.findall(r'<td[^>]*>(.*?)</td>', domain_table.group(), re.DOTALL)
        names = [re.sub(r'<[^>]+>','',r).strip() for r in rows
                 if re.sub(r'<[^>]+>','',r).strip() and not re.match(r'^\d+%?$', re.sub(r'<[^>]+>','',r).strip())]
        for name in names:
            for kw in HIGH_RISK_KEYWORDS:
                if kw in name.lower():
                    risk_domains.append(name)
                    break

    risk_json = json.dumps(risk_domains)

    # Upgraded script with risk assessment
    new_script = f"""
<script>
(function(){{
  var btn=document.getElementById('dom-calc-btn');
  if(!btn)return;
  var riskDomains={risk_json};
  btn.addEventListener('click',function(){{
    var calc=document.getElementById('score-calc');
    var ds=JSON.parse(calc.getAttribute('data-domains'));
    var ps=+(document.getElementById('dom-passing-score').value)||65;
    var weighted=0,total=0,weak=[],critical=[],rowData=[];
    ds.forEach(function(d){{
      var elId='dom-'+d.n.toLowerCase().replace(/[^a-z0-9]/g,'-').slice(0,30);
      var el=document.getElementById(elId);
      if(!el)return;
      var s=Math.min(100,Math.max(0,parseFloat(el.value)||0));
      weighted+=s/100*d.w;total+=d.w;
      var isRisk=riskDomains.some(function(r){{return r===d.n;}});
      if(s<ps)weak.push(d.n+' ('+Math.round(s)+'%)');
      if(s<50&&isRisk)critical.push(d.n);
      rowData.push({{name:d.n,score:Math.round(s),pass:s>=ps,risk:isRisk&&s<60}});
    }});
    var ov=total>0?Math.round(weighted/total*100):0;
    var ok=ov>=ps;
    var riskLevel=critical.length>0?'HIGH':weak.length>2?'MEDIUM':ok?'LOW':'MEDIUM';
    var res=document.getElementById('dom-calc-result');
    res.innerHTML='';
    res.style.cssText='background:'+(ok?'#F0FDF4':'#FFF1F2')+';border:1.5px solid '+(ok?'#86EFAC':'#FCA5A5')+';border-radius:8px;padding:14px;margin-top:12px;';

    var h=document.createElement('div');
    h.style.cssText='font-size:1.1rem;font-weight:700;color:'+(ok?'#16A34A':'#DC2626');
    h.textContent=(ok?'✅ Likely to PASS — ':'❌ Not ready — ')+ov+'% overall'+(ok?'':' (need '+ps+'%)');
    res.appendChild(h);

    var riskEl=document.createElement('div');
    var riskColor=riskLevel==='HIGH'?'#DC2626':riskLevel==='MEDIUM'?'#D97706':'#16A34A';
    riskEl.style.cssText='margin:8px 0 0;font-size:0.82rem;padding:6px 10px;background:'+(riskLevel==='HIGH'?'#FEF2F2':riskLevel==='MEDIUM'?'#FFFBEB':'#F0FDF4')+';border-radius:6px;color:'+riskColor+';font-weight:600;';
    riskEl.textContent='🎯 Risk Level: '+riskLevel+(riskLevel==='HIGH'?' — Critical domain(s) below 50%. Do not book yet.':riskLevel==='MEDIUM'?' — Some weak areas. Focused revision recommended.':' — You appear ready. Good luck!');
    res.appendChild(riskEl);

    if(critical.length){{
      var cd=document.createElement('div');
      cd.style.cssText='margin:8px 0 0;font-size:0.82rem;padding:8px 10px;background:#FEF2F2;border-left:3px solid #DC2626;border-radius:4px;';
      cd.textContent='⚠️ High-Risk Domains: '+critical.join(', ')+' — These domains heavily influence overall pass/fail. Prioritise before booking.';
      res.appendChild(cd);
    }}

    if(weak.length){{
      var wd=document.createElement('div');
      wd.style.cssText='margin:10px 0 6px;font-size:0.83rem;font-weight:600;color:#374151;';
      wd.textContent='⚠️ Domains needing more study:';
      res.appendChild(wd);
      var ul=document.createElement('ul');
      ul.style.cssText='margin:0;padding-left:18px;font-size:0.82rem;color:#DC2626;';
      weak.forEach(function(w){{
        var li=document.createElement('li');li.textContent=w;ul.appendChild(li);
      }});
      res.appendChild(ul);
    }}

    var bh=document.createElement('div');
    bh.style.cssText='margin:10px 0 0;font-size:0.79rem;color:#475569;border-top:1px solid #E2E8F0;padding-top:8px;';
    bh.textContent='Per-domain breakdown:';
    res.appendChild(bh);

    rowData.forEach(function(r){{
      var row=document.createElement('div');
      row.style.cssText='display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px solid #F1F5F9;'+(r.risk?'background:#FFF7ED;padding-left:6px;':'');
      var nm=document.createElement('span');
      nm.textContent=r.name+(r.risk?' ⚠':' ');
      var sc=document.createElement('span');
      sc.style.cssText='font-weight:700;color:'+(r.pass?'#16A34A':r.risk?'#DC2626':'#D97706');
      sc.textContent=r.score+'% '+(r.pass?'✓':'✗');
      row.appendChild(nm);row.appendChild(sc);res.appendChild(row);
    }});
  }});
}})();
</script>"""

    new_content = content[:script_match.start()] + new_script + content[script_match.end():]
    return new_content, True


def enhance(content, url):
    changed = False

    content, c1 = patch_course_schema(content, url)
    if c1: changed = True

    content, c2 = upgrade_calculator_risk(content)
    if c2: changed = True

    return content, changed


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

    posts = [p for p in all_posts
             if len(p.get('content','')) > 5000 and p['id'] not in done]
    if args.limit: posts = posts[:args.limit]

    print(f"Processing {len(posts)} posts ({len(done)} done)\n")
    ok = fail = 0

    for i, p in enumerate(posts, 1):
        post_id = p['id']
        url     = p.get('url', '')
        slug    = url.split('/')[-1].replace('.html','')
        content = p.get('content','')

        new_content, changed = enhance(content, url)
        print(f"  [{i:03d}/{len(posts)}] {slug[:52]:<52}", end=' ', flush=True)

        if not changed:
            print('⚪ no change')
            done.add(post_id)
            ok += 1
            continue

        for attempt in range(3):
            try:
                svc.posts().patch(blogId=BLOG_ID, postId=post_id,
                                  body={'content': new_content}).execute()
                print('✅')
                done.add(post_id)
                ok += 1
                break
            except Exception as e:
                if attempt < 2: time.sleep(3)
                else:
                    print(f'❌ {str(e)[:50]}')
                    fail += 1

        if i % 10 == 0:
            DONE_FILE.write_text(json.dumps(list(done)))
        time.sleep(0.8)

    DONE_FILE.write_text(json.dumps(list(done)))
    print(f"\n{'='*60}\n✅ Done: {ok}   ❌ Failed: {fail}")


if __name__ == '__main__':
    main()
