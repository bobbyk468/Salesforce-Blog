"""
Practice questions batch 2: Consultant + Admin/Specialist certs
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

'salesforce-certified-field-service.html': [
  Q('A dispatcher needs to automatically assign work orders to the nearest available technician with the required skill. What feature handles this?',
    ['A) Manual assignment from the Dispatch Console','B) Salesforce Scheduler automated booking','C) Field Service Optimization (Auto-Schedule) with resource skills and service territories configured','D) Case Assignment Rules'],
    'C','Field Service Optimization evaluates technician availability, skills, location, and priority to auto-assign work orders. The dispatcher sets optimization goals (minimize travel, maximize utilization) and the engine assigns optimally.'),
  Q('What is a "Service Territory" in Salesforce Field Service?',
    ['A) A custom report grouping field service cases by region','B) A geographic region that defines where service resources (technicians) operate, used to scope work orders and optimization','C) A territory used in Territory Management for sales','D) A Salesforce Maps polygon for routing'],
    'B','Service Territories are hierarchical geographic regions in Field Service. Work orders are scoped to territories; resources are assigned to territories. The optimization engine respects territory boundaries when scheduling.'),
  Q('What is a "Service Resource" in Field Service?',
    ['A) The equipment or parts used during a service call','B) A technician, dispatcher, or crew that can be assigned to work orders — linked to a User or a non-user resource record','C) A spare parts inventory item','D) A Field Service mobile app license'],
    'B','Service Resources represent people (technicians, crews) that can be assigned to service appointments. Each resource is linked to a User and has skills, availability hours, service territory memberships, and capacity settings.'),
  Q('Universal Containers field technicians need to complete a checklist and capture photos during a job. Which Field Service feature supports this?',
    ['A) Knowledge Articles embedded in the work order','B) Work Order Line Items with photo upload','C) Field Service Mobile App with Flows — guided work steps using Flow on mobile','D) Salesforce Files attached to the Case'],
    'C','Field Service Lightning Mobile App supports custom Flows as guided procedures. Technicians follow step-by-step instructions, capture signatures, photos, and complete checklists — all on the mobile device during the job.'),
  Q('What is a "Service Appointment" in Field Service?',
    ['A) A customer-facing appointment booking portal','B) The schedulable entity in Field Service that represents a specific time window assigned to a resource for completing a Work Order or Work Order Line Item','C) A Salesforce Calendar event linked to a Case','D) An appointment type in Health Cloud'],
    'B','Service Appointments are the scheduling objects in Field Service. Each Work Order or Work Order Line Item has one or more Service Appointments with a scheduled start/end time, assigned resource, and status (Scheduled, Dispatched, In Progress, Completed).'),
  Q('A field technician arrives on site and finds they need a part not on the work order. What Field Service capability lets them request a part from a mobile warehouse van?',
    ['A) Manually call the dispatcher','B) Product Requests — technicians can create parts requests from the Field Service Mobile App, triggering a transfer from a mobile inventory location','C) Chatter post to the Field Service group','D) Submit a Case escalation'],
    'B','Product Requests in Field Service allow technicians to request inventory items. These trigger product transfers from warehouses or mobile vans to the technician. Inventory is tracked through Product Consumed records on completion.'),
  Q('Universal Containers wants to track the time a technician spends on each work order for billing. What object captures this?',
    ['A) Case Comment with timestamps','B) Service Report','C) Time Sheet Line — part of Field Service Time Tracking, linked to Resource Absences or Service Appointments','D) Activity History on the Work Order'],
    'C','Field Service Time Tracking uses Time Sheets and Time Sheet Lines. Technicians log time against Service Appointments; Time Sheet Lines capture start/end times per task. These feed into billing and payroll.'),
  Q('What does the "Gantt chart" in the Field Service Dispatcher Console show?',
    ['A) Revenue by technician performance','B) A visual timeline of all service appointments assigned to resources within a territory for a selected time period — enabling drag-and-drop rescheduling','C) A geographic map of technician locations','D) A bar chart of work order completion rates'],
    'B','The Dispatcher Console Gantt is the primary scheduling UI. Dispatchers see all resources on the Y-axis and time on the X-axis. Appointments appear as draggable blocks; dispatchers can manually assign, move, and reschedule visually.'),
  Q('What is the purpose of "Crew Management" in Salesforce Field Service?',
    ['A) Managing the dispatcher team within Salesforce','B) Grouping multiple service resources into a named crew that can be assigned as a unit to a work order requiring multiple workers','C) A shift scheduling feature for call centre agents','D) An Omni-Channel routing pool for field agents'],
    'B','Crew Management lets you define crews (e.g., a two-person installation team). Crews can be assigned to service appointments as a single entity, with each crew member\'s schedule updated simultaneously.'),
  Q('What triggers the "Scheduling Policy" engine in Field Service?',
    ['A) Any record save on the Work Order object','B) When scheduling (manual or auto) is invoked — the Scheduling Policy defines goals and constraints (skill matching, SLAs, territory, travel time) used by the optimization engine','C) A nightly batch job that reschedules all appointments','D) A custom Apex trigger on the Service Appointment object'],
    'B','Scheduling Policies are rule sets that guide the optimization engine. They define work rules (skill requirements, time windows) and service objectives (minimize travel, maximize utilization). Policies are selected when running optimization.'),
  Q('Universal Containers needs to send customers an appointment reminder SMS 24 hours before a visit. What is the declarative solution?',
    ['A) A custom Apex @future method triggered by a Flow','B) A Flow with a Scheduled Path on the Service Appointment object, triggered 24 hours before Scheduled Start, using a Send SMS action or custom notification','C) A Workflow Rule that sends an email only','D) A Scheduled Apex class'],
    'B','Record-Triggered Flows with Scheduled Paths can fire at a configured time offset relative to a date field (e.g., 24 hours before Scheduled_Start__c). Combined with a custom SMS action (via a connected messaging provider), this creates the reminder.'),
  Q('What is a "Work Type" in Field Service?',
    ['A) A custom field categorising the type of issue on a Case','B) A template that defines default duration, skills required, and other standard attributes for a category of work — applied to Work Orders to pre-fill these settings','C) A record type on the Work Order object','D) A skill certification category for technicians'],
    'B','Work Types are templates for common work categories (e.g., "HVAC Maintenance", "Electrical Installation"). When a Work Type is applied to a Work Order, it pre-fills estimated duration, required skills, and work order line item templates.'),
  Q('How does Field Service handle "Contractor" resources who work for multiple companies?',
    ['A) Contractors must have a standard Salesforce user license','B) Contractors can be set up as Service Resources with a "Contractor" resource type, optionally linked to a User record, and assigned to service territories for the periods they work','C) Contractors are managed in a separate org','D) Contractors use the Customer Community license'],
    'B','Field Service supports contractor resources as non-employee service resources. They can be linked to a User account (for mobile app access) or managed as capacity-only resources assigned to territories during contracted periods.'),
  Q('Universal Containers wants all completed work order service reports to be automatically emailed to the customer. What is the recommended approach?',
    ['A) Train technicians to manually email the report','B) Use a Service Report template in Field Service; configure an after-save Flow on Service Appointment to generate and email the Service Report when Status changes to Completed','C) Use a Workflow Rule email alert','D) Use a scheduled batch Apex class to email reports nightly'],
    'B','Field Service includes Service Report templates that auto-generate PDF summaries of completed work (parts used, time, signature, notes). A Flow triggered on appointment completion generates and emails the report using the Send Email action.'),
  Q('What is the maximum distance radius that the optimization engine considers when auto-scheduling in Field Service?',
    ['A) Fixed at 50 miles','B) Determined by the Service Territory\'s boundary and the Scheduling Policy travel time constraints — not a fixed global limit','C) 100 km globally enforced by Salesforce','D) The distance is set per technician profile'],
    'B','The optimization engine respects service territory boundaries and the travel time constraints defined in the Scheduling Policy. There is no fixed global radius — the effective range is determined by how territories are defined and policy constraints.'),
],

'salesforce-certified-account-engagement.html': [
  Q('What is the primary purpose of Salesforce Account Engagement (formerly Pardot)?',
    ['A) Sending transactional emails from Salesforce CRM','B) B2B marketing automation — nurturing leads and prospects through automated email journeys, scoring, grading, and alignment with Sales Cloud','C) Social media management and scheduling','D) Customer support and case management automation'],
    'B','Account Engagement is Salesforce\'s B2B marketing automation platform. It automates lead nurturing via email journeys (Engagement Studio), scores prospects on behaviour, grades on fit, and syncs with Sales Cloud for seamless marketing-to-sales handoff.'),
  Q('What is the difference between a "Prospect Score" and a "Prospect Grade" in Account Engagement?',
    ['A) Score measures fit; Grade measures engagement','B) Score measures engagement (page views, email opens, form fills — how active); Grade measures fit (job title, company, industry — how ideal the prospect is)','C) Score is automatically calculated; Grade must be set manually','D) There is no difference — they are the same metric'],
    'B','Prospect Score = behaviour/interest (increases with every email open, page view, form fill). Prospect Grade = profile fit (A–F, based on criteria like title, company size, industry) — tells sales if this person is the right target.'),
  Q('What is "Engagement Studio" in Account Engagement?',
    ['A) A Salesforce Studio feature for building engagement metrics reports','B) Account Engagement\'s drip programme builder — a visual canvas for creating multi-step automated email journeys with conditional logic based on prospect actions','C) A tool for creating landing page A/B tests','D) A Community feature for engaging customers'],
    'B','Engagement Studio replaces the legacy Pardot Drip Programmes. It offers a visual canvas for building nurture journeys: send email → wait → check action (opened? clicked?) → branch → send different email — with delays and conditional paths.'),
  Q('Universal Containers wants a prospect to be automatically assigned to a sales rep when their score reaches 100 and grade is A. What handles this?',
    ['A) A Salesforce Assignment Rule on the Lead object','B) An Account Engagement Automation Rule that triggers "Assign to User" when Score = 100 AND Grade = A','C) A Workflow Rule on the Prospect object','D) A manual review process by the marketing team'],
    'B','Automation Rules in Account Engagement fire when prospects meet criteria (score, grade, activity, field values). The "Assign to User/Queue" action assigns the prospect and syncs the Lead/Contact assignment to Salesforce.'),
  Q('What is a "Completion Action" in Account Engagement?',
    ['A) An action that runs when an Engagement Studio programme completes','B) An action triggered immediately when a prospect takes a specific action (submits a form, clicks an email link, visits a page) — such as adding a tag, increasing score, or sending a notification','C) A final step in a nurture journey that closes the prospect record','D) An action triggered on deal closure in Salesforce'],
    'B','Completion Actions fire instantly when a prospect completes a specific interaction: form submit, email click/open, file download, page view. They execute actions like add tags, change score, notify users, or add to lists.'),
  Q('How does Account Engagement sync with Salesforce CRM?',
    ['A) Batch sync every 24 hours','B) Near-real-time bi-directional sync via the Salesforce-Account Engagement connector — prospects sync as Leads or Contacts in Salesforce; Salesforce field changes sync back to Account Engagement','C) One-way sync only — Salesforce to Account Engagement','D) Manual import/export via CSV'],
    'B','Account Engagement syncs with Salesforce in near real time (every few minutes). Prospects are mapped to Leads or Contacts. When a CRM rep updates a field in Salesforce, it syncs back to Account Engagement (based on sync rules for conflict resolution).'),
  Q('Universal Containers wants to track website visitor behaviour before form submission. Which Account Engagement feature enables this?',
    ['A) Web-to-Lead forms','B) Account Engagement tracking pixel (first-party cookie) — placed on all website pages, it anonymously tracks page views and links them to a prospect once they fill a form','C) Google Analytics integration only','D) Salesforce Web Analytics module'],
    'B','The Account Engagement tracking pixel (a JavaScript snippet) places a first-party cookie. Anonymous visitors are tracked with page view history. Once a prospect submits a form (identified), all their previous anonymous activity is retrospectively linked to their prospect record.'),
  Q('What is a "Dynamic List" in Account Engagement?',
    ['A) A manually maintained prospect list that admins update','B) An automatically maintained prospect list based on criteria — prospects are added and removed in real time as they meet or stop meeting the defined criteria','C) A list created from a Salesforce report','D) A list of prospects imported from a CSV file'],
    'B','Dynamic Lists automatically add/remove prospects based on criteria (field values, behaviour, tags). As prospect data changes, the list updates automatically — ideal for segments like "Prospects in the IT industry with Score > 50".'),
  Q('What is a "Form Handler" in Account Engagement?',
    ['A) An Account Engagement native form builder','B) A mechanism that allows Account Engagement to capture submissions from an existing third-party form (not an Account Engagement form) by mapping fields and submitting data to Account Engagement','C) A Salesforce Web-to-Lead HTML form','D) A Flow that processes form submissions'],
    'B','Form Handlers let you keep your existing website forms while still pushing submissions into Account Engagement as prospects. You embed a hidden action URL and map your form fields to Account Engagement fields.'),
  Q('Universal Containers wants to measure which email content generates the most pipeline. Which Account Engagement report provides this?',
    ['A) Email List Report showing open rates','B) Pipeline Report in Account Engagement showing how marketing interactions contributed to Opportunities — using Pardot Campaigns linked to Salesforce Opportunities via Campaign Member','C) Salesforce Dashboard showing lead source','D) An Engagement Studio funnel report'],
    'B','Account Engagement connects to Salesforce Opportunities via Campaign associations. Pipeline and Revenue reports in Account Engagement show the dollar value of Opportunities touched by specific marketing campaigns, emails, or programmes.'),
  Q('What does "Account Engagement Campaign" represent?',
    ['A) An email send to a list of prospects','B) A marketing initiative that groups related marketing activities (emails, forms, landing pages) and tracks the first-touch source for each prospect, attributing their conversion to that campaign','C) A Salesforce Campaign object with a linked email list','D) A campaign in Salesforce Marketing Cloud'],
    'B','Account Engagement Campaigns track the first-touch source for each prospect — which marketing initiative first brought them in. Campaigns are mapped to Salesforce Campaigns for unified reporting across marketing and sales.'),
  Q('What is the "Prospect Audit" in Account Engagement used for?',
    ['A) An annual data quality review','B) A detailed log of every activity a prospect has performed — page views, email opens, form submissions, clicks — enabling sales reps to see buying intent before calling','C) A security audit of prospect data access','D) An export of all prospect records for compliance'],
    'B','The Prospect Audit (Activity history) in Account Engagement gives a chronological view of every prospect interaction tracked by the system. Sales reps use this intel to tailor their outreach based on the prospect\'s demonstrated interests.'),
  Q('Which Account Engagement feature allows sending one-to-one personalised emails from a rep\'s email address?',
    ['A) Engagement Studio email sends','B) Account Engagement Engage — a Sales Cloud integration that lets reps send pre-approved, tracked email templates individually from their own email address','C) Salesforce Inbox templates','D) Marketing Cloud 1:1 email sends'],
    'B','Pardot Engage (Salesforce Engage) lets sales reps send pre-approved Account Engagement email templates directly from Salesforce or Gmail/Outlook. Activity is tracked in Account Engagement and Salesforce for both marketing and sales visibility.'),
  Q('What is the "B2B Marketing Analytics" app in Account Engagement?',
    ['A) A standalone reporting tool separate from Salesforce','B) A CRM Analytics (Einstein Analytics) app that provides advanced Account Engagement reporting including pipeline attribution, campaign performance, and lifecycle stage analysis in interactive dashboards','C) Google Analytics integration for B2B tracking','D) A Marketing Cloud reporting module'],
    'B','B2B Marketing Analytics is a pre-built CRM Analytics (Einstein Analytics) app for Account Engagement customers. It provides multi-touch attribution models, pipeline influence reports, and funnel analysis beyond what native Account Engagement reports offer.'),
  Q('Universal Containers wants to prevent marketing emails from sending to prospects who have not engaged in 12 months. What is the correct approach?',
    ['A) Manually review and delete inactive prospects monthly','B) Use an Automation Rule or Dynamic List to identify and suppress prospects with no email open/click in the last 12 months from active nurture lists or mark them Do Not Email','C) Use a Validation Rule on the Prospect object','D) Schedule a CSV export and delete inactive records'],
    'B','Re-engagement strategy: create a Dynamic List of prospects with last_activity < 12 months ago and no email engagement. Use an Automation Rule to either run a re-engagement sequence or mark Do Not Email to protect sender reputation.'),
],

'salesforce-certified-crm-analytics-and.html': [
  Q('What is SAQL (Salesforce Analytics Query Language) used for in CRM Analytics?',
    ['A) Querying Salesforce objects directly like SOQL','B) Writing custom queries in CRM Analytics dashboards and datasets — a stream-processing language for aggregating, filtering, and transforming data within the analytics engine','C) Defining machine learning model parameters','D) Building recipes in Data Prep'],
    'B','SAQL is the query language behind CRM Analytics lenses and dashboards. It operates on datasets (not Salesforce objects directly) and supports projections, filters, group-by aggregations, and foreachunique operations on the analytics engine.'),
  Q('What is a "Dataset" in CRM Analytics?',
    ['A) A Salesforce report saved as a dataset','B) A compressed, columnar data store in the CRM Analytics engine, loaded from Salesforce objects or external sources via Recipes or Dataflows, optimised for fast analytical queries','C) A CSV file uploaded to Salesforce Files','D) A snapshot of a Salesforce report for historical comparison'],
    'B','Datasets are the core data containers in CRM Analytics. They store pre-processed, compressed data columnarised for fast aggregation. Dashboards query datasets (not live Salesforce objects) via SAQL, enabling sub-second responses on millions of rows.'),
  Q('What is the difference between a "Dataflow" and a "Recipe" in CRM Analytics?',
    ['A) Dataflows are for real-time data; Recipes are for batch processing','B) Recipes are the modern visual data prep tool (successor to Dataflows) with more transformations, incremental loading, and a drag-and-drop UI; Dataflows are the legacy JSON-based ETL','C) Dataflows handle Salesforce data; Recipes handle external data','D) There is no difference — they are interchangeable'],
    'B','Recipes (Data Prep) is the modern, visual replacement for Dataflows. Recipes support more transformations, incremental data loading (load only new/changed records), and a node-based visual UI. Dataflows use JSON configuration and have been largely superseded by Recipes.'),
  Q('Universal Containers wants to predict which opportunities are likely to close this quarter using CRM Analytics. Which feature enables this?',
    ['A) SAQL predictive functions','B) Einstein Discovery — CRM Analytics\'s built-in predictive ML that analyses historical data, surfaces predictions (e.g., deal score), and explains key drivers','C) Salesforce Forecasting module','D) A custom Apex ML integration'],
    'B','Einstein Discovery (integrated into CRM Analytics) trains statistical models on historical Salesforce data, deploys predictions on records (e.g., Opportunity win probability), and provides "story" explanations of which factors most influence the outcome.'),
  Q('What is a "Lens" in CRM Analytics?',
    ['A) A filter applied to a dashboard','B) A single visualization (chart, table, scatter plot, etc.) created by querying a dataset — the building block for assembling dashboards','C) A saved view of a Salesforce report','D) A CRM Analytics user permission set'],
    'B','Lenses are individual analytics visualisations tied to a specific dataset query. They can be saved, shared, and assembled into dashboards. A lens includes the SAQL query, chart type, grouping, measures, and filters.'),
  Q('How does CRM Analytics handle data security — ensuring users only see data they are authorised to see?',
    ['A) CRM Analytics has no security — all users see all data','B) Via Security Predicates (row-level filters on datasets that check user attributes) and Dataset Row-Level Security policies that enforce Salesforce sharing rules','C) By creating separate datasets for each user role','D) By restricting dashboard access only — all dataset data is visible'],
    'B','CRM Analytics row-level security uses Security Predicates (conditions like "\'Region\' == \\"$User.Region\\"") that filter dataset rows based on the running user\'s attributes. This matches the user\'s Salesforce access without replicating sharing rules into datasets.'),
  Q('Universal Containers wants to embed a CRM Analytics dashboard inside a Salesforce record page. What is the correct approach?',
    ['A) Use an iframe linking to the CRM Analytics URL','B) Add a CRM Analytics Dashboard component to the Lightning record page in Lightning App Builder — the dashboard filters to the record\'s context automatically via bindings','C) Create a separate Visualforce page hosting the dashboard','D) Export the dashboard as an image and embed it on the page layout'],
    'B','The CRM Analytics Dashboard LWC component (available in Lightning App Builder) embeds a dashboard directly on a record page. Context bindings (e.g., RecordId) filter the dashboard to show only data relevant to the current record.'),
  Q('What is an "Einstein Prediction" in the context of CRM Analytics (formerly Einstein Analytics)?',
    ['A) A pre-configured Salesforce forecast','B) A field on a Salesforce object (Lead, Opportunity, Case, etc.) that displays a predicted value (e.g., Win Probability, Churn Risk) computed by an Einstein Discovery model and writeback to the record','C) A chatbot prediction in Service Cloud','D) A Salesforce Flow that recommends next best actions'],
    'B','Einstein Predictions write ML-computed scores back to Salesforce object fields (via Einstein Prediction Builder or Einstein Discovery deployment). Reps see predictions inline on the record page in real time as a field value.'),
  Q('What is the purpose of the "XMD" (Extended Metadata) file in CRM Analytics?',
    ['A) A metadata file for Salesforce objects','B) Dataset-level metadata that defines display formatting, field labels, dimension/measure classifications, default chart types, and date formatting for CRM Analytics fields','C) An export format for CRM Analytics datasets','D) Security predicate configuration file'],
    'B','XMD files define how CRM Analytics displays dataset fields — labels, format strings, currency symbols, measure/dimension classification, and fiscal calendar settings. XMD is applied at the dataset level and affects all lenses/dashboards using it.'),
  Q('Universal Containers wants to refresh a CRM Analytics dataset hourly from Salesforce. What is the maximum refresh frequency for Salesforce data in CRM Analytics?',
    ['A) Once per day','B) Every hour using scheduled Recipe runs (available on Enterprise and above licences with sufficient compute capacity)','C) Every 15 minutes in real time','D) Only manual refresh is supported'],
    'B','CRM Analytics supports scheduled Recipe/Dataflow runs. The minimum schedule interval depends on license and available compute hours. Hourly refresh is achievable on Enterprise Analytics licences with sufficient compute allocation.'),
  Q('What is "Compare Tables" in CRM Analytics used for?',
    ['A) Comparing two different datasets','B) A visualisation that shows measures across multiple dimension values in a tabular format — similar to a pivot table — enabling easy comparison across categories','C) A tool for comparing a current dashboard to a previous version','D) An audit tool showing changes between dataset refreshes'],
    'B','Compare Tables in CRM Analytics are a lens type that shows aggregated values (measures) broken down across dimension values in rows and columns — like a pivot table. They enable at-a-glance comparison of performance across categories.'),
  Q('What does the "story" generated by Einstein Discovery communicate to a business user?',
    ['A) A narrative explanation of Salesforce release notes','B) A plain-language explanation of what factors most influence a metric (e.g., win rate), showing the relative impact of each factor and recommendations for improvement','C) A marketing campaign story for customer engagement','D) A written summary of the user\'s dashboard activity'],
    'B','Einstein Discovery "stories" explain the drivers of a business outcome in plain language: "Opportunities with a next step set are 35% more likely to close." They surface key correlations and recommendations without requiring data science expertise.'),
  Q('Universal Containers wants to create a KPI metric visible to field reps on a mobile device via the CRM Analytics mobile app. What is required?',
    ['A) CRM Analytics dashboards are not available on mobile','B) Build a mobile-optimised dashboard using the CRM Analytics Designer with responsive layouts, published to the Salesforce mobile app under the Analytics tab','C) Export the KPI to a Salesforce Report and view on mobile','D) Use a custom LWC on the mobile page layout instead'],
    'B','CRM Analytics dashboards are fully available on iOS and Android via the Salesforce mobile app. Designers can create mobile-optimised layouts in the Dashboard Designer — compact components, vertical stacking, and large tap targets for mobile use.'),
  Q('What is the "Query Mode" toggle in a CRM Analytics lens for?',
    ['A) Switching between Salesforce data and external data sources','B) Choosing between Live Query (direct SOQL against Salesforce objects, for real-time but slower queries) and dataset-based queries (fast, pre-processed, but with some latency)','C) Selecting between SAQL and SQL for query writing','D) Enabling AI-powered auto-query generation'],
    'B','CRM Analytics supports two query modes: dataset mode (pre-loaded, fast) and live mode (direct SOQL on Salesforce objects, real-time but slower). Live mode is useful for small datasets where real-time accuracy is critical over speed.'),
  Q('What is the "Dashboard Designer" in CRM Analytics used for?',
    ['A) Designing Salesforce Lightning page layouts','B) A drag-and-drop canvas for assembling CRM Analytics dashboards from lenses, charts, tables, numbers, filters, and widgets — with interactions and faceting configured visually','C) A tool for drawing ER diagrams of datasets','D) A report builder for Salesforce standard reports'],
    'B','Dashboard Designer is the CRM Analytics visual composition tool. Designers drag lenses and widgets onto a canvas, configure interactions (clicking a chart filters other charts — faceting), set dynamic filters, and apply styles without SAQL knowledge.'),
],

'salesforce-certified-data-cloud.html': [
  Q('What is the primary purpose of Salesforce Data Cloud?',
    ['A) A backup and archive solution for Salesforce data','B) A real-time customer data platform (CDP) that unifies data from multiple sources, creates a single customer profile, enables segmentation, and activates data across marketing and service channels','C) A data warehouse replacing Snowflake or BigQuery','D) A tool for migrating data between Salesforce orgs'],
    'B','Data Cloud is Salesforce\'s CDP (Customer Data Platform). It ingests data from multiple sources (CRM, web, mobile, offline), runs identity resolution to merge profiles, enables segment creation, and activates segments to Marketing Cloud, Salesforce CRM, and external ad platforms.'),
  Q('What is "Identity Resolution" in Salesforce Data Cloud?',
    ['A) A feature for resetting Salesforce user passwords','B) The process of matching and merging data records from multiple sources that represent the same real-world individual into a unified Individual profile using configurable match and reconciliation rules','C) A process for verifying email addresses in marketing lists','D) A customer support process for resolving identity disputes'],
    'B','Identity Resolution in Data Cloud uses match rules (email, phone, name+address combinations) to link data across sources. Reconciliation rules determine which source wins for each attribute. The result is a unified Individual and Contact Point profile.'),
  Q('What is a "Data Stream" in Salesforce Data Cloud?',
    ['A) A real-time data visualization stream','B) A configured ingestion pipeline that pulls data from a source (Salesforce CRM, Marketing Cloud, mobile SDK, S3, MuleSoft) into Data Cloud on a defined schedule or in real time','C) A streaming API for Salesforce Platform Events','D) A Salesforce Connect External Object for real-time queries'],
    'B','Data Streams are the ingestion mechanism in Data Cloud. You configure a Data Stream by selecting a source connector (Salesforce CRM, Marketing Cloud, Ingestion API, cloud storage) and mapping source fields to the Data Cloud data model.'),
  Q('What is a "Unified Individual" in Salesforce Data Cloud?',
    ['A) A Salesforce Contact record with all fields filled out','B) The resolved, merged customer profile in Data Cloud that combines data from all ingested sources after identity resolution — the single view of the customer','C) A Salesforce Person Account','D) A Marketing Cloud All Subscribers record'],
    'B','After identity resolution, Data Cloud creates Unified Individual records that merge attributes from multiple source profiles (Contact, Lead, anonymous web visitor). The Unified Individual is the "golden record" — the single customer view.'),
  Q('Universal Containers wants to build a segment of customers who purchased in the last 30 days but have not opened any marketing email. What Data Cloud feature is used?',
    ['A) Salesforce Report with a cross-filter','B) Segment Builder in Data Cloud — drag-and-drop interface using unified profile attributes and calculated insights to define the segment criteria','C) A Marketing Cloud Smart Capture form','D) An Account Engagement Automation Rule'],
    'B','Segment Builder lets marketers define audiences using any unified profile attribute, calculated insight, or related data from the data lake. Segments auto-refresh based on the defined refresh cadence, always reflecting the current qualifying population.'),
  Q('What is a "Calculated Insight" in Salesforce Data Cloud?',
    ['A) An Einstein Analytics prediction score','B) A custom metric computed over Data Cloud data using SQL and materialised back on the Unified Individual profile — e.g., total lifetime value, days since last purchase, engagement score','C) A real-time calculation in a Salesforce formula field','D) A calculated field in a CRM Analytics dataset'],
    'B','Calculated Insights run SQL against the Data Cloud data lake and materialise results (aggregated metrics, running totals, date differences) as attributes on the Unified Profile or related entities. They power segmentation and personalisation with custom business metrics.'),
  Q('Which Data Cloud feature enables sending a segment of customers to Facebook Ads as a Custom Audience?',
    ['A) Data Cloud Reports published to Chatter','B) Activation — configure an Activation Target (Facebook/Google/etc.) and create an Activation that maps segment members and attributes to the external ad platform','C) A Marketing Cloud Journey with a Facebook entry source','D) Salesforce Advertising Studio'],
    'B','Activations in Data Cloud take a segment and push it to an Activation Target — Marketing Cloud, Salesforce CRM, Amazon Ads, Facebook Ads, Google Ads, etc. The Activation maps unified profile attributes to the target system\'s expected fields.'),
  Q('What is the "Ingestion API" in Salesforce Data Cloud used for?',
    ['A) Reading data out of Data Cloud via REST','B) Pushing data INTO Data Cloud from any external system (custom apps, IoT, third-party databases) using a REST API — enabling real-time or near-real-time data ingestion without a pre-built connector','C) The API for running SOQL against the Data Cloud data lake','D) An API for activating segments'],
    'B','The Ingestion API is a REST endpoint that accepts batches of events or objects from any system. It\'s used when no pre-built Data Stream connector exists (custom apps, IoT devices, legacy systems). Data is ingested into a configured data stream and processed into the data lake.'),
  Q('What is the "Data Lake Object" concept in Salesforce Data Cloud?',
    ['A) A Salesforce object stored in an external data lake','B) The table structure in Data Cloud\'s built-in data lake where ingested data is stored after processing — mapped from Data Streams into a standard or custom schema','C) A Data Cloud equivalent of a Salesforce custom object','D) An External Object created via Salesforce Connect'],
    'B','Data Lake Objects (DLOs) are the table schema in Data Cloud\'s data lake. Each Data Stream maps to a DLO. Standard DLOs follow the Customer 360 Data Model (Individual, Contact Point Email, Unified Individual, etc.); custom DLOs hold non-standard data.'),
  Q('Universal Containers needs to use Data Cloud segments to personalise website content for known customers in real time. Which feature enables this?',
    ['A) Personalization through an Account Engagement landing page swap','B) Data Cloud for Marketing — activate segments to Marketing Cloud Personalization (formerly Interaction Studio) or use the Data Cloud Web SDK for real-time website personalisation','C) Salesforce Experience Cloud personalisation rules','D) A custom Apex REST API returning segment membership'],
    'B','Data Cloud segments can be activated to Marketing Cloud Personalization for web/app personalisation. The Data Cloud Web SDK also enables real-time event tracking and profile look-up on the website to serve personalised content based on segment membership.'),
  Q('What is "Related Attributes" in Salesforce Data Cloud Segment Builder?',
    ['A) Custom fields added to the Unified Individual object','B) The ability to filter segments based on data from related entities (e.g., purchase history, email engagement, service cases) that are associated with the Unified Individual via a defined relationship path','C) Attributes inherited from a parent segment','D) Custom fields copied from Salesforce CRM objects'],
    'B','Related Attributes allow segment criteria to span related Data Lake Objects. For example, "Individuals who have a related Order with Amount > $500 in the last 90 days" — the Order entity is related to the Individual via a path defined in the data model.'),
  Q('What does the "Contact Point" data model in Salesforce Data Cloud represent?',
    ['A) A geographic location where customers are contacted','B) A specific channel identifier for an individual — e.g., Contact Point Email (email address), Contact Point Phone (phone number), Contact Point Address (postal address)','C) A Salesforce Contact record','D) A Salesforce Contact point of escalation'],
    'B','Contact Points are the channel-specific identifiers linked to a Unified Individual. They represent how a customer can be reached across channels (email, phone, postal) and are the key matching fields used during identity resolution.'),
  Q('Universal Containers has millions of records ingesting into Data Cloud from multiple sources. How does Data Cloud handle performance for large-scale ingestion?',
    ['A) Data Cloud requires data to be pre-aggregated before ingestion','B) Data Cloud is built on Hyperforce infrastructure with a columnar, massively parallel processing engine that scales horizontally — no manual partitioning or index management needed','C) Data Cloud performance degrades proportionally with volume','D) Data Cloud caps ingestion at 10 million records per month'],
    'B','Data Cloud is built for massive scale on Hyperforce. Its underlying engine processes billions of rows using parallel processing. The platform manages partitioning, indexing, and compute scaling transparently — customers don\'t manage infrastructure.'),
  Q('What is the Data Cloud "Profile API" used for?',
    ['A) Managing Data Cloud user profiles','B) A REST API that allows external systems to look up a real-time, unified customer profile (Unified Individual with all contact points, attributes, and calculated insights) by identity resolution key','C) An API for creating new Data Cloud segments via code','D) An API for activating Data Cloud segments to ad platforms'],
    'B','The Profile API provides real-time customer profile look-up from external applications (mobile apps, websites, call centre CTI) — enabling real-time personalisation decisions based on the unified customer data in Data Cloud.'),
  Q('What is the role of the "Data Model" tab in Salesforce Data Cloud setup?',
    ['A) Building Salesforce object relationships','B) Defining how Data Stream fields (raw ingested data) are mapped to standard Data Cloud objects (Individual, Contact Point, Engagement, etc.) and establishing relationship paths between entities','C) Creating custom objects for Salesforce CRM','D) Configuring Data Cloud security predicates'],
    'B','The Data Model tab shows the data lake schema and lets admins map fields from Data Lake Objects to standard Customer 360 data model entities (like mapping a "customer_email" field to the Contact Point Email object). Proper mapping is critical for identity resolution and segmentation.'),
],

'salesforce-certified-revenue-cloud.html': [
  Q('What is Salesforce Revenue Cloud and what products does it combine?',
    ['A) A billing add-on for Salesforce CRM','B) An end-to-end revenue lifecycle management suite combining Salesforce CPQ (Configure Price Quote), Salesforce Billing, and Revenue Recognition into a unified platform built on Salesforce CRM','C) A financial services analytics product','D) A standalone ERP for revenue management'],
    'B','Revenue Cloud covers the entire quote-to-cash process: CPQ for configuring and pricing products, Billing for invoicing and payment collection, and Revenue Recognition for accounting compliance — all natively on the Salesforce platform.'),
  Q('What is the purpose of a "Price Rule" in Salesforce CPQ (within Revenue Cloud)?',
    ['A) Setting a fixed list price for a product','B) A conditional pricing logic rule that adjusts the price on a Quote Line based on selected configuration (attributes, quantities, other products in the quote)','C) A Validation Rule that prevents invalid price entry','D) An approval workflow triggered when a discount exceeds a threshold'],
    'B','Price Rules in CPQ evaluate conditions and inject calculated prices into Quote Line fields. They run automatically during quoting to implement volume discounts, bundle pricing, cross-product discounts, or any conditional price logic without code.'),
  Q('What is a "Price Book" vs a "Discount Schedule" in Salesforce CPQ?',
    ['A) They are the same thing with different names','B) Price Books define the list price for products; Discount Schedules define tiered discounts based on quantity, automatically reducing the price as quantity increases','C) Discount Schedules replace Price Books in CPQ','D) Price Books apply to standard products; Discount Schedules apply to subscription products only'],
    'B','Price Books set the starting unit price. Discount Schedules (CPQ-specific) define quantity-based tiered discounts: e.g., 0-10 units = 0% discount, 11-50 units = 10% discount. CPQ applies both to calculate the net price.'),
  Q('What is a "Bundle" in Salesforce CPQ and how does it differ from a standard product?',
    ['A) A bundle is a discounted multi-product set','B) A CPQ Bundle is a parent product (the bundle) containing child products (bundle components/options) that are configured together, priced as a package, and appear as one group on the quote line','C) A bundle is just a product with multiple variants','D) Bundles are only available in B2B Commerce'],
    'B','CPQ Bundles structure complex product configurations. A parent bundle product contains required and optional components. The bundle is priced as a unit (with component prices optionally hidden or contributing to the total). Guided configuration helps reps select options.'),
  Q('What is the role of "Contract" and "Subscription" objects in Salesforce Billing (Revenue Cloud)?',
    ['A) Contracts are legal documents stored in Files; Subscriptions are tracked in Opportunities','B) When a CPQ Quote is accepted and contracted, it creates a Contract with Subscription records representing recurring products — the basis for renewal quoting and amendment orders','C) Contracts are only for Enterprise licence agreements','D) Subscriptions are managed in a separate ISV product'],
    'B','In CPQ/Revenue Cloud, contracted quotes create Contract records. Subscription products on the quote become Subscription records linked to the Contract, representing ongoing recurring revenue. These subscriptions drive renewal automation and amendment workflows.'),
  Q('Universal Containers wants automatic invoice generation when an order is activated. What Salesforce Billing feature handles this?',
    ['A) A Workflow Rule on the Order object','B) Billing Rules in Salesforce Billing — define when invoices are generated (on activation, on a billing date, on usage), automatically creating Invoice records and Invoice Lines','C) A custom Apex trigger on Order Activation','D) An Automation Tool configured in Revenue Cloud Setup'],
    'B','Billing Rules in Salesforce Billing define the billing trigger (activation, date-based, usage-based) and target dates for invoice generation. When the trigger fires, Billing automatically creates Invoice and Invoice Line records from Order Products.'),
  Q('What is "Revenue Recognition" in the context of Salesforce Revenue Cloud?',
    ['A) Marketing attribution for recognised revenue','B) The accounting process of allocating recognised revenue to correct periods according to ASC 606/IFRS 15 standards — Salesforce Revenue Cloud automates this with Revenue Schedules','C) A Salesforce forecast module for predicted revenue','D) The process of approving a large deal for recognition'],
    'B','Revenue Recognition ensures revenue is allocated to the correct accounting periods, not recognised in full at invoice. Revenue Cloud creates Revenue Schedules that spread recognition across contract terms in compliance with ASC 606 (US) and IFRS 15 (global).'),
  Q('What is a "Quote Line" in Salesforce CPQ?',
    ['A) A line item on a Salesforce Invoice','B) A record representing a specific product on a CPQ Quote — including quantity, unit price, discount, and net price — the building block of a quote','C) A row in the Salesforce price book','D) A subscription charge line in Billing'],
    'B','Quote Lines (SBQQ__QuoteLine__c) represent individual products on a CPQ Quote. Each Quote Line has product details, quantity, list price, discount, and net price. Bundle components also appear as Quote Lines grouped under the bundle.'),
  Q('Universal Containers offers monthly SaaS subscriptions. A customer wants to upgrade mid-month. How does CPQ handle proration?',
    ['A) CPQ does not support mid-term changes','B) CPQ calculates prorated charges automatically based on the remaining contract term — adding the prorated difference for the upgrade and crediting the old subscription for the unused period','C) A manual credit note must be issued outside Salesforce','D) The upgrade takes effect from the next renewal date only'],
    'B','CPQ handles amendments with built-in proration. When a rep creates an amendment order to upgrade a subscription, CPQ calculates the prorated additional charge for the remainder of the contract term and creates the corresponding order and invoice adjustments.'),
  Q('What is the "Approval Process" trigger threshold in Salesforce CPQ typically used for?',
    ['A) Triggering approval when a quote is sent to a customer','B) Triggering approval workflows when Quote-level or Quote Line-level discounts exceed configured thresholds — ensuring large discounts are reviewed by managers','C) Triggering approval for all quotes regardless of discount','D) Triggering approval when a bundle configuration is invalid'],
    'B','CPQ\'s approval conditions check discount percentages, net prices, or other fields. A Quote Line discount > 20% might require manager approval; >40% might require VP approval. Approval Chain rules define the hierarchy of required approvers.'),
  Q('What is an "Order" in Salesforce Revenue Cloud and how is it created from a CPQ Quote?',
    ['A) An Opportunity with a signed contract','B) When a CPQ Quote is approved and the customer accepts, the rep clicks "Order" — CPQ creates an Order and Order Products from the Quote Lines, initiating fulfilment and billing','C) An order created manually in Sales Cloud','D) A Work Order in Field Service'],
    'B','The CPQ "Order" button on an accepted Quote auto-creates an Order and Order Product records from all Quote Lines. The Order then flows to Salesforce Billing (for invoice generation) and to provisioning/fulfilment systems.'),
  Q('What is "CPQ Twin Fields" feature used for?',
    ['A) Duplicating products in the price book','B) Synchronising field values between Quote Fields and Order Fields — when a CPQ Quote is converted to an Order, Twin Field mappings copy values from Quote Line fields to Order Product fields','C) Creating two versions of a quote for comparison','D) Linking two products that must always be sold together'],
    'B','Twin Fields map CPQ-specific Quote Line fields (SBQQ__*) to standard Order Product fields. This ensures custom configuration data captured during quoting is preserved on the resulting Order Products for downstream billing and fulfilment.'),
  Q('Universal Containers wants to prevent a CPQ Quote from being submitted if required products are missing from the configuration. What is the correct approach?',
    ['A) A Validation Rule on the Quote Line object','B) A CPQ Product Rule — specifically a "Validation" type rule that blocks save/submit if defined criteria (missing required components, incompatible options) are not met','C) An Approval Process with a validation step','D) A custom Apex trigger on Quote object insertion'],
    'B','CPQ Product Rules include Validation rules that check quote configuration on save or submit. A Validation rule with a configured error condition blocks the quote progression and displays an error message to the rep.'),
  Q('What is "Evergreen Subscription" handling in Salesforce CPQ?',
    ['A) A subscription that renews automatically without a fixed end date — managed in CPQ as a subscription with no end date, billed on a rolling monthly or annual basis','B) A subscription tied to environmental/sustainability products','C) A subscription that cannot be cancelled','D) A legacy CPQ subscription model replaced in Revenue Cloud'],
    'A','Evergreen (or auto-renewing) subscriptions have no fixed end date — they continue until cancelled. CPQ supports evergreen subscriptions with co-termination options and amendment management without a hard expiry.'),
  Q('Which Salesforce Billing feature enables payment processing from within Salesforce?',
    ['A) Salesforce Pay','B) Payment Gateway integration — Salesforce Billing connects to payment gateways (Stripe, Cybersource, Adyen) via a gateway adapter to process credit card, ACH, and other payments on Invoice records','C) PayPal integration via a custom LWC','D) Billing does not support payment processing — invoices are handled externally'],
    'B','Salesforce Billing integrates with payment gateways via adapters. Payment runs process outstanding invoices, charge the customer\'s payment method on file, and create Payment records linked to Invoices. The gateway adapter handles the actual transaction.'),
],

'salesforce-certified-marketing-cloud.html': [
  Q('What is the purpose of "Journey Builder" in Marketing Cloud?',
    ['A) Building email templates with drag-and-drop','B) An automated, multi-channel customer journey orchestration tool that moves contacts through a personalised path (email, SMS, push, ads) based on their behaviour and attributes','C) A tool for planning marketing campaign calendars','D) A reporting tool for measuring campaign ROI'],
    'B','Journey Builder orchestrates multi-step, multi-channel customer journeys. Contacts enter via a trigger (data extension, API, CloudPage), and Journey Builder routes them through activities (emails, waits, decision splits, updates) based on their actions.'),
  Q('What is an "Entry Source" in Journey Builder?',
    ['A) The first email in a journey sequence','B) The mechanism that adds contacts to a Journey — options include Data Extension, API Event, Salesforce Data (CRM), Audience, CloudPage, and Inbound Chat event','C) The source database for Journey reporting','D) A Marketing Cloud Business Unit that initiates journeys'],
    'B','Entry Sources define how contacts enter a Journey. Common sources: Data Extension (batch), API Event (real-time), Salesforce Data (CRM records), Inbound Interaction (web action). Each contact enters once or can re-enter based on re-entry settings.'),
  Q('What is "Content Builder" in Salesforce Marketing Cloud?',
    ['A) A tool for building Salesforce website content','B) Marketing Cloud\'s centralised content management and email/SMS/push content creation tool with a drag-and-drop block editor, asset library, and template management','C) A content recommendation engine','D) A tool for creating printed marketing materials'],
    'B','Content Builder is Marketing Cloud\'s modern content creation hub. It offers a block-based email builder, asset library (images, documents), content blocks for reuse, and template management — replacing the legacy Classic Email Studio.'),
  Q('What is a "Transactional Journey" in Marketing Cloud?',
    ['A) A journey that sends transactional emails like order confirmations and shipping notifications in near real time via the Transactional Messaging API entry source','B) A journey designed for financial transactions','C) A journey that moves contacts through purchase stages','D) A weekly batch send to a full subscriber list'],
    'A','Transactional Journeys (using the Transactional Sending API entry source) are designed for high-priority, real-time individual sends like order confirmations, password resets, and shipping notifications — optimised for immediate delivery.'),
  Q('What is the "Audience Builder" (Contact Builder) in Marketing Cloud?',
    ['A) A social media audience builder for Facebook Ads','B) A tool for defining subscriber lists and audience segments; Contact Builder specifically manages the Marketing Cloud contact data model — linking subscriber data across multiple Data Extensions','C) An email list import tool','D) A tool for A/B testing audience segments'],
    'B','Contact Builder (now unified into Audience Builder) manages the Marketing Cloud data model — defining relationships between Data Extensions that represent different aspects of a contact (purchases, preferences, browsing) for unified profile building.'),
  Q('Universal Containers uses Marketing Cloud and Salesforce CRM. Which feature synchronises Salesforce Campaigns to Marketing Cloud for sending?',
    ['A) Marketing Cloud Connect — the native integration that syncs Salesforce Leads, Contacts, Campaigns, and Reports to Marketing Cloud as sendable data','B) Data Loader import from Salesforce to Marketing Cloud','C) Salesforce Sharing Rules applied to Marketing Cloud','D) Marketing Cloud API callout to Salesforce CRM'],
    'A','Marketing Cloud Connect is the native integration bridge. It syncs Salesforce Campaigns to Marketing Cloud as filtered subscriber lists, enables triggered sends from CRM journeys, and surfaces Marketing Cloud tracking data back in Salesforce records.'),
  Q('What is the difference between "All Subscribers" and a "Subscriber List" in Marketing Cloud?',
    ['A) No difference — all subscribers are in a subscriber list','B) All Subscribers is the master repository of all Marketing Cloud subscriber records (at the account or BU level); Subscriber Lists are subsets/groups used to target specific audiences for sends','C) Subscriber Lists can only be imported; All Subscribers is populated automatically','D) All Subscribers is for email; Subscriber Lists are for SMS'],
    'B','All Subscribers is the global contact record repository — every subscriber the account has ever had. Subscriber Lists are curated groups within All Subscribers. Sends can target either, but All Subscribers is not typically used directly for sends.'),
  Q('What is Marketing Cloud\'s "Automation Studio" best suited for?',
    ['A) Real-time, 1:1 triggered email journeys','B) Scheduled batch marketing operations: SQL queries, file imports/exports, email sends to static lists, data management tasks — all orchestrated in a linear activity sequence on a schedule','C) A/B testing and send time optimization','D) Building multi-channel customer journeys with decision splits'],
    'B','Automation Studio runs scheduled or triggered batch processes: SQL Query Activities (segment DEs), File Transfer Activities (import/export), Send Activities, Data Extension Activities. Best for nightly data refresh, batch segmentation, and scheduled sends.'),
  Q('What is a "Suppression List" used for in Marketing Cloud Email Studio?',
    ['A) A list of emails pending approval for send','B) A list of subscribers or email addresses excluded from a send even if they appear in the target audience — preventing messages to unsubscribes, complaints, or specific exclusion groups','C) A spam filter for inbound emails','D) A list of blocked domain names'],
    'B','Suppression Lists are applied to sends to exclude matching subscribers regardless of their presence in the send audience. Use cases: unsubscribes from other lists, internal addresses, confirmed complainers, or customer-specific exclusion lists.'),
  Q('What is the "Preference Centre" in Marketing Cloud?',
    ['A) Marketing Cloud\'s admin settings page','B) A subscriber-facing web page (typically a CloudPage) where subscribers manage their own communication preferences — opting in/out of specific email types or frequency','C) A preference setting for Marketing Cloud Admin users','D) A Salesforce Setup preference page for Marketing Cloud config'],
    'B','Preference Centres give subscribers control over their communication preferences. Built on CloudPages, they update subscriber attributes or list membership in Marketing Cloud based on subscriber choices — reducing unsubscribes by offering granular opt-down options.'),
  Q('What is "Send Throttling" or "Send Splitting" in Marketing Cloud?',
    ['A) Sending to a random 10% sample for A/B testing','B) Spreading a large send over time (e.g., 100,000 emails per hour) to avoid overwhelming a receiving mail server or a website linked in the email — protecting sender reputation and site load','C) Splitting a send between two Business Units','D) Limiting the number of emails per subscriber per day'],
    'B','Send Throttling controls the rate at which emails are sent from Marketing Cloud. This protects both the recipient mail server from being flagged as spam and any linked website from a traffic spike if millions of emails link to the same page.'),
  Q('Universal Containers wants to personalise email subject lines with each recipient\'s first name from a Data Extension. What is the correct syntax?',
    ['A) {{FirstName}}','B) %%FirstName%% (AMPscript substitution strings for Subject lines) or %%=v(@firstName)=%% for a variable','C) [FirstName] (merge field format)','D) #FirstName# (Marketing Cloud personalisation string)'],
    'B','AMPscript personalisation strings use the %%FieldName%% syntax in subject lines and preheader text. In the email body, full AMPscript (SET @var = AttributeValue("FirstName"); %%=v(@var)=%%) provides more flexibility.'),
  Q('What is the "Einstein Send Time Optimization" feature in Marketing Cloud?',
    ['A) A feature that delays sends to avoid peak server load times','B) An AI-powered feature that predicts the optimal time to send to each individual subscriber to maximise open rates, based on their historical engagement patterns','C) A scheduling tool for the best global time zone send times','D) A tool that optimises email loading time and code efficiency'],
    'B','Einstein Send Time Optimization (STO) uses machine learning to predict when each subscriber is most likely to engage with email. Each recipient gets the email at their personalised optimal time within a configured delivery window.'),
  Q('What is "Multi-Org" account structure in Marketing Cloud?',
    ['A) A way to manage multiple Salesforce CRM orgs in Marketing Cloud','B) A single Marketing Cloud parent account with multiple child Business Units — enabling enterprise organisations to segment data, users, and sends by brand, region, or business line','C) Multiple Marketing Cloud accounts under one billing agreement','D) A feature for merging multiple Marketing Cloud accounts'],
    'B','Marketing Cloud Enterprise 2.0 accounts use a parent account with multiple Business Units (BUs). Each BU operates with its own subscribers, data, sends, and users. The parent account provides top-level governance, shared content, and cross-BU reporting.'),
],

'salesforce-certified-slack-consultant.html': [
  Q('What is the primary role of a Salesforce Slack Consultant?',
    ['A) Building Slack bots using Python','B) Designing and implementing Slack as a digital HQ — integrating Slack with Salesforce CRM, configuring channels, workflows, and governance for enterprise adoption','C) Managing Slack\'s infrastructure and server administration','D) Creating Slack marketing campaigns'],
    'B','The Slack Consultant role focuses on Salesforce-Slack integration (CRM notifications, record updates from Slack), enterprise Slack governance (workspace structure, user provisioning, SSO), and adoption strategy.'),
  Q('What is "Slack Connect" in Salesforce Slack?',
    ['A) The integration between Slack and Salesforce CRM','B) A feature that allows Slack channels to be shared between different companies\' Slack workspaces — enabling collaboration with external partners and customers without email','C) A Slack API for connecting to external databases','D) A Salesforce App for monitoring Slack usage'],
    'B','Slack Connect enables multi-company channels where employees from different organisations share a single channel. This replaces email chains for vendor, partner, and customer collaboration — all within the Slack workspace with full compliance controls.'),
  Q('What is a "Workflow" in Slack (Workflow Builder)?',
    ['A) A Salesforce Flow triggered from a Slack message','B) A no-code automation in Slack that triggers on specific events (emoji reaction, message in channel, shortcut) and executes steps (send message, open form, call a webhook) — without writing code','C) A Slack API webhook configuration','D) A Jira workflow integrated into Slack'],
    'B','Workflow Builder is Slack\'s no-code automation tool. It triggers on Slack events (new channel member, emoji, shortcut) and runs steps: send a message, post a form, call an external webhook. No Slack API coding required.'),
  Q('Universal Containers wants Salesforce Opportunity stage changes to automatically notify the Slack deal channel. What is the correct Salesforce-Slack integration approach?',
    ['A) A custom Slack bot written in Node.js','B) Salesforce Flow with a "Post to Slack" action (using the Salesforce for Slack integration) that triggers on Opportunity stage change and sends a formatted message to the configured channel','C) A Workflow Rule email alert forwarded to a Slack email integration','D) Slack\'s incoming webhook configured manually'],
    'B','The Salesforce for Slack integration includes Flow actions for posting Slack messages. A Record-Triggered Flow on Opportunity (when StageName changes) can use the "Send Slack Message" Flow action to notify the deal channel in real time.'),
  Q('What is the "Salesforce for Slack" app and what does it enable?',
    ['A) A Slack-themed Salesforce UI skin','B) The official Salesforce app installed in Slack that provides Salesforce record previews (unfurling), record creation/update from Slack, notifications from Salesforce, and Sales Cloud commands in Slack','C) A standalone app unrelated to Salesforce CRM','D) A Slack app for creating Salesforce reports'],
    'B','Salesforce for Slack bridges the two platforms: Salesforce links unfurl as rich previews in Slack, reps can update Salesforce records from Slack via modals, and Salesforce automations can send structured Slack messages with buttons.'),
  Q('What is a "Slack Channel" governance best practice for enterprise Salesforce implementations?',
    ['A) One channel for all company communication','B) Define a channel naming convention (e.g., deal-{opportunity-name}, proj-{project-name}), set default channels for new members, archive inactive channels, and use channel types (public/private/shared) appropriately','C) Allow employees to create any channels freely without restrictions','D) Restrict all channels to managers only'],
    'B','Enterprise Slack governance requires naming conventions for discoverability, clear guidelines on public vs private channels, default channels for onboarding, and regular channel hygiene (archiving inactive channels).'),
  Q('What is the "Slack Enterprise Grid" deployment model?',
    ['A) A premium Slack theme for enterprise customers','B) An Enterprise Grid organisation contains multiple workspaces under a central enterprise-level administration layer — enabling consistent policy enforcement, cross-workspace channels, and unified user management','C) A Slack server deployed on-premise','D) A Slack plan that includes unlimited app integrations'],
    'B','Enterprise Grid is Slack\'s largest deployment option. Multiple workspaces (e.g., one per division or region) sit under a shared Grid org. Admins manage SSO, data retention, app policies, and org-wide channels from the Grid admin layer.'),
  Q('Universal Containers needs Slack messages in a specific channel to be retained for 7 years for compliance. How is this configured?',
    ['A) Slack messages cannot be retained — they auto-delete after 90 days','B) Configure a Message Retention Policy in Slack Enterprise Admin for the specific channel, combined with a compliant Slack-connected archiving solution (e.g., Aware, Global Relay)','C) Use the Slack Export API to manually download messages monthly','D) Enable Slack Compliance Manager in Salesforce Setup'],
    'B','Slack supports configurable retention policies at workspace and channel level (Enterprise plan). For legal/compliance archiving beyond 7 years, integrate with a certified Slack DLP/archiving partner (Aware, Global Relay, Smarsh) via the Slack Compliance API.'),
  Q('What is "Slack Huddle" and how is it used in a Salesforce team context?',
    ['A) A Slack poll feature for team decisions','B) A lightweight audio (and optional video) conversation started directly in a Slack channel or DM — like a spontaneous voice call for quick collaboration without scheduling a meeting','C) A Salesforce meeting scheduling tool integrated with Slack','D) A group messaging feature for large channels'],
    'B','Huddles are Slack\'s real-time audio conversation feature. Teams in deal channels or project channels use Huddles for quick stand-ups, impromptu problem-solving, or sales call debrief — without leaving Slack or scheduling a Zoom meeting.'),
  Q('Universal Containers wants to use Slack to manage the approval process for large Salesforce quotes. What is the correct approach?',
    ['A) Build a custom Slack bot in Python to poll Salesforce for pending approvals','B) Use Salesforce Approval Process with a "Slack Notification" step, or configure a Salesforce Flow that posts an interactive approval request to Slack with Approve/Reject buttons using Block Kit actions','C) Email the approval request to a Slack channel email address','D) Slack cannot be integrated with Salesforce Approval Processes'],
    'B','Salesforce-Slack integration supports interactive messages with Block Kit buttons. An Approval Process notification can trigger a Flow that posts an interactive Slack message to the approver with Approve/Reject buttons that trigger back to Salesforce.'),
  Q('What is the "Slack App Directory" relevant to enterprise governance?',
    ['A) A list of all Slack users in the organisation','B) The marketplace of Slack app integrations; enterprise admins control which apps users can install via App Allowlisting/Blocklisting policies in Enterprise Admin to prevent shadow IT','C) A Salesforce AppExchange for Slack-specific apps','D) A directory of Slack channels sorted by topic'],
    'B','Enterprise Slack admins manage app governance via allowlisting (only pre-approved apps) or blocklisting (deny specific apps). This prevents employees from installing unapproved apps that may exfiltrate data or create compliance risks.'),
  Q('What is the difference between a "Public Channel," "Private Channel," and "Shared Channel" in Slack?',
    ['A) No difference — all channels are visible to all users','B) Public channels are visible/joinable by all workspace members; Private channels are invite-only and content is hidden from non-members; Shared channels (Slack Connect) are shared across different workspaces/companies','C) Private channels are only for admins; Shared channels are for API use only','D) Public channels are archived; Private channels are active'],
    'B','Three channel types: Public (discoverable and joinable by all), Private (invite-only, searchable only for members — content not visible to non-members), Shared (Slack Connect — spans multiple companies\' workspaces for external collaboration).'),
  Q('Universal Containers wants to build a Slack app that can update Salesforce records via interactive message buttons. What technology stack is used?',
    ['A) Salesforce Flows with standard Slack integration — no code required','B) A Slack app (hosted on Heroku or AWS) using the Slack SDK to handle button interactions, calling Salesforce REST API with an OAuth token to update records in response to user actions','C) A Salesforce Visualforce page embedded in Slack','D) Salesforce Canvas apps displayed inside Slack'],
    'B','Custom Slack apps with interactive components require a server-side app (Node.js/Python with Slack Bolt SDK) that handles Slack\'s event payloads (button clicks send an HTTP POST to your app\'s endpoint), then calls Salesforce REST API to perform the action.'),
  Q('What is the recommended Slack adoption metric for a Slack Consultant to track post-deployment?',
    ['A) Number of channels created per week','B) Daily Active Users (DAU) as a % of total licensed users, messages sent per active user, and channel engagement rates — combined with qualitative user feedback on workflow adoption','C) Total message count in the #general channel','D) Number of Slack apps installed per workspace'],
    'B','Slack adoption metrics focus on: DAU/MAU ratio (stickiness), messages per active user (engagement depth), % of key personas (sales reps, service agents) actively using Salesforce-integrated Slack workflows, and reduction in email volume.'),
  Q('What is the "Slack App Manifest" used for?',
    ['A) A document describing how a Slack app should be used by end users','B) A YAML or JSON configuration file that defines a Slack app\'s features, scopes, event subscriptions, slash commands, interactive components, and OAuth settings — enabling version-controlled, reproducible app configuration','C) A Slack admin export of all installed apps','D) A manifest of all Slack messages for compliance purposes'],
    'B','The App Manifest is a declarative configuration file for Slack apps. Instead of configuring an app manually in the Slack API dashboard, you define its capabilities in a YAML file and import it — enabling DevOps practices (version control, CI/CD) for Slack app development.'),
],

'salesforce-slack-administrator.html': [
  Q('What is the primary responsibility of a Salesforce Slack Administrator?',
    ['A) Writing Slack bot code in Python','B) Managing a Slack workspace: user provisioning, channel administration, app management, security/compliance settings, and driving team adoption — without deep coding requirements','C) Administering Salesforce CRM only','D) Building custom Salesforce-Slack integrations'],
    'B','The Slack Administrator role focuses on workspace setup, user management, channel hygiene, app governance (which apps are allowed), security settings (SSO, 2FA, data retention), and helping teams use Slack effectively.'),
  Q('How are new users provisioned in a Slack Enterprise workspace?',
    ['A) Users create their own accounts via the Slack website','B) Via SCIM provisioning from the corporate IdP (Okta, Azure AD, OneLogin) — users are automatically added, updated, and deactivated in Slack based on their IdP group membership','C) Admins manually invite each user by email','D) Users provision themselves using the company email domain'],
    'B','Enterprise Slack uses SCIM (System for Cross-domain Identity Management) for automated user lifecycle management. When an employee is onboarded in the IdP, SCIM provisions them in Slack automatically. Offboarding deactivates the Slack account.'),
  Q('What is the purpose of "Default Channels" in Slack workspace settings?',
    ['A) Channels that cannot be archived','B) Channels that all new workspace members are automatically added to when they join — ensuring every employee has access to company-wide announcements and onboarding information','C) Channels with default message retention of 90 days','D) Admin-only channels visible to all members'],
    'B','Default Channels are configured by admins to automatically include all new members. Typical examples: #general, #announcements, #company-news. New employees are instantly connected to key communications without manual intervention.'),
  Q('What does "Guest Access" in Slack enable?',
    ['A) Allowing public internet users to read Slack channels','B) Providing external contractors or partners with limited Slack access — restricted to specific channels only, without access to internal channels or org-wide directories','C) Enabling read-only access for auditors','D) Providing free Slack licenses to non-employees'],
    'B','Slack Guest accounts (Single Channel or Multi-Channel) give external users access to only specified channels. They cannot see internal channels, the member directory, or other restricted content — providing controlled external collaboration.'),
  Q('Universal Containers wants to prevent employees from sending Slack messages to personal email addresses. What setting addresses this?',
    ['A) Block all email integrations in Slack','B) Configure Slack\'s "Approved Domains" (Slack Connect) settings to restrict Slack Connect invitations to pre-approved company domains only','C) Disable the /email slash command','D) Use a DLP integration to scan and block outbound messages'],
    'B','Slack Connect (external sharing) can be restricted to approved domains. Admins configure which external domains are allowed to share channels with the company workspace, preventing ad-hoc sharing with personal or unapproved external accounts.'),
  Q('What is "Data Loss Prevention" (DLP) in the context of Slack administration?',
    ['A) Preventing data from being deleted from Slack','B) Integrating a third-party DLP tool (via Slack\'s Events API) that monitors messages in real time, detects sensitive content (PII, credit card numbers), and automatically flags or removes violating messages','C) The Slack built-in feature that encrypts all messages','D) Salesforce Shield encryption applied to Slack messages'],
    'B','Slack does not have built-in DLP scanning. Enterprise customers integrate third-party DLP solutions (Nightfall, Symantec, Digital Guardian) via the Slack Events API and Message Retention API to monitor and enforce content policies.'),
  Q('What is "Workspace Analytics" in Slack used for?',
    ['A) Analysing marketing campaign performance in Slack channels','B) Built-in analytics in Slack Admin that shows workspace usage: active members, messages sent, channels with most activity, app usage — enabling admins to measure adoption and identify underused areas','C) A Power BI integration for Slack data analysis','D) A Salesforce report showing Slack engagement metrics'],
    'B','Slack Workspace Analytics (Admin dashboard) shows adoption metrics: Daily/Weekly/Monthly active members, message activity trends, public/private channel counts, file sharing volume — helping admins understand and improve adoption.'),
  Q('What is "Channel Management" best practice for large Slack workspaces?',
    ['A) Allow unlimited channel creation with no naming rules','B) Define naming conventions (proj-, deal-, team-, help-), set channel purposes and topics, enforce minimum member requirements for private channels, and archive inactive channels quarterly','C) Limit all employees to 5 channels maximum','D) Use only private channels for all communication'],
    'B','Channel hygiene prevents Slack sprawl. Best practices: naming conventions for discoverability, mandatory channel descriptions (purpose, owner), restricted creation for certain channel types (private), and regular audits to archive inactive channels.'),
  Q('How does Slack SSO (Single Sign-On) work?',
    ['A) Users set a Slack password that syncs with their AD password','B) SAML 2.0 SSO: the corporate IdP (Okta, Azure AD) is configured as the Identity Provider; Slack is the Service Provider. Users authenticate to the IdP once and access Slack without a separate password','C) Slack uses OAuth with Google Workspace for SSO','D) Slack has no SSO capability — separate passwords required'],
    'B','Slack supports SAML 2.0 SSO. When enabled, users clicking "Sign in with SSO" are redirected to the corporate IdP. On successful IdP authentication, a SAML assertion is sent to Slack, granting access without a Slack-specific password.'),
  Q('Universal Containers wants all Slack messages in the #legal-cases channel retained for 7 years. What is the approach?',
    ['A) Enable message history in Slack settings','B) Configure a channel-specific retention policy (Enterprise plan) and integrate a certified Slack-connected archiving solution to capture and store messages in an external compliant repository','C) Export the channel manually every year','D) Slack retains all messages indefinitely by default'],
    'B','Slack Enterprise allows per-channel retention policies overriding workspace defaults. For legal compliance archiving (7 years), pair Slack retention with a certified archiving partner (Global Relay, Smarsh, Aware) that stores a complete, tamper-evident archive externally.'),
  Q('What is the recommended way to onboard a new Salesforce sales team to Slack?',
    ['A) Send a single email explaining Slack features','B) Create onboarding channels, configure Default Channels, set up automated welcome messages using Workflow Builder, define standard channel structures (deal channels, team channels), and conduct live training sessions','C) Let the team self-discover Slack features without guidance','D) Restrict new users to #general only for the first month'],
    'B','Structured onboarding drives adoption: Default Channels ensure immediate connection to key channels, automated welcome workflows provide guided setup, predefined channel templates (deal channels) establish consistent working patterns, and training accelerates value realisation.'),
  Q('What is a "Workspace" vs an "Organization" in Slack?',
    ['A) They are the same thing','B) A Workspace is a single Slack environment for a team or company; an Organization (Enterprise Grid) is a parent layer containing multiple workspaces under centralised administration','C) Organizations are only for Enterprise customers on-premise','D) Workspaces are for external users; Organizations are for internal users'],
    'B','Standard Slack: one Workspace per company. Enterprise Grid: an Organization (Org) contains multiple Workspaces — e.g., one per region or business unit — with a shared admin layer, org-wide channels, and unified compliance controls.'),
  Q('What happens when a Slack user is deactivated?',
    ['A) Their messages are deleted immediately','B) The user can no longer log in; their message history is retained in channels; their DMs remain visible to themselves (until admin deletes) but they cannot send new messages or access files','C) Their account and all messages are permanently deleted','D) They are moved to a Guest account automatically'],
    'B','Deactivating a Slack user prevents login and removes them from channels visually, but their message history is preserved in channels (visible to remaining members). Account deactivation is reversible; permanent deletion removes message history.'),
  Q('What is the "Slack App" governance model for enterprise workspaces?',
    ['A) All apps are allowed by default with no admin controls','B) Admins can configure App Allowlisting (only pre-approved apps can be installed), require approval for new app requests, or set Blocklisted apps that cannot be installed — preventing shadow IT app sprawl','C) Apps are managed by Salesforce, not Slack admins','D) Only Salesforce-built apps can be installed in enterprise workspaces'],
    'B','Slack Enterprise offers fine-grained app governance: Allowlist mode (only approved apps), Request & Approval flow (users request, admins review), or free installation with post-installation review. This controls security risk and data governance.'),
  Q('Universal Containers wants to integrate Slack with their existing ITSM tool for automated incident alerts. What is the recommended approach?',
    ['A) Ask the ITSM vendor to email a Slack channel','B) Use the ITSM tool\'s native Slack integration (if available), or configure an Incoming Webhook URL in Slack and configure the ITSM tool to POST alert messages to that webhook — no custom coding required','C) Build a custom Node.js integration from scratch','D) Use a Slack Workflow Builder webhook trigger'],
    'B','Incoming Webhooks are the simplest Slack integration for outbound notifications from external tools. Generate a webhook URL for a channel; the external system (ITSM, monitoring, CI/CD) POSTs a JSON message to the URL and it appears in the Slack channel.'),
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
    if not questions:
        continue
    pg = by_slug.get(slug)
    if not pg:
        print(f'NOT FOUND: {slug}'); continue

    time.sleep(0.2)
    full = service.pages().get(blogId=BLOG_ID, pageId=pg['id'], fields='id,title,content').execute()
    content = full['content']
    title   = full['title']
    cert_name = re.sub(r'\s*(Exam Guide\s*\d*|[\|–—].*$)', '', title, flags=re.I).strip()
    print(f'\n── {cert_name} ({slug})')

    if 'Practice Exam Questions' in content:
        print(f'   Already has practice questions, skipping')
        continue

    pq_html = make_pq_html(cert_name, questions)
    faq_pos = content.find('<div style="margin:28px 0;">')
    if faq_pos > 0:
        content = content[:faq_pos] + pq_html + '\n' + content[faq_pos:]
    else:
        content = content.rstrip() + '\n' + pq_html

    print(f'   New size: {len(content):,} chars')
    service.pages().update(blogId=BLOG_ID, pageId=pg['id'], body={'title': title, 'content': content}).execute()
    print(f'   Pushed')
    updated += 1

print(f'\nBatch 2 done. {updated} pages updated.')
