"""
Practice questions batch 5: Remaining Accredited Professional + Marketing Cloud Admin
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

'salesforce-marketing-cloud.html': [
  Q('What is the primary focus of the Salesforce Marketing Cloud Email Specialist certification?',
    ['A) Writing AMPscript and SSJS code','B) Email marketing best practices: building and sending emails, managing subscribers and lists, setting up automations, interpreting analytics, and ensuring email deliverability','C) Marketing Cloud Journey Builder advanced configuration','D) Marketing Cloud Administrator setup and configuration'],
    'B','The Marketing Cloud Email Specialist cert validates email-focused skills: subscriber management, list hygiene, email builds (Content Builder), send classifications, Automation Studio for email sends, tracking/reporting, and deliverability best practices.'),
  Q('What is a "Suppression List" in Marketing Cloud Email Studio?',
    ['A) A list of spam complaints submitted by competitors','B) A list of email addresses or subscriber keys excluded from a send even if they appear in the target data extension — preventing emails to unsubscribers, complainers, or specific exclusion groups','C) A Salesforce marketing budget suppression tool','D) A list of blocked sender domains'],
    'B','Suppression Lists are applied during sends to exclude matching addresses regardless of their appearance in the target audience. Common uses: global unsubscribes, DNS blacklisted addresses, internal test addresses, or client-specified exclusion lists.'),
  Q('What is the difference between "Hard Bounce" and "Soft Bounce" in email deliverability?',
    ['A) Hard bounces are temporary failures; soft bounces are permanent','B) Hard bounces are permanent delivery failures (invalid address, domain does not exist) — the address is immediately suppressed; Soft bounces are temporary failures (inbox full, server unavailable) — retried before suppressing','C) Both result in immediate suppression','D) Soft bounces only occur with SMS sends'],
    'B','Hard bounces (code 5xx) mean the address is invalid or domain does not exist — Marketing Cloud immediately suppresses and will not send to that address again. Soft bounces (code 4xx) are temporary; Marketing Cloud retries before eventually suppressing persistent soft bouncers.'),
  Q('What is a "Send Classification" in Marketing Cloud?',
    ['A) Classifying emails by subject line category for reporting','B) A configuration combining a Delivery Profile (IP address, physical address) and Sender Profile (from name/address) with a CAN-SPAM classification (Commercial or Transactional) — applied to each email send','C) A Marketing Cloud licence type for email sending','D) An Automation Studio activity type for email delivery'],
    'B','Send Classifications define the from address (Sender Profile), the sending IP (Delivery Profile), and the unsubscribe behaviour (Commercial = global unsubscribe; Transactional = send regardless of unsubscribe status for order confirmations and password resets).'),
  Q('Universal Containers wants to automatically remove subscribers who have not opened any email in 12 months. What is the correct approach?',
    ['A) Manually review and delete inactive subscribers monthly','B) Create a SQL Query in Automation Studio querying the _Open data view for subscribers with no opens in 12 months, write results to a Suppression List or exclusion DE, then use it in future sends','C) A Journey Builder re-engagement journey that auto-suppresses non-openers','D) Use Einstein Engagement Scoring to automatically remove inactive subscribers'],
    'B','List hygiene: SQL query the _Open data view for subscribers with last_open_date older than 12 months, identify those with zero opens. Write to a DE that is used as a suppression list in send definitions — protecting sender reputation by not emailing persistent non-openers.'),
  Q('What is a "Publication List" in Marketing Cloud?',
    ['A) A list of published email templates in Content Builder','B) A list representing a specific category of email communication (e.g., "Monthly Newsletter") that subscribers can opt into or out of — supporting granular subscription management beyond global unsubscribes','C) A read-only list of all sent campaigns','D) A list of Marketing Cloud Business Units'],
    'B','Publication Lists enable granular opt-out management: subscribers can unsubscribe from the "Promotional" publication list but remain subscribed to "Transactional" emails. This reduces full unsubscribes by offering category-level preference control.'),
  Q('What does the "Preview and Test" functionality in Marketing Cloud Content Builder validate?',
    ['A) Tests the email server connection before sending','B) Renders the email with real subscriber data to verify personalisation (merge fields, AMPscript), checks rendering across email clients (via Email on Acid/Litmus integration), and sends test emails to specified addresses','C) Validates the HTML/CSS code for syntax errors only','D) Tests the email\'s spam score against spam filters'],
    'B','Preview and Test: (1) Preview renders the email with actual subscriber data — verifying AMPscript personalisation and dynamic content; (2) Test Send dispatches to specified addresses so stakeholders review formatting before the live send.'),
  Q('What is the Marketing Cloud "Sender Score" and why does it matter?',
    ['A) An internal Marketing Cloud metric rating email template quality','B) A reputation score (0-100) assigned to a sending IP address by Return Path/Validity, reflecting inbox placement rates and sender reputation — lower scores cause inbox filtering and spam folder placement','C) A score given by subscribers rating received emails','D) A Salesforce metric tracking Marketing Cloud account health'],
    'B','Sender Score rates IP reputation. A score below 70 typically indicates deliverability problems — ISPs may route emails to spam. Maintaining high scores requires: low bounce rates, low complaint rates, high engagement, and consistent sending volume.'),
  Q('What is the purpose of "Link Wrapping" in Marketing Cloud?',
    ['A) Visually wrapping URLs in the email HTML','B) Marketing Cloud replaces all links in an email with tracked redirect URLs — when a subscriber clicks, Marketing Cloud records the click event (subscriber, link, time) before redirecting them to the original destination','C) Shortening long URLs for mobile display','D) Encrypting links for security purposes'],
    'B','Link wrapping is how Marketing Cloud tracks clicks. All links are replaced with tracking URLs pointing to Marketing Cloud\'s tracking domain. When clicked, Marketing Cloud logs the click event (creating a _Click data view record) then performs a 302 redirect to the original URL.'),
  Q('What is "CAN-SPAM compliance" requirement for commercial emails in the US?',
    ['A) All emails must use opt-in only lists','B) Commercial emails must include: a clear from address, honest subject line, physical postal address of the sender, a clear unsubscribe mechanism, and honour unsubscribes within 10 business days','C) Commercial emails can only be sent to subscribers who double opt-in','D) CAN-SPAM only applies to B2C emails, not B2B'],
    'B','US CAN-SPAM Act requires: accurate From name and address, non-deceptive subject line, clear identification as an advertisement, physical postal address, conspicuous unsubscribe mechanism, and honouring unsubscribe requests within 10 business days. Marketing Cloud\'s Send Classification handles compliance elements.'),
],

'net-zero-cloud-accredited-professional.html': [
  Q('What is Salesforce Net Zero Cloud designed for?',
    ['A) A cloud infrastructure service with zero carbon emissions','B) A sustainability management platform for tracking, reporting, and reducing greenhouse gas (GHG) emissions, energy consumption, and other environmental metrics across an organisation\'s operations and supply chain','C) A tool for calculating Salesforce data centre energy usage','D) A carbon offset marketplace within Salesforce'],
    'B','Net Zero Cloud provides: GHG emissions data ingestion (Scope 1, 2, 3), automated carbon calculations, energy tracking, sustainability goal management, science-based target alignment, and reporting for frameworks like CDP, GRI, and TCFD.'),
  Q('What is the difference between Scope 1, Scope 2, and Scope 3 emissions in Net Zero Cloud?',
    ['A) They represent three levels of data accuracy','B) Scope 1: direct emissions from owned/controlled sources (company fleet, on-site combustion). Scope 2: indirect emissions from purchased energy (electricity, heat). Scope 3: all other indirect emissions in the value chain (supply chain, business travel, product use)','C) Scope 1-3 represent three reporting periods (monthly, quarterly, annual)','D) They are three different carbon offset categories'],
    'B','The GHG Protocol defines three scopes. Net Zero Cloud captures all three: Scope 1 (fuel combustion, refrigerants), Scope 2 (electricity/heat purchased), and Scope 3 (supply chain, employee commuting, business travel, product end-of-life) — the most comprehensive and complex category.'),
  Q('What is an "Emission Factor" in Salesforce Net Zero Cloud?',
    ['A) A performance rating for low-emission vehicles in a company fleet','B) A coefficient that converts an activity (kilowatt-hours of electricity consumed, kilometres flown) into a CO₂-equivalent emissions amount — stored and maintained in Net Zero Cloud for accurate carbon calculations','C) A financial factor used to price carbon credits','D) An AI factor predicting future emission levels'],
    'B','Emission Factors (EFs) convert activity data into CO₂e emissions. Net Zero Cloud maintains a library of emission factors (e.g., 0.233 kg CO₂e per kWh for UK grid electricity). When consumption data is ingested, Net Zero Cloud multiplies by the EF to calculate emissions.'),
  Q('How does Net Zero Cloud help with supply chain (Scope 3) emissions tracking?',
    ['A) It automatically reads supplier emissions from their ESG reports','B) Via the Supplier Portal (Experience Cloud site) where suppliers enter their own emissions data, combined with spend-based calculation methods using EEIO emission factors when direct data is unavailable','C) Scope 3 is not supported in Net Zero Cloud — only Scope 1 and 2','D) By integrating with every supplier\'s ERP system'],
    'B','Net Zero Cloud\'s Supplier Collaboration portal lets companies invite suppliers to report their Scope 1 and 2 data (which becomes the buyer\'s Scope 3). Where direct data is unavailable, spend-based calculations using Environmentally Extended Input-Output (EEIO) factors estimate emissions.'),
  Q('What is the "Science Based Targets" (SBT) tracking feature in Net Zero Cloud?',
    ['A) A feature that automatically sets sustainability targets based on industry benchmarks','B) A goal management tool that tracks progress toward SBT-validated emission reduction targets — comparing current trajectory against the Paris Agreement-aligned reduction pathway and flagging gaps','C) A database of published science papers on climate science','D) An approval workflow for Salesforce to validate customer sustainability targets'],
    'B','Net Zero Cloud includes goal tracking aligned with Science Based Targets initiative (SBTi) criteria. Organisations set reduction targets (e.g., 50% reduction by 2030 vs 2019 baseline) and Net Zero Cloud monitors actual emissions vs the required trajectory to stay on path.'),
  Q('Universal Containers wants to report GHG emissions for the CDP (Carbon Disclosure Project). What does Net Zero Cloud provide?',
    ['A) Net Zero Cloud submits directly to CDP on the company\'s behalf','B) Pre-built sustainability disclosure templates and data structures aligned to CDP, GRI, TCFD, and other frameworks — enabling companies to extract formatted data for submission to these reporting organisations','C) A Salesforce-certified carbon accounting software with automatic CDP submission','D) Net Zero Cloud is only for internal reporting — not external framework compliance'],
    'B','Net Zero Cloud includes reporting templates aligned with major sustainability frameworks (CDP, GRI, TCFD, SASB, UN SDGs). Companies export their tracked data in the format required for each framework — greatly simplifying the compliance reporting process.'),
  Q('What type of data does Net Zero Cloud ingest for calculating emissions?',
    ['A) Only data entered manually by sustainability team members','B) Activity data from multiple sources: utility bills (electricity, gas, water), fuel consumption logs, fleet mileage, business travel (flights, hotels), waste disposal records — via bulk upload, API, or integration with ERP/finance systems','C) Only real-time IoT sensor data from physical facilities','D) Financial data only — net zero calculations are based on revenue'],
    'B','Net Zero Cloud accepts diverse data types: utility bills, energy meters, fleet telematics, HR travel data, procurement spend. Data can be ingested via Excel upload, REST API, MuleSoft integration, or native Salesforce connection to financial/ERP systems.'),
  Q('What is an "Audit Trail" feature in Net Zero Cloud used for?',
    ['A) Tracking changes to Salesforce configuration settings','B) Recording the provenance, calculation methodology, and data sources behind each emission record — enabling third-party verifiers and auditors to trace how reported numbers were calculated for assurance purposes','C) Logging user login activity in Net Zero Cloud','D) Tracking changes to sustainability targets'],
    'B','Net Zero Cloud maintains audit trails for each emissions record: the source data, the emission factor used, the calculation method, who entered/approved it, and when. This enables third-party assurance (required for CDP, GRI, and investor sustainability disclosures).'),
],

'energy-and-utilities-cloud-accredited.html': [
  Q('What is Salesforce Energy and Utilities Cloud designed for?',
    ['A) Managing Salesforce data centre energy consumption','B) A purpose-built CRM for energy and utility companies — covering residential and commercial customer management, service orders, billing integration, field service for meter/grid work, and clean energy programme management','C) A cloud-based energy trading platform','D) An IoT platform for smart meter management'],
    'B','Energy and Utilities Cloud (EUC) builds on Salesforce Industries/Vlocity with energy-specific data models: Premises, Service Points, Meter reads, Rate plans, Energy programs (EV, solar, demand response), and OmniStudio-powered guided processes for customer service reps.'),
  Q('What is a "Service Point" in Salesforce Energy and Utilities Cloud?',
    ['A) A customer contact point for billing enquiries','B) A physical location where a utility service (electricity, gas, water) is delivered — representing the meter and associated infrastructure at a premise, linked to the customer account and billing arrangement','C) A point of presence for field service crews','D) A network node in the utility grid model'],
    'B','Service Points in EUC represent the physical delivery point for a utility service (electric meter, gas meter at a premise). They link to the Account (customer), Premises (address), Meter, and current Rate Plan — forming the core of the utility customer data model.'),
  Q('What is a "Premise" in the Energy and Utilities Cloud data model?',
    ['A) A legal premise for a contract dispute','B) A physical location (address) where utility services are delivered — a Premise can have multiple Service Points (e.g., electricity and gas services at the same address), and is distinct from the Account (customer)','C) A customer account record for a residential customer','D) A geographic region in the utility service territory'],
    'B','Premises represent addresses in EUC. One Premise can have multiple Service Points (electricity meter, gas meter, water meter at the same house). Premises are linked to Accounts (who pays) but are separate because a premise can change ownership while retaining service history.'),
  Q('What is the "Energy Program" feature in Salesforce Energy and Utilities Cloud?',
    ['A) An internal training program for utility company staff','B) A module for managing demand response, EV charging incentives, community solar, home energy efficiency, and other customer-facing energy programs — tracking enrollment, participation, and incentive payments','C) A billing program for commercial energy customers','D) A regulatory compliance program for utility certification'],
    'B','Energy Programs in EUC manage utility demand-side programs: residential solar incentives, EV charging rate plans, demand response participation, energy efficiency rebates, and community solar subscriptions — including enrollment, eligibility verification, and benefit tracking.'),
  Q('How does Energy and Utilities Cloud handle "Meter Data" integration?',
    ['A) Meter reads are entered manually by utility staff','B) Via AMI/Smart Meter integration — meter reads flow from Advanced Metering Infrastructure (AMI) systems into EUC via APIs or MuleSoft, creating Meter Read records linked to Service Points for billing calculation and customer usage display','C) Meter data is stored in Salesforce Files as CSV exports','D) EUC has no meter data functionality — billing systems handle this'],
    'B','Smart meter data flows from MDM (Meter Data Management) systems into EUC via API integration. Interval data and daily reads are stored as Meter Reads linked to Service Points, enabling usage analytics, anomaly detection, and customer-facing usage displays.'),
  Q('What is "Field Service Integration" in Energy and Utilities Cloud used for?',
    ['A) Integrating Energy Cloud with the Salesforce AppExchange','B) Coordinating field crews for utility work: meter installations, service restoration, infrastructure maintenance — using Field Service Lightning for scheduling, dispatch, and mobile work order completion integrated with EUC service orders','C) Managing energy trading field offices','D) Field auditing of utility billing accuracy'],
    'B','EUC integrates with Field Service Lightning for: meter exchange and installation work orders, outage restoration crew dispatch, distribution infrastructure maintenance, and home energy assessment visits — all linked to the EUC service point and premises data model.'),
  Q('Universal Containers (a utility) wants to display a residential customer\'s 12-month usage history and bill amounts on their self-service portal. What components are involved?',
    ['A) A standard Salesforce Contact record with historical billing notes','B) Experience Cloud portal + EUC Meter Read and Bill data + FlexCards displaying usage charts and bill history + OmniScript for payment and service requests','C) A Marketing Cloud email showing the bill data','D) A Salesforce Report embedded in an iFrame on the utility website'],
    'B','A residential self-service portal in EUC uses: Experience Cloud for the portal, FlexCards to display usage history and bill amounts from Meter Read and Invoice records, OmniScripts for service requests (start/stop service, payment arrangement), and Usage Charts for visual consumption trends.'),
  Q('What is the "Clean Energy Transition" feature set in Energy and Utilities Cloud?',
    ['A) A Salesforce product for decarbonising the cloud','B) Tools supporting utilities\' shift to renewable energy: solar program management, EV charging rate plans, battery storage incentives, grid modernisation project tracking, and sustainability reporting — helping utilities manage the energy transition journey','C) Carbon offset purchasing tools for utility customers','D) Smart grid hardware management tools'],
    'B','EUC\'s Clean Energy features support the utility industry\'s transition: solar interconnection management, distributed energy resource (DER) program management, EV rate plan enrollment, and sustainability goal tracking — enabling utilities to digitise their clean energy customer programs.'),
],

'marketing-cloud-intelligence-accredited.html': [
  Q('What is Salesforce Marketing Cloud Intelligence (formerly Datorama)?',
    ['A) Einstein AI inside Marketing Cloud Journey Builder','B) A marketing analytics and intelligence platform that ingests data from all marketing sources (Google Ads, Facebook, Marketing Cloud, Salesforce CRM), unifies it in a single model, and provides advanced cross-channel marketing analytics','C) Marketing Cloud\'s email performance dashboard','D) An audience segmentation tool in Marketing Cloud'],
    'B','Marketing Cloud Intelligence (Datorama) is the marketing analytics layer: it ingests data from 170+ marketing platform connectors, applies data harmonisation (unifying metrics across channels), enables custom calculated metrics, and provides a canvas-based dashboard builder for cross-channel ROI measurement.'),
  Q('What is the "Data Stream" in Marketing Cloud Intelligence used for?',
    ['A) Real-time email send event tracking','B) A configured data connection to a marketing data source (Google Analytics, Meta Ads, Salesforce, CSV) that automatically pulls data on a schedule into the MCI workspace for unified analysis','C) A streaming API for real-time Marketing Cloud events','D) A data export from MCI to another platform'],
    'B','Data Streams in MCI are connectors to data sources. MCI has 170+ pre-built connectors (Google Ads, Facebook, LinkedIn, email platforms, CRM) plus CSV and API inputs. Data is harmonised using a unified model and refreshed on configured schedules.'),
  Q('What is "TotalConnect" in Marketing Cloud Intelligence?',
    ['A) A complete integration between Marketing Cloud and Salesforce CRM','B) A data harmonisation framework in MCI that maps disparate metrics and dimensions from different marketing platforms into a common model — enabling cross-channel comparisons (e.g., comparing "Clicks" from Google vs Facebook in the same chart)','C) A full-stack Marketing Cloud licence bundle','D) A tool for connecting Marketing Cloud to external data warehouses'],
    'B','TotalConnect is MCI\'s semantic data model that maps platform-specific metrics/dimensions to standard unified fields. "Impressions" in Google Ads and "Reach" in Facebook are both mapped to standard fields — enabling true cross-channel apple-to-apple comparisons.'),
  Q('What is a "Calculated Metric" in Marketing Cloud Intelligence?',
    ['A) A metric automatically calculated by the data connector','B) A custom formula-based metric created by the user to compute derived KPIs (e.g., Cost per Lead = Spend / Leads, ROAS = Revenue / Spend) not natively in the data source — available across all dashboards','C) A metric calculated only at report run time','D) A metric imported from Salesforce CRM'],
    'B','Calculated Metrics in MCI are custom KPIs built using a formula language: (Spend / Clicks) for CPC, (Revenue / Spend) for ROAS, (Leads / Impressions) for Lead Rate. Once created, they are reusable across all dashboards in the workspace.'),
  Q('Universal Containers wants to see which combination of channels (paid search + email + social) drives the most conversions. Which MCI feature addresses this?',
    ['A) A Marketing Cloud Journey Builder report','B) Multi-Touch Attribution modelling in MCI — assigning conversion credit to touchpoints across the customer journey based on configured attribution models (last touch, first touch, linear, algorithmic)','C) A custom SQL query in Automation Studio','D) Einstein Attribution in Account Engagement'],
    'B','Marketing Cloud Intelligence includes attribution modelling: assigning credit for conversions to marketing touchpoints. Models include: Last Touch (100% to last click), First Touch (100% to first click), Linear (equal credit), and time-decay — enabling marketing mix optimisation.'),
  Q('What is the "Benchmark" feature in Marketing Cloud Intelligence?',
    ['A) A Salesforce platform performance benchmark tool','B) Industry and platform comparison data that shows how a company\'s marketing KPIs (CTR, open rate, CPC) compare to industry averages — enabling performance contextualisation beyond raw numbers','C) A benchmark for Marketing Cloud licence pricing','D) A feature for comparing two campaign periods'],
    'B','MCI Benchmarks provide industry-standard reference points for marketing KPIs. Seeing a 2% CTR is more meaningful when you know the industry average is 1.5% — MCI surfaces these benchmarks alongside actual metrics for context-rich performance analysis.'),
  Q('How does Marketing Cloud Intelligence handle data from a custom in-house marketing platform with no native connector?',
    ['A) It cannot — only supported platforms are available','B) Via the MCI API Data Stream (custom JSON/REST input) or via file upload (CSV), enabling any data source to be ingested using a custom mapping — no pre-built connector required','C) Via a manual data entry form in MCI','D) By building a custom connector from scratch using the MCI SDK'],
    'B','MCI supports custom data ingestion via: API Data Streams (POST JSON data to an MCI API endpoint on any schedule), CSV uploads, Google Sheets, and Google BigQuery/Amazon Redshift connectors — enabling ANY marketing data source to be included in the unified analytics workspace.'),
],

'marketing-cloud-personalization.html': [
  Q('What is Salesforce Marketing Cloud Personalization (formerly Interaction Studio)?',
    ['A) A tool for personalising Marketing Cloud email templates','B) A real-time personalisation engine that tracks customer behaviour across web, mobile, and email in real time, builds individual customer profiles, and serves personalised content, product recommendations, and next-best-actions','C) A preference centre tool for subscriber management','D) A Salesforce Flow that personalises record pages based on user role'],
    'B','MCP captures real-time behavioural signals (page views, product clicks, content engagement), builds a live customer profile, and enables real-time personalisation decisions: which banner to show, which products to recommend, which email to trigger — all in milliseconds.'),
  Q('What is a "Recipe" in Marketing Cloud Personalization for product recommendations?',
    ['A) A data transformation recipe in Automation Studio','B) A configured recommendation algorithm (e.g., "Most Popular in Category", "Bought Together", "Recently Viewed") that defines how products or content are ranked and served to each individual visitor','C) A scheduled automation recipe for personalisation triggers','D) A content template combining multiple personalisation variables'],
    'B','Recommendation Recipes in MCP define the logic for product/content recommendations: collaborative filtering algorithms (users who viewed X also viewed Y), popularity algorithms (trending items), explicit rules (exclude out-of-stock items, boost sale items) — personalised per visitor.'),
  Q('What is "Einstein Decisions" in Marketing Cloud Personalization?',
    ['A) A chatbot decision tree for customer service','B) An AI-driven decisioning engine that selects the most relevant offer, content, or action for each customer in real time based on their behavioural profile, context, and defined business rules','C) A reporting tool that decides which campaigns to run','D) Einstein\'s recommendation for which Marketing Cloud features to implement'],
    'B','Einstein Decisions (Decisions in MCP) runs real-time AI to select the best action (product recommendation, offer, content) for each visitor from a defined set of options — balancing personalisation (individual profile match), exploration (surface new items), and business rules (inventory, margins).'),
  Q('How does Marketing Cloud Personalization integrate with Salesforce Marketing Cloud journeys?',
    ['A) There is no integration between MCP and Marketing Cloud journeys','B) MCP can trigger Journey Builder entries based on real-time behavioural events (abandoned cart, high-value product view, predictive score change) and can personalise journey emails using MCP recommendations and segment data','C) MCP replaces Journey Builder entirely','D) MCP integration requires custom API development'],
    'B','MCP-MC integration: (1) MCP can fire Journey Builder entry events based on real-time triggers (e.g., visitor abandons cart → enters Journey); (2) Journey Builder emails can display MCP-personalised product recommendations via MCP\'s email embed script for real-time content.'),
  Q('What is a "Segment" in Marketing Cloud Personalization and how does it differ from an MC segment?',
    ['A) MCP segments and Marketing Cloud segments are the same thing','B) MCP Segments are real-time, behavioural segments built from the live customer profile (in-session behaviour, product affinity, life-stage) — updated in real time; MC segments are batch-based on static data extension criteria','C) MCP segments can only be used within MCP — not in Marketing Cloud','D) MCP segments require manual refreshing; MC segments are automatic'],
    'B','MCP segments update in real time as customer behaviour changes. A visitor browsing luxury items is immediately added to the "High-Value Prospect" segment mid-session. MC segmentation is typically batch-processed against static DEs — not real-time behavioural.'),
  Q('What is "Web SDK" in Marketing Cloud Personalization?',
    ['A) A Salesforce web development framework for building portals','B) A JavaScript snippet deployed on the company website that tracks visitor page views, product interactions, search queries, and identity signals — sending behavioural events to MCP for real-time profile building and personalisation','C) A Marketing Cloud SDK for building email templates','D) An SDK for building Marketing Cloud custom activities'],
    'B','The MCP Web SDK (formerly Interaction Studio Sitemap) tracks website behaviour. It is configured with a Sitemap that defines which page elements to track (product views, category browsing, cart events) and sends events to MCP for real-time profile updates and personalisation responses.'),
],

'marketing-cloud-advanced-cross-channel.html': [
  Q('What does the Marketing Cloud Advanced Cross-Channel (formerly Social Studio) accreditation cover?',
    ['A) Advanced email marketing in Marketing Cloud','B) Managing cross-channel marketing execution including social media listening, engagement, content publishing, cross-channel campaign measurement, and integration of social data with Marketing Cloud journeys','C) Advanced SMS and push notification configuration in Marketing Cloud','D) Marketing Cloud Connect advanced configuration'],
    'B','The Advanced Cross-Channel accreditation validates skills in orchestrating marketing across social, mobile (SMS/Push), and email channels using Marketing Cloud — including social listening, cross-channel journey design, mobile messaging, and unified campaign analytics.'),
  Q('What is "MobileConnect" in Salesforce Marketing Cloud?',
    ['A) A mobile app for Marketing Cloud administrators','B) Marketing Cloud\'s SMS/MMS and push notification channel — enabling bulk and 1:1 SMS sends, keyword-triggered responses, two-way SMS conversations, and mobile push notifications for apps','C) A Salesforce mobile CRM app','D) A connector between Marketing Cloud and mobile devices for preview'],
    'B','MobileConnect is Marketing Cloud\'s mobile messaging channel. It supports: outbound SMS/MMS marketing sends, inbound keyword response (text STOP to unsubscribe, text JOIN to opt in), two-way conversational SMS, and mobile push notifications via MobilePush for apps.'),
  Q('What is "Social Studio" (now part of Marketing Cloud) used for?',
    ['A) Designing social media graphics and images','B) Social media management: monitoring brand mentions and keywords across social networks, engaging with customers (respond, like, share) from a unified inbox, scheduling content publication, and measuring social performance','C) Creating Facebook and Instagram ad campaigns','D) Managing influencer relationships and payments'],
    'B','Social Studio (now Salesforce Social — transitioning to new tools) provides: social listening (monitor keywords, brand mentions, sentiment), unified publishing (schedule posts to multiple networks), engagement (manage responses from one inbox), and analytics.'),
  Q('What is "Journey Builder" multi-channel capability for cross-channel campaigns?',
    ['A) Journey Builder only supports email channels','B) Journey Builder orchestrates multi-channel journeys using email, SMS (MobileConnect), push notifications, advertising audiences (Meta, Google), and in-app messages — routing each contact to the most effective channel based on their preferences and behaviour','C) Cross-channel routing requires separate tools for each channel','D) Journey Builder uses AI to automatically select the best channel without any configuration'],
    'B','Journey Builder\'s strength is cross-channel orchestration: a single journey can send an email, wait for open, if not opened send an SMS, update an advertising audience if still no response — meeting customers on their preferred channel at each step.'),
  Q('What is "Advertising Studio" in Marketing Cloud?',
    ['A) A tool for creating Marketing Cloud email ad templates','B) A module that activates Marketing Cloud subscriber data as advertising audiences on Facebook, Instagram, Google, YouTube, LinkedIn, and Twitter — enabling customer-match targeting and suppression of existing customers from acquisition ads','C) A paid media buying platform within Salesforce','D) A tool for measuring advertising attribution'],
    'B','Advertising Studio pushes Marketing Cloud data (email lists, segments, purchase history) to social and search ad platforms as matched audiences. This enables: targeting known customers with personalised ads, excluding current customers from acquisition campaigns, and retargeting website visitors.'),
  Q('Universal Containers wants to suppress existing high-value customers from Facebook acquisition ads. How does Marketing Cloud handle this?',
    ['A) Export a customer list from Salesforce and manually upload to Facebook','B) Advertising Studio syncs a data extension of existing customers to Facebook as a Lookalike audience exclusion — the ad platform matches email addresses and suppresses those customers from seeing acquisition ads','C) Use Facebook Business Manager to manually exclude known customers','D) This is not possible within Marketing Cloud — separate tools are required'],
    'B','Advertising Studio\'s audience sync: create a DE with existing customer emails, sync to Facebook as a custom audience. In Facebook Ads Manager, use this audience as an exclusion on acquisition campaigns — suppressing known customers automatically, updated on a schedule.'),
],

'salesforce-consumer-goods-cloud.html': [
  Q('What is Salesforce Consumer Goods Cloud designed for?',
    ['A) Managing consumer product e-commerce storefronts','B) A CRM solution for consumer goods manufacturers and distributors — providing field rep tools for retail store visits, shelf auditing, order capture, promotion management, and account planning for CPG companies','C) A B2C loyalty and rewards platform','D) A product information management (PIM) system for CPG brands'],
    'B','Consumer Goods Cloud (CGC) is built for CPG field sales and merchandising teams: retail store execution (visit planning, shelf auditing, planogram compliance), mobile order capture, promotion management, and account-based planning — all on a mobile-optimised platform.'),
  Q('What is a "Retail Store Visit" in Salesforce Consumer Goods Cloud?',
    ['A) A marketing event at a retail store','B) A scheduled field rep visit to a retail account — tracking objectives, tasks completed, product audits, out-of-stock findings, photos, and orders captured during the physical visit using the CGC mobile app','C) A customer support visit to a retail partner','D) An executive visit report in Salesforce Cases'],
    'B','Store Visits in CGC structure the field rep\'s retail account visits: assigned tasks (check shelf facings, audit promotions, capture orders), visit objectives, completion status, and activity log. Visit templates can be configured per retail account type.'),
  Q('What is "Planogram Compliance" in Consumer Goods Cloud?',
    ['A) A compliance report for Salesforce system administrators','B) Verifying that products are placed on retail shelves according to the agreed planogram (shelf layout specification) — field reps audit shelf positions, facing counts, and product placement during store visits using the mobile app','C) A legal compliance check for product labelling standards','D) An automated AI image recognition tool only'],
    'B','Planogram compliance is a core CGC field activity. Reps compare actual shelf placement against the agreed planogram, recording facing counts, share of shelf, out-of-stock items, and non-compliance issues — with photos captured via the mobile app.'),
  Q('What is the "Einstein Vision for Consumer Goods" feature?',
    ['A) Einstein-generated sales forecasts for consumer goods','B) An AI image recognition capability that automatically identifies products on retail shelves from photos taken during store visits — detecting out-of-stocks, planogram compliance, and competitor product presence without manual counting','C) Einstein-powered demand forecasting for CPG supply chains','D) A computer vision tool for factory quality inspection'],
    'B','Einstein Vision for Consumer Goods uses computer vision to analyse store visit photos: automatically detecting SKUs on shelf, counting facings, identifying out-of-stocks, and checking planogram compliance — dramatically reducing the time reps spend on manual shelf auditing.'),
  Q('What is "Account Planning" in Salesforce Consumer Goods Cloud?',
    ['A) Managing Salesforce Account record data for CGC customers','B) A structured framework for CPG account managers to set annual growth targets, plan promotional activities, track trade spend, and monitor performance against plans for key retail accounts — aligned to annual joint business planning (JBP)','C) A financial planning module for CPG company budgets','D) A feature for planning new product launches'],
    'B','Account Planning in CGC supports Joint Business Planning: account managers set volume/revenue targets per retail account, plan promotional events and trade investments, track execution against plan, and review performance — aligned with the structured JBP process CPG companies run with major retailers.'),
],

'salesforce-consumer-goods-cloud-trade.html': [
  Q('What is the "Trade Promotion Management" (TPM) feature in Salesforce Consumer Goods Cloud?',
    ['A) Managing trade shows and exhibition events for CPG brands','B) A module for planning, executing, and evaluating promotional activities with retail partners — tracking promotional spend, expected vs actual ROI, settlement of trade allowances, and fund management across accounts','C) A tool for managing the Salesforce partner trade programme','D) A pricing module for setting wholesale trade prices'],
    'B','Trade Promotion Management in CGC covers the full trade promotion lifecycle: fund allocation (setting promotional budgets per account/product), promotion planning (dates, mechanics, targets), execution tracking, deduction management (retailer invoiced deductions), and post-event ROI analysis.'),
  Q('What is a "Trade Fund" in Consumer Goods Cloud Trade Promotion?',
    ['A) A financial fund investing in retail real estate','B) A promotional budget pool allocated to an account, category, or brand — from which promotional activities are funded. Trade Funds track planned vs actual spend and available budget for trade promotions.','C) A Salesforce budget allocation for CPG account managers\' travel expenses','D) A fund created by retailers for co-op advertising'],
    'B','Trade Funds are budget containers in CGC TPM. A brand might allocate $500,000 in Trade Funds for key retail accounts in Q4. Promotions draw from the fund; the TPM module tracks spend vs budget, alerting when funds are overcommitted.'),
  Q('What is "Deduction Management" in Trade Promotion?',
    ['A) Managing tax deductions for CPG companies','B) Tracking and resolving deductions that retailers apply to payment invoices — where retailers subtract promotional allowances before paying the CPG manufacturer, requiring reconciliation against planned trade spend commitments','C) Deducting product defects from retailer invoices','D) Managing employee expense deductions in HR Cloud'],
    'B','Deduction Management is one of the most complex TPM processes. Retailers often deduct promotional allowances directly from invoice payments. CGC\'s deduction management matches deductions to corresponding promotions, identifies invalid deductions, and manages the dispute/resolution process.'),
  Q('What is "Post-Event Analysis" in Trade Promotion Management?',
    ['A) Reviewing the results of a product launch event for marketing insights','B) Evaluating actual promotion performance (baseline vs incremental volume, actual spend, ROI) after the promotion ends — comparing planned targets to actuals to determine which promotion mechanics deliver the best return','C) A regulatory review of promotional claims made in advertising','D) Analysing trade show attendance data after the event'],
    'B','Post-Event Analysis (PEA) in CGC TPM evaluates whether a promotion achieved its objectives: was the planned incremental lift achieved? What was the actual ROI vs plan? This data feeds future promotion planning — improving the accuracy and effectiveness of the trade spend portfolio.'),
  Q('Universal Containers (CPG brand) wants field reps to view and update trade promotion status during store visits. What is the mobile experience for this?',
    ['A) Field reps use a desktop Salesforce browser during store visits','B) The Consumer Goods Cloud mobile app provides field reps with a mobile-optimised view of promotions active at each retail account — allowing them to verify display compliance, capture photos, and flag execution issues during the visit','C) Trade promotion status is only available to account managers in the office','D) Reps receive a weekly PDF email showing promotion status'],
    'B','The CGC mobile app surfaces active trade promotions for each store visit account — showing the promotion dates, mechanics (BOGO, display, price reduction), execution requirements, and compliance status. Reps can capture photos and mark activities as complete during the visit.'),
],

'b2b-commerce-for-developers-accredited.html': [
  Q('What is the B2B Commerce for Developers Accredited Professional credential focused on?',
    ['A) Building B2C Commerce storefronts using SFCC cartridges','B) Customising Salesforce B2B Commerce storefronts with LWC development, custom checkout integration classes, Apex extensions, and API-level integration — beyond declarative Experience Builder configuration','C) Administering B2B Commerce buyer groups and catalogs only','D) Developing mobile apps for B2B Commerce'],
    'B','The B2B Commerce for Developers AP validates ability to: build custom LWC storefront components, write Apex checkout integration classes (CartValidate, CartTax, CartShipping, CartPricing), extend Commerce functionality with custom logic, and integrate with external systems via APIs.'),
  Q('What is a "Checkout Integration Class" in Salesforce B2B Commerce development?',
    ['A) A class that controls UI rendering during checkout','B) An Apex class implementing a B2B Commerce checkout interface (CartValidate, CartShipping, CartTax, CartPricing) that plugs into the checkout pipeline at a specific step to apply custom business logic','C) A class managing the order confirmation email','D) An Apex class that replaces the entire checkout flow'],
    'B','B2B Commerce uses a checkout pipeline with integration points. Developers write Apex classes implementing specific interfaces: CartValidate (validate inventory/eligibility), CartShipping (calculate shipping), CartTax (calculate tax), CartPricing (custom pricing). These are registered as checkout integration classes in Setup.'),
  Q('What is the "Commerce Connect API" (ConnectApi) used for in B2B Commerce development?',
    ['A) Connecting a B2B Commerce store to external ERP systems','B) An Apex namespace providing Commerce-specific methods for cart operations (add/remove items, checkout), product retrieval, and order placement — handling business logic, entitlement checks, and pricing without raw DML','C) A REST API for building headless B2B Commerce storefronts','D) A tool for testing B2B Commerce checkout flows'],
    'B','ConnectApi.CommerceCart and related classes provide the correct Apex entry points for cart and checkout operations in B2B Commerce. Using ConnectApi ensures proper entitlement evaluation, pricing application, and business rule enforcement — unlike raw DML which bypasses commerce logic.'),
  Q('Universal Containers wants to add a custom field captured during checkout to the resulting Order. What development approach is required?',
    ['A) Add the field directly to the Order object and it populates automatically','B) Build a custom LWC checkout step component to capture the field, implement a CartValidate or CartShipping integration class to store the field data, and configure Order field mapping to copy it to the Order on checkout completion','C) Use a Flow triggered by Order creation to copy the field value','D) Add the custom field to the Cart object and it auto-copies to Order'],
    'B','Custom checkout fields require: (1) Custom LWC checkout step to display the input, (2) Apex integration class to receive and store the custom data on the CartItem or WebCart, (3) Order Twin Field mapping or post-order Apex to copy the value to the Order/Order Product on completion.'),
  Q('What is the "Product Search Index" in B2B Commerce and how does a developer manage it?',
    ['A) A standard Salesforce search index applied to Product2 records','B) A Commerce-specific search index built from the product catalog that enables full-text product search, faceted filtering, and sorting on the storefront — rebuilt via the Commerce Search Index rebuild job when catalog changes are made','C) An Elasticsearch integration managed outside Salesforce','D) An index automatically maintained by Salesforce with no developer intervention'],
    'B','B2B Commerce Search requires a Search Index built from the Product Catalog. Developers trigger index rebuilds (via Setup or API) after product catalog changes so the storefront search reflects current products, prices, and attributes. Search APIs (ConnectApi.CommerceSearch) power the storefront search experience.'),
],

'salesforce-contact-center-accredited.html': [
  Q('What is the Salesforce Contact Center Accredited Professional credential focused on?',
    ['A) Salesforce call centre technology infrastructure management','B) Designing and implementing customer service contact centre solutions on Salesforce: Omni-Channel routing, telephony integration (CTI), Case management, knowledge base, Einstein bots, and cross-channel service analytics','C) Managing a Salesforce support team internally','D) CRM data migration for contact centre platforms'],
    'B','Contact Center AP validates ability to architect and configure end-to-end contact centre solutions: Omni-Channel routing (voice, chat, email, social), CTI telephony integration, Service Cloud console, Einstein Bot deflection, knowledge management, and supervisor analytics.'),
  Q('What is "Omni-Channel" routing in Salesforce and how does it improve contact centres?',
    ['A) A marketing multi-channel campaign tool','B) A Service Cloud feature that intelligently routes incoming work items (Cases, Chats, Calls, Messaging sessions) to the most suitable available agent based on skill, capacity, priority, and queue configuration — eliminating manual assignment','C) A tool for sending marketing messages across multiple channels','D) An Experience Cloud feature for multi-channel self-service'],
    'B','Omni-Channel routes work automatically: Cases from email, Chat sessions, WhatsApp messages, and calls are all routed to agents based on: required skills, agent availability/capacity, work item priority, and queue membership — giving agents a unified work queue across all channels.'),
  Q('What is "Einstein Bot" in the Salesforce Contact Centre context?',
    ['A) An AI tool that assists human agents by suggesting responses','B) A conversational AI bot deployed on chat channels (web chat, messaging) that handles common customer enquiries autonomously (FAQ, order status, password reset), deflecting cases that would otherwise require human agents','C) An Einstein feature that predicts case escalations','D) A chatbot for internal employee support only'],
    'B','Einstein Bots are pre-agent chatbots that handle routine interactions (account balance, order status, appointment booking) using NLU and configured dialog flows. When the bot cannot resolve the issue, it escalates to a human agent with full conversation context transferred.'),
  Q('What is "CTI (Computer Telephony Integration)" in Salesforce Service Cloud?',
    ['A) A tool for creating custom telephone IVR menus','B) Integration between Salesforce and telephone systems — enabling click-to-dial, screen pop (auto-opening the caller\'s record when a call arrives), call logging, and transfer controls from within the Salesforce Service Cloud console','C) A Salesforce VoIP phone system replacement','D) A reporting tool for call centre telephony metrics'],
    'B','CTI via Open CTI (Salesforce\'s browser-based telephony integration framework) connects third-party telephony systems (Amazon Connect, Genesys, Avaya, Five9) to Salesforce. Agents get: screen pop on inbound calls, click-to-dial outbound, automatic activity logging, and call controls within Salesforce.'),
  Q('What is the "Supervisor Dashboard" in Omni-Channel Supervisor for contact centre management?',
    ['A) A dashboard for Salesforce admin supervisors to monitor system health','B) A real-time view for contact centre supervisors showing: all agents\' current status and capacity, work item queue depths, agent workload by channel, and the ability to reassign or close work items — enabling live floor management','C) A reporting dashboard showing weekly call centre KPIs','D) An Einstein analytics dashboard for historical contact centre data'],
    'B','The Omni-Channel Supervisor dashboard gives supervisors real-time visibility: which agents are available/busy/offline, queue backlog per channel, work items in queue, and agent handle time. Supervisors can transfer work, intervene in escalations, and adjust capacity in real time.'),
  Q('Universal Containers wants customers to resolve issues via WhatsApp before being escalated to a human agent. What Salesforce solution addresses this?',
    ['A) Marketing Cloud MobileConnect SMS channel','B) Salesforce Messaging for In-App and Web (or WhatsApp Business messaging via a messaging partner) — routing WhatsApp messages through Omni-Channel to Einstein Bots for automated resolution, then to agents if needed','C) Experience Cloud chat widget embedded in WhatsApp','D) A custom WhatsApp integration built with Apex REST endpoints'],
    'B','Salesforce supports WhatsApp as a messaging channel via Messaging for In-App and Web (MIAW) with a Meta-approved messaging partner. Incoming WhatsApp messages enter Omni-Channel routing — served first by an Einstein Bot for self-service, then escalated to agents who see the full WhatsApp conversation in the Service Console.'),
],

'cpq-and-billing-consultant-accredited.html': [
  Q('What is the CPQ and Billing Consultant Accredited Professional credential designed to validate?',
    ['A) Ability to write custom Apex for CPQ','B) Advanced Salesforce CPQ and Billing configuration skills: complex product rules, price rules, quote templates, contract and subscription management, billing rules, payment processing, and revenue recognition setup','C) Basic CPQ product catalog configuration','D) Salesforce Revenue Cloud architecture design'],
    'B','CPQ & Billing AP validates end-to-end quote-to-cash configuration: CPQ product bundles, pricing waterfalls, approval processes, quote templates, amendment and renewal workflows, Billing rules (invoice generation), payment gateway integration, and revenue schedule management.'),
  Q('What is the "Pricing Waterfall" in Salesforce CPQ?',
    ['A) A visual chart showing pricing trends over time','B) The sequential application of pricing components to arrive at the final net price: List Price → Additional Discount → Partner Discount → Contract Price → Net Price — each component applied in a defined order','C) A CPQ report showing price changes across product versions','D) A Flow that evaluates multiple pricing conditions'],
    'B','CPQ\'s pricing waterfall defines the order in which price adjustments are applied. Understanding the waterfall (and which field stores each intermediate price) is essential for CPQ configuration — e.g., a Partner Discount applies after the standard discount, before special price rules.'),
  Q('What is a "Price Action" in Salesforce CPQ?',
    ['A) A trigger that initiates a price change on a product','B) A component of a Price Rule that specifies what to do when the rule\'s conditions are met: set a field value (price, discount %, amount) on the Quote Line to the result of a Price Action calculation','C) A workflow action triggered by a price approval','D) A user action to manually change a price in the quote editor'],
    'B','Price Actions define the output of a Price Rule: when conditions are true, set the Unit Price to X, or set the Additional Discount to Y%, or set the Net Price to Z. Price Actions use Source variables (constants, lookups, totals) to calculate the target value.'),
  Q('What is a "Quote Template" in Salesforce CPQ used for?',
    ['A) A template for creating new CPQ Quote records quickly','B) A configurable document template that defines the layout and content of the CPQ-generated Quote PDF — including columns, sections, company branding, signature blocks, and which fields appear — for customer-facing proposals','C) A template for configuring CPQ approval processes','D) A template email for sending the quote to the customer'],
    'B','Quote Templates control the appearance of the CPQ Quote PDF document: header/footer branding, which line item columns show, line item grouping by product family, summary sections, terms and conditions, and signature block. Multiple templates can be created for different sales scenarios.'),
  Q('What is "Order Product Amendment" in Salesforce CPQ and Billing?',
    ['A) Correcting a typo in an Order Product description','B) Creating a change order mid-term to modify an existing active subscription: upgrading product tier, adding users, reducing quantity — generating prorated charges/credits and updating the underlying Contract and Subscriptions','C) Amending a CPQ Price Book entry for a product','D) Adding new products to a completed Order after activation'],
    'B','Amendment Orders in CPQ allow mid-term subscription changes. When a rep creates an amendment, CPQ: loads current subscriptions from the Contract, calculates prorated credits for removed/reduced products and charges for added/upgraded products, and creates a new Order reflecting the net changes.'),
  Q('What is a "Billing Rule" in Salesforce Billing?',
    ['A) A validation rule preventing invalid invoice amounts','B) A configuration defining when and how invoices are generated for an Order Product: the billing frequency (monthly, annual), billing cycle (anniversary, evergreen), and timing relative to service delivery (advance vs arrears)','C) A rule governing payment terms for customer invoices','D) A rule controlling which products appear on invoices'],
    'B','Billing Rules in Salesforce Billing define the invoice generation trigger (on Order activation, on a billing date schedule), frequency (monthly, annual), and timing (advance billing vs arrears). Different products on the same Order can have different Billing Rules applied via their Order Products.'),
],

'salesforce-heroku-developer-accredited.html': [
  Q('What is Heroku and why is it relevant to Salesforce developers?',
    ['A) A Salesforce subsidiary for hosting Salesforce metadata','B) A cloud application platform (PaaS) owned by Salesforce that runs Node.js, Ruby, Python, Java, and other language apps — used by Salesforce developers for server-side logic, APIs, and background processing that extends beyond Apex capabilities','C) A Heroku-specific CRM alternative to Salesforce','D) A code deployment tool for Salesforce DX'],
    'B','Heroku is Salesforce\'s PaaS for running traditional web apps and APIs. Salesforce developers use Heroku when they need: complex server logic in non-Apex languages, long-running processes (no 10-second Apex limit), heavy compute, or third-party library/framework usage.'),
  Q('What is "Heroku Connect" and why is it used?',
    ['A) A tool for connecting two Heroku apps together','B) A data sync service that provides bi-directional synchronisation between Heroku\'s PostgreSQL database and Salesforce objects — enabling Heroku apps to read/write Salesforce data without continuous API calls','C) A Salesforce connector for Heroku log monitoring','D) A marketplace for Heroku add-ons related to Salesforce'],
    'B','Heroku Connect maps Salesforce objects to PostgreSQL tables. Changes in Salesforce sync to Postgres; changes in Postgres sync to Salesforce. Heroku apps query Postgres (fast, no API limits) and Heroku Connect handles the Salesforce sync asynchronously.'),
  Q('What is a "Dyno" in Heroku?',
    ['A) A Heroku database table partition','B) The containerised unit of compute in Heroku — each dyno runs an instance of your application process. Scaling an app means adding more dynos; each dyno has its own memory/CPU allocation and runs independently.','C) A Heroku scheduled task configuration','D) A Heroku deployment environment (staging, production)'],
    'B','Dynos are Heroku\'s lightweight containers running application processes. Heroku apps can scale horizontally by running multiple dynos of the same process type. Common process types: web (HTTP server), worker (background jobs), clock (schedulers).'),
  Q('What is the "Heroku Postgres" add-on used for in Salesforce-connected applications?',
    ['A) A read replica of the Salesforce database','B) Heroku\'s managed PostgreSQL database service — the primary persistence layer for Heroku apps, commonly used with Heroku Connect to store a sync\'d copy of Salesforce data for high-performance queries by Heroku applications','C) A tool for importing Salesforce reports into PostgreSQL','D) A replacement for Salesforce Big Objects in Heroku environments'],
    'B','Heroku Postgres is a managed PostgreSQL service. In Salesforce architectures, it is often paired with Heroku Connect for a "data sync" pattern: Salesforce data is replicated to Postgres, enabling Heroku apps to query millions of records without Salesforce API limits.'),
  Q('When would a Salesforce developer choose Heroku over Apex for implementing business logic?',
    ['A) Always — Heroku is more powerful than Apex in all cases','B) When the logic requires: long-running processes (>10s), non-Apex languages/libraries, heavy compute, third-party AI/ML frameworks, or when the app needs to scale independently of Salesforce governor limits','C) When the org has reached Apex code coverage requirements','D) When the project uses Lightning Web Components'],
    'B','Use Heroku when: processing exceeds Apex\'s 10-second CPU limit, you need Python/R for ML, you need Node.js for real-time WebSocket apps, you need to use npm packages unavailable in Apex, or you need elastically scalable compute independent of Salesforce infrastructure.'),
  Q('What is the "Heroku Platform API" used for in a Salesforce developer context?',
    ['A) Querying Salesforce data from a Heroku app','B) Programmatically managing Heroku infrastructure: deploying apps, scaling dynos, managing environment variables, and configuring add-ons — enabling CI/CD automation of Heroku app lifecycle management','C) The API for connecting Heroku to Marketing Cloud','D) A REST API for reading Heroku log data'],
    'B','The Heroku Platform API enables DevOps automation: programmatic deployment (via GitHub Actions or Jenkins), dyno scaling, config var management, and add-on provisioning. This integrates Heroku lifecycle management into CI/CD pipelines alongside Salesforce DX deployments.'),
],

'order-management-administrator.html': [
  Q('What is Salesforce Order Management (OMS) designed for?',
    ['A) Managing internal Salesforce procurement orders','B) An end-to-end order lifecycle management system: capturing orders (from B2C/B2B Commerce or external channels), orchestrating fulfilment (routing to warehouses, drop-ship), processing returns/refunds, and tracking order status in a unified platform','C) A CPQ order creation tool','D) A Salesforce ERP for inventory management'],
    'B','Salesforce OMS handles the post-checkout order journey: order ingestion (from Commerce Cloud, POS, or external channels), fulfilment orchestration (route to optimal fulfilment location), carrier integration (shipping label generation), and returns/exchanges processing.'),
  Q('What is an "Order Summary" in Salesforce Order Management?',
    ['A) A PDF document summarising customer orders','B) The core OMS record representing a placed customer order — containing order total, line items (Order Product Summaries), fulfilment groups, payment summary, shipping details, and status tracking through the fulfilment lifecycle','C) A Salesforce report summarising monthly orders','D) A CPQ quote that has been accepted as an order'],
    'B','Order Summary is the central OMS object. It contains: order totals, Order Product Summaries (line items), one or more Fulfilment Orders (allocation to specific fulfilment locations), Payment Summary (payment method, authorisation), and status tracking from Placed to Shipped.'),
  Q('What is a "Fulfilment Order" in Salesforce Order Management?',
    ['A) An order placed with a supplier to fulfil a customer order','B) A subset of an Order Summary allocated to a specific fulfilment location (warehouse, store, drop-ship vendor) — containing the line items to be picked, packed, and shipped from that location','C) A shipping carrier label attached to the order','D) A return merchandise authorisation for a customer order'],
    'B','Fulfilment Orders represent the allocation of order lines to specific fulfilment locations. A single Order Summary may have multiple Fulfilment Orders if items ship from different locations (e.g., item A ships from warehouse; item B drop-ships from vendor).'),
  Q('What is the "Order Routing" capability in Salesforce Order Management?',
    ['A) Routing customer order enquiries to the correct service agent','B) The process of intelligently selecting the optimal fulfilment location for each order line based on inventory availability, proximity to the customer, shipping cost, and capacity — often configured as a "ship from store" or "distributed order management" workflow','C) Routing order approvals through an approval chain','D) Routing orders to the correct payment processor'],
    'B','Order Routing in OMS evaluates fulfilment location candidates against configurable rules: inventory availability, distance from delivery address, fulfilment capacity, and cost. The routing engine assigns each order line to the optimal location, creating Fulfilment Orders.'),
  Q('What is a "Return Order" in Salesforce Order Management?',
    ['A) A request to return a product to the supplier','B) The OMS record tracking a customer return — capturing returned items, return reason, condition, and driving the returns process: return label generation, disposition (restock, dispose, refurbish), and refund processing','C) An order that was cancelled before fulfilment','D) A duplicate order that was sent back to the customer'],
    'B','Return Orders in OMS manage the entire returns lifecycle: customer initiates return (via self-service or agent), return label generated, items received and inspected, disposition determined (restock vs disposition), and refund issued via Payment Gateway integration.'),
],

'order-management-developer-accredited.html': [
  Q('What is the Order Management Developer Accredited Professional credential focused on?',
    ['A) CPQ order management configuration','B) Customising Salesforce OMS via Apex (OrderSummary API, custom fulfilment logic), Flow (post-order automation), integration development (carrier APIs, WMS, ERP), and extending the OMS data model for complex fulfilment scenarios','C) Basic OMS admin configuration only','D) Building Commerce Cloud storefront checkout flows'],
    'B','OMS Developer AP validates: custom Apex for OMS workflows, OrderSummary and FulfilmentOrder Apex APIs, integrating external carrier/WMS/ERP systems, building custom routing logic via Apex or Flow, and extending OMS with platform events for event-driven fulfilment.'),
  Q('What is the "FulfilmentOrder" Apex API used for in OMS development?',
    ['A) Creating new fulfilment orders from an Apex batch job','B) Programmatically managing fulfilment order lifecycle: create, submit to fulfilment (activating for picking), cancel, and update product summaries — enabling custom fulfilment workflow logic beyond declarative configuration','C) An API for reading order data only — no write access','D) A REST API for WMS integration'],
    'B','The ConnectApi.FulfilmentOrder Apex class provides methods for fulfilment order lifecycle management: activateFulfilmentOrders() (submit for picking), cancelFulfilmentOrderItems() (partial cancel), and createFulfilmentOrder() — enabling Apex-driven custom fulfilment workflows.'),
  Q('How does Salesforce OMS integrate with external Warehouse Management Systems (WMS)?',
    ['A) OMS includes a built-in WMS — no external integration needed','B) Via Platform Events or outbound API calls: OMS publishes order details via Platform Events (or REST callouts) to the WMS when a Fulfilment Order is ready for picking; the WMS publishes back shipment confirmation events that OMS consumes to update order status','C) Only via batch file export from OMS to WMS nightly','D) Via Salesforce Connect External Objects reading WMS data'],
    'B','OMS-WMS integration is event-driven: when a Fulfilment Order is activated (ready to pick), OMS publishes a Platform Event or calls a REST API to the WMS with order details. The WMS fulfils the order and sends a confirmation (via Platform Event or REST POST) — OMS consumes this to update shipping status.'),
  Q('What is a "Product Summary" in the OMS data model?',
    ['A) A summary field on the Product2 record','B) An Order Product Summary record within an Order Summary that represents an individual line item: product, quantity ordered, quantity allocated, quantity shipped, price, and tax — tracking the lifecycle of each product in the order','C) A Salesforce report summarising product performance','D) A B2B Commerce product catalog summary'],
    'B','Order Product Summaries (OPS) track each line item in an Order Summary through the fulfilment lifecycle: originalQuantity (ordered) → allocatedQuantity → shippedQuantity → returnedQuantity. This granular tracking enables partial shipments, partial returns, and detailed order status reporting.'),
  Q('Universal Containers wants to automatically trigger a warehouse pick instruction when a Fulfilment Order is created. What is the recommended OMS development approach?',
    ['A) A nightly batch job checking for new Fulfilment Orders','B) An after-insert Record-Triggered Flow or Apex trigger on FulfilmentOrder that fires when a new Fulfilment Order with status "Allocated" is created, calling an external WMS API via a Named Credential to submit the pick instruction in real time','C) A Scheduled Apex job polling the WMS every 5 minutes','D) A manual process where an OMS admin exports and emails the pick list'],
    'B','Real-time warehouse integration: Record-Triggered Flow (or Apex trigger) on FulfilmentOrder insert/status change → External Service or Apex callout to WMS API via Named Credential → WMS receives pick instruction → WMS confirms via callback. This eliminates polling and provides real-time fulfilment initiation.'),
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

print(f'\nBatch 5 done. {updated} pages updated.')
