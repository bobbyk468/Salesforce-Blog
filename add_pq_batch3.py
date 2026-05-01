"""
Practice questions batch 3: Industry Cloud + Nonprofit/Education + Accredited Professionals
"""
import re, time
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

def Q(q, opts, ans, exp):
    return {'q': q, 'opts': opts, 'ans': ans, 'exp': exp}

CERT_QUESTIONS = {

'salesforce-certified-nonprofit-cloud.html': [
  Q('What is the "Nonprofit Cloud Case Management" feature designed for?',
    ['A) Managing fundraising donations','B) Tracking client service delivery — intake, assessments, care plans, services delivered, and outcomes — for human services nonprofits','C) Managing nonprofit grant applications','D) Tracking volunteer hours only'],
    'B','Nonprofit Cloud Case Management supports the full client journey in human services: intake screening, eligibility, care planning, service referrals, and outcome measurement — all on the Salesforce platform.'),
  Q('What object in Nonprofit Cloud represents a program that delivers services to clients?',
    ['A) Campaign','B) Program (part of the Program Management module) — tracks program details, capacity, funding source, and links to Service Delivery records','C) Opportunity','D) Work Order'],
    'B','The Program object in Nonprofit Cloud represents an organisation\'s programs (e.g., "Job Training", "Food Assistance"). Programs are linked to Service Deliveries that track what was delivered to each client.'),
  Q('How does Nonprofit Cloud handle "Outcome Management"?',
    ['A) Via standard Salesforce Reports only','B) Through configurable Outcome Plans linked to clients — tracking measurable indicators, targets, and actual results against defined program goals','C) Via the NPSP Household object','D) Through a custom Visualforce dashboard'],
    'B','Outcome Management in Nonprofit Cloud enables nonprofits to define measurable outcomes (indicators with targets), create outcome plans for clients, and track actual results — demonstrating program impact and reporting to funders.'),
  Q('What is "Referral Management" in Nonprofit Cloud Case Management?',
    ['A) Referring Salesforce support cases to Tier 2','B) The ability to refer a client to another program or external service provider, tracking the referral status (sent, accepted, declined) within the same platform','C) Referring donors to peer fundraisers','D) Referring volunteers to events'],
    'B','Referral Management tracks when a case manager sends a client to another internal program or an external community resource. The referral status, response, and client outcome are all tracked within Salesforce.'),
  Q('Universal Containers (a nonprofit) wants to track which volunteers attended which events. Which Nonprofit Cloud feature handles this?',
    ['A) Campaign Members on a Campaign record','B) Volunteer Management (WDC Volunteers for Salesforce or Nonprofit Cloud Volunteer Management) — tracking volunteer shifts, sign-ups, hours, and attendance per event','C) Activity History on Contact records','D) Custom junction object between Contact and Event'],
    'B','Nonprofit Cloud includes Volunteer Management functionality for tracking volunteer roles, shifts, sign-ups, and hours. Volunteer hours are reportable for impact measurement and grant reporting.'),
  Q('What is the "Benefit Management" module in Nonprofit Cloud designed for?',
    ['A) Managing employee benefits for nonprofit staff','B) Tracking the benefits (goods, services, financial assistance) that clients are eligible for and have received — including eligibility determination and benefit issuance','C) Managing donor benefits like event tickets and merchandise','D) Managing healthcare benefits for program participants'],
    'B','Benefit Management tracks client eligibility for specific benefits (food vouchers, rental assistance, counselling sessions), records what was issued, and manages inventory of available benefits — critical for government-funded nonprofits.'),
  Q('How does Nonprofit Cloud integrate with NPSP (Nonprofit Success Pack)?',
    ['A) They are completely separate products with no overlap','B) Nonprofit Cloud builds on and extends NPSP — NPSP handles fundraising/constituent management (Households, Gifts, Affiliations) while Nonprofit Cloud adds program delivery, case management, and outcome tracking','C) Nonprofit Cloud replaces NPSP entirely','D) NPSP is a Marketing Cloud module; Nonprofit Cloud is a CRM module'],
    'B','Nonprofit Cloud and NPSP complement each other. NPSP is the foundation for constituent and fundraising management. Nonprofit Cloud layers on program delivery, case management, outcomes, benefits, and referrals for a complete mission delivery platform.'),
  Q('What is a "Household" in NPSP/Nonprofit Cloud?',
    ['A) A geographic territory for fundraising','B) An Account record automatically created to group related Contacts (family members) — enabling household-level giving tracking, relationship management, and consolidated communications','C) A physical location for program delivery','D) A budget allocation unit within a program'],
    'B','NPSP\'s Household Account model groups family members under a shared Account (Household). Donations from all members roll up to the Household, enabling combined giving history, household-level asks, and family relationship tracking.'),
  Q('Universal Containers nonprofit tracks grant funding for specific programs. Which object stores grant award information?',
    ['A) Opportunity with a "Grant" Record Type','B) The GAU (General Accounting Unit) Allocation in NPSP — or a custom Grant Management object that tracks funder, award amount, reporting requirements, and linked program expenditures','C) A Campaign tied to each grant funder','D) A Contract object with grant terms'],
    'B','NPSP uses General Accounting Units (GAUs) to allocate donations to specific funds/programs. For full grant management (reporting requirements, milestones, match tracking), nonprofits extend NPSP with grant management objects or use a managed grant management package.'),
  Q('What is "Constituent Management" in the context of Nonprofit Cloud?',
    ['A) Managing Salesforce system configuration','B) The 360-degree view of all people connected to the nonprofit — donors, volunteers, clients, board members, alumni — tracking their relationships, engagement history, and giving within a unified platform','C) Managing constituent data exports for annual reports','D) A government compliance module for nonprofit reporting'],
    'B','Constituent Management is the core of any nonprofit CRM — unified profiles of everyone the nonprofit interacts with, their roles (donor, volunteer, client, alumni), giving history, program participation, and relationship connections.'),
],

'salesforce-certified-education-cloud.html': [
  Q('What is the "Education Data Architecture" (EDA) in Salesforce Education Cloud?',
    ['A) A Salesforce data warehouse for education analytics','B) A managed package that provides a purpose-built data model for higher education — including objects for Students, Academic Programs, Courses, Enrollments, Terms, and Campus Life','C) A government reporting standard for K-12 schools','D) A custom object framework built from scratch per institution'],
    'B','EDA (now "Starter Pack" in Education Cloud) provides the foundational data model: Account (University/Department), Contact (Student), Course Connection (enrollment), Program Enrollment, Academic Program, Term — purpose-built for higher ed.'),
  Q('What object in Education Cloud represents a student\'s enrollment in a specific course section?',
    ['A) Opportunity with a course Record Type','B) Course Connection (hed__Course_Enrollment__c) — linking a Student Contact to a Course Offering (specific section of a course in a term)','C) Activity record on the Student Contact','D) Case record tracking course registration requests'],
    'B','Course Connections link a student Contact to a Course Offering (a specific section taught in a term). The Course Connection stores enrollment status, grade, and role (student, faculty, TA).'),
  Q('How does Education Cloud track a student\'s "academic journey" from prospect to alumni?',
    ['A) Through a single record type on the Contact object','B) Through lifecycle stages tracked across objects: Prospect (CRM lead), Applicant (Admissions), Enrolled Student (Course Connections, Program Enrollment), Active (Term history), and Alumni (Relationship tracking)','C) Only through Salesforce Admissions Connect','D) Via a single Status picklist on the Contact record'],
    'B','Education Cloud tracks the full student lifecycle across multiple objects and stages — from prospect recruitment through admissions, enrollment, academic progress, student success interventions, graduation, and alumni engagement.'),
  Q('What is "Admissions Connect" in Salesforce Education Cloud?',
    ['A) A marketing automation tool for student recruitment','B) A managed package that extends EDA with an end-to-end admissions workflow — online applications, document collection, status tracking, communications, and decision management','C) A financial aid processing system','D) A student portal for self-service enrollment'],
    'B','Admissions Connect (part of Education Cloud) digitises the admissions process: configurable online applications, automated status updates, document management, interview scheduling, committee review workflows, and decision communications.'),
  Q('Universal Containers (a university) wants early alerts when students show signs of academic risk (missed classes, low grades). Which Education Cloud capability supports this?',
    ['A) Salesforce Forecasting applied to student GPA','B) Student Success Hub — aggregates early alert signals (attendance, grades, assignments) and surfaces at-risk students to advisors for proactive outreach and intervention','C) A custom Apex scheduler comparing grade records','D) Reports filtered by GPA threshold sent to advisors weekly'],
    'B','Student Success Hub in Education Cloud monitors leading indicators of academic risk. Configurable alert rules trigger when thresholds are breached; advisors see prioritised student lists with context to guide intervention conversations.'),
  Q('What is a "Program Enrollment" in Education Cloud EDA?',
    ['A) A student\'s enrollment in a single course','B) A record representing a student\'s enrollment in an academic program (major, degree, certificate) — tracking program, start term, expected graduation, academic standing, and advisor assignment','C) A fee payment record for program tuition','D) A faculty member\'s program assignment'],
    'B','Program Enrollments link a student to an academic program (Bachelor of Science in Computer Science). They track academic standing, expected graduation date, advisor, and degree audit progress — distinct from individual Course Connections.'),
  Q('How does Education Cloud support "Advancement" (alumni fundraising)?',
    ['A) Through a separate Salesforce product — Education Cloud does not cover fundraising','B) EDA integrates with NPSP for alumni constituent management — tracking alumni relationships, giving history, major gift pipelines, and event participation within a unified platform','C) Only via Marketing Cloud email campaigns','D) Through Salesforce CPQ configured for donation products'],
    'B','Education Cloud uses NPSP for advancement — alumni are Contacts in the EDA model, and their giving history is tracked via NPSP Opportunities and Households. This unifies the student-to-alumni-to-donor lifecycle in one platform.'),
  Q('What is "Actionable Relationship Center" (ARC) in Salesforce Education Cloud?',
    ['A) A Career Services feature for job placement tracking','B) A visual relationship explorer on any record that shows all connected people, organizations, and relationships in a graphical network view — enabling staff to see the full constituent relationship web','C) A reporting tool for academic outcomes','D) A scheduling tool for advisor appointments'],
    'B','ARC (Actionable Relationship Center) is a Lightning component that displays a visual relationship graph: who knows whom, what roles they hold, affiliated organisations, group memberships — helping advisors and advancement staff understand the full relationship context.'),
  Q('Universal Containers university wants students to self-register for courses online. Which Education Cloud feature supports this?',
    ['A) Course registration is handled by the SIS — not Salesforce','B) Experience Cloud student portal integrated with Education Cloud — students browse Course Offerings, check prerequisites via Program Enrollment data, and register via a self-service site','C) A Web-to-Lead form for course requests','D) An Omni-Channel routing queue for registration requests'],
    'B','Education Cloud integrates with Experience Cloud to create student portals. Students can view their Program Enrollment, search Course Offerings, check prerequisites and availability, and register — with data written directly to Salesforce Course Connection records.'),
  Q('What is the "Intelligent Advisor" integration with Salesforce Education Cloud used for?',
    ['A) An AI chatbot for student questions','B) OmniStudio Intelligent Advisor (formerly Oracle Policy Automation) — a guided interview tool for complex eligibility determinations like financial aid, scholarship qualification, and housing placement integrated into Education Cloud processes','C) An academic advisor scheduling tool','D) A machine learning model predicting graduation probability'],
    'B','Intelligent Advisor provides guided, rule-driven eligibility interviews for complex determinations (financial aid eligibility, scholarship criteria). It integrates with Salesforce Education Cloud to write determinations back to the student record.'),
],

'salesforce-certified-nonprofit-success.html': [
  Q('What is the NPSP "Household Account Model" and why is it used?',
    ['A) A model that groups donations by household geography','B) A data model where Contacts representing family members share a single Account (Household) — enabling household-level giving totals, combined communications, and family relationship tracking','C) An account type for housing nonprofits only','D) A model that creates one Account per Contact'],
    'B','NPSP\'s Household Account model automatically creates and maintains a Household Account for each Contact. Family members are linked to the same Household, enabling combined giving history and household naming conventions for donor communications.'),
  Q('What does the "Soft Credits" feature in NPSP allow nonprofits to track?',
    ['A) Partial payment installments on large gifts','B) Credit given to a Contact for influencing a donation made by another Contact (e.g., a board member who introduced a major donor) — without the soft-credited Contact being the actual donor','C) A discount offered to donors for matching gifts','D) Credit for in-kind donations of goods or services'],
    'B','Soft Credits (via OCR — Opportunity Contact Roles) attribute donation influence to Contacts who didn\'t make the gift directly. NPSP rolls up soft credit totals separately, enabling recognition of influencers without double-counting hard gift totals.'),
  Q('What is the NPSP "Engagement Plan" feature?',
    ['A) A strategic plan for volunteer engagement','B) A template-based task and activity creation tool — automatically generates a series of follow-up tasks (calls, emails, meetings) on a schedule when applied to a Contact, Account, or Opportunity','C) A donor engagement scoring model','D) A plan for engaging board members in fundraising'],
    'B','Engagement Plans are NPSP task templates. When applied, they auto-create a series of timed tasks for the assigned staff member — e.g., "Call within 3 days, Send thank-you within 7 days, Schedule visit within 30 days" — standardising stewardship workflows.'),
  Q('How does NPSP handle "Recurring Donations"?',
    ['A) Via a custom Apex batch job','B) Via the NPSP Recurring Donations object — tracking scheduled giving (monthly, annual), automatically creating Opportunity records on schedule, managing status changes, and forecasting expected revenue','C) Through a standard Salesforce subscription product','D) Through a connected Stripe billing integration only'],
    'B','NPSP\'s Recurring Donations object tracks pledge schedules. For each active recurring donation, NPSP automatically creates Opportunity records on the configured schedule, making it easy to track expected vs actual recurring revenue.'),
  Q('What is the "Donation Matching" capability in NPSP?',
    ['A) Automatically deducting donation amounts from a budget','B) The ability to link a donor\'s gift to a corporate employer match — creating an additional Opportunity for the matching gift and relating both to the Contact\'s giving history','C) Matching donors to volunteer opportunities','D) An A/B test of donation ask amounts'],
    'B','Many employers match employee donations. NPSP tracks this via the Payment Matching functionality: the employee\'s donation Opportunity is linked to a matching gift Opportunity from the employer, both counting toward fundraising totals.'),
  Q('Universal Containers (a nonprofit) wants to segment donors for a year-end appeal based on cumulative giving. Which NPSP feature stores lifetime giving?',
    ['A) A custom formula field on Contact','B) NPSP Rollup Summary Fields on Contact — nTotal Gifts, Total Gifts This Year, Last Gift Amount, Last Gift Date — automatically maintained by NPSP batch rollup jobs','C) A Salesforce Report saved as a static list','D) The Account Total Revenue field'],
    'B','NPSP maintains numerous rollup fields on Contact (and Household Account) tracking total gifts, this year\'s gifts, largest gift, last gift date, etc. These are essential for donor segmentation, major gift identification, and LYBUNT/SYBUNT analysis.'),
  Q('What is a "GAU Allocation" in NPSP?',
    ['A) A government grant allocation form','B) A General Accounting Unit Allocation — splitting a donation Opportunity across multiple restricted/unrestricted funds (GAUs) so financial reporting shows which funds received which portions of each gift','C) A geographical allocation of donors by region','D) A volunteer hour allocation to a program'],
    'B','GAU Allocations allow nonprofits to split a donation across multiple General Accounting Units (funds). A $1,000 donation might be split: $600 to the General Fund GAU and $400 to the Scholarship Fund GAU — enabling fund-level financial reporting.'),
  Q('What is the "Affiliations" feature in NPSP?',
    ['A) A tool for tracking Salesforce partner affiliations','B) A junction object (npe5__Affiliation__c) that tracks a Contact\'s relationships to Accounts (employers, board memberships, volunteer organisations) with role, start date, and end date','C) A donor recognition affiliation for major gift clubs','D) The relationship between NPSP and Salesforce.org'],
    'B','NPSP Affiliations track a Contact\'s roles at various organisations (Primary Employer, Board Member, Volunteer, Alumni of). This enables constituency-based filtering, relationship mapping, and targeted communications.'),
  Q('How does NPSP\'s "BERD" (Batch Entry and Recurring Donations) gift entry work?',
    ['A) Batch entry is not supported in NPSP','B) The NPSP Gift Entry tool (Batch Gift Entry) lets staff enter multiple donations rapidly in a tabular interface, applying matching gift templates, applying allocations, and processing payments in bulk','C) BERD is only used for online donation processing','D) BERD requires a separate data import using Data Loader'],
    'B','NPSP\'s Batch Gift Entry provides a spreadsheet-like interface for processing multiple donations quickly — common after events, mail campaigns, or check processing days. Staff enter gift amounts, donor lookups, and allocations in one streamlined screen.'),
  Q('Universal Containers wants to automatically send a personalised thank-you email within 48 hours of each donation. What NPSP/Salesforce approach accomplishes this?',
    ['A) Train staff to manually send emails within 48 hours','B) A Record-Triggered Flow on Opportunity (Stage = Closed Won with a Gift Record Type) that sends an email using a personalised email template via the Send Email action, fired on record creation','C) NPSP has a built-in auto-thank-you feature','D) A Workflow Rule email alert (deprecated)'],
    'B','A Record-Triggered Flow (before-save or after-save) on Opportunity, filtered to gift record types and Closed Won stage, can invoke a Send Email action with a personalised template referencing the donor\'s name, gift amount, and date — meeting the 48-hour requirement.'),
],

'salesforce-certified-omnistudio.html': [
  Q('What is the difference between OmniStudio Administrator and OmniStudio Developer certifications?',
    ['A) There is no difference — they cover the same topics','B) OmniStudio Administrator focuses on configuring and managing OmniStudio tools declaratively; OmniStudio Developer focuses on extending OmniStudio with custom Apex, LWC, and complex integration patterns','C) Administrator is for Salesforce employees only','D) Developer covers only DataRaptors; Administrator covers all tools'],
    'B','The Admin cert validates ability to configure FlexCards, OmniScripts, DataRaptors, and Integration Procedures using declarative tools. The Developer cert adds Apex Remote Actions, custom LWC integration, and complex customisation patterns.'),
  Q('What is the purpose of the "Preview" mode in OmniScript designer?',
    ['A) Publishing the OmniScript to production','B) Testing the OmniScript in a live simulation with real Salesforce data — showing how elements render, how conditions behave, and how server actions respond without activating the script','C) Sending the OmniScript for peer review','D) Previewing the OmniScript on a mobile device only'],
    'B','Preview mode in OmniScript designer renders the actual runtime experience with live data. Admins can test step navigation, conditional visibility, server-side Integration Procedure calls, and DataRaptor responses interactively.'),
  Q('Which OmniScript element is used to display dynamic data fetched from Salesforce in a read-only formatted way?',
    ['A) Text Block element','B) Display Block — renders data from the JSON data node (populated by a DataRaptor or Integration Procedure) in a formatted, read-only HTML display within the OmniScript step','C) Formula element','D) Disclosure element'],
    'B','Display Blocks render HTML content dynamically in OmniScript using merge fields from the data JSON node. They are used for showing pre-fetched record data, summaries, or contextual information to the user before they make selections.'),
  Q('What is a "Navigation Action" in a FlexCard?',
    ['A) A back button on the FlexCard','B) A Card Action that navigates the user to a Salesforce record page, list view, related list, or external URL when a button is clicked','C) A FlexCard that displays a navigation menu','D) A Salesforce App Launcher shortcut'],
    'B','Navigation Actions on FlexCards define where a button click takes the user — to a related record, a filtered list view, a specific App Builder page, or an external URL. They are configured declaratively without code.'),
  Q('How does OmniStudio handle multi-language support?',
    ['A) OmniStudio does not support multiple languages','B) OmniStudio uses a translation framework where element label keys are defined in the designer, and translated values are managed in OmniStudio Translation records — rendered based on the user\'s locale','C) Separate OmniScript versions must be created per language','D) Language is controlled by browser settings only'],
    'B','OmniStudio\'s translation layer uses label keys for each display element. Translations are stored in OmniStudio Translation records and resolved at runtime based on the running user\'s locale, enabling a single OmniScript to support multiple languages.'),
  Q('What is the "Calculation Procedure" (or Decision Matrix) in OmniStudio used for?',
    ['A) Scheduling automated OmniScript runs','B) A table-driven decision engine that evaluates input values against a matrix of rules to return an output — used for insurance rating, eligibility determination, and pricing without complex code','C) A DataRaptor transform for mathematical calculations','D) An Apex class for complex calculations'],
    'B','Decision Matrices (Calculation Procedures) store business rules in a tabular format — rows define conditions; outputs define return values. An Integration Procedure or OmniScript calls the Decision Matrix to evaluate rules without hard-coded Apex logic.'),
  Q('Universal Containers wants an OmniScript to look up an Account, display its details, and allow the user to update one field. What combination of OmniStudio tools achieves this?',
    ['A) A standalone DataRaptor with a custom LWC form','B) DataRaptor Load (fetch Account data) → OmniScript (display via Display Block + editable field) → DataRaptor Save (update the field) orchestrated via Integration Procedure','C) A Salesforce Flow with an OmniStudio embed','D) A custom Apex class with a Visualforce page'],
    'B','The standard OmniStudio pattern: (1) On-load Integration Procedure calls a DataRaptor Turbo Extract to fetch Account data into the JSON node; (2) OmniScript displays it using Display Block and an editable field; (3) On submit, a DataRaptor Load saves the update.'),
  Q('What is the "Vlocity Card" relationship to OmniStudio FlexCards?',
    ['A) They are completely different products','B) Vlocity Cards were the predecessor name for FlexCards — Salesforce renamed them as part of integrating Vlocity into OmniStudio. They are the same technology with an updated name.','C) Vlocity Cards use different configuration than FlexCards','D) Vlocity Cards are only available for Health Cloud'],
    'B','Vlocity was acquired by Salesforce and rebranded as OmniStudio. Vlocity Cards became FlexCards; Vlocity Omniscripts became OmniScripts; Vlocity DataRaptors remain DataRaptors. The underlying technology is identical — just renamed.'),
  Q('What is a "FlexCard State" in OmniStudio?',
    ['A) A saved version of a FlexCard configuration','B) A conditional display mode on a FlexCard — different states (e.g., Active, Inactive, Error) show different layouts, fields, and actions based on data values, enabling contextual card behaviour','C) A FlexCard deployed to a specific Salesforce environment','D) A FlexCard visibility setting for specific profiles'],
    'B','FlexCard States enable the same card to display differently based on data context. For example, a Service Request FlexCard might show an "Open" state with action buttons, an "In Progress" state with status details, and a "Closed" state with resolution info.'),
  Q('How does OmniStudio integrate with Salesforce Industries (Vlocity) products like Health Cloud or Financial Services Cloud?',
    ['A) OmniStudio is a separate product and does not integrate with Industries products','B) OmniStudio is the underlying guided experience and data integration layer for Salesforce Industries products — Health Cloud care plans, FSC financial planning, Telecom order management all use OmniScripts, FlexCards, and DataRaptors natively','C) Integration requires a custom middleware layer','D) OmniStudio only integrates with standard Salesforce objects'],
    'B','OmniStudio is embedded in all Salesforce Industries (Vlocity) products. Health Cloud patient intake OmniScripts, FSC financial planning FlexCards, and Telco product configuration OmniScripts are all built on OmniStudio as the interaction framework.'),
],

'salesforce-certified-experience-cloud.html': [
  Q('What is the difference between a "Customer Community" and a "Partner Community" in Experience Cloud?',
    ['A) Partner Communities support Opportunity and lead sharing with partner users; Customer Communities are for B2C self-service (cases, knowledge) without full CRM record access','B) Customer Communities are more expensive than Partner Communities','C) Partner Communities require MuleSoft integration','D) There is no difference — both support the same use cases'],
    'A','Customer Community: B2C self-service — knowledge, case management, limited CRM access. Partner Community (PRM): B2B channel partner portal — Opportunity sharing, lead distribution, deal registration, partner role hierarchy, reports for partners.'),
  Q('What is "Experience Builder" in Salesforce Experience Cloud?',
    ['A) A tool for building Salesforce internal apps','B) A drag-and-drop, low-code page builder for designing and customising Experience Cloud site pages — adding LWC components, setting layouts, applying themes, and configuring page properties','C) An API for building Experience Cloud sites programmatically','D) A tool for building Flow screens for Experience Cloud'],
    'B','Experience Builder is the primary design tool for Experience Cloud sites. Admins drag components (standard, custom LWC, or AppExchange) onto page templates, configure properties, set visibility rules, and apply branding — all without deploying code.'),
  Q('What is a "Sharing Set" in Experience Cloud and when is it used?',
    ['A) A set of sharing rules for internal Salesforce users','B) A configuration that grants Experience Cloud external users (portal members) access to records related to their Contact or Account — when OWD is Private and standard sharing rules don\'t cover external users','C) A group of reports shared with community members','D) A set of components shared across multiple Experience Cloud sites'],
    'B','Sharing Sets grant external community users access to records where they have a lookup relationship (e.g., show a customer their own Cases where Contact = Community User\'s Contact). Required when OWD is Private and role hierarchy doesn\'t apply to external users.'),
  Q('What is the "Guest User" profile in Experience Cloud?',
    ['A) A profile for Salesforce admin users viewing the community','B) A special profile that defines permissions for unauthenticated site visitors — controlling which objects, records, and pages are accessible without logging in','C) A temporary user profile for partner trial access','D) A read-only profile for internal users reviewing the community'],
    'B','The Guest User profile controls what unauthenticated (anonymous) visitors can do on a public Experience Cloud site. Salesforce enforces strict limits: Guest Users cannot access most objects by default — admins must explicitly grant access.'),
  Q('Universal Containers wants partners to register new deals (leads/opportunities) through a portal. Which Experience Cloud template supports this natively?',
    ['A) Customer Service template','B) Partner Central (PRM) template — includes deal registration, lead distribution, partner fund requests, and MDF (Market Development Funds) management out of the box','C) Microsite template','D) Lightning Bolt template'],
    'B','Partner Central is Salesforce\'s Partner Relationship Management (PRM) template for Experience Cloud. It includes deal registration forms, lead sharing, opportunity collaboration, partner tiers, and MDF management — natively, with minimal configuration.'),
  Q('What is the "CMS Content" feature in Experience Cloud?',
    ['A) A managed package for content marketing','B) Salesforce CMS — a structured content management system integrated with Experience Cloud that stores and delivers content (articles, images, news, media) to sites with multi-channel publishing and translation support','C) A Chatter feed for internal content sharing','D) A document library hosted on Salesforce Files'],
    'B','Salesforce CMS provides structured content types (Image, Document, News) that can be authored once and published to multiple Experience Cloud sites and channels. Content is managed centrally and surfaced via CMS Connect or content components.'),
  Q('What is "Headless Experience Cloud" and when is it used?',
    ['A) An Experience Cloud site without a navigation header','B) Using Salesforce as a headless backend (data, identity, Apex logic) while a separately-hosted frontend (React, Angular, LWR SSR) handles the UI — connected via Experience Cloud APIs and connected apps','C) An Experience Cloud site with no LWC components','D) A mobile app built with Salesforce Mobile SDK'],
    'B','Headless Experience Cloud decouples the frontend from Salesforce. Developers build the UI in any framework (React, Next.js) and use Salesforce as the backend via REST/GraphQL APIs — offering maximum frontend flexibility while retaining Salesforce data and authentication.'),
  Q('What is the "Digital Experiences" object in Salesforce Setup?',
    ['A) A custom object for tracking digital marketing interactions','B) The Salesforce Setup record that represents each Experience Cloud site — its URL, template, status (Active/Inactive/Preview), and member settings are all managed via this object','C) The object that stores Experience Cloud page content','D) A metadata type for Experience Cloud component configuration'],
    'B','Each Experience Cloud site is represented by a Digital Experience record in Setup (also called a "Network" record). It controls the site URL, template, branding, login options, self-registration, and publishing status.'),
  Q('Universal Containers wants community members to rate and comment on Knowledge Articles. What must be enabled?',
    ['A) Create a custom Comments object linked to Knowledge','B) Enable Article Rating and Chatter in Experience Cloud setup, and add the Article Detail page with the Rating and Comments components in Experience Builder','C) Create a separate Feedback form using a custom LWC','D) Enable reputation points in Community Management'],
    'B','Experience Cloud supports Article ratings (thumbs up/down or stars) and Chatter-based comments on Knowledge Articles natively. Enable these in Community Settings and add the appropriate components to the Article Detail page in Experience Builder.'),
  Q('What does "Lightning Web Runtime" (LWR) offer that the legacy Aura-based Experience Cloud template does not?',
    ['A) Support for custom LWC components','B) Server-Side Rendering (SSR) for dramatically faster page load times, better Core Web Vitals scores, and a React-compatible component model for modern frontend development','C) Salesforce data connectivity','D) Mobile app packaging support'],
    'B','LWR templates use SSR to generate HTML on the server — dramatically reducing First Contentful Paint (FCP) and Largest Contentful Paint (LCP) compared to client-side-rendered Aura sites. LWR is the modern standard for performance-critical Experience Cloud sites.'),
],

'public-sector-solutions-accredited.html': [
  Q('What is Salesforce Public Sector Solutions designed for?',
    ['A) Managing Salesforce government contracts','B) A suite of industry-specific solutions for government agencies — including licensing and permitting, grant management, inspection management, benefits eligibility, and emergency response on the Salesforce platform','C) A CRM for defence contractors only','D) A compliance reporting tool for public companies'],
    'B','Public Sector Solutions (PSS) provides purpose-built data models, OmniStudio-powered guided processes, and Experience Cloud portals for government digital services: permits, inspections, licences, grant disbursement, and constituent management.'),
  Q('What is the "Business License Management" feature in Salesforce Public Sector Solutions?',
    ['A) Managing Salesforce product licences for government agencies','B) A configurable licence application and renewal workflow — constituents apply via an Experience Cloud portal, staff review and inspect, approvals route through configurable workflows, and licences are issued and tracked digitally','C) A feature for managing internal IT software licences','D) A Salesforce AppExchange package for licence plate management'],
    'B','Business License Management in PSS enables government agencies to digitise the full licence lifecycle: online application, document upload, fee payment, inspection scheduling, compliance review, approval, issuance, and renewal — all in Salesforce.'),
  Q('Which OmniStudio feature is used in Public Sector Solutions for guided constituent intake processes?',
    ['A) Salesforce Flow only — OmniStudio is not used in PSS','B) OmniScripts — the multi-step, guided interview tool used for licence applications, benefits eligibility screening, permit requests, and grant applications in the constituent-facing portal','C) Visualforce pages with custom controllers','D) Lightning App Builder page layouts only'],
    'B','OmniScripts power the guided citizen-facing processes in PSS: multi-step applications, eligibility screenings, document uploads, and declarations. They surface in Experience Cloud portals for self-service government digital transactions.'),
  Q('What is "Inspection Management" in Salesforce Public Sector Solutions?',
    ['A) Quality inspection of Salesforce metadata deployments','B) A module that manages the scheduling, assignment, conduct, and outcomes of government inspections (building inspections, health inspections, food safety) linked to permits and licences','C) Internal IT security inspection workflows','D) A tool for inspecting Experience Cloud site performance'],
    'B','Inspection Management in PSS handles the full inspection lifecycle: scheduling inspector visits, routing to inspectors based on territory and skills, mobile inspection checklists (via Field Service Mobile), outcome recording, violation tracking, and follow-up enforcement.'),
  Q('What is "Emergency Response Management" in Salesforce Public Sector Solutions?',
    ['A) Salesforce\'s internal disaster recovery product','B) A solution that helps government agencies coordinate emergency response — tracking incidents, mobilising resources, managing shelters, distributing aid, and communicating with residents during crises','C) An integration with 911 emergency dispatch systems','D) A cybersecurity incident response framework'],
    'B','Emergency Response Management in PSS provides: incident tracking, resource mobilisation (staff, equipment, shelters), aid distribution tracking, volunteer management, and resident communication workflows — enabling coordinated government crisis response.'),
  Q('How does Salesforce Public Sector Solutions handle "Grant Management"?',
    ['A) Via a standard Salesforce Opportunity-based model','B) Through a purpose-built Grant Management module: grant applications via portal, eligibility review, award management, disbursement tracking, milestone reporting, and compliance monitoring — all within Salesforce','C) Grant management is not included in PSS','D) Via a third-party AppExchange grant management package only'],
    'B','PSS Grant Management covers the full grant lifecycle for both awarding agencies (manage grant programs, review applications, disburse funds) and grantees (apply, report outcomes, manage compliance) — digitising government grant administration end-to-end.'),
  Q('What is "Benefit Management" in the Public Sector Solutions context?',
    ['A) Managing employee benefits for government workers','B) Tracking citizen eligibility, enrollment, and receipt of public benefits programs (unemployment, housing assistance, social services) — including eligibility determination via guided OmniScript interviews','C) A tool for tracking benefits of Salesforce PSS licences','D) Managing vendor benefit contracts for government procurement'],
    'B','Benefit Management in PSS tracks the citizen benefit lifecycle: eligibility screening, application, document verification, benefit issuance, ongoing case management, recertification, and case closure — supporting social services, housing, and assistance programs.'),
  Q('Universal Containers (a city government) wants citizens to apply for building permits online. What PSS components are used?',
    ['A) A custom Salesforce website with manual backend processing','B) Experience Cloud portal (citizen-facing) + OmniScript (guided permit application) + PSS Permit data model + Inspection Management (for site inspections) + Approval workflows','C) Salesforce Forms installed from AppExchange','D) A Salesforce Sites page with a Web-to-Case form'],
    'B','PSS permit workflows combine: Experience Cloud for the citizen portal, OmniScript for the guided multi-step permit application, the PSS permit data model (Permit, Inspection, Violation objects), and configurable approval workflows — delivering a complete digital permitting solution.'),
  Q('What is the "360-Degree Constituent View" in Salesforce Public Sector Solutions?',
    ['A) A 360-degree camera surveillance system integrated with Salesforce','B) A unified view of a citizen\'s all interactions with the government agency — permits, licences, cases, benefits, inspections, payments, and communications — in one Salesforce record view','C) A report showing 360 days of constituent activity','D) A constituent satisfaction survey tool'],
    'B','The 360-degree constituent view in PSS gives government workers a complete picture of any citizen\'s relationship with the agency: all their permits, licences, applications, cases, benefit enrollments, and payment history — enabling informed, personalised service.'),
  Q('What integration pattern connects Salesforce Public Sector Solutions with external government systems (e.g., legacy mainframes, DMV databases)?',
    ['A) Manual data entry from external systems','B) MuleSoft API-led connectivity — System APIs expose legacy government systems; Process APIs orchestrate data exchange; Experience APIs deliver to PSS — or direct REST/SOAP integrations via Named Credentials','C) Salesforce Connect External Objects for all data','D) File-based batch imports via SFTP'],
    'B','Government agencies often have decades-old legacy systems. MuleSoft is the recommended integration approach for PSS: wrapping legacy systems in modern System APIs, enabling real-time data exchange with Salesforce without expensive mainframe rewrites.'),
],

'financial-services-cloud-accredited.html': [
  Q('What is Salesforce Financial Services Cloud (FSC) designed for?',
    ['A) Managing Salesforce\'s own financial accounts','B) A purpose-built CRM for financial services firms — banking, wealth management, insurance — providing client household models, financial account tracking, referral management, and compliance features','C) A general-purpose accounting software','D) A standalone investment portfolio management system'],
    'B','FSC adds financial services-specific data models and features on top of Salesforce CRM: Household/Group models for wealth management, Financial Account objects for banking, Policy objects for insurance, referral management, and compliance/audit tools.'),
  Q('What is the "Household" model in Financial Services Cloud for wealth management?',
    ['A) A geographic territory grouping of clients','B) A group of related individuals (family, business partners) under a shared Account — enabling advisors to see total AUM across all household members, joint accounts, and family relationships in one view','C) A budgeting tool for client household expenses','D) A model only used in retail banking'],
    'B','FSC\'s Household Account groups related clients for a unified advisor view: combined AUM, all accounts, family relationships, life events, and goals — enabling holistic advice conversations and identifying wallet share opportunities.'),
  Q('What is a "Financial Account" object in FSC?',
    ['A) A Salesforce user\'s billing account','B) A record representing a client\'s financial product — checking account, brokerage account, mortgage, insurance policy — linked to their Client (Contact) record with balance, status, and account-level details','C) A general ledger account for nonprofit accounting','D) An Account record for a financial institution client'],
    'B','Financial Accounts are FSC\'s core objects representing clients\' financial products. They include: account type, balance, status, ownership (primary, joint), related advisor, and financial holdings — giving advisors a complete product view per client.'),
  Q('What is the "Referral Management" feature in FSC?',
    ['A) Referring IT support cases to Tier 2','B) A workflow for tracking inter-department or inter-advisor client referrals — capturing referral source, referred client, referring advisor, status, and outcome — with automated follow-up tasks and reporting on referral conversion','C) A marketing referral programme for new client acquisition only','D) Referring clients to external advisors outside the firm'],
    'B','Referral Management in FSC tracks formal referrals between advisors (e.g., wealth advisor referring a client to mortgage banking). Referral records capture the source advisor, referred client, product area, status, and conversion outcome for relationship credit.'),
  Q('What is "Action Plan" in Financial Services Cloud used for?',
    ['A) A project management tool for FSC implementations','B) A templated set of tasks automatically generated for standardised client processes — onboarding, annual review, KYC update — ensuring consistent service delivery and compliance with regulatory requirements','C) A compliance violation remediation plan','D) A financial planning document for clients'],
    'B','Action Plans are FSC task templates that generate a standardised checklist of activities for repeatable client processes. When triggered (new client onboarding, annual review), all required tasks are created, assigned, and tracked against the client record.'),
  Q('How does FSC handle "Know Your Customer" (KYC) and compliance tracking?',
    ['A) FSC does not include compliance features','B) FSC provides Compliance categories on client records, tracks KYC document collection and verification dates, supports custom compliance checklist fields, and integrates with compliance platforms via APIs','C) KYC is handled by a separate Salesforce product','D) Compliance tracking is only available in the Government Cloud version'],
    'B','FSC includes compliance-focused features: compliance segment fields, document tracking for KYC/AML requirements, audit trail visibility, and integration points with regulatory compliance systems. Action Plans enforce compliance processes.'),
  Q('What is "Interaction Summaries" in Salesforce FSC?',
    ['A) A summary of all system API interactions','B) A structured record of client meetings, calls, and significant interactions — capturing topics discussed, commitments made, participants, and linking to related financial accounts and goals for a complete engagement history','C) A report summarising client satisfaction scores','D) An automated summary of email communications generated by AI'],
    'B','Interaction Summaries in FSC capture the substance of client interactions beyond standard Activity records. They include structured fields for meeting purpose, topics, action items, and links to financial accounts or plans discussed — critical for relationship continuity.'),
  Q('Universal Containers (a bank) wants relationship managers to see all products owned across all household members in one screen. What FSC feature enables this?',
    ['A) A custom Salesforce report filtered by household','B) The FSC Relationship Map and Household 360 view — a visual display of all connected individuals, their financial accounts, AUM totals, and relationship roles on the Household record','C) A custom Visualforce page aggregating Account records','D) Salesforce Reports with a household grouping filter'],
    'B','FSC\'s Household 360 view and Relationship Map show all household members, their individual financial accounts, combined AUM, and relationship types (spouse, dependent, trustee) visually — enabling advisors to see the complete financial picture in one screen.'),
  Q('What is the "Insurance" data model in FSC and what does it track?',
    ['A) Salesforce\'s own insurance coverage for the platform','B) FSC Insurance objects track: Policies (insurance products owned by clients), Coverage, Claims, Insurance Agents, and Beneficiaries — enabling a complete insurance portfolio view alongside other financial products','C) An insurance-specific version of Salesforce with a different license','D) A third-party insurance integration package only'],
    'B','FSC includes Insurance-specific objects: Insurance Policy (policy number, type, premium, renewal date), Coverage (what\'s covered), Claims (filed claims and status), and Beneficiary records — enabling a unified financial and insurance view per client.'),
  Q('What is the "Life Events" feature in Financial Services Cloud used for?',
    ['A) Tracking marketing event attendance for financial clients','B) A tool for advisors to record and proactively respond to significant client life events (marriage, retirement, inheritance, home purchase) that trigger financial planning needs and product opportunities','C) Logging major Salesforce platform release events','D) Scheduling financial planning appointments'],
    'B','Life Events in FSC (marriage, new baby, job change, retirement, inheritance) are triggers for proactive advisor outreach. Recording a life event can auto-create tasks, suggest relevant financial products, and trigger a review Action Plan — enabling event-driven advisory.'),
],

'salesforce-health-cloud-accredited.html': [
  Q('What is Salesforce Health Cloud designed for?',
    ['A) Managing Salesforce\'s corporate health insurance','B) A purpose-built CRM for healthcare and life sciences — providing patient/member relationship management, care coordination, care plans, utilisation management, and provider network management on Salesforce','C) An EHR (Electronic Health Record) system','D) A clinical trial management system'],
    'B','Health Cloud is NOT an EHR — it is a CRM layer on top of Salesforce that provides: patient 360, care team coordination, care plan management, provider/payer workflows, and integration with clinical systems via FHIR APIs.'),
  Q('What is the "Patient 360" view in Salesforce Health Cloud?',
    ['A) A 360-day patient engagement report','B) A unified view of a patient or member that aggregates clinical data (from EHR via FHIR), claims data, social determinants, care team, care plans, and communication history in one Salesforce screen','C) A 360-question patient health survey','D) A 360-degree virtual reality health assessment tool'],
    'B','Patient 360 in Health Cloud provides care teams with a consolidated view of: clinical history (FHIR-integrated), active care plans, care team members, upcoming appointments, social determinants, and communication timeline — enabling whole-person care.'),
  Q('What is a "Care Plan" in Health Cloud?',
    ['A) A billing plan for patient healthcare costs','B) A structured, personalised patient management document containing goals, barriers, interventions, and tasks — assigned to care team members with progress tracking over time','C) A health insurance coverage plan','D) A clinical trial protocol document'],
    'B','Care Plans in Health Cloud define the patient\'s care goals (e.g., "Reduce A1C to below 7"), barriers (e.g., "Transportation to appointments"), problems (diagnoses), and interventions (tasks assigned to specific care team members with due dates and status tracking).'),
  Q('What is "Intelligent Appointment Management" in Salesforce Health Cloud?',
    ['A) A chatbot that books medical appointments','B) A scheduling module for healthcare organisations that matches patient needs with provider availability, specialty, location preference, and insurance — supporting self-service scheduling via an Experience Cloud patient portal','C) An AI tool that predicts appointment no-shows','D) A calendar integration with EMR scheduling systems'],
    'B','Intelligent Appointment Management in Health Cloud allows patients to self-schedule appointments based on provider availability, specialty, and location. Staff can also use it for scheduling. It integrates with EHR scheduling via FHIR where available.'),
  Q('How does Salesforce Health Cloud integrate with Electronic Health Records (EHRs)?',
    ['A) Health Cloud replaces the EHR — no integration needed','B) Via FHIR (Fast Healthcare Interoperability Resources) R4 APIs — Health Cloud can ingest patient demographics, clinical observations, conditions, medications, and immunisations from FHIR-compliant EHRs into the Health Cloud data model','C) Via file-based HL7 message imports','D) Health Cloud does not integrate with EHRs'],
    'B','Health Cloud includes FHIR R4 support: Data Sources can be configured to pull FHIR resources (Patient, Observation, Condition, MedicationRequest, Immunization) from EHR FHIR endpoints and map them to Health Cloud objects — no custom code required.'),
  Q('What is the "Provider Data Management" module in Health Cloud for payer organisations?',
    ['A) Managing healthcare provider contacts in a standard CRM','B) A module for health insurers to maintain an accurate, current provider network directory — tracking provider demographics, specialties, network participation, credentialling status, and accepting-new-patients flags','C) A module for managing medical device providers','D) A billing system for provider payments'],
    'B','Provider Data Management in Health Cloud helps payers maintain accurate provider directories — a regulatory requirement. It tracks credentialling, network participation, location, specialties, and ensures the member-facing directory reflects current provider status.'),
  Q('What is "Utilisation Management" in Salesforce Health Cloud?',
    ['A) Managing Salesforce licence utilisation for healthcare clients','B) A module for health payers and providers to manage prior authorisation requests, medical necessity reviews, and concurrent/retrospective utilisation review — streamlining the authorisation workflow','C) A tool for tracking hospital bed utilisation rates','D) Managing EHR system resource utilisation'],
    'B','Utilisation Management in Health Cloud automates prior authorisation workflows: providers submit requests, payers review clinical criteria (integrated with decision support), approvals are tracked, and status is communicated back — reducing friction in the authorization process.'),
  Q('What role does Experience Cloud play in a Salesforce Health Cloud implementation?',
    ['A) No role — Health Cloud has its own separate portal','B) Experience Cloud provides the patient-facing portal: self-service appointment scheduling, care plan viewing, health education content, secure messaging with care teams, and claims/benefits self-service','C) Experience Cloud is only used for internal staff portals in healthcare','D) Experience Cloud is replaced by a custom mobile app in Health Cloud'],
    'B','Health Cloud commonly deploys an Experience Cloud patient/member portal: patients view appointments, access care plans, message their care team, check claim status, and access health education — all tied to their Health Cloud record for staff visibility.'),
  Q('Universal Containers (a health plan) wants to identify high-risk members for proactive outreach. Which Health Cloud capability supports this?',
    ['A) Standard Salesforce Reports filtered by diagnosis code','B) Health Cloud Stratification and Risk Scores — using claims data, clinical indicators, and social determinants to calculate member risk scores that priority-rank members for care management outreach','C) Einstein Activity Capture applied to health data','D) A custom Apex batch job scoring members nightly'],
    'B','Health Cloud supports risk stratification: calculated risk scores based on claims data, clinical markers, and SDOH factors surface high-risk members for proactive care management. Care managers work prioritised member lists for outreach.'),
  Q('What is "Social Determinants of Health" (SDOH) tracking in Health Cloud?',
    ['A) Tracking social media health trends','B) Recording non-clinical factors affecting patient health outcomes — housing instability, food insecurity, transportation barriers, social isolation — and linking them to care interventions that address these root causes','C) A social network for healthcare professionals','D) SDOH tracking is not supported in Salesforce Health Cloud'],
    'B','SDOH factors are captured on the patient record in Health Cloud (as Care Barriers or custom SDOH assessments) and linked to care plan interventions. Addressing SDOH is critical for whole-person care and value-based care programme success.'),
],

'salesforce-manufacturing-cloud.html': [
  Q('What is Salesforce Manufacturing Cloud designed for?',
    ['A) Managing manufacturing equipment in Salesforce','B) A purpose-built CRM for manufacturers — providing run-rate business agreement tracking (sales agreements), account-based forecasting, and channel partner collaboration for B2B manufacturing relationships','C) An ERP system for production planning','D) A supply chain management platform'],
    'B','Manufacturing Cloud addresses the specific CRM needs of manufacturers: tracking long-term sales agreements with distributors/dealers (run-rate business), account-based forecasting that combines CRM data with ERP actuals, and partner portal for channel management.'),
  Q('What is a "Sales Agreement" in Salesforce Manufacturing Cloud?',
    ['A) A standard Salesforce Contract record','B) A long-term B2B purchasing arrangement with a specific account — tracking planned vs actual quantities and revenue over time (monthly/quarterly) for run-rate products, enabling forecast accuracy monitoring','C) A CPQ Quote that has been accepted','D) A marketing agreement with a distribution partner'],
    'B','Sales Agreements in Manufacturing Cloud represent ongoing customer commitments: an account agrees to purchase 1,000 units/month of a product for 12 months. Actual shipments (from ERP) are reconciled against planned quantities for actuals-vs-plan reporting.'),
  Q('What is "Account-Based Forecasting" in Manufacturing Cloud?',
    ['A) A forecast based on the number of accounts in the CRM','B) A forecasting model that combines Sales Agreement planned quantities, sales rep opportunity pipeline, and ERP actuals at the account level — providing a unified view of expected vs committed revenue by account','C) The standard Salesforce forecasting module renamed for manufacturing','D) A forecast based on account territory'],
    'B','Account-Based Forecasting in Manufacturing Cloud aggregates: run-rate planned quantities from Sales Agreements, opportunity pipeline (project/growth business), and actual shipped quantities from ERP — giving account managers a unified demand picture per account.'),
  Q('How does Manufacturing Cloud integrate with ERP systems to bring in actuals?',
    ['A) ERP integration is not supported — actuals are entered manually','B) Via MuleSoft or direct REST API integration that pushes shipment, invoice, and order actuals from the ERP into Salesforce Manufacturing Cloud actuals fields on Sales Agreement and Account Forecast records','C) Via a nightly file export from ERP to Salesforce','D) Through a Salesforce Connect External Object reading ERP data live'],
    'B','Manufacturing Cloud relies on ERP actuals (shipped quantities, invoiced revenue) to calculate plan-vs-actual. MuleSoft is the recommended integration pattern: an ERP System API feeds actuals into Manufacturing Cloud via a scheduled or event-driven integration.'),
  Q('What is the "Partner Performance" feature in Manufacturing Cloud?',
    ['A) A performance review tool for Salesforce implementation partners','B) Analytics and visibility into indirect channel partner performance — tracking partner sales against targets, agreement compliance, lead conversion rates, and fund utilisation in the partner portal','C) A certification tracking system for manufacturing technicians','D) A tool for rating supplier delivery performance'],
    'B','Manufacturing Cloud provides channel managers with partner performance dashboards: sales against quota, Sales Agreement plan vs actual, deal registration pipeline, and MDF utilisation — enabling data-driven channel partner development conversations.'),
  Q('What is the "Rebate Management" feature in Salesforce Manufacturing Cloud?',
    ['A) A tool for processing customer product returns','B) A module for defining, tracking, and paying volume-based rebate programs — where customers or partners earn rebates based on achieving purchase thresholds, calculated and accrued automatically','C) A module for managing marketing rebates only','D) A discount management tool for CPQ quotes'],
    'B','Rebate Management in Manufacturing Cloud automates the rebate lifecycle: define rebate programs (product, volume threshold, payout %), calculate accruals as purchases occur, process payouts, and give customers visibility into their rebate status via a portal.'),
  Q('What is the purpose of the "Actionable Segmentation" feature in Manufacturing Cloud?',
    ['A) Segmenting manufacturing plant floors into zones','B) Grouping accounts into dynamic segments based on business criteria (industry, tier, growth rate) and automatically associating them with specific programs, pricing tiers, or partner assignments for targeted account management','C) A marketing segmentation tool for email campaigns','D) Segmenting product lines by manufacturing process'],
    'B','Actionable Segmentation allows account managers to define rules-based account groups (e.g., "Tier 1 automotive accounts with >$1M annual spend") and automatically apply specific programs, price books, or account team assignments to the segment.'),
  Q('Universal Containers (a manufacturer) wants dealers to register and track deals through an Experience Cloud portal. Which Manufacturing Cloud feature supports this?',
    ['A) A custom Visualforce page for dealer login','B) Partner Central (PRM) Experience Cloud template with Manufacturing Cloud extensions — deal registration, Sales Agreement visibility, rebate tracking, and partner performance dashboards for dealer self-service','C) The standard Sales Cloud mobile app shared with dealers','D) A separate Salesforce org for each dealer'],
    'B','Manufacturing Cloud extends the PRM Partner Central template with manufacturing-specific features: dealers register deals, view their Sales Agreement plan vs actuals, check rebate balances, and see performance dashboards — all in a branded partner portal.'),
  Q('What is "Intelligent Document Automation" in the context of Manufacturing Cloud?',
    ['A) Automated invoice processing from the ERP','B) Using OmniStudio Document Generation to automatically create Sales Agreements, rebate summaries, and account review documents by merging Salesforce data into branded templates — eliminating manual document creation','C) AI-powered scanning of shipping manifests','D) Automated compliance documentation for ISO certification'],
    'B','Manufacturing Cloud leverages OmniStudio Document Generation for automated creation of Sales Agreement documents, quarterly business review presentations, and rebate statements — merging data from Salesforce records into branded document templates.'),
  Q('What is the role of "Einstein Analytics for Manufacturing" in Manufacturing Cloud?',
    ['A) Generating AI-written product descriptions','B) Pre-built CRM Analytics dashboards for manufacturing KPIs: account performance vs forecast, Sales Agreement plan vs actual, pipeline health, rebate accruals, and partner performance — providing instant analytical value','C) A manufacturing plant monitoring tool','D) An AI tool for optimising production schedules'],
    'B','Manufacturing Cloud includes pre-built CRM Analytics (Einstein Analytics) apps with manufacturing-specific dashboards. Account managers and sales ops get immediate visibility into run-rate health, pipeline, forecast accuracy, and partner performance without building reports from scratch.'),
],

'salesforce-loyalty-management.html': [
  Q('What is Salesforce Loyalty Management designed for?',
    ['A) Managing employee loyalty and rewards programs','B) A platform for building and managing customer loyalty programs — points accrual, tier progression, rewards redemption, partner management, and program analytics — natively on Salesforce','C) A tool for managing partner loyalty discounts','D) A CRM feature for tracking customer retention rates'],
    'B','Salesforce Loyalty Management is a native Salesforce solution for customer loyalty programs. Brands use it to define earning rules (how members earn points), reward catalogues (what points can be redeemed for), tiers, and partner earning/redemption arrangements.'),
  Q('What is a "Loyalty Program" object in Salesforce Loyalty Management?',
    ['A) A standard Campaign with a loyalty type','B) The top-level container defining the loyalty program structure: currency (points/miles), tiers, partner rules, expiry policies, and member enrollment settings','C) A Marketing Cloud journey for loyalty emails','D) A custom object created from scratch by each implementation'],
    'B','The Loyalty Program object is the program definition: its name, loyalty currency (points, miles, stars), tier configuration, partner programs, program currency expiry rules, and enrollment options. Members enroll in a specific Loyalty Program.'),
  Q('What is a "Loyalty Program Member" in Salesforce?',
    ['A) A Salesforce user who manages the loyalty program','B) An individual or account enrolled in a loyalty program — with a unique member number, current points balance, tier status, and enrollment date — the core transactional entity in Loyalty Management','C) A marketing list member opted into loyalty emails','D) An internal employee enrolled in an incentive program'],
    'B','Loyalty Program Members represent enrolled customers. Each member has a points/currency balance, tier level, membership number, and transaction history. All earning and redemption transactions are associated with the member record.'),
  Q('How does Salesforce Loyalty Management calculate points earned for a transaction?',
    ['A) Manually by a loyalty administrator after each purchase','B) Via configurable Earning Rules — defining how many points are earned per currency spent, per product category, per channel, or per promotional activity — applied automatically when a transaction is processed','C) Via a custom Apex calculation on every order','D) Through a fixed global exchange rate set once in program setup'],
    'B','Earning Rules in Loyalty Management define the points accrual logic: "Earn 1 point per $1 spent on apparel" or "Earn 2x points on weekend purchases." Multiple rules can stack, with priority and qualifying criteria controlling application.'),
  Q('What is a "Loyalty Tier" and how does tier progression work?',
    ['A) A price tier in a product price book','B) A loyalty program level (Silver, Gold, Platinum) with associated benefits — members progress by accumulating qualifying points/spend in a period; tier upgrades trigger benefit changes and recognition communications','C) A tier of users in the Salesforce role hierarchy','D) A geographic tier defining which markets the program operates in'],
    'B','Tiers incentivise higher spending by offering escalating benefits. Tier progression rules define qualifying criteria (e.g., spend $5,000/year for Gold). When criteria are met, the member\'s tier updates, triggering benefit changes and communication.'),
  Q('Universal Containers (a retailer) wants members to redeem points at partner hotels. How does Loyalty Management handle partner redemptions?',
    ['A) Partners must have separate Salesforce loyalty programs','B) Via Partner Program setup — defining the exchange rate between the brand\'s points and the partner\'s reward currency, configuring the redemption flow, and enabling partner-specific transactions in Loyalty Management','C) Points redemption at partners requires a custom integration only','D) Salesforce Loyalty Management does not support partner redemptions'],
    'B','Loyalty Management supports partner earning and redemption. You configure Partner Programs with exchange rates (1,000 points = 1 hotel night), and redemption transactions debit the member\'s balance while communicating the redemption to the partner system.'),
  Q('What is the "Reward Catalogue" in Loyalty Management?',
    ['A) A product catalogue for selling loyalty merchandise','B) A collection of redeemable rewards (gift cards, discounts, experiences, products) with point costs, inventory, eligibility conditions, and expiry — displayed to members as redemption options','C) A marketing content catalogue for loyalty emails','D) A catalogue of loyalty program templates'],
    'B','The Reward Catalogue defines what members can redeem points for: product vouchers, discounts, charity donations, travel rewards, exclusive experiences. Each reward has a point cost, availability rules, and optionally an inventory limit.'),
  Q('How does Salesforce Loyalty Management integrate with Salesforce Marketing Cloud for loyalty communications?',
    ['A) Loyalty data cannot be used in Marketing Cloud','B) Via Marketing Cloud Connect — Loyalty Program Member data, transaction events, and tier changes sync to Marketing Cloud and trigger personalised Journey Builder journeys (welcome, tier upgrade, points expiry warnings)','C) Via a nightly CSV export from Loyalty to Marketing Cloud','D) Marketing Cloud communicates directly with the Loyalty Management API without Salesforce CRM sync'],
    'B','Loyalty data flows to Marketing Cloud via the standard Salesforce-Marketing Cloud integration. Tier change events, points milestones, and expiry warnings trigger personalised email/SMS journeys — keeping members engaged with timely, relevant loyalty communications.'),
  Q('What is a "Transaction Journal" in Salesforce Loyalty Management?',
    ['A) A financial accounting journal for loyalty program costs','B) An immutable audit log of all points earning and redemption transactions for a member — ensuring an accurate, complete, auditable record of every points movement with timestamps and transaction details','C) A marketing analytics report on loyalty transactions','D) A configuration log of loyalty rule changes'],
    'B','The Transaction Journal records every points credit and debit: purchase earnings, manual adjustments, partner earnings, redemptions, expirations. It is the auditable ledger of all balance movements for regulatory, reconciliation, and member dispute purposes.'),
  Q('Universal Containers wants to run a double-points promotion during the holiday season. Which Loyalty Management feature handles this?',
    ['A) Manually doubling all point calculations during the period','B) A Promotion record with defined active dates, multiplier rules, and eligible products/categories — automatically applied when a qualifying transaction occurs during the promotional period','C) A Marketing Cloud send overriding the standard earning rules','D) A custom Apex trigger on transaction creation'],
    'B','Promotions in Loyalty Management define time-limited bonus earning rules: 2x points on electronics during November 1-30, bonus points on first purchase, etc. Promotions layer on top of base earning rules and are deactivated automatically after the end date.'),
],

}

def make_pq_html(cert_name, questions):
    qblocks = ''
    for i, q in enumerate(questions, 1):
        opts_html = ''.join(f'<p style="margin:3px 0 3px 12px;font-size:0.86rem;color:#475569;">{o}</p>' for o in q['opts'])
        qblocks += f'''
<div style="margin-bottom:18px;padding:16px 20px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
  <p style="font-weight:700;color:#1e3a8a;font-size:0.88rem;margin:0 0 8px;"><strong>Q{i}.</strong> {q["q"]}</p>
  {opts_html}
  <details style="margin-top:10px;">
    <summary style="cursor:pointer;font-size:0.83rem;color:#1e4db7;font-weight:600;list-style:none;">&#9658; Show Answer</summary>
    <div style="margin-top:8px;padding:10px 14px;background:#ecfdf5;border-radius:8px;border-left:4px solid #10b981;">
      <p style="margin:0;font-size:0.85rem;color:#065f46;"><strong>&#10003; Correct: {q["ans"]}</strong> &#8212; {q["exp"]}</p>
    </div>
  </details>
</div>'''
    return f'''
<div style="margin:32px 0;">
  <h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 6px;">Practice Exam Questions &#8212; {cert_name}</h2>
  <p style="font-size:0.85rem;color:#64748b;margin:0 0 18px;">Scenario-based questions reflecting the style and difficulty of the actual {cert_name} exam. Updated for Winter &#39;26.</p>
  {qblocks}
</div>'''

all_pages = service.pages().list(blogId=BLOG_ID, maxResults=500, status='LIVE', fields='items(id,title,url)').execute().get('items', [])
by_slug = {p['url'].split('/')[-1]: p for p in all_pages}

updated = 0
for slug, questions in CERT_QUESTIONS.items():
    if not questions: continue
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}'); continue
    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']; title = full['title']
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()
    print(f'\n── {cert_name} ({slug})')
    if 'Practice Exam Questions' in content:
        print(f'   Already has PQs, skipping'); continue
    pq_html = make_pq_html(cert_name, questions)
    faq_pos = content.find('<div style="margin:28px 0;">')
    content = (content[:faq_pos] + pq_html + '\n' + content[faq_pos:]) if faq_pos > 0 else (content.rstrip() + '\n' + pq_html)
    print(f'   New size: {len(content):,} chars')
    service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
    print(f'   Pushed'); updated += 1

print(f'\nBatch 3 done. {updated} pages updated.')
