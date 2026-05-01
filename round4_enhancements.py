#!/usr/bin/env python3
"""
Round 4 SEO enhancements — Gemini recommendations:
  1. @id linking between Course / EducationalOccupationalCredential / Person schemas
  2. Expert Take column added to Domain Difficulty table
  3. Per-domain Score Calculator (tells users WHERE they're weak)
  4. Official Resources section (E-E-A-T trust signal)
  5. Updated Author schema with Trailblazer profile

Usage:
  python3 round4_enhancements.py --limit 5    # test first
  python3 round4_enhancements.py              # run all
  python3 round4_enhancements.py --resume     # skip already done
"""

import re, json, time, argparse
from pathlib import Path
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

TOKEN_FILE  = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/blogger_token.json')
BLOG_ID     = '2970751047681084253'
BLOG_URL    = 'https://salesforcesamples.blogspot.com'
DONE_FILE   = Path('/Users/brahmajikatragadda/Downloads/Salesforce Blog/round4_done.json')
AUTHOR_ID   = f'{BLOG_URL}/p/about-krishnamohan-salesforce_01882250926.html#author'
TBLAZER_URL = 'https://trailblazer.salesforce.com/profileView?u=brahmaji'

# Domain keyword → Expert Take tip
EXPERT_TIPS = {
    'automation':         "Hands-on Flow Builder practice essential — memorization alone fails 40% of candidates",
    'flow':               "Build flows in a dev org — declarative vs. programmatic tradeoffs appear frequently",
    'process':            "Real-world scenario questions — hands-on Trailhead projects required",
    'security':           "Master OWD → Profiles → Permission Sets hierarchy; draw diagrams while studying",
    'sharing':            "Role hierarchy and sharing rules interplay — scenario-based questions dominate",
    'access':             "Profile vs. permission set distinctions tested heavily — hands-on practice needed",
    'architecture':       "Scenario-based — sketch architecture diagrams; understand trade-offs not just features",
    'integration':        "Know REST vs. SOAP vs. Bulk vs. Streaming API — real integration experience helps",
    'data':               "Object relationships and data modeling limits — practice in Salesforce org",
    'analytics':          "Build reports in a dev org — all report types (summary, matrix, joined) tested",
    'reports':            "Practice every report type — summary, matrix, joined — in a live Salesforce org",
    'dashboard':          "Hands-on dashboard components — chart types and dynamic filters tested",
    'configuration':      "Mix of hands-on setup knowledge and conceptual understanding",
    'setup':              "Navigating Salesforce Setup efficiently — org-wide defaults and features",
    'lightning':          "Lightning Experience UI and component model — hands-on LWC practice",
    'apex':               "Code practice in a Scratch Org — syntax errors and governor limits tested",
    'deployment':         "CI/CD and change sets — real deployment experience gives clear advantage",
    'developer':          "Programming practice required — declarative + programmatic trade-offs",
    'mulesoft':           "DataWeave syntax and connector configuration — hands-on Anypoint practice",
    'marketing':          "Journey Builder configuration — hands-on Marketing Cloud org required",
    'commerce':           "SFRA cartridge model and Business Manager — store front hands-on practice",
    'service':            "Case management workflows — hands-on Service Cloud org practice",
    'sales':              "Lead-to-opportunity lifecycle — scenario questions from real sales processes",
    'agentforce':         "Very new material — Trailhead Agentforce trails are the primary study source",
    'ai':                 "Einstein feature set and limitations — AI Trailhead modules are essential",
    'cloud':              "Feature-specific — use Trailhead modules for each cloud's feature set",
    'omnistudio':         "OmniScript and DataRaptor — hands-on Vlocity/OmniStudio practice required",
    'consultant':         "Business process mapping — real client scenario practice is essential",
    'object':             "Standard vs. custom object limits and relationships — know every relationship type",
    'model':              "Data modeling patterns — entity-relationship diagrams while studying",
    'query':              "SOQL and SOSL syntax — practice writing queries in Developer Console",
    'testing':            "Test class coverage requirements — write actual Apex test classes",
    'field':              "Field-level security and field types — hands-on configuration practice",
    'workflow':           "Workflow Rules vs. Process Builder vs. Flow — know when to use each",
    'report':             "All report types and running user concepts — build in dev org",
    'user':               "User management, profiles, roles — hands-on org admin experience",
    'sharing':            "Sharing model depth — OWD, sharing rules, teams — diagram-based study",
}

DEFAULT_EXPERT_TIPS = {
    'high':     "Core exam domain — blend of conceptual and hands-on practice; allocate 35–40% of study time",
    'med_high': "Significant weight — mix of Trailhead modules and org hands-on practice",
    'medium':   "Moderate difficulty — solid understanding with targeted Trailhead study",
    'low':      "Lighter weight — quick review of key concepts and common edge cases",
}

# Trailhead cert page slugs (used for Official Resources section)
TRAILHEAD_SLUGS = {
    'administrator':            'administrator',
    'advanced-administrator':   'advancedadministrator',
    'app-builder':              'platformappbuilder',
    'platform-developer-i':     'platformdeveloperI',
    'platform-developer-ii':    'platformdeveloperII',
    'javascript-developer':     'javascriptdeveloperI',
    'agentforce-specialist':    'agentforcespecialist',
    'ai-associate':             'aiassociate',
    'ai-specialist':            'aispecialist',
    'sales-cloud-consultant':   'salescloudconsultant',
    'service-cloud-consultant': 'servicecloudconsultant',
    'experience-cloud':         'experiencecloudconsultant',
    'data-cloud':               'datacloudconsultant',
    'marketing-cloud':          'marketingcloudconsultant',
    'omnistudio-developer':     'omnistudiodeveloper',
    'omnistudio-consultant':    'omnistudioconsultant',
    'mulesoft-developer':       'mulesoftdeveloperI',
    'business-analyst':         'businessanalyst',
    'cpq-specialist':           'cpqspecialist',
    'field-service':            'fieldserviceconsultant',
    'nonprofit-cloud':          'nonprofitcloudconsultant',
    'education-cloud':          'educationcloudconsultant',
    'revenue-cloud':            'revenuecloudconsultant',
    'b2c-commerce':             'b2ccommercedeveloper',
    'integration-architect':    'integrationarchitect',
    'data-architect':           'dataarchitect',
    'sharing-visibility':       'sharingandvisibilityarchitect',
    'identity-access':          'identityandaccessmanagementarchitect',
    'technical-architect':      'certifiedtechnicalarchitect',
    'ux-designer':              'uxdesigner',
    'strategy-designer':        'strategydesigner',
}

def get_trailhead_url(slug):
    for key, tb in TRAILHEAD_SLUGS.items():
        if key in slug:
            return f'https://trailhead.salesforce.com/credentials/{tb}'
    return 'https://trailhead.salesforce.com/credentials'


def get_expert_tip(domain_name, weight):
    name_l = domain_name.lower()
    for keyword, tip in EXPERT_TIPS.items():
        if keyword in name_l:
            return tip
    # fallback by weight tier
    if weight >= 18: return DEFAULT_EXPERT_TIPS['high']
    if weight >= 13: return DEFAULT_EXPERT_TIPS['med_high']
    if weight >= 9:  return DEFAULT_EXPERT_TIPS['medium']
    return DEFAULT_EXPERT_TIPS['low']


def difficulty_label(weight):
    if weight >= 18: return ('🔴', 'High',       '#FEE2E2', '#991B1B')
    if weight >= 13: return ('🟠', 'Medium-High', '#FFEDD5', '#9A3412')
    if weight >= 9:  return ('🟡', 'Medium',       '#FEF9C3', '#92400E')
    return           ('🟢', 'Lower',        '#DCFCE7', '#166534')


def build_difficulty_table_v2(domains):
    """Domain Difficulty table WITH Expert Take column."""
    if not domains:
        return ''
    rows = ''
    for name, weight in domains:
        icon, label, bg, color = difficulty_label(weight)
        tip = get_expert_tip(name, weight)
        rows += (
            f'<tr style="background:{bg};">'
            f'<td style="padding:8px 10px;font-weight:600;color:#1e293b;">{name}</td>'
            f'<td style="padding:8px 10px;text-align:center;font-weight:700;">{weight}%</td>'
            f'<td style="padding:8px 10px;text-align:center;color:{color};font-weight:700;white-space:nowrap;">{icon} {label}</td>'
            f'<td style="padding:8px 10px;font-size:0.79rem;color:#374151;font-style:italic;">{tip}</td>'
            f'</tr>\n'
        )
    return f"""
<div class="domain-difficulty" style="background:#FFFBEB;border:1.5px solid #FDE68A;border-radius:10px;padding:18px 22px;margin:24px 0;">
  <h4 style="margin:0 0 14px;color:#92400E;font-size:0.95rem;">🎯 Domain Priority &amp; Study Approach — Expert Guide</h4>
  <div style="overflow-x:auto;">
  <table style="width:100%;border-collapse:collapse;font-size:0.82rem;min-width:560px;">
    <thead>
      <tr style="background:#FDE68A;">
        <th style="padding:8px 10px;text-align:left;color:#78350F;">Domain</th>
        <th style="padding:8px 10px;text-align:center;color:#78350F;">Weight</th>
        <th style="padding:8px 10px;text-align:center;color:#78350F;">Priority</th>
        <th style="padding:8px 10px;text-align:left;color:#78350F;">Expert Take</th>
      </tr>
    </thead>
    <tbody>
{rows}    </tbody>
  </table>
  </div>
  <p style="margin:10px 0 0;font-size:0.76rem;color:#78716C;">
    Based on Salesforce Spring &#39;26 official exam guide + real exam experience &nbsp;·&nbsp;
    🔴 High (≥18%) &nbsp;·&nbsp; 🟠 Medium-High (13–17%) &nbsp;·&nbsp; 🟡 Medium (9–12%) &nbsp;·&nbsp; 🟢 Lower (&lt;9%)
  </p>
</div>
"""


def build_per_domain_calculator(domains, passing_pct=65):
    """Per-domain score calculator — shows WHERE candidates are weak."""
    if not domains:
        return build_simple_calculator(passing_pct)

    domain_inputs = ''
    domain_js_array = json.dumps([{'n': n, 'w': w} for n, w in domains])

    for name, weight in domains:
        safe_id = re.sub(r'[^a-z0-9]', '-', name.lower())[:30]
        domain_inputs += (
            f'<div style="display:flex;align-items:center;gap:10px;margin:6px 0;">'
            f'<label style="flex:1;font-size:0.81rem;color:#374151;">{name} <span style="color:#94a3b8;">({weight}%)</span></label>'
            f'<input id="dom-{safe_id}" type="number" min="0" max="100" value="65" '
            f'style="width:70px;padding:4px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.88rem;text-align:center;">'
            f'<span style="font-size:0.79rem;color:#64748b;">%</span>'
            f'</div>\n'
        )

    calc_js = f"""(function(){{
  var domains={domain_js_array};
  var passing={passing_pct};
  var total=0,weighted=0;
  var breakdown='';
  var weak=[];
  domains.forEach(function(d){{
    var id='dom-'+d.n.toLowerCase().replace(/[^a-z0-9]/g,'-').slice(0,30);
    var el=document.getElementById(id);
    if(!el)return;
    var score=Math.min(100,Math.max(0,parseFloat(el.value)||0));
    var contrib=(score/100)*d.w;
    weighted+=contrib;
    total+=d.w;
    var ok=score>=passing;
    if(!ok)weak.push(d.n+' ('+Math.round(score)+'%)');
    breakdown+='<div style="display:flex;justify-content:space-between;font-size:0.8rem;padding:3px 0;border-bottom:1px solid #F1F5F9;">'
      +'<span>'+d.n+'</span>'
      +'<span style="font-weight:700;color:'+(ok?'#16A34A':'#DC2626')+'">'+Math.round(score)+'% '+(ok?'✓':'✗')+'</span>'
      +'</div>';
  }});
  var overall=total>0?Math.round(weighted/total*100):0;
  var passed=overall>=passing;
  var res=document.getElementById('dom-calc-result');
  res.innerHTML='<div style="background:'+(passed?'#F0FDF4':'#FFF1F2')+';border:1.5px solid '+(passed?'#86EFAC':'#FCA5A5')+';border-radius:8px;padding:14px;">'
    +'<div style="font-size:1.1rem;font-weight:700;color:'+(passed?'#16A34A':'#DC2626')+'">'
    +(passed?'✅ Likely to PASS — '+overall+'% overall':'❌ Not ready — '+overall+'% (need '+passing+'%)')
    +'</div>'
    +(weak.length>0?'<div style="margin:10px 0 6px;font-size:0.83rem;color:#374151;font-weight:600;">⚠️ Domains needing more study:</div>'
      +'<ul style="margin:0;padding-left:18px;font-size:0.82rem;color:#DC2626;">'+weak.map(function(w){{return'<li>'+w+'</li>';}}).join('')+'</ul>':'')
    +'<div style="margin:10px 0 0;font-size:0.79rem;color:#475569;border-top:1px solid #E2E8F0;padding-top:8px;">Per-domain breakdown:</div>'
    +breakdown
    +'</div>';
}})()"""

    return f"""
<div id="score-calc" style="background:#F0F9FF;border:1.5px solid #BAE6FD;border-radius:10px;padding:20px 24px;margin:28px 0;">
  <h3 style="margin:0 0 6px;font-size:1.05rem;color:#0369A1;">📊 Per-Domain Score Calculator</h3>
  <p style="margin:0 0 14px;font-size:0.83rem;color:#475569;">Enter your expected score in each domain to see <em>where</em> you need to focus.</p>
  <div style="max-height:280px;overflow-y:auto;padding-right:4px;">
{domain_inputs}  </div>
  <div style="margin-top:10px;display:flex;align-items:center;gap:12px;">
    <label style="font-size:0.82rem;color:#334155;">Passing score (%):
      <input id="dom-passing" type="number" value="{passing_pct}" min="50" max="80"
             style="width:60px;padding:4px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.88rem;margin-left:6px;">
    </label>
    <button onclick="{calc_js.replace(chr(10),' ')}"
            style="background:#0369A1;color:#fff;border:none;border-radius:6px;padding:8px 20px;font-size:0.88rem;font-weight:600;cursor:pointer;">
      Calculate
    </button>
  </div>
  <div id="dom-calc-result" style="margin-top:14px;"></div>
</div>
"""


def build_simple_calculator(passing_pct=65):
    return f"""
<div id="score-calc" style="background:#F0F9FF;border:1.5px solid #BAE6FD;border-radius:10px;padding:20px 24px;margin:28px 0;">
  <h3 style="margin:0 0 6px;font-size:1.05rem;color:#0369A1;">📊 Passing Score Calculator</h3>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px;">
    <label style="font-size:0.82rem;color:#334155;">Questions correct
      <input id="sc-correct" type="number" min="0" max="100" value="42"
             style="width:100%;margin-top:4px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.9rem;"></label>
    <label style="font-size:0.82rem;color:#334155;">Total questions
      <input id="sc-total" type="number" min="1" max="120" value="60"
             style="width:100%;margin-top:4px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.9rem;"></label>
  </div>
  <label style="font-size:0.82rem;color:#334155;">Passing score (%)
    <input id="sc-pass" type="number" value="{passing_pct}" min="50" max="80"
           style="width:80px;margin:4px 0 0 8px;padding:6px 8px;border:1px solid #CBD5E1;border-radius:6px;font-size:0.9rem;">
  </label><br>
  <button onclick="(function(){{var c=+document.getElementById('sc-correct').value,t=+document.getElementById('sc-total').value,p=+document.getElementById('sc-pass').value,s=Math.round(c/t*100),ok=s>=p;document.getElementById('sc-result').innerHTML='<strong style=color:'+(ok?'#16A34A':'#DC2626')+'>'+s+'% — '+(ok?'✅ PASS':'❌ Need '+p+'%')+'</strong><br><small style=color:#64748b>'+(ok?'Keep going — maintain this pace.':'Need '+(Math.ceil(p/100*t)-c)+' more correct answers.')+'</small>';}})()"
          style="margin-top:12px;background:#0369A1;color:#fff;border:none;border-radius:6px;padding:8px 20px;font-size:0.88rem;font-weight:600;cursor:pointer;">Calculate</button>
  <div id="sc-result" style="margin-top:10px;font-size:0.9rem;min-height:24px;"></div>
</div>
"""


def build_official_resources(title, slug, post_url):
    """E-E-A-T trust signal — links to official Salesforce documentation."""
    tb_url   = get_trailhead_url(slug)
    cert_name = re.sub(r'\s*–.*$', '', title).replace(' Certification', '').strip()
    return f"""
<div style="background:#F8FAFC;border:1.5px solid #E2E8F0;border-radius:10px;padding:18px 22px;margin:28px 0;">
  <h3 style="margin:0 0 14px;font-size:1rem;color:#1e293b;display:flex;align-items:center;gap:8px;">
    📚 Official Study Resources
  </h3>
  <ul style="margin:0;padding-left:0;list-style:none;display:grid;gap:8px;">
    <li style="display:flex;align-items:flex-start;gap:8px;">
      <span style="color:#0176D3;font-size:1rem;">🏆</span>
      <div>
        <a href="{tb_url}" target="_blank" rel="noopener" style="color:#0176D3;font-weight:600;text-decoration:none;">
          Official {cert_name} Certification Page — Salesforce Trailhead ↗
        </a>
        <p style="margin:2px 0 0;font-size:0.78rem;color:#64748b;">Official exam guide, objectives, and registration links</p>
      </div>
    </li>
    <li style="display:flex;align-items:flex-start;gap:8px;">
      <span style="color:#0176D3;font-size:1rem;">📖</span>
      <div>
        <a href="https://help.salesforce.com/s/" target="_blank" rel="noopener" style="color:#0176D3;font-weight:600;text-decoration:none;">
          Salesforce Help &amp; Documentation ↗
        </a>
        <p style="margin:2px 0 0;font-size:0.78rem;color:#64748b;">Primary reference — every exam answer traces back to official Help docs</p>
      </div>
    </li>
    <li style="display:flex;align-items:flex-start;gap:8px;">
      <span style="color:#0176D3;font-size:1rem;">🎓</span>
      <div>
        <a href="https://trailhead.salesforce.com" target="_blank" rel="noopener" style="color:#0176D3;font-weight:600;text-decoration:none;">
          Salesforce Trailhead — Free Hands-On Learning ↗
        </a>
        <p style="margin:2px 0 0;font-size:0.78rem;color:#64748b;">Build hands-on experience in free Trailhead Playgrounds</p>
      </div>
    </li>
    <li style="display:flex;align-items:flex-start;gap:8px;">
      <span style="color:#0176D3;font-size:1rem;">📝</span>
      <div>
        <a href="https://www.webassessor.com" target="_blank" rel="noopener" style="color:#0176D3;font-weight:600;text-decoration:none;">
          Book Your Exam — Webassessor / Kryterion ↗
        </a>
        <p style="margin:2px 0 0;font-size:0.78rem;color:#64748b;">Official exam booking portal — online proctored or test centre</p>
      </div>
    </li>
  </ul>
  <p style="margin:14px 0 0;font-size:0.76rem;color:#94a3b8;border-top:1px solid #E2E8F0;padding-top:10px;">
    ℹ️ This guide is an independent study resource. It is not affiliated with, endorsed by, or sponsored by Salesforce, Inc.
    Always verify current exam objectives at the official Salesforce certification portal.
  </p>
</div>
"""


def update_schema_ids(content, url, title):
    """Add @id to Course and EducationalOccupationalCredential, link them."""
    base_id = url.replace('https://salesforcesamples.blogspot.com', '')
    course_id = url + '#course'
    cred_id   = url + '#credential'

    def patch_schema(raw_json, type_name, extra_fields):
        try:
            d = json.loads(raw_json)
            if d.get('@type') == type_name:
                if '@id' not in d:
                    d['@id'] = extra_fields.get('id', '')
                for k, v in extra_fields.items():
                    if k != 'id' and k not in d:
                        d[k] = v
                return json.dumps(d, separators=(',', ':'))
        except: pass
        return raw_json

    def replacer(m):
        raw = m.group(1)
        raw = patch_schema(raw, 'Course', {
            'id': course_id,
            'educationalCredentialAwarded': {'@id': cred_id},
            'author': {'@id': AUTHOR_ID},
        })
        raw = patch_schema(raw, 'EducationalOccupationalCredential', {
            'id': cred_id,
        })
        raw = patch_schema(raw, 'Person', {
            'id': AUTHOR_ID,
            'url': TBLAZER_URL,
            'sameAs': [
                TBLAZER_URL,
                f'{BLOG_URL}/p/about-krishnamohan-salesforce_01882250926.html'
            ],
        })
        return f'<script type="application/ld+json">{raw}</script>'

    return re.sub(
        r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',
        replacer,
        content,
        flags=re.DOTALL
    )


def extract_domains_from_table(content):
    """Extract domains from the existing domain-difficulty div."""
    table = re.search(r'class="domain-difficulty".*?</table>', content, re.DOTALL)
    if not table: return []
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', table.group(), re.DOTALL)
    result = []
    for row in rows:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
        if len(cells) >= 2:
            name   = re.sub(r'<[^>]+>', '', cells[0]).strip()
            weight = re.sub(r'<[^>]+>', '', cells[1]).strip().rstrip('%')
            try:
                w = int(weight)
                if 4 < w < 45 and name:
                    result.append((name, w))
            except: pass
    return result


def enhance(content, title, url, slug):
    changes = []

    # 1. Update @id in schemas
    new_content = update_schema_ids(content, url, title)
    if new_content != content:
        content = new_content
        changes.append('schema-ids')

    # 2. Replace old difficulty table with new Expert Take version
    if 'class="domain-difficulty"' in content:
        domains = extract_domains_from_table(content)
        if domains and 'Expert Take' not in content:
            new_table = build_difficulty_table_v2(domains)
            content   = re.sub(
                r'<div class="domain-difficulty"[^>]*>.*?</div>\s*</div>',
                new_table.strip(),
                content,
                count=1,
                flags=re.DOTALL
            )
            changes.append(f'difficulty-v2({len(domains)}d)')

    # 3. Replace simple calculator with per-domain calculator
    if 'score-calc' in content and 'dom-calc-result' not in content:
        domains = extract_domains_from_table(content)
        # Detect passing score from content
        ps_match = re.search(r'Passing Score.*?(\d{2,3})%', content, re.DOTALL)
        passing  = int(ps_match.group(1)) if ps_match else 65
        new_calc = build_per_domain_calculator(domains, passing) if domains else build_simple_calculator(passing)
        content  = re.sub(
            r'<div id="score-calc".*?</div>\s*</div>',
            new_calc.strip(),
            content,
            count=1,
            flags=re.DOTALL
        )
        changes.append('calculator-v2')

    # 4. Add Official Resources section before last h2 or at end of main content
    if 'Official Study Resources' not in content and 'official-resources' not in content:
        resources = build_official_resources(title, slug, url)
        # Insert before last h2
        h2s = list(re.finditer(r'<h2[^>]*>', content))
        if h2s:
            pos     = h2s[-1].start()
            content = content[:pos] + resources + content[pos:]
        else:
            content += resources
        changes.append('official-resources')

    return content, changes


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

    posts = [p for p in all_posts if p['id'] not in done]
    if args.limit: posts = posts[:args.limit]

    print(f"Processing {len(posts)} posts ({len(done)} already done)\n")

    ok = fail = 0
    for i, p in enumerate(posts, 1):
        post_id = p['id']
        url     = p.get('url', '')
        title   = p['title']
        slug    = url.split('/')[-1].replace('.html', '')
        content = p.get('content', '')

        new_content, changes = enhance(content, title, url, slug)
        label = ', '.join(changes) if changes else 'no changes'
        print(f"  [{i:03d}/{len(posts)}] {slug[:48]:<48} {label}", end=' ', flush=True)

        if not changes:
            print()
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
    print(f"\n{'='*60}")
    print(f"✅ Done: {ok}   ❌ Failed: {fail}")


if __name__ == '__main__':
    main()
