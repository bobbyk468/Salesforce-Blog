"""
Expand 4 thin pages (~12K chars) with cert-specific content:
- Tableau Desktop Foundations
- Tableau Data Analyst
- Technical Architect – Evaluation
- Technical Architect – Review Board
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'

EXPANSIONS = {

'salesforce-certified-tableau-desktop.html': '''
<div style="margin:24px 0;padding:20px 24px;background:#eff6ff;border-radius:12px;border:1px solid #bfdbfe;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;margin:0 0 10px;">Who Should Take Tableau Desktop Foundations?</h2>
  <p style="font-size:0.87rem;color:#475569;margin:0 0 10px;line-height:1.6;">
    Tableau Desktop Foundations (formerly Tableau Desktop Specialist) is the entry-level Tableau certification. It is ideal for:
  </p>
  <ul style="margin:0 0 12px 20px;font-size:0.87rem;color:#475569;line-height:1.7;">
    <li>Salesforce Administrators and Consultants who work with Tableau data sources</li>
    <li>Business analysts creating dashboards for internal stakeholders</li>
    <li>Sales Operations teams building territory and pipeline visualisations</li>
    <li>Anyone starting the Tableau certification path before moving to Tableau Data Analyst</li>
  </ul>
  <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
    No prerequisites are required. Salesforce recommends 3+ months of hands-on Tableau Desktop experience before sitting the exam.
  </p>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Exam Domain Breakdown</h2>
  <div style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
      <tr><th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:left;">Domain</th><th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:center;">Weight</th></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Connecting to and Preparing Data</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">25%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Exploring and Analysing Data</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">35%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Sharing Insights</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">25%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Understanding Tableau Concepts</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">15%</td></tr>
    </table>
  </div>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Key Topics to Master</h2>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Data Connection Types</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Live connection vs extract, data source filters, joins (inner, left, right, full), unions, and blending across data sources.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Chart Types and When to Use Them</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Bar, line, scatter, map, heat map, treemap, bullet, waterfall — know when each is appropriate and how to build them in Tableau Desktop.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Calculated Fields and LOD Expressions</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Basic calculated fields, date functions, string functions, and introduction to FIXED, INCLUDE, and EXCLUDE Level of Detail expressions.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Filters and Parameters</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Dimension filters, measure filters, context filters, table calculation filters, filter order of operations, and interactive parameters.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Dashboard and Story Design</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Dashboard layout containers (horizontal/vertical), actions (filter, highlight, URL), device designer for responsive dashboards, and Tableau Stories for presentations.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Publishing and Sharing</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Publishing workbooks and data sources to Tableau Server/Cloud, permission levels (Viewer, Explorer, Creator), subscriptions, and download options.</p>
    </div>
  </div>
</div>

<div style="margin:24px 0;padding:16px 20px;background:#fefce8;border-radius:10px;border:1px solid #fde68a;">
  <h3 style="font-size:0.95rem;font-weight:700;color:#92400e;margin:0 0 8px;">📚 Recommended Study Plan (3–4 weeks)</h3>
  <ul style="margin:0 0 0 18px;font-size:0.86rem;color:#78350f;line-height:1.8;">
    <li><strong>Week 1:</strong> Complete the Tableau Desktop Foundations Trailhead Trailmix. Install Tableau Desktop (free 14-day trial) and connect to the Superstore sample dataset.</li>
    <li><strong>Week 2:</strong> Build 10 different chart types from scratch. Practise joins, blends, and extracts. Create at least 3 calculated fields using IF/IIF, DATETRUNC, and ZN functions.</li>
    <li><strong>Week 3:</strong> Master LOD expressions (FIXED is the most exam-tested). Build an interactive dashboard with filter actions and parameter controls. Practise publishing to Tableau Public.</li>
    <li><strong>Week 4:</strong> Review the official exam guide domain by domain. Take at least 2 practice tests. Focus extra time on filter order of operations and data blending concepts.</li>
  </ul>
</div>

<div style="margin:24px 0;padding:14px 18px;background:#f0fdf4;border-radius:10px;border:1px solid #bbf7d0;font-size:0.85rem;color:#166534;">
  <strong>Career Path:</strong> After Tableau Desktop Foundations, the natural progression is
  <a href="{BASE}/p/salesforce-certified-tableau-data.html" style="color:#15803d;">Tableau Data Analyst</a> →
  <a href="{BASE}/p/salesforce-certified-tableau-consultant.html" style="color:#15803d;">Tableau Consultant</a> →
  <a href="{BASE}/p/salesforce-certified-tableau-architect.html" style="color:#15803d;">Tableau Architect</a>.
  Tableau Desktop Foundations holders report an average salary of $85,000–$110,000 in data analyst roles.
</div>
'''.replace('{BASE}', BASE),

'salesforce-certified-tableau-data.html': '''
<div style="margin:24px 0;padding:20px 24px;background:#eff6ff;border-radius:12px;border:1px solid #bfdbfe;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;margin:0 0 10px;">What Is the Tableau Certified Data Analyst Exam?</h2>
  <p style="font-size:0.87rem;color:#475569;margin:0 0 10px;line-height:1.6;">
    The Tableau Certified Data Analyst (formerly Tableau Desktop Certified Associate) validates intermediate-to-advanced Tableau skills.
    Unlike the Foundations exam, Data Analyst tests <strong>applied, practical skills</strong> — candidates must work with actual Tableau
    Desktop during a hands-on exam component. You build and analyse real workbooks, not just answer multiple-choice questions.
  </p>
  <p style="font-size:0.87rem;color:#475569;margin:0;line-height:1.6;">
    This is the certification Salesforce and most employers require before considering someone a credentialed Tableau professional.
  </p>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Exam Domain Breakdown</h2>
  <div style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
      <tr><th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:left;">Domain</th><th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:center;">Weight</th></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Connecting to and Preparing Data</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">22%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Exploring and Analysing Data</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">42%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Sharing Insights</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">20%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Understanding Tableau Concepts</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">16%</td></tr>
    </table>
  </div>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Advanced Topics Tested (Beyond Foundations)</h2>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Level of Detail (LOD) Expressions</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Deep mastery of FIXED, INCLUDE, and EXCLUDE LODs. Understand when to use each, how they interact with filters, and common use cases like cohort analysis and per-customer averages.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Table Calculations</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Running total, percent of total, rank, moving average, year-over-year difference. Know how Addressing and Partitioning control the calculation direction.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Data Preparation in Tableau Prep</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Cleaning steps, pivots, joins, unions, aggregations, and publishing flows to Tableau Server/Cloud. The Data Analyst exam increasingly tests Tableau Prep knowledge.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Advanced Chart Types</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Box-and-whisker plots, Gantt charts, dual-axis charts, combined axis charts, and custom territory maps. Know when each communicates data most effectively.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Statistical Analysis</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Reference lines, bands, and distributions. Trend lines (linear, exponential, logarithmic). Forecasting with confidence intervals. Understanding R-squared and p-value in context.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Security and Row-Level Data Access</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">User filters for row-level security, data source permissions, project and workbook permissions on Tableau Server/Cloud, and credential management for embedded data sources.</p>
    </div>
  </div>
</div>

<div style="margin:24px 0;padding:16px 20px;background:#fefce8;border-radius:10px;border:1px solid #fde68a;">
  <h3 style="font-size:0.95rem;font-weight:700;color:#92400e;margin:0 0 8px;">📚 Study Plan for Tableau Data Analyst (5–6 weeks)</h3>
  <ul style="margin:0 0 0 18px;font-size:0.86rem;color:#78350f;line-height:1.8;">
    <li><strong>Week 1–2:</strong> Master LOD expressions — build 20 different LOD-based calculations on the Superstore dataset. Understand filter order: Context → Data Source → Extract → Fixed LOD → Include/Exclude LOD → Dimension → Measure.</li>
    <li><strong>Week 3:</strong> Table calculations — build running totals, percent of total, and YoY difference. Practise changing Addressing/Partitioning to see how it affects results.</li>
    <li><strong>Week 4:</strong> Statistical analysis features — add trend lines, reference distributions, and build a forecast. Run through Tableau Prep basics: join two data sources, pivot columns to rows, publish a flow.</li>
    <li><strong>Week 5–6:</strong> Practise with hands-on performance questions. The exam includes a performance-based component where you build views in live Tableau Desktop — practise speed as well as accuracy.</li>
  </ul>
</div>

<div style="margin:24px 0;padding:14px 18px;background:#f0fdf4;border-radius:10px;border:1px solid #bbf7d0;font-size:0.85rem;color:#166534;">
  <strong>Next Steps:</strong>
  <a href="{BASE}/p/salesforce-certified-tableau-consultant.html" style="color:#15803d;">Tableau Consultant</a> →
  <a href="{BASE}/p/salesforce-certified-tableau-architect.html" style="color:#15803d;">Tableau Architect</a>. Tableau Data Analyst holders typically work in Business Intelligence, Sales Operations, or Data Engineering roles at salaries of $95,000–$135,000 USD.
</div>
'''.replace('{BASE}', BASE),

'salesforce-certified-technical.html': '''
<div style="margin:24px 0;padding:20px 24px;background:#fff7ed;border-radius:12px;border:1px solid #fed7aa;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#9a3412;margin:0 0 10px;">What Is the Salesforce Technical Architect – Evaluation Exam?</h2>
  <p style="font-size:0.87rem;color:#7c2d12;margin:0 0 10px;line-height:1.6;">
    The CTA Evaluation exam (also known as the CTA Written Exam) is the <strong>first of two components</strong> required to earn the Salesforce Certified Technical Architect (CTA) designation — the most prestigious Salesforce credential.
    Unlike other Salesforce exams, the Evaluation exam is <strong>essay-based</strong>, not multiple choice.
  </p>
  <p style="font-size:0.87rem;color:#7c2d12;margin:0;line-height:1.6;">
    Candidates receive a complex scenario involving a fictional company and must write detailed technical architecture recommendations across multiple domains in 4 hours. Submissions are evaluated by a panel of CTAs.
  </p>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Prerequisites Required</h2>
  <p style="font-size:0.87rem;color:#475569;margin:0 0 12px;line-height:1.6;">Before you can sit the CTA Evaluation, you must hold ALL of the following active credentials:</p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:0.85rem;">
    <div style="padding:8px 12px;background:#f8fafc;border-radius:6px;border:1px solid #e2e8f0;color:#334155;">✅ Salesforce Administrator</div>
    <div style="padding:8px 12px;background:#f8fafc;border-radius:6px;border:1px solid #e2e8f0;color:#334155;">✅ Platform App Builder</div>
    <div style="padding:8px 12px;background:#f8fafc;border-radius:6px;border:1px solid #e2e8f0;color:#334155;">✅ Platform Developer I</div>
    <div style="padding:8px 12px;background:#f8fafc;border-radius:6px;border:1px solid #e2e8f0;color:#334155;">✅ Application Architect</div>
    <div style="padding:8px 12px;background:#f8fafc;border-radius:6px;border:1px solid #e2e8f0;color:#334155;">✅ System Architect</div>
    <div style="padding:8px 12px;background:#f8fafc;border-radius:6px;border:1px solid #e2e8f0;color:#334155;">✅ One additional Architect-track cert</div>
  </div>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">Domains Covered in the Evaluation Exam</h2>
  <div style="overflow-x:auto;">
    <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
      <tr><th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:left;">Domain</th><th style="padding:8px 14px;border:1px solid #e2e8f0;background:#f1f5f9;color:#1e3a8a;text-align:center;">Weight</th></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Salesforce Fundamentals and Data Architecture</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">20%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Integration Architecture</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">25%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Identity and Access Management</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">20%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Governance and Lifecycle Management</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">15%</td></tr>
      <tr><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#334155;">Solution Design and Technical Leadership</td><td style="padding:8px 14px;border:1px solid #e2e8f0;color:#1e4db7;text-align:center;font-weight:700;">20%</td></tr>
    </table>
  </div>
</div>

<div style="margin:24px 0;padding:16px 20px;background:#fef2f2;border-radius:10px;border:1px solid #fecaca;">
  <h3 style="font-size:0.95rem;font-weight:700;color:#991b1b;margin:0 0 8px;">⚠️ Realistic Timeline: 12–24 Months</h3>
  <p style="font-size:0.86rem;color:#7f1d1d;margin:0;line-height:1.6;">
    Most candidates preparing for the CTA Evaluation spent 12–24 months building knowledge across all architecture domains.
    Join the Salesforce CTA Study Group (Trailblazer Community), work through publicly available CTA scenario packs, and practise writing structured architecture essays with time constraints. Pass rates are below 30% — this is intentionally the hardest Salesforce exam.
  </p>
</div>

<div style="margin:24px 0;padding:14px 18px;background:#f0fdf4;border-radius:10px;border:1px solid #bbf7d0;font-size:0.85rem;color:#166534;">
  <strong>Related:</strong>
  <a href="{BASE}/p/salesforce-certified-technical_01637671919.html" style="color:#15803d;">CTA Review Board Exam</a> ·
  <a href="{BASE}/p/salesforce-certified-application.html" style="color:#15803d;">Application Architect</a> ·
  <a href="{BASE}/p/salesforce-certified-system-architect.html" style="color:#15803d;">System Architect</a> ·
  <a href="{BASE}/p/salesforce-cta-certification-path-how.html" style="color:#15803d;">Full CTA Certification Path Guide</a>
</div>
'''.replace('{BASE}', BASE),

'salesforce-certified-technical_01637671919.html': '''
<div style="margin:24px 0;padding:20px 24px;background:#fff7ed;border-radius:12px;border:1px solid #fed7aa;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#9a3412;margin:0 0 10px;">What Is the CTA Review Board Exam?</h2>
  <p style="font-size:0.87rem;color:#7c2d12;margin:0 0 10px;line-height:1.6;">
    The <strong>Salesforce Certified Technical Architect (CTA) Review Board</strong> is the second and final component of the CTA designation —
    taken after passing the CTA Evaluation (Written) exam. It is a <strong>live, 2-hour panel defence</strong> conducted via video conference
    before 3 active CTAs.
  </p>
  <p style="font-size:0.87rem;color:#7c2d12;margin:0;line-height:1.6;">
    The candidate receives a scenario the morning of the exam and must present a technical architecture recommendation in a 30-minute
    presentation followed by 90 minutes of Q&A where the board probes every architectural decision. This format tests real-world
    judgement, trade-off analysis, and communication skills at the CTA level.
  </p>
</div>

<div style="margin:24px 0;">
  <h2 style="font-size:1.05rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 14px;">What the Board Evaluates</h2>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Architecture Reasoning</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Can you explain WHY you chose each architectural pattern and articulate the trade-offs of alternatives you considered?</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Breadth Across All Domains</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">The board will probe integration, identity, data architecture, security, and governance — you must be authoritative across all domains, not just your specialty.</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Handling Contradictions</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">The board introduces constraints mid-Q&A that conflict with your original design. Can you adapt your recommendation while explaining the impact?</p>
    </div>
    <div style="background:#f8fafc;border-radius:8px;padding:14px 16px;border:1px solid #e2e8f0;">
      <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 6px;">Communication Clarity</p>
      <p style="font-size:0.84rem;color:#475569;margin:0;">Technical depth must be communicated clearly to both technical architects and business stakeholders. Jargon without explanation is penalised.</p>
    </div>
  </div>
</div>

<div style="margin:24px 0;padding:16px 20px;background:#fef2f2;border-radius:10px;border:1px solid #fecaca;">
  <h3 style="font-size:0.95rem;font-weight:700;color:#991b1b;margin:0 0 8px;">⚠️ CTA Review Board Pass Rate</h3>
  <p style="font-size:0.86rem;color:#7f1d1d;margin:0;line-height:1.6;">
    The CTA Review Board has an estimated pass rate of 30–40% per attempt. Most successful candidates attempt the board 2–3 times.
    After each failed attempt, Salesforce provides written feedback identifying the weak domains — use this feedback to target your preparation.
    There is no limit on the number of attempts, but you must pay the exam fee for each board sitting.
  </p>
</div>

<div style="margin:24px 0;padding:16px 20px;background:#f0f9ff;border-radius:10px;border:1px solid #bae6fd;">
  <h3 style="font-size:0.95rem;font-weight:700;color:#0c4a6e;margin:0 0 8px;">💡 Top Preparation Tips from CTA Holders</h3>
  <ul style="margin:0 0 0 18px;font-size:0.86rem;color:#075985;line-height:1.8;">
    <li>Join the <strong>Salesforce Architect Community</strong> on Trailblazer and find a study group of fellow CTA candidates for mock boards.</li>
    <li>Practise presenting architecture scenarios out loud, timed to 30 minutes. Record yourself and review for clarity and confidence.</li>
    <li>Build depth in your <strong>weaker domains</strong> (most candidates are strong in one area but weak in IAM or governance).</li>
    <li>Know the <strong>Salesforce Well-Architected framework</strong> — the board expects candidates to reference it when justifying decisions.</li>
    <li>After a failed attempt, wait for written feedback before scheduling your next board sitting — the feedback is gold.</li>
  </ul>
</div>

<div style="margin:24px 0;padding:14px 18px;background:#f0fdf4;border-radius:10px;border:1px solid #bbf7d0;font-size:0.85rem;color:#166534;">
  <strong>Related Resources:</strong>
  <a href="{BASE}/p/salesforce-certified-technical.html" style="color:#15803d;">CTA Evaluation Exam Guide</a> ·
  <a href="{BASE}/p/salesforce-certified-application.html" style="color:#15803d;">Application Architect</a> ·
  <a href="{BASE}/p/salesforce-certified-system-architect.html" style="color:#15803d;">System Architect</a> ·
  <a href="{BASE}/p/salesforce-cta-certification-path-how.html" style="color:#15803d;">Full CTA Path Guide</a>
</div>
'''.replace('{BASE}', BASE),

}

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

for slug, extra_content in EXPANSIONS.items():
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}'); continue
    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']
    title   = full['title']
    print(f'\n── {title} ({slug}) ── Current: {len(content):,} chars')

    # Insert before the FAQ section
    faq_pos = content.find('<div style="margin:28px 0;">')
    if faq_pos > 0:
        content = content[:faq_pos] + extra_content + '\n' + content[faq_pos:]
    else:
        content = content.rstrip() + '\n' + extra_content

    print(f'   New size: {len(content):,} chars')
    service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
    print(f'   ✅ Pushed')

print('\nExpansion complete.')
