"""
Create the missing Salesforce AI Associate certification page.
Slug: salesforce-ai-associate-certification.html
"""
import time
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'
BASE = 'https://salesforcesamples.blogspot.com'
SLUG = 'salesforce-ai-associate-certification'
PAGE_URL = f'{BASE}/p/{SLUG}.html'

TITLE = 'Salesforce AI Associate Certification Exam Guide 2026 | Domains, Practice Questions & Study Tips'

CONTENT = '''<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Salesforce AI Associate certification exam guide 2026: 3 domains, 40 questions, 65% passing score. Free practice questions, study tips, and full domain breakdown.">
  <meta name="keywords" content="salesforce ai associate certification, salesforce ai associate exam guide, salesforce ai associate study guide, salesforce certified ai associate 2026">
  <meta name="author" content="KrishnaMohan Katragadda">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html">

  <meta property="og:type" content="article">
  <meta property="og:url" content="https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html">
  <meta property="og:title" content="Salesforce AI Associate Certification Exam Guide 2026">
  <meta property="og:description" content="Complete guide to the Salesforce Certified AI Associate exam: domains, objectives, passing score, and free practice questions.">
  <meta property="og:site_name" content="Salesforce Cert Guide">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Salesforce AI Associate Certification Exam Guide 2026">
  <meta name="twitter:description" content="Salesforce AI Associate exam guide: 40 questions, 70 min, 65% passing score. Full domain breakdown and practice questions.">

  <script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Salesforce AI Associate Certification Exam Guide 2026",
  "description": "Complete guide to the Salesforce Certified AI Associate exam: domains, objectives, 65% passing score, and free practice questions for Winter \'26.",
  "url": "https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html",
  "inLanguage": "en-US",
  "datePublished": "2026-03-14",
  "dateModified": "2026-03-14",
  "author": {
    "@type": "Person",
    "name": "KrishnaMohan Katragadda",
    "url": "https://salesforcesamples.blogspot.com/p/about-krishnamohan-salesforce.html"
  },
  "publisher": {
    "@type": "Organization",
    "name": "Salesforce Cert Guide",
    "url": "https://salesforcesamples.blogspot.com"
  },
  "mainEntityOfPage": {
    "@type": "WebPage",
    "@id": "https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html"
  }
}
  </script>

  <script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://salesforcesamples.blogspot.com"},
    {"@type": "ListItem", "position": 2, "name": "All Certifications", "item": "https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html"},
    {"@type": "ListItem", "position": 3, "name": "Salesforce AI Associate", "item": "https://salesforcesamples.blogspot.com/p/salesforce-ai-associate-certification.html"}
  ]
}
  </script>

  <script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is the passing score for the Salesforce AI Associate exam?",
      "acceptedAnswer": {"@type": "Answer", "text": "The passing score for the Salesforce Certified AI Associate exam is 65% (26 out of 40 questions correct). This is lower than most Salesforce exams, reflecting its entry-level nature."}
    },
    {
      "@type": "Question",
      "name": "How many questions are on the Salesforce AI Associate exam?",
      "acceptedAnswer": {"@type": "Answer", "text": "The Salesforce AI Associate exam has 40 multiple-choice questions to be completed in 70 minutes. There are also 5 unscored pilot questions included in the count."}
    },
    {
      "@type": "Question",
      "name": "Is the Salesforce AI Associate certification free?",
      "acceptedAnswer": {"@type": "Answer", "text": "The standard exam fee is $75. However, Salesforce periodically offers free vouchers through Trailhead promotions and learning events. Check the Salesforce certification voucher page for current offers."}
    },
    {
      "@type": "Question",
      "name": "What is the difference between AI Associate and AI Specialist?",
      "acceptedAnswer": {"@type": "Answer", "text": "AI Associate is an entry-level certification testing foundational AI concepts, Salesforce Einstein features, and ethical AI principles. AI Specialist is an advanced exam requiring hands-on configuration of Einstein, Prompt Builder, Model Builder, Copilot, and Data Cloud AI features. Take AI Associate first if you are new to AI concepts."}
    },
    {
      "@type": "Question",
      "name": "Do I need any prerequisites to take the Salesforce AI Associate exam?",
      "acceptedAnswer": {"@type": "Answer", "text": "There are no formal prerequisites for the Salesforce AI Associate certification. It is designed as an entry-level exam accessible to anyone with basic Salesforce knowledge or general AI awareness."}
    }
  ]
}
  </script>

  <style>
    *{box-sizing:border-box;margin:0;padding:0}
    body{font-family:'Segoe UI',Arial,sans-serif;color:#1a1a1a;background:#f8f9fa;line-height:1.75}
    .wrap{max-width:900px;margin:0 auto;padding:24px 16px}
    h1{font-size:clamp(1.4rem,3vw,2rem);font-weight:800;color:#0a2540;margin:0 0 12px;line-height:1.3}
    h2{font-size:1.2rem;font-weight:700;color:#0a2540;margin:28px 0 12px}
    h3{font-size:1rem;font-weight:600;color:#1a1a2e;margin:18px 0 8px}
    p{margin:0 0 14px}
    ul,ol{margin:0 0 14px;padding-left:22px}
    li{margin-bottom:6px}
    a{color:#005fb2;text-decoration:none}
    a:hover{text-decoration:underline}
    table{width:100%;border-collapse:collapse;margin:14px 0;font-size:0.93rem}
    th{background:#0a2540;color:#fff;padding:10px 12px;text-align:left}
    td{padding:9px 12px;border-bottom:1px solid #e0e6ed}
    tr:nth-child(even) td{background:#f4f7fb}
    .badge{display:inline-block;padding:3px 10px;border-radius:20px;font-size:0.78rem;font-weight:600;margin:2px}
    .badge-entry{background:#e8f5e9;color:#2e7d32}
    .card{background:#fff;border:1px solid #e0e6ed;border-radius:10px;padding:18px 22px;margin:18px 0}
    .highlight{background:#fff8e1;border-left:4px solid #f4a900;padding:12px 16px;border-radius:0 8px 8px 0;margin:16px 0}
    details{border:1px solid #e0e6ed;border-radius:8px;padding:12px 16px;margin:10px 0;background:#fff}
    details summary{font-weight:600;cursor:pointer;color:#0a2540;list-style:none;padding-right:20px;position:relative}
    details summary::after{content:"＋";position:absolute;right:0;top:0;font-size:1.1rem;color:#005fb2}
    details[open] summary::after{content:"－"}
    details p{margin:10px 0 0;color:#333}
    .domain-bar{background:#e8f0fe;border-radius:6px;height:10px;margin-top:4px}
    .domain-fill{background:#005fb2;height:10px;border-radius:6px}
    .pq-option{display:block;background:#f4f7fb;border:1px solid #e0e6ed;border-radius:6px;padding:10px 14px;margin:6px 0;cursor:pointer}
    .pq-option:hover{border-color:#005fb2;background:#e8f0fe}
    .pq-answer{background:#e8f5e9;border:1px solid #a5d6a7;border-radius:6px;padding:12px 16px;margin:8px 0;display:none}
    details.pq-block[open] .pq-answer{display:block}
    .breadcrumb{font-size:0.82rem;color:#666;margin-bottom:18px}
    .breadcrumb a{color:#005fb2}
    .meta-row{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 18px;font-size:0.82rem;color:#555}
    .quick-nav{background:#f0f7ff;border:1px solid #cce0ff;border-radius:10px;padding:16px 20px;margin:20px 0 28px}
    .quick-nav h2{font-size:1rem;color:#003d7a;margin:0 0 10px}
    .quick-nav ul{margin:0;padding-left:20px}
    .quick-nav li{margin:4px 0}
    .quick-nav a{color:#005fb2;font-size:0.93rem}
  </style>
</head>
<body>
<div class="wrap">

  <div class="breadcrumb">
    <a href="https://salesforcesamples.blogspot.com">Home</a> &rsaquo;
    <a href="https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html">All Certifications</a> &rsaquo;
    AI Associate
  </div>

  <div class="meta-row">
    <span class="badge badge-entry">Entry Level</span>
    <span>&#128197; Updated Winter &#39;26</span>
    <span>&#9989; 40 Questions &bull; 70 min &bull; 65% passing</span>
  </div>

  <h1>Salesforce AI Associate Certification Exam Guide 2026</h1>
  <p>The <strong>Salesforce Certified AI Associate</strong> is the entry-level AI certification from Salesforce. It validates foundational knowledge of AI concepts, Salesforce&#39;s AI features (Einstein), and responsible AI principles. No prerequisites required — it&#39;s the right starting point for anyone new to AI on the Salesforce platform.</p>

  <div class="quick-nav">
    <h2>&#128203; Quick Navigation</h2>
    <ul>
      <li><a href="#overview">Exam At a Glance</a></li>
      <li><a href="#domains">Exam Domains &amp; Objectives</a></li>
      <li><a href="#sample-questions">Sample Exam Questions</a></li>
      <li><a href="#faq">Frequently Asked Questions</a></li>
      <li><a href="#tips">Exam Success Tips</a></li>
      <li><a href="#practice">Practice Exam Questions</a></li>
    </ul>
  </div>

  <h2 id="overview">&#128202; Exam At a Glance</h2>
  <table>
    <tr><th>Detail</th><th>Value</th></tr>
    <tr><td>Exam Name</td><td>Salesforce Certified AI Associate</td></tr>
    <tr><td>Exam Code</td><td>AI-Associate</td></tr>
    <tr><td>Level</td><td>Entry Level (no prerequisites)</td></tr>
    <tr><td>Questions</td><td>40 multiple-choice (+ 5 unscored pilot questions)</td></tr>
    <tr><td>Time Limit</td><td>70 minutes</td></tr>
    <tr><td>Passing Score</td><td>65% (26/40 correct)</td></tr>
    <tr><td>Exam Fee</td><td>$75 USD (retake: $75)</td></tr>
    <tr><td>Delivery</td><td>Online proctored (Kryterion) or test centre</td></tr>
    <tr><td>Maintenance</td><td>Annual release maintenance on Trailhead</td></tr>
    <tr><td>Valid for</td><td>1 year (annual maintenance required)</td></tr>
  </table>

  <div class="highlight">
    <strong>&#127919; Who should take this exam?</strong> Salesforce Admins, Business Analysts, consultants, or any professional who works on the Salesforce platform and wants to understand how AI fits in — especially before pursuing the <a href="https://salesforcesamples.blogspot.com/p/salesforce-ai-specialist-certification.html">AI Specialist</a> or <a href="https://salesforcesamples.blogspot.com/p/salesforce-certified-platform.html">Platform Foundations</a> certification.
  </div>

  <h2 id="domains">&#128203; Exam Domains &amp; Objectives</h2>
  <p>The AI Associate exam covers three domains. The middle domain (<em>AI Capabilities in Salesforce</em>) accounts for two-thirds of the exam.</p>

  <div class="card">
    <h3>Domain 1: AI Fundamentals — 17%</h3>
    <div class="domain-bar"><div class="domain-fill" style="width:17%"></div></div>
    <p style="margin-top:10px">Core concepts you need to know:</p>
    <ul>
      <li><strong>Machine learning basics:</strong> supervised vs unsupervised vs reinforcement learning; classification, regression, clustering</li>
      <li><strong>Deep learning &amp; neural networks:</strong> what they are at a conceptual level (not mathematical)</li>
      <li><strong>Natural Language Processing (NLP):</strong> how AI understands human language — key for Einstein features that interpret text</li>
      <li><strong>Generative AI concepts:</strong> large language models (LLMs), prompt engineering basics, tokens, hallucination risk</li>
      <li><strong>Data fundamentals for AI:</strong> training data, labelled data, data quality, feature engineering concepts</li>
      <li><strong>AI vs rule-based systems:</strong> when AI is appropriate vs deterministic logic</li>
    </ul>
    <div class="highlight">&#128269; <strong>Exam tip:</strong> You don&#39;t need to know maths. Focus on <em>what</em> these concepts mean, <em>when</em> Salesforce uses each type, and <em>why</em> data quality matters for AI output quality.</div>
  </div>

  <div class="card">
    <h3>Domain 2: AI Capabilities in Salesforce — 66%</h3>
    <div class="domain-bar"><div class="domain-fill" style="width:66%"></div></div>
    <p style="margin-top:10px">This is the biggest domain — focus most of your study time here.</p>
    <ul>
      <li><strong>Einstein Prediction Builder:</strong> create custom AI predictions for any field on any object; prediction factors, scorecard; when to use vs Flow/Apex rules</li>
      <li><strong>Einstein Discovery:</strong> automated statistical analysis, model stories, predictions in records, writeback; requires CRM Analytics licence</li>
      <li><strong>Einstein Next Best Action:</strong> recommendation strategy, action flow, surfacing on record pages; integrates with Einstein Prediction Builder scores</li>
      <li><strong>Einstein Lead &amp; Opportunity Scoring:</strong> out-of-the-box predictive scoring; differences between standard Einstein scoring and custom Prediction Builder</li>
      <li><strong>Einstein Activity Capture:</strong> automatically syncs emails and events from Gmail/Outlook to Salesforce records; privacy implications</li>
      <li><strong>Einstein Bots (now Agentforce):</strong> dialog design, intent classification, entity extraction, bot handoff to human agents</li>
      <li><strong>Generative AI features — Einstein Copilot / Prompt Builder:</strong> grounding prompts with CRM data, prompt templates, out-of-the-box generative actions</li>
      <li><strong>Data Cloud for AI:</strong> unified data profiles, calculated insights, activation; how Data Cloud data feeds Einstein features</li>
      <li><strong>Trusting AI in Salesforce:</strong> Einstein Trust Layer — data masking, zero data retention, toxicity detection, audit trail for generative AI outputs</li>
    </ul>
    <div class="highlight">&#128269; <strong>Exam tip:</strong> Know the difference between <em>predictive</em> AI (Prediction Builder, Scoring) and <em>generative</em> AI (Copilot, Prompt Builder). The exam tests whether you can identify the right Einstein feature for a scenario.</div>
  </div>

  <div class="card">
    <h3>Domain 3: Ethical Considerations of AI — 17%</h3>
    <div class="domain-bar"><div class="domain-fill" style="width:17%"></div></div>
    <p style="margin-top:10px">Responsible AI principles and Salesforce&#39;s framework:</p>
    <ul>
      <li><strong>Salesforce&#39;s Trusted AI Principles:</strong> Responsible, Accountable, Transparent, Empowering, Inclusive (RATIE)</li>
      <li><strong>Bias in AI:</strong> types of bias (data bias, algorithmic bias, confirmation bias); impact on underrepresented groups; how to detect and mitigate</li>
      <li><strong>Transparency &amp; explainability:</strong> why AI decisions must be explainable; Einstein Prediction Builder&#39;s prediction factors as an example</li>
      <li><strong>Human oversight:</strong> AI augmenting human decision-making vs replacing it; importance of human review for high-stakes decisions</li>
      <li><strong>Data privacy in AI:</strong> GDPR, CCPA implications for AI training data; consent for personal data use in models</li>
      <li><strong>AI governance:</strong> acceptable use policies, model monitoring, detecting model drift</li>
    </ul>
    <div class="highlight">&#128269; <strong>Exam tip:</strong> Salesforce frames this around their published Trusted AI principles. Memorise the RATIE acronym and be able to identify which principle applies to a given scenario.</div>
  </div>

  <h2 id="sample-questions">&#10067; Sample Exam Questions</h2>

  <details>
    <summary>A company notices that Einstein Lead Scoring ranks leads from one geographic region consistently lower. Which AI concept best explains this issue?</summary>
    <p><strong>Answer: Data bias.</strong> If training data historically under-represents leads from that region, the model learns to score them lower — a form of data bias. The fix is to audit training data for representation and retrain the model with balanced data.</p>
  </details>

  <details>
    <summary>A sales manager wants to surface Einstein Recommendations on the Opportunity record page only when the probability exceeds 70%. Which tool creates this logic?</summary>
    <p><strong>Answer: Einstein Next Best Action with a Recommendation Strategy.</strong> NBA uses a Flow-based strategy to define the conditions (Einstein Opportunity Score &gt; 70) under which a recommendation surfaces. Prediction Builder provides the score; Next Best Action handles the conditional display.</p>
  </details>

  <details>
    <summary>A customer service team uses a generative AI feature to draft case resolution emails. The legal team requires that no customer PII appears in the prompt sent to the LLM. Which Salesforce feature satisfies this requirement?</summary>
    <p><strong>Answer: Einstein Trust Layer — Data Masking.</strong> The Einstein Trust Layer automatically detects and masks PII (names, email addresses, phone numbers) in prompts before they are sent to the LLM. Masked data is restored in the response without the LLM ever seeing the raw PII.</p>
  </details>

  <details>
    <summary>Which type of machine learning is used when an Einstein Prediction Builder model is trained on historical Salesforce records that include both input fields and a known outcome (e.g., Won/Lost)?</summary>
    <p><strong>Answer: Supervised learning.</strong> Supervised learning trains a model on labelled examples — records where the outcome is already known. Einstein Prediction Builder uses supervised learning: it learns from historical Won/Lost opportunities to predict future ones.</p>
  </details>

  <h2 id="faq">&#10067; Salesforce AI Associate FAQ</h2>
  <div style="margin:28px 0;">
    <details>
      <summary>What is the difference between AI Associate and AI Specialist?</summary>
      <p>AI Associate is entry-level: it tests understanding of AI concepts, Einstein feature use cases, and ethical AI principles. AI Specialist is an advanced, hands-on exam requiring you to configure Einstein Prompt Builder, Model Builder, Copilot, and Data Cloud AI features. Take AI Associate first if you are new to AI, then progress to AI Specialist once you have hands-on experience with generative AI features.</p>
    </details>
    <details>
      <summary>Do I need any prerequisites for the AI Associate exam?</summary>
      <p>No formal prerequisites. Salesforce recommends 6+ months of Salesforce experience and familiarity with AI concepts via Trailhead, but there is no required certification. It is suitable for admins, BAs, consultants, and non-technical professionals.</p>
    </details>
    <details>
      <summary>What is the passing score?</summary>
      <p>65% — you need 26 correct answers out of 40 scored questions. This is lower than most Salesforce certifications (which require 65–75%), making it one of the more achievable entry-level credentials.</p>
    </details>
    <details>
      <summary>How long should I study for the AI Associate exam?</summary>
      <p>Most candidates pass in 1–3 weeks of focused study. The recommended Trailhead trail takes 6–8 hours. Supplement with the official study guide, practice questions, and hands-on exploration of Einstein features in a Developer org. If you already use Salesforce daily, 1 week is often enough.</p>
    </details>
    <details>
      <summary>Is the AI Associate exam available in other languages?</summary>
      <p>The exam is available in English. Additional language versions may be available — check the Salesforce certification exam registration page for current language options when scheduling.</p>
    </details>
    <details>
      <summary>What Trailhead content should I study?</summary>
      <p>Complete the <em>Prepare for your Salesforce Certified AI Associate Credential</em> Trailmix on Trailhead (official prep). Key modules: AI Basics for Business, Salesforce Einstein AI, Responsible Creation of Artificial Intelligence, and Einstein Prediction Builder basics.</p>
    </details>
  </div>

  <h2 id="tips">&#128161; Exam Success Tips</h2>
  <div class="card">
    <ul>
      <li><strong>Focus 70% of study time on Domain 2</strong> (AI Capabilities in Salesforce). Know each Einstein feature by name, use case, and what distinguishes it from similar tools.</li>
      <li><strong>Learn the Einstein Trust Layer</strong> — data masking, zero data retention, toxicity detection, audit trail. These appear in multiple question formats.</li>
      <li><strong>Memorise RATIE</strong> (Responsible, Accountable, Transparent, Empowering, Inclusive) — Salesforce&#39;s Trusted AI principles. At least 3–4 questions test which principle applies to a scenario.</li>
      <li><strong>Know supervised vs unsupervised learning</strong> — the exam tests this with Salesforce scenario framing (e.g., &ldquo;trained on historical records with known outcomes&rdquo; = supervised).</li>
      <li><strong>Understand bias types</strong> — data bias, algorithmic bias, and how they affect underrepresented groups. The ethical considerations domain (17%) is reliably tested.</li>
      <li><strong>Practice with free Trailhead quizzes</strong> — after each module, the quizzes test the same knowledge as the exam. Take them seriously.</li>
      <li><strong>Time management:</strong> 70 minutes for 40 questions = 1 min 45 sec per question. Flag and skip questions you are unsure of; return at the end.</li>
    </ul>
  </div>

  <h2 id="practice">Practice Exam Questions — Salesforce AI Associate Certification</h2>
  <p>Work through these scenario-based questions. Click each question to reveal the answer and explanation.</p>

  <details class="pq-block">
    <summary>1. A Salesforce admin enables Einstein Lead Scoring for the sales team. After 30 days, the model goes live. What does Einstein use to build this predictive model?</summary>
    <div class="pq-answer">
      <p><strong>A) The admin&#39;s manually configured scoring rules</strong><br>
      <strong>B) Historical lead records with Won/Lost outcomes from your own org</strong> &#9989;<br>
      <strong>C) Industry benchmark data from Salesforce&#39;s global dataset</strong><br>
      <strong>D) Real-time web browsing behaviour of each lead</strong></p>
      <p><strong>Explanation:</strong> Einstein Lead Scoring is a supervised ML model trained on your org&#39;s own historical leads. It requires a minimum number of leads with both positive (converted) and negative (not converted) outcomes to build a model. Each org gets a model based on its own data, not Salesforce global benchmarks.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>2. Which Salesforce feature automatically syncs emails and calendar events from a rep&#39;s Gmail account to related Contact and Opportunity records without manual data entry?</summary>
    <div class="pq-answer">
      <p><strong>A) Einstein Activity Capture</strong> &#9989;<br>
      <strong>B) Einstein Next Best Action</strong><br>
      <strong>C) Salesforce Inbox</strong><br>
      <strong>D) Email-to-Case</strong></p>
      <p><strong>Explanation:</strong> Einstein Activity Capture automatically logs emails and events from Gmail or Outlook to the relevant Salesforce records. It uses AI to match activities to contacts and opportunities. Note: Activity Capture data is stored outside the standard Salesforce database and has data retention limits.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>3. A company&#39;s AI model consistently approves loan applications from applicants in certain zip codes while rejecting equally qualified applicants from other zip codes. This is an example of:</summary>
    <div class="pq-answer">
      <p><strong>A) Model overfitting</strong><br>
      <strong>B) Algorithmic transparency</strong><br>
      <strong>C) Data bias leading to discriminatory outcomes</strong> &#9989;<br>
      <strong>D) Reinforcement learning failure</strong></p>
      <p><strong>Explanation:</strong> When a model systematically disadvantages groups based on location, race, or other protected characteristics, it reflects data bias — training data that under-represents or misrepresents certain groups. This violates Salesforce&#39;s Trusted AI principle of being <em>Inclusive</em> and <em>Responsible</em>.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>4. An admin wants to create a custom AI prediction to flag accounts likely to churn within 90 days. Which Einstein tool is designed for this specific use case?</summary>
    <div class="pq-answer">
      <p><strong>A) Einstein Discovery</strong><br>
      <strong>B) Einstein Prediction Builder</strong> &#9989;<br>
      <strong>C) Einstein Lead Scoring</strong><br>
      <strong>D) Einstein Opportunity Scoring</strong></p>
      <p><strong>Explanation:</strong> Einstein Prediction Builder lets admins create custom binary classification predictions (Yes/No outcomes) for any Salesforce object and field — including custom objects. It&#39;s the right tool for predicting churn on Account records. Einstein Discovery is for statistical analysis and automated insights, not custom object predictions.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>5. Salesforce&#39;s Einstein Trust Layer includes "zero data retention." What does this mean for generative AI features?</summary>
    <div class="pq-answer">
      <p><strong>A) Salesforce stores all prompts for 30 days then deletes them</strong><br>
      <strong>B) The LLM provider does not retain prompt or response data after the interaction</strong> &#9989;<br>
      <strong>C) Users must delete conversation history manually</strong><br>
      <strong>D) CRM data is never used in prompts</strong></p>
      <p><strong>Explanation:</strong> Zero data retention means that the third-party LLM (e.g., OpenAI, Anthropic) is contractually prohibited from retaining, training on, or logging prompt/response data after the interaction ends. This protects customer data privacy when using generative AI features within Salesforce.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>6. A service agent uses Einstein Copilot to draft a reply to a customer complaint. The generated draft includes the customer&#39;s phone number in the response. Which Trust Layer feature should prevent this?</summary>
    <div class="pq-answer">
      <p><strong>A) Toxicity detection</strong><br>
      <strong>B) Audit trail</strong><br>
      <strong>C) Data masking</strong> &#9989;<br>
      <strong>D) Zero data retention</strong></p>
      <p><strong>Explanation:</strong> Data Masking in the Einstein Trust Layer detects PII (phone numbers, email addresses, SSNs, names) in prompts before they are sent to the LLM, replacing them with tokens. The response is de-tokenised before display. This prevents PII from ever leaving Salesforce&#39;s trust boundary and reaching the LLM.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>7. Which Salesforce Trusted AI principle is most directly addressed by providing users with an explanation of why an Einstein prediction was made (e.g., "Top factors: Annual Revenue, Industry")?</summary>
    <div class="pq-answer">
      <p><strong>A) Responsible</strong><br>
      <strong>B) Inclusive</strong><br>
      <strong>C) Transparent</strong> &#9989;<br>
      <strong>D) Accountable</strong></p>
      <p><strong>Explanation:</strong> Transparency means users can understand why an AI system made a particular decision or recommendation. Einstein Prediction Builder&#39;s "top prediction factors" (e.g., Annual Revenue had the most influence) is a direct implementation of the Transparent principle in Salesforce&#39;s RATIE framework.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>8. A retail company wants to show personalised product recommendations on their Commerce Cloud storefront based on individual browsing and purchase history. Which Einstein capability supports this?</summary>
    <div class="pq-answer">
      <p><strong>A) Einstein Prediction Builder</strong><br>
      <strong>B) Einstein Product Recommendations</strong> &#9989;<br>
      <strong>C) Einstein Next Best Action</strong><br>
      <strong>D) Einstein Lead Scoring</strong></p>
      <p><strong>Explanation:</strong> Einstein Product Recommendations uses collaborative filtering and behavioural data (views, purchases, cart additions) to surface personalised product suggestions on Commerce Cloud storefronts. Next Best Action is for CRM-based recommendations in service/sales scenarios, not e-commerce product suggestions.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>9. What is "model drift" in the context of AI, and why is it relevant to Salesforce Einstein models?</summary>
    <div class="pq-answer">
      <p><strong>A) A model that performs well in testing but fails in production</strong><br>
      <strong>B) Gradual degradation in model accuracy as the underlying data patterns change over time</strong> &#9989;<br>
      <strong>C) An AI model being replaced by a newer version</strong><br>
      <strong>D) Inconsistent results caused by network latency</strong></p>
      <p><strong>Explanation:</strong> Model drift occurs when real-world data patterns change after a model is trained (e.g., economic conditions shift, customer behaviour changes), causing prediction accuracy to decline. For Einstein models, Salesforce recommends monitoring model performance and retraining periodically. Prediction Builder shows a model health score to help detect drift.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>10. An AI model trained on customer support tickets correctly classifies 95% of cases as "resolved" because 95% of historical tickets were resolved. However, it rarely detects the 5% that escalate. This is an example of:</summary>
    <div class="pq-answer">
      <p><strong>A) Overfitting to positive examples due to class imbalance</strong> &#9989;<br>
      <strong>B) Reinforcement learning failure</strong><br>
      <strong>C) Underfitting caused by insufficient training data</strong><br>
      <strong>D) Feature extraction error</strong></p>
      <p><strong>Explanation:</strong> Class imbalance occurs when training data is heavily skewed toward one outcome. A model trained on 95% resolved cases learns to always predict "resolved" and appears accurate but fails at the minority class (escalations). The fix is data balancing techniques (oversampling, undersampling) or adjusting class weights.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>11. Which of the following best describes the role of "grounding" in Salesforce Prompt Builder?</summary>
    <div class="pq-answer">
      <p><strong>A) Preventing the LLM from generating off-topic content by adding content filters</strong><br>
      <strong>B) Injecting relevant CRM data (account, contact, case details) into the prompt context so the LLM generates accurate, personalised responses</strong> &#9989;<br>
      <strong>C) Training a custom LLM on your company&#39;s internal data</strong><br>
      <strong>D) Caching previous AI responses for reuse</strong></p>
      <p><strong>Explanation:</strong> Grounding means enriching a prompt with real CRM data before sending it to the LLM. In Prompt Builder, you add merge fields (account name, case description, contact history) to the prompt template. This gives the LLM the context it needs to generate relevant, accurate responses without hallucinating details it doesn&#39;t have.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>12. A healthcare organisation wants to use AI to help diagnose patient conditions. According to responsible AI principles, what is the most important safeguard before deploying the model?</summary>
    <div class="pq-answer">
      <p><strong>A) Ensure the model achieves 100% accuracy on test data</strong><br>
      <strong>B) Establish human oversight so clinicians review and approve all AI recommendations before acting on them</strong> &#9989;<br>
      <strong>C) Replace clinician decision-making entirely to reduce human error</strong><br>
      <strong>D) Train the model on the largest dataset available regardless of data source</strong></p>
      <p><strong>Explanation:</strong> For high-stakes decisions (medical, legal, financial), Salesforce&#39;s responsible AI principle of being <em>Empowering</em> and <em>Accountable</em> requires that AI augments human decision-making rather than replacing it. Clinicians must review AI recommendations — AI provides a second opinion, not a final decision.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>13. Einstein Discovery has been configured for an org. A sales manager sees a "Story" showing that opportunities with a multi-year contract term are 40% more likely to close. Where can this insight be surfaced directly on the Opportunity record?</summary>
    <div class="pq-answer">
      <p><strong>A) Einstein Lead Scoring widget</strong><br>
      <strong>B) Einstein Discovery writeback predictions on the record page</strong> &#9989;<br>
      <strong>C) Einstein Next Best Action recommendations</strong><br>
      <strong>D) Einstein Activity Capture summary</strong></p>
      <p><strong>Explanation:</strong> Einstein Discovery supports "writeback" — it can write prediction scores and improvement suggestions directly to Opportunity fields, which then display on the record page via Lightning components. This makes the insight actionable at the point of need without leaving the record.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>14. A Salesforce architect is evaluating whether to use a rule-based automation (Flow) or AI (Einstein Prediction Builder) to flag at-risk accounts. When is AI the better choice?</summary>
    <div class="pq-answer">
      <p><strong>A) When the exact conditions that predict risk are well known and consistent</strong><br>
      <strong>B) When risk patterns are complex, not fully understood, and vary across different account segments</strong> &#9989;<br>
      <strong>C) When compliance requires a fully auditable, deterministic decision process</strong><br>
      <strong>D) When real-time response is required and there is no tolerance for uncertainty</strong></p>
      <p><strong>Explanation:</strong> AI is best suited when patterns are complex and not fully understood — it can discover non-obvious combinations of factors that predict risk. Flow/rules work better when the logic is known and deterministic. In high-compliance scenarios where every decision must be explainable step by step, rule-based systems are often preferred.</p>
    </div>
  </details>

  <details class="pq-block">
    <summary>15. Which statement correctly describes the difference between predictive AI and generative AI in the Salesforce context?</summary>
    <div class="pq-answer">
      <p><strong>A) Predictive AI generates new text; generative AI forecasts outcomes</strong><br>
      <strong>B) Predictive AI forecasts outcomes based on patterns in historical data; generative AI creates new content (text, images) based on prompts</strong> &#9989;<br>
      <strong>C) Both types do the same thing but use different algorithms</strong><br>
      <strong>D) Generative AI is always more accurate than predictive AI for CRM use cases</strong></p>
      <p><strong>Explanation:</strong> Predictive AI (Einstein Prediction Builder, Lead Scoring, Opportunity Scoring) analyses historical data to forecast future outcomes (Will this lead convert? Will this deal close?). Generative AI (Einstein Copilot, Prompt Builder) creates new content — emails, case summaries, knowledge articles — based on a natural language prompt. Both serve different purposes and are often used together.</p>
    </div>
  </details>

  <div style="background:#f0f7ff;border:1px solid #cce0ff;border-radius:10px;padding:18px 22px;margin:32px 0">
    <h2 style="font-size:1.05rem;margin:0 0 12px">&#128218; Related Certifications</h2>
    <ul style="margin:0;padding:0;list-style:none">
      <li style="margin:6px 0"><a href="https://salesforcesamples.blogspot.com/p/salesforce-ai-specialist-certification.html">&#8594; Salesforce AI Specialist Certification Exam Guide 2026 — the next step after AI Associate</a></li>
      <li style="margin:6px 0"><a href="https://salesforcesamples.blogspot.com/p/salesforce-certified-platform.html">&#8594; Salesforce Platform Foundations Exam Guide 2026 — another entry-level certification</a></li>
      <li style="margin:6px 0"><a href="https://salesforcesamples.blogspot.com/p/salesforce-administrator-certification.html">&#8594; Salesforce Administrator Exam Guide 2026</a></li>
      <li style="margin:6px 0"><a href="https://salesforcesamples.blogspot.com/p/which-salesforce-certification-should-i.html">&#8594; Which Salesforce certification should I get first?</a></li>
      <li style="margin:6px 0"><a href="https://salesforcesamples.blogspot.com/p/salesforce-certifications-guide-all.html">&#8594; All Salesforce certifications — complete guide</a></li>
    </ul>
  </div>

  <div style="background:#fff8e1;border-left:4px solid #f4a900;padding:16px 20px;border-radius:0 8px 8px 0;margin:24px 0">
    <strong>&#9889; About this guide:</strong> Written by KrishnaMohan Katragadda, a multi-certified Salesforce professional.
    Exam objectives sourced from the official <em>Salesforce Certified AI Associate Exam Guide</em> (Winter &#39;26).
    <a href="https://salesforcesamples.blogspot.com/p/about-krishnamohan-salesforce.html">About the author &#8594;</a>
  </div>

</div>
</body>
</html>'''

# Check if page already exists
all_pages = []
token = None
while True:
    resp = service.pages().list(blogId=BLOG_ID, fields='items(id,title,url),nextPageToken',
                                fetchBodies=False, pageToken=token).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

existing = [p for p in all_pages if SLUG in p['url']]
if existing:
    print(f"Page already exists: {existing[0]['url']}")
else:
    result = service.pages().insert(
        blogId=BLOG_ID,
        body={'title': TITLE, 'content': CONTENT}
    ).execute()
    print(f"✅ Created: {result['url']}")
    print(f"   Title: {result['title']}")
    print(f"   ID: {result['id']}")
