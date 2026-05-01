"""
Practice questions batch 4: Remaining APs + MuleSoft variants + Tableau + CTA + misc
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

'salesforce-certified-mulesoft.html': [
  Q('What is the "Mule Integration Fundamentals" exam designed to validate?',
    ['A) Advanced MuleSoft API design and architecture','B) Foundational understanding of MuleSoft Anypoint Platform concepts: integration basics, core components, Anypoint Studio usage, and deploying simple Mule applications','C) Salesforce-specific MuleSoft connector configuration only','D) DataWeave advanced transformation scripting'],
    'B','The MuleSoft Certified Integration Foundations (Fundamentals) exam tests core concepts: what Anypoint Platform is, how Mule flows work, basic DataWeave, connector usage, and deploying to CloudHub — entry-level MuleSoft knowledge.'),
  Q('What is the purpose of Anypoint Studio in MuleSoft development?',
    ['A) A web browser-based API testing tool','B) The Eclipse-based IDE for designing, developing, testing, and debugging Mule applications — with a drag-and-drop flow editor, connector palette, and integrated DataWeave editor','C) The production deployment console for Mule apps','D) A tool for writing RAML API specifications only'],
    'B','Anypoint Studio is MuleSoft\'s desktop IDE. Developers build Mule applications visually (drag-and-drop connectors and processors into flows) and write DataWeave transformations — then deploy directly to CloudHub or on-premise from Studio.'),
  Q('What is a "Flow" in a Mule application?',
    ['A) A sequence of screens in an OmniScript','B) The fundamental building block of a Mule application — a sequence of components (source, processors, operations) that receive a message, process it, and optionally produce a response','C) A MuleSoft scheduler configuration','D) A DataWeave script file'],
    'B','Mule Flows are event-driven pipelines: a source (HTTP listener, scheduler, message queue) triggers the flow, then processors (DataWeave transforms, connectors, routers, error handlers) process the message in sequence.'),
  Q('What does the "HTTP Listener" connector do in a Mule flow?',
    ['A) Makes outbound HTTP calls to external APIs','B) Exposes the Mule application as an HTTP endpoint — listening on a configured path and port, triggering the flow when an HTTP request arrives, and returning the flow output as the HTTP response','C) Monitors HTTP traffic for security threats','D) Loads HTTP configuration from a properties file'],
    'B','The HTTP Listener is the most common flow source for REST APIs. It opens a socket on the configured host/port/path, triggers the flow when a request arrives, and sends the final flow payload as the HTTP response.'),
  Q('What is DataWeave\'s "map" function used for?',
    ['A) Creating geographic maps in the UI','B) Transforming each element in an array by applying a function — returning a new array of the same length with each element transformed according to the expression','C) Looking up key-value pairs in an object','D) Filtering elements from an array that do not match a condition'],
    'B','DataWeave\'s map operator (payload map (item, index) -> {...}) iterates over an array and applies a transformation to each element, returning a new array. It is equivalent to JavaScript\'s Array.map() or Python\'s list comprehension.'),
  Q('What is the "Scatter-Gather" router in MuleSoft used for?',
    ['A) Distributing messages to different queues based on content','B) Executing multiple integration routes in parallel simultaneously and aggregating all their responses into a single collection before continuing — enabling parallel fan-out integration patterns','C) Filtering messages based on multiple conditions','D) Routing messages in a round-robin fashion to multiple consumers'],
    'B','Scatter-Gather splits a message, sends it to multiple routes simultaneously (all run in parallel), waits for all routes to complete, and merges their responses into a collection. Ideal for calling multiple APIs in parallel and combining results.'),
  Q('What is a "Sub-Flow" in MuleSoft and when is it used?',
    ['A) A flow that runs after an error occurs','B) A reusable, private flow component called by other flows using the Flow Reference processor — used to modularise common logic without creating a new independently-triggered flow','C) A secondary flow that runs after the main flow completes','D) A flow that runs inside a Batch Job'],
    'B','Sub-Flows are reusable logic blocks called from other flows via Flow Reference. They run in the same thread and transaction context as the calling flow. Unlike private flows, sub-flows cannot be triggered independently — they exist only to be called.'),
  Q('What is the "Transform Message" component in Anypoint Studio?',
    ['A) A component that changes the HTTP method of a request','B) The visual DataWeave editor component — where developers write DataWeave code to transform the Mule message payload, attributes, or variables from one format/structure to another','C) A component that encrypts message content','D) A component for logging message content to the console'],
    'B','The Transform Message component is the DataWeave editor in Anypoint Studio. It shows input (inferred from upstream components), output mapping, and the DataWeave script. It transforms payload, attributes, and variables.'),
  Q('What is the purpose of a "Global Configuration Element" in a Mule application?',
    ['A) Setting JVM memory parameters for the Mule runtime','B) A reusable, shared configuration (e.g., HTTP connector config, Salesforce connection, database credentials) defined once and referenced by multiple components throughout the application','C) A global variable accessible across multiple Mule applications','D) A Mule application-level error handler'],
    'B','Global Configuration Elements centralise reusable configuration. An HTTP Listener Config (host, port, TLS) or Salesforce Config (credentials, connection settings) is defined once globally and referenced by all connectors that need it — avoiding duplication.'),
  Q('What does "CloudHub" provide that on-premise Mule Runtime does not?',
    ['A) Support for DataWeave transformations','B) Fully managed infrastructure: auto-scaling, high availability, built-in load balancing, managed certificates, and zero-touch runtime upgrades — eliminating infrastructure management burden','C) Support for the Salesforce Connector','D) Real-time message processing capability'],
    'B','CloudHub is an iPaaS — Salesforce/MuleSoft manages all infrastructure. Customers deploy application JARs and CloudHub handles provisioning, scaling, load balancing, monitoring, and runtime updates. On-premise requires customers to manage all servers.'),
],

'salesforce-certified-mulesoft-platform_01448473433.html': [
  Q('What distinguishes the MuleSoft Platform Architect II certification from Platform Architect I?',
    ['A) Platform Architect II covers CloudHub only; Architect I covers on-premise','B) Architect II validates deeper expertise in designing enterprise-scale integration architectures: governance, complex transformation patterns, performance tuning, and multi-cloud/hybrid deployments','C) Architect II is for Salesforce-only integrations','D) There is no difference in difficulty'],
    'B','Platform Architect II builds on Architect I by testing advanced topics: designing scalable API-led architectures at enterprise scale, runtime fabric, advanced DataWeave, Anypoint Platform governance, performance architecture, and complex security patterns.'),
  Q('What is "Runtime Fabric" and how does it differ from CloudHub in MuleSoft?',
    ['A) Runtime Fabric is a legacy product; CloudHub is the modern replacement','B) Runtime Fabric deploys Mule runtimes in customer-managed Kubernetes (on-premise or cloud) giving data residency control; CloudHub is fully managed by MuleSoft with shared infrastructure','C) Runtime Fabric only supports on-premise deployments','D) There is no difference — they use the same infrastructure'],
    'B','Runtime Fabric (RTF) runs Mule containers in customer-controlled Kubernetes clusters — ideal when data must stay on-premise or in a specific cloud region. CloudHub uses MuleSoft-managed shared infrastructure in specific AWS regions.'),
  Q('What is "API Autodiscovery" in Anypoint Platform?',
    ['A) Automatic detection of APIs running on the network','B) A mechanism linking a deployed Mule application to its API definition in API Manager — enabling runtime policy enforcement, analytics tracking, and SLA management for the specific API deployment','C) Automatic generation of API documentation from code','D) A feature that auto-discovers external APIs for integration'],
    'B','API Autodiscovery links a Mule app to an API Manager API version using an API ID. Once linked, API Manager applies configured policies (rate limiting, OAuth) to the running app at runtime via the Mule agent — without redeploying the app.'),
  Q('What is "Object Store v2" in CloudHub and when is it used?',
    ['A) Salesforce Object Storage for large files','B) A persistent key-value store for Mule applications running on CloudHub — used for caching, storing state across flow executions (e.g., watermarks for delta processing), and sharing data across CloudHub workers','C) A version-controlled object model in DataWeave','D) A secondary database for Mule application data'],
    'B','Object Store v2 (OSv2) is CloudHub\'s managed, persistent key-value store. Common uses: storing last-processed IDs (watermarks) for incremental data sync, caching API responses, and maintaining idempotency keys for deduplication.'),
  Q('What is the "Mule Maven Plugin" used for in enterprise MuleSoft deployments?',
    ['A) Managing Maven dependencies in Anypoint Studio','B) A Maven plugin that enables deploying Mule applications to CloudHub, Runtime Fabric, or on-premise via CI/CD pipelines — integrating MuleSoft deployment into Jenkins, GitHub Actions, or Azure DevOps','C) Generating DataWeave code from Maven POM files','D) Running MuleSoft unit tests locally'],
    'B','The Mule Maven Plugin enables command-line and CI/CD-driven deployment of Mule apps: mvn deploy:deploy targets CloudHub, RTF, or on-premise based on configuration. This is how enterprise teams automate MuleSoft deployments in their CI/CD pipelines.'),
  Q('What is "Watermark" in MuleSoft batch processing used for?',
    ['A) Adding a digital signature to processed documents','B) Storing the timestamp or ID of the last successfully processed record — enabling incremental (delta) data processing: on the next run, only records newer than the watermark are queried','C) Marking records as processed in the source system','D) A MuleSoft Batch Job configuration for maximum batch size'],
    'B','Watermarks enable incremental sync: after processing all records up to timestamp T, store T as the watermark. On the next run, query WHERE last_modified > T. The Mule ObjectStore or OSv2 stores the watermark between executions.'),
  Q('What is "Anypoint Flex Gateway" in MuleSoft?',
    ['A) A network gateway for CloudHub workers','B) A lightweight, high-performance API gateway that can be deployed anywhere (Docker, Kubernetes, bare metal) to enforce Anypoint API Manager policies on any API — not just Mule-built APIs','C) An API gateway for Salesforce Experience Cloud sites','D) A load balancer for multiple CloudHub deployments'],
    'B','Anypoint Flex Gateway extends MuleSoft\'s policy enforcement to ANY API — not just Mule-built. It runs as a lightweight container and enforces API Manager policies (rate limiting, auth, DLP) on REST/GraphQL APIs built in any technology.'),
  Q('What is "API Versioning" best practice in MuleSoft enterprise architecture?',
    ['A) Never version APIs — change them in place','B) Include the major version in the URL (/api/v1/) or Accept header, maintain backward-compatible changes within a version, and deprecate old versions with advance notice and migration paths','C) Create a new Mule application for every API change','D) Use the application name to indicate the version'],
    'B','API versioning prevents breaking consumers when APIs evolve. v1 consumers continue working while v2 consumers use the new contract. Deprecation notices and sunset timelines give consumers time to migrate. Semantic versioning (major.minor.patch) guides change classification.'),
  Q('What is the recommended pattern for handling secrets (passwords, API keys) in MuleSoft applications?',
    ['A) Hardcode secrets in application properties files','B) Use Anypoint Secrets Manager (or secure properties with the Mule Secure Configuration Properties module) — encrypting secrets at rest and injecting them at runtime without exposing plaintext in source code','C) Store secrets in a global variable in the Mule flow','D) Pass secrets as query parameters in API calls'],
    'B','Secure Configuration Properties module encrypts sensitive values in properties files using a master key. Anypoint Secrets Manager provides a centrally managed, rotatable secret vault for CloudHub/RTF deployments — keeping secrets out of source control.'),
  Q('How does MuleSoft handle "Idempotency" in integration scenarios?',
    ['A) MuleSoft guarantees exactly-once delivery natively','B) Implement an idempotency key pattern: assign a unique key to each request; on receipt, check Object Store for the key; if found (duplicate), return the cached response; if new, process and store the result with the key','C) Retry failed messages until successful','D) Use a Salesforce duplicate rule to prevent re-processing'],
    'B','Idempotency ensures duplicate requests don\'t cause duplicate side effects. The standard pattern: client sends a unique idempotency key; the server (Mule app) checks OSv2/cache for that key; if already processed, returns the stored response; if new, processes and caches it.'),
],

'salesforce-certified-mulesoft-catalyst.html': [
  Q('What is the "MuleSoft Catalyst" methodology?',
    ['A) A MuleSoft product for accelerating data loading','B) MuleSoft\'s prescriptive implementation methodology and toolkit — providing delivery frameworks, architecture patterns, reusable assets, and governance models for successful large-scale MuleSoft platform rollouts','C) A consulting service sold by MuleSoft Professional Services','D) A code generation tool for MuleSoft connectors'],
    'B','MuleSoft Catalyst is a methodology for scaling API-led connectivity across an enterprise. It includes: the Center for Enablement (C4E) model, asset management best practices, governance frameworks, and delivery playbooks for platform-scale MuleSoft adoption.'),
  Q('What is the "Center for Enablement" (C4E) in MuleSoft Catalyst?',
    ['A) A Salesforce support centre for MuleSoft customers','B) An internal organisational model where a central integration team produces reusable assets (APIs, connectors, templates) and enables other teams across the enterprise to self-serve integration — reducing duplication and accelerating delivery','C) A Salesforce Trailhead learning programme for MuleSoft','D) A governance board that approves all MuleSoft integrations'],
    'B','The C4E is an "asset factory" model: a small central team produces certified, reusable integration assets (System APIs, RAML specs, DataWeave libraries) and publishes them to Anypoint Exchange. Business teams discover and reuse these assets — multiplying productivity.'),
  Q('What is the "Operational Model" in MuleSoft Catalyst?',
    ['A) A model for operating CloudHub infrastructure','B) The governance, processes, and team structures that define how the organisation plans, builds, governs, and operates its API and integration platform at scale — covering ownership, lifecycle management, and metrics','C) A Salesforce operating expenditure model','D) A model for defining Mule application operational alerts'],
    'B','The Operational Model in Catalyst defines: team structures (C4E, delivery teams), API lifecycle management processes, governance policies (design standards, security requirements), and platform success metrics — ensuring consistent, scalable integration operations.'),
  Q('What is the "Engage" phase in the MuleSoft Catalyst framework?',
    ['A) Engaging with MuleSoft sales for licensing','B) The initial project phase where the C4E team aligns stakeholders, assesses the current state, defines the target integration architecture, and establishes the operating model and governance before building begins','C) The phase where C4E members train business teams on Anypoint Studio','D) The post-go-live phase for platform adoption measurement'],
    'B','Catalyst\'s Engage phase covers: stakeholder alignment, current state assessment (inventory of existing APIs and integrations), target architecture definition, C4E team formation, governance model design, and success metrics establishment.'),
  Q('What are "Reusable Assets" in the MuleSoft Catalyst context?',
    ['A) Recycled hardware for MuleSoft deployments','B) Pre-built, certified integration components (API specifications, connector configurations, DataWeave libraries, Mule application templates) published to Anypoint Exchange for self-service reuse across teams','C) Salesforce Apex classes reused in Mule applications','D) MuleSoft CloudHub worker configurations saved as templates'],
    'B','Reusable assets are the C4E\'s primary output: RAML API specs, Mule application templates, DataWeave libraries, error handling frameworks, and System API implementations. Published to Exchange, they enable teams to "build on" rather than "build from scratch."'),
  Q('How does a MuleSoft Catalyst Consultant measure the success of a Catalyst engagement?',
    ['A) By the number of Mule applications deployed','B) Via defined KPIs: asset reuse rate (% of projects using Exchange assets), time-to-integration (days from request to deployed API), API monetisation metrics, and reduction in point-to-point integrations','C) By Salesforce licence count growth','D) By counting API documentation pages published'],
    'B','Catalyst success metrics include: asset reuse rate (target: >70% of projects reuse existing Exchange assets), time-to-API (from design to deployment), reduction in custom code, and business value metrics like reduced integration cost per project.'),
  Q('What is the difference between a "Catalyst Delivery Accelerator" and a "Catalyst Project Template"?',
    ['A) They are the same thing with different names','B) Delivery Accelerators are end-to-end solution accelerators (e.g., Salesforce-ERP sync starter kit) with pre-built APIs, DataWeave, and documentation; Project Templates are lighter scaffolding for common patterns without complete implementations','C) Delivery Accelerators are only for CloudHub; Project Templates are for on-premise','D) Project Templates are sold separately; Delivery Accelerators are free'],
    'B','Delivery Accelerators in MuleSoft Catalyst are comprehensive starter kits for common integration patterns (Salesforce-SAP, Salesforce-Workday). They include working Mule apps, API specs, DataWeave mappings, and deployment configs — dramatically reducing time-to-value.'),
  Q('What is the purpose of "API Governance" in MuleSoft Catalyst?',
    ['A) Controlling who can purchase MuleSoft API licenses','B) Establishing and enforcing standards for API design (RAML style guide), security (OAuth, rate limiting policies), lifecycle management (versioning, deprecation), and quality (testing requirements) across all APIs in the organisation','C) Monitoring API performance metrics only','D) Managing API documentation publication'],
    'B','API Governance in Catalyst ensures consistency, security, and quality across all APIs: design standards prevent API sprawl, mandatory policies enforce security, lifecycle rules prevent orphaned APIs, and quality gates ensure tested, reliable APIs reach production.'),
  Q('What is the "Build" phase deliverable in MuleSoft Catalyst?',
    ['A) Building Anypoint Studio on developer machines','B) The implementation of System APIs, Process APIs, and Experience APIs per the agreed architecture — following the established standards, published to Exchange, tested, and deployed to the appropriate target environment','C) Building the MuleSoft business case for executive approval','D) Building the data model in Salesforce CRM'],
    'B','In the Build phase, teams implement APIs following the Catalyst patterns: RAML-first design in Design Center, Mule implementation in Anypoint Studio, unit tests, published to Exchange, and deployed via CI/CD pipeline to the target environment.'),
  Q('How does MuleSoft Catalyst address the challenge of organisations with hundreds of existing point-to-point integrations?',
    ['A) Recommend deleting all existing integrations and rebuilding','B) Use an incremental strangler-fig approach: introduce System APIs as facades over legacy systems, gradually migrating consumers to the new API layer while retiring point-to-point connections in phases','C) Maintain all existing integrations and add Mule on top','D) Only address new integrations — existing integrations are out of scope'],
    'B','Catalyst\'s approach to legacy integration debt is incremental modernisation: System APIs wrap existing systems (strangler pattern), consumers migrate to the new API layer, and point-to-point connections are retired as consumers migrate — without a big-bang rewrite.'),
],

'salesforce-certified-tableau-consultant.html': [
  Q('What is the primary focus of the Tableau Business Intelligence Analyst/Consultant certification?',
    ['A) Tableau Server administration and deployment','B) Designing and building analytical dashboards and reports that communicate insights effectively to business stakeholders — including data connection, calculation creation, and dashboard best practices','C) DataWeave transformation for Tableau data sources','D) Tableau CRM (Einstein Analytics) dataset building'],
    'B','The Tableau Consultant (BI Analyst) cert validates ability to: connect to data sources, build effective visualisations and dashboards, create calculations (LOD, table calcs), apply filters, and design for clarity and performance.'),
  Q('What is a "Level of Detail" (LOD) expression in Tableau?',
    ['A) A filter controlling the level of data detail shown in a view','B) A calculation that allows controlling the granularity of aggregation independently of the view — enabling computations at a different level (FIXED, INCLUDE, EXCLUDE) than the view\'s dimensions','C) A parameter controlling how many rows are displayed','D) A Tableau feature for drilling down through hierarchies'],
    'B','LOD expressions override the view\'s aggregation level. FIXED computes at specified dimension(s) regardless of view. INCLUDE adds dimensions to the view\'s level. EXCLUDE removes dimensions from the view\'s level — enabling complex comparisons like year-over-year or cohort analysis.'),
  Q('What is the difference between a "Continuous" and "Discrete" field in Tableau?',
    ['A) Continuous fields are text; Discrete fields are numbers','B) Discrete fields (blue) create column/row headers — finite, categorical values; Continuous fields (green) create axes — infinite, numerical ranges. Dates and numbers can be either depending on use','C) Continuous fields cannot be filtered; Discrete fields can','D) Discrete fields are dimensions; Continuous fields are always measures'],
    'B','In Tableau: Blue pill = Discrete (creates a header, partitions the view). Green pill = Continuous (creates an axis, shows a range). A date field can be Discrete (shows each year as a separate column header) or Continuous (shows a continuous timeline axis).'),
  Q('What is a "Context Filter" in Tableau and why is it used?',
    ['A) A filter that filters the entire dashboard globally','B) A filter that runs first, reducing the data set before other filters are applied — used to improve performance by limiting the data other filters, top N calculations, and table calculations operate on','C) A filter visible to the dashboard viewer for self-service filtering','D) A filter applied to individual worksheets only'],
    'B','Context Filters create a temporary table of filtered data, and all other filters operate on that subset. Adding a context filter to "Region = North" before a Top 10 Products filter means "Top 10 products in the North" — not "Top 10 overall filtered to North."'),
  Q('Universal Containers wants a Tableau dashboard showing each sales rep\'s performance vs quota. Quota values are stored in a separate spreadsheet. What is the recommended approach?',
    ['A) Re-enter quota values manually in each chart','B) Join or blend the quota spreadsheet with the Salesforce data source in Tableau — relating both sources on the rep name/ID field to display quota alongside actuals in the same view','C) Create a calculated field estimating quota from historical averages','D) Store quota in Tableau Parameters instead of a data source'],
    'B','Data Blending (or joins if data is in the same source) combines multiple data sources. The quota spreadsheet is the secondary source linked to the primary Salesforce data on Rep ID. Quota values from the secondary source appear alongside actuals.'),
  Q('What is "Table Calculation" in Tableau?',
    ['A) A calculation performed on database tables before data reaches Tableau','B) A secondary calculation computed on the aggregated results already in the view — operating on what Tableau has already computed (SUM, AVG) rather than row-level data, enabling running totals, percent of total, and rank','C) A calculated field using a lookup table reference','D) A Tableau function for creating pivot tables'],
    'B','Table Calculations run on aggregated values in the view partition. Common types: RUNNING_SUM(), WINDOW_AVG(), RANK(), FIRST(), LAST(), LOOKUP(). They enable year-over-year growth, moving averages, and ranking without modifying the underlying data.'),
  Q('What is the purpose of a "Dashboard Action" in Tableau?',
    ['A) An automated scheduled action on a Tableau dashboard','B) An interactive behaviour triggered by user interaction (click, hover, menu) that filters other sheets, highlights data, navigates to a URL, or navigates to another dashboard — enabling linked analytical experiences','C) An admin action to publish or share a dashboard','D) An action that refreshes the dashboard data'],
    'B','Dashboard Actions create interactivity: clicking a region on a map filters all other sheets (Filter Action); clicking a bar highlights the corresponding elements (Highlight Action); clicking a customer name opens their Salesforce record (URL Action).'),
  Q('What is "Parameter" in Tableau and how is it different from a Filter?',
    ['A) Parameters and Filters are the same in Tableau','B) A Parameter is a user-controlled input variable (number, string, date) that can dynamically change a calculation, reference line, filter condition, or bin size — unlike Filters which directly restrict data displayed','C) Parameters are only for admin use; Filters are for viewers','D) Parameters control which data source is used; Filters control which rows are shown'],
    'B','Parameters are dynamic input controls: a "Top N" parameter lets users choose how many top products to show; a "Metric Selector" parameter switches which measure is displayed. Filters directly hide/show data; Parameters change calculations and logic.'),
  Q('Universal Containers wants a Tableau dashboard to automatically show the most recent 13 months of data. What is the best approach?',
    ['A) Hard-code a date range filter to specific months','B) Use a Relative Date Filter (Last 13 months) — this automatically moves forward as time passes without requiring manual updates to the date filter','C) Use a calculated field that flags records in the last 13 months and filter on it','D) Create a new dashboard every month with an updated date range'],
    'B','Relative Date Filters ("last N months/years/weeks") automatically adjust relative to today. This is the most maintainable approach — no manual updates needed as time passes. Absolute date ranges require manual maintenance.'),
  Q('What does the "Marks Card" in Tableau control?',
    ['A) Marking a calculated field as a dimension or measure','B) The visual encoding properties of the marks in the view: mark type (bar, line, shape, text), colour, size, label, detail, and tooltip — dragging fields to marks card properties changes how data is visually encoded','C) A card displayed on the dashboard for KPI metrics','D) The version marks in Tableau Server content'],
    'B','The Marks Card controls every visual attribute of the marks plotted in the view. Drag a dimension to Colour to colour marks by category; drag a measure to Size to size marks by value; drag a field to Label to show its value on each mark.'),
],

'salesforce-certified-tableau-desktop.html': [
  Q('What is the primary purpose of Tableau Desktop?',
    ['A) Administering Tableau Server user accounts','B) A data analysis and visualisation tool for creating interactive dashboards, charts, and reports by connecting to data sources, building views, and sharing insights with stakeholders','C) A SQL query editor for database analysis','D) A tool for building Tableau Server environments'],
    'B','Tableau Desktop is the authoring tool where analysts create data connections, build visualisations (sheets), assemble dashboards, and create stories. Completed workbooks are published to Tableau Server/Cloud for broader sharing.'),
  Q('What is a ".hyper" file in Tableau Desktop?',
    ['A) A hyperlink configuration file for Tableau dashboards','B) Tableau\'s proprietary extract file format — a compressed, columnar data store that enables fast, in-memory query processing offline without connecting to the original data source','C) A Tableau hyperparameter tuning configuration','D) A compressed Tableau workbook file format'],
    'B','.hyper is the Tableau Data Extract format (replacing the older .tde). It stores a snapshot of data in a highly optimised columnar format. Extracts enable fast queries, offline work, and scheduled refresh to keep data current.'),
  Q('What is the difference between a "Join" and a "Relationship" in Tableau Desktop?',
    ['A) They are identical — Tableau uses both terms interchangeably','B) Joins combine data into a single flat table at the row level (potential duplicates/nulls); Relationships are a flexible, query-time connection that preserves original table granularity and avoids many join issues','C) Joins are only for Excel data; Relationships are for databases','D) Relationships require a primary key; Joins do not'],
    'B','Relationships (Tableau\'s modern default) define how tables relate but defer the actual join to query time — using the relevant tables and fields for each view, avoiding LOD distortions. Joins create a fixed merged table upfront, which can cause measure aggregation issues.'),
  Q('What is a "Dual Axis" chart in Tableau Desktop used for?',
    ['A) Displaying two separate dashboards side by side','B) Combining two different chart types or measures on the same view using two overlapping axes — e.g., bar chart for Sales on left axis + line chart for Profit Ratio on right axis','C) Splitting a chart into two halves by a dimension','D) Showing data from two different data sources on one chart'],
    'B','Dual Axis overlays two measure axes on the same view. Drag a second measure to the right side of the view; right-click → Dual Axis; then Synchronise Axis. This enables combining chart types (bar + line) to show two metrics with different scales together.'),
  Q('What is the "Show Me" panel in Tableau Desktop?',
    ['A) A feature to show dashboard content to stakeholders','B) A smart chart type recommendation panel that suggests appropriate visualisation types based on the fields currently selected in the view — helping analysts choose the right chart for their data','C) A panel showing the data source schema','D) A viewer mode for presenting dashboards in full screen'],
    'B','Show Me analyses the fields on shelves (dimensions, measures, dates) and highlights which chart types are appropriate. Clicking a chart type in Show Me automatically reconfigures the view — a quick way to switch visualisation types.'),
  Q('What is a "Calculated Field" in Tableau Desktop?',
    ['A) A field automatically calculated by Tableau from the database','B) A new field created within Tableau using Tableau\'s formula language — enabling custom metrics (profit ratio = SUM(Profit)/SUM(Sales)), string manipulations, date calculations, and logical comparisons not in the original data','C) A field with a default filter applied','D) A numeric field that auto-sums in table views'],
    'B','Calculated Fields extend the data with custom logic: row-level calculations (IF [Sales] > 1000 THEN "High" ELSE "Low" END), aggregated measures (SUM([Profit])/SUM([Sales])), date differences (DATEDIFF(\'month\',[Start Date],[End Date])), and string manipulations.'),
  Q('What is the "Page" shelf in Tableau Desktop used for?',
    ['A) Navigating between dashboard pages','B) Creating a "flip-book" animation effect — dragging a date or dimension to Pages creates a control that steps through each value, enabling frame-by-frame animated views of how data changes over a dimension or time','C) Setting the page size for printing','D) Separating multiple worksheets within one view'],
    'B','The Pages shelf creates a viewer control for sequentially stepping through dimension values — like an animation of monthly sales by region. Each "page" is a different value of the field on Pages, creating a sequential storytelling effect.'),
  Q('What is a "Crosstab" (text table) in Tableau and when is it appropriate?',
    ['A) A chart type showing geographic data on a map','B) A table-style view (rows × columns of dimension values) showing a measure as text numbers — appropriate when exact values matter more than visual pattern recognition or when users need to copy numbers','C) A cross-data-source comparison view','D) A pivot table feature that requires a specific data connection'],
    'B','Crosstabs show exact numbers in a grid. They are useful for financial summaries, executive scorecards requiring exact figures, or as a complement to charts when precise values need to be readable. Tableau auto-creates crosstabs when only text dimensions and measures are in the view.'),
  Q('Universal Containers wants to show regional sales on a map in Tableau. What data is required?',
    ['A) Latitude and longitude coordinates for every sales record','B) A geographic field (Country, State, City, Zip Code) that Tableau can recognise and geocode — OR latitude/longitude columns — to place marks on a map','C) A Mapbox API key configured in Tableau Desktop','D) A GIS shapefile import'],
    'B','Tableau has built-in geocoding for standard geographic fields (Country, State, City, Postal Code, etc.). Assign the geographic role to the field; Tableau auto-generates Latitude/Longitude. Custom regions or non-standard geographies require latitude/longitude columns or shapefile imports.'),
  Q('What is "Story" in Tableau Desktop?',
    ['A) A narrative text document attached to a dashboard','B) A presentation format that sequences multiple sheets and dashboards into a guided narrative — with caption boxes providing context for each "story point" to communicate a data-driven finding from beginning to conclusion','C) A version history feature in Tableau Server','D) An AI-generated description of dashboard insights'],
    'B','Tableau Stories are sequences of worksheets/dashboards with annotations (story point captions) that tell a guided analytical narrative. Stories are used for presenting findings to stakeholders — stepping through analysis from problem statement to recommendation.'),
],

'salesforce-certified-tableau-data.html': [
  Q('What is the Tableau Data Analyst certification primarily designed to validate?',
    ['A) Tableau Server administration skills','B) Ability to connect and prepare data, perform exploratory analysis, create effective visualisations, and communicate data-driven insights using Tableau Desktop and Tableau Prep Builder','C) Advanced DataWeave transformation skills','D) SQL database administration for Tableau data sources'],
    'B','Tableau Data Analyst validates end-to-end analytics skills: data connection and prep (Tableau Prep), building calculated fields, designing effective charts, applying filters and parameters, and assembling insightful dashboards in Tableau Desktop.'),
  Q('What is Tableau Prep Builder used for?',
    ['A) Building Tableau Server deployments','B) A visual ETL tool for cleaning, shaping, and combining data from multiple sources before analysis — applying steps like filter, clean, aggregate, join, and union to produce an output for Tableau Desktop analysis','C) A tool for building Tableau calculated fields','D) An API for automating Tableau Desktop actions'],
    'B','Tableau Prep Builder is the data preparation companion to Tableau Desktop. Analysts use it to clean messy data (standardise values, remove duplicates, fix nulls), reshape tables (pivot, unpivot), join/union sources, and output clean data for analysis.'),
  Q('What is a "Profiling" view in Tableau Prep Builder?',
    ['A) Viewing a saved Tableau profile configuration','B) A visual data quality summary for each field in a step — showing value distribution (histogram/bar chart), null count, unique value count, and sample values to help analysts identify data quality issues at a glance','C) A view of which users profiled the data source','D) A CPU/memory profiling view of Prep performance'],
    'B','The Profile Pane in Tableau Prep shows per-field data quality metrics: value distribution, % nulls, unique values, and sample data. Analysts use this to spot anomalies (outliers, unexpected categories, excessive nulls) before the data reaches analysis.'),
  Q('What is a "Wildcard Union" in Tableau Prep Builder?',
    ['A) A union that combines all tables in a database','B) A union that automatically includes all files matching a pattern (e.g., all .csv files matching "sales_2025_*.csv") — enabling automatic ingestion of new files added to a folder without reconfiguring the flow','C) A union that merges tables with mismatched schemas','D) A union of data from multiple different database connections'],
    'B','Wildcard Union in Tableau Prep automatically includes all files in a folder matching a pattern. When new monthly files are added, they are automatically included in the flow on the next run — ideal for regularly arriving incremental file drops.'),
  Q('What does the "Pivot" step in Tableau Prep Builder do?',
    ['A) Changes the sort order of rows in the output','B) Transforms columns into rows (or rows into columns) — converting a wide format (separate columns per month: Jan, Feb, Mar) into a tall/narrow format (Month, Value) that Tableau Desktop prefers for analysis','C) Creates a pivot table summary in the output','D) Rotates the data visualisation 90 degrees'],
    'B','Pivot in Tableau Prep reshapes data between wide and narrow formats. Wide-to-narrow (most common): separate columns like "Q1 Sales", "Q2 Sales" become two columns: "Quarter" and "Sales Amount" — making time series analysis much easier in Tableau Desktop.'),
  Q('What is an "Aggregation" step in Tableau Prep Builder?',
    ['A) Combining two data flows into one output','B) A step that groups data by one or more dimensions and computes aggregate measures (SUM, AVG, COUNT, MIN, MAX) — reducing row count and creating pre-aggregated output datasets','C) Adding calculated fields using Tableau\'s formula language','D) Merging (joining) two data sources into one table'],
    'B','Aggregation steps in Tableau Prep group rows by selected dimensions and aggregate measures. Useful for: pre-computing customer totals before joining to another table, creating summary datasets for specific analyses, or reducing large datasets before loading into Desktop.'),
  Q('Universal Containers has data spread across 12 monthly Excel files with identical structure. How should Tableau Prep handle this?',
    ['A) Import each file separately and join them all','B) Use a Union with Wildcard matching on the file pattern — Tableau Prep automatically reads all matching files and stacks them as rows in a single unified dataset','C) Manually copy all data into one Excel file first','D) Use a Tableau parameter to switch between files at runtime'],
    'B','Tableau Prep\'s Wildcard Union auto-reads all files matching a pattern from a folder. 12 monthly files with identical columns are unioned into one continuous dataset without manual merging — and new files added to the folder are automatically included.'),
  Q('What is a "Join" step in Tableau Prep Builder and when is it preferable to a Union?',
    ['A) Joins and Unions do the same thing in Tableau Prep','B) Join combines two tables horizontally — adding columns from one table to rows in another based on a matching key (e.g., linking Customer ID to Orders). Union stacks rows vertically when tables have the same columns.','C) Joins combine multiple Prep flows; Unions combine columns from the same flow','D) Joins are only for database connections; Unions are only for file-based data'],
    'B','Join: two tables with different columns, related by a key (Orders JOIN Customers ON CustomerID) — adds customer attributes to each order row. Union: multiple tables with the same structure (January + February + March sales files) — stacks all rows together.'),
  Q('What is the "Output" step in Tableau Prep Builder?',
    ['A) A step that displays the data preview','B) The final step that writes the cleaned, prepared data to a destination: Tableau Data Extract (.hyper), published data source on Tableau Server/Cloud, database table, or CSV file — making it available for Tableau Desktop or other consumers','C) An output log showing flow execution results','D) A step that emails the prepared data to stakeholders'],
    'B','The Output step defines the destination for Tableau Prep\'s prepared data. Publishing to Tableau Server/Cloud as a Published Data Source enables multiple Desktop users to connect to the same clean dataset — the recommended enterprise pattern.'),
  Q('What is the Tableau "Data Guide" feature used for in Tableau Desktop analysis?',
    ['A) A printed guide to Tableau\'s data connection types','B) An AI-powered panel (Tableau Pulse / Ask Data) that automatically surfaces key insights, statistical summaries, outliers, and trends in the current view — helping analysts understand the data more quickly','C) A tutorial guide for new Tableau Desktop users','D) A guide to setting up Tableau Server data sources'],
    'B','The Data Guide (and related Tableau AI features like Tableau Pulse) automatically surfaces insights about the currently viewed data: statistical summaries, notable outliers, trends, and correlations — augmenting analyst discovery with automated analysis.'),
],

'salesforce-certified-technical.html': [
  Q('What is the Salesforce Certified Technical Architect (CTA) Evaluation exam?',
    ['A) A multiple-choice exam on advanced Salesforce topics','B) A scenario-based essay examination where candidates write a written architecture recommendation for a complex multi-system Salesforce scenario — demonstrating depth of architectural thinking and written communication','C) A proctored coding test in Apex','D) An interview conducted by a Salesforce CTA board member'],
    'B','The CTA Evaluation is a written exam (approximately 3 hours) presenting a complex scenario. Candidates write a structured architecture recommendation covering data model, security, integration, deployment, and governance — demonstrating CTA-level thinking in writing before proceeding to the Review Board.'),
  Q('What are the prerequisite certifications required before attempting the CTA program?',
    ['A) Only Salesforce Administrator and Platform Developer I','B) Both Application Architect (comprising System Architect + App Architect credential areas) and all domain exams (Administrator, Platform Dev I, Platform Dev II, and others as required by the path)','C) Only Salesforce Certified Technical Architect — no prerequisites','D) Salesforce Administrator and Salesforce Consultant credentials only'],
    'B','The CTA program requires holding the Application Architect and System Architect certifications (which themselves require domain certs: Admin, PD I, PD II, App Builder, Data Architecture, Sharing & Visibility, Integration Architecture, Identity & Access Management, Dev Lifecycle & Deployment).'),
  Q('How long does the typical CTA Evaluation exam take?',
    ['A) 90 minutes — multiple choice format','B) Approximately 3–4 hours for the written essay portion — candidates receive a scenario document and write a comprehensive architecture recommendation','C) 30 minutes — only diagrams are required','D) Multiple days across several sessions'],
    'B','The CTA Evaluation is a time-boxed written examination (typically 3 hours 45 minutes). Candidates receive a complex scenario and write architecture recommendations covering solution design, data model, security, integration, deployment, and handling of specific constraints.'),
  Q('What competencies does the CTA Evaluation assess beyond technical knowledge?',
    ['A) Typing speed and grammar only','B) Structured problem-solving, ability to justify architectural decisions with trade-off analysis, risk identification, written communication clarity, and stakeholder-appropriate explanation of complex technical choices','C) Hands-on coding ability in Apex','D) Knowledge of Salesforce pricing and licensing'],
    'B','CTAs are assessed on: clear architectural recommendation with rationale, identification of risks and mitigations, trade-off analysis (not just one answer — discuss alternatives), appropriate technology selection, governance recommendations, and clear written communication for executive audiences.'),
  Q('What is a key strategic skill demonstrated in a strong CTA Evaluation response?',
    ['A) Recommending the most expensive Salesforce products','B) Balancing business requirements against technical constraints — acknowledging limitations, proposing phased approaches, identifying risks with mitigations, and recommending governance rather than only prescribing a solution','C) Showing familiarity with all Salesforce product names','D) Diagnosing the cause of the scenario\'s problems without recommending solutions'],
    'B','Strong CTA responses show strategic thinking: "Given the data volume constraint, I recommend a phased approach..." or "While Option A is technically feasible, Option B better aligns with the stated budget constraint because..." — demonstrating architect-level decision-making.'),
],

'salesforce-certified-technical_01637671919.html': [
  Q('What is the Salesforce Certified Technical Architect (CTA) Review Board?',
    ['A) A committee that reviews Salesforce product pricing','B) The final stage of CTA certification — a panel defence where candidates present a live architecture recommendation to a board of existing CTAs who probe the design with follow-up questions','C) A peer review of the CTA Evaluation written exam','D) A group that reviews Salesforce partner implementations'],
    'B','The CTA Review Board is a 4-hour panel session: candidates receive a scenario 2 weeks prior, prepare an architecture recommendation and presentation, then defend it live to a board of 3–5 sitting CTAs who challenge assumptions and probe for depth.'),
  Q('How long do candidates have to prepare between receiving the Review Board scenario and the panel session?',
    ['A) 24 hours','B) Approximately 2 weeks — candidates receive the case study scenario in advance and use the time to prepare a comprehensive architecture recommendation, diagrams, and presentation','C) The scenario is given on the day of the Review Board only','D) 4 weeks with a mid-point check-in'],
    'B','CTA Review Board candidates receive the scenario document approximately 2 weeks before the panel date. This time is used to analyse requirements, design architecture, prepare slides/diagrams, and practise defending the recommendation.'),
  Q('What does the CTA Review Board evaluate beyond the written recommendation?',
    ['A) Typing speed and slide design quality','B) Ability to think on their feet — responding to board challenges, pivoting when a constraint is changed mid-session, defending architecture choices under pressure, and communicating complex decisions clearly to executive-level stakeholders','C) Salesforce product knowledge quiz performance','D) Number of Salesforce certifications held'],
    'B','The board probes: "How would your architecture change if the budget was halved?" or "What if the client rejects MuleSoft?" Candidates must adapt their recommendation live — demonstrating the situational awareness and communication skills of a real consulting architect.'),
  Q('What is the recommended structure for a CTA Review Board presentation?',
    ['A) A 100-page technical specification document','B) A structured presentation covering: business context understanding, key assumptions, architecture recommendation with diagrams, phasing/roadmap, risk register with mitigations, governance recommendations, and a decision log explaining alternatives considered','C) A Salesforce demo of the recommended solution','D) A financial ROI model for the recommended solution'],
    'B','Best-practice CTA presentations are structured for clarity: executive summary, assumptions, current state analysis, recommended architecture (with diagrams), phasing, risks/mitigations, alternative options considered (and why not chosen), and governance recommendations.'),
  Q('What does a CTA board member typically probe when a candidate recommends a specific integration pattern?',
    ['A) The cost of the integration tool only','B) The rationale for the pattern choice ("Why REST over SOAP? Why real-time over batch?"), failure modes and retry strategies, monitoring approach, and how it handles edge cases like network failure or source system downtime','C) Whether the candidate can implement the integration themselves in code','D) The vendor\'s SLA for the integration middleware'],
    'B','Board probing on integration decisions typically explores: why this pattern vs alternatives, failure handling (what happens when X fails?), data consistency guarantees, monitoring and alerting strategy, and scaling considerations — testing depth of architectural thinking beyond the happy path.'),
],

'salesforce-certified-communications-cloud.html': [
  Q('What is Salesforce Communications Cloud designed for?',
    ['A) Managing internal Salesforce employee communications','B) A purpose-built CRM for telecommunications companies — providing BSS/OSS integration, complex product catalog management, CPQ for telecom bundles, and order management for service providers','C) A marketing communications platform','D) A customer communications management tool for all industries'],
    'B','Communications Cloud (formerly Vlocity Telecom) is built for CSPs (Communication Service Providers): managing complex telecom products (bundles, plans, devices), customer accounts, service orders, and integrating with OSS/BSS systems (billing, provisioning, network).'),
  Q('What is the "Product Catalogue Management" feature in Salesforce Communications Cloud?',
    ['A) A marketing catalogue for promoting Salesforce products','B) A structured product definition system for defining complex hierarchical telecom products: plans, bundles, add-ons, devices, and their eligibility rules, pricing, and compatibility constraints','C) A catalogue of Salesforce Communications Cloud AppExchange apps','D) A content management system for communication templates'],
    'B','The Product Catalog in Communications Cloud defines the full telecom product hierarchy: top-level offerings (mobile plan + device bundle), components (data add-on, international calling), eligibility rules (new vs existing customers), and pricing plans — the foundation for CPQ and ordering.'),
  Q('What is "Order Decomposition" in Salesforce Communications Cloud?',
    ['A) Cancelling a customer order after submission','B) Breaking a high-level customer order (e.g., "5G Business Bundle for 50 employees") into individual technical order lines for each subsystem (network provisioning, SIM activation, billing setup) that fulfilment systems can process','C) Splitting an order between multiple billing entities','D) Decomposing order data for regulatory reporting'],
    'B','Order Decomposition in Communications Cloud translates a commercial order into technical provisioning actions: SIM provisioning order to the HLR, billing account setup to the BSS, network configuration to the OSS — each handled by the appropriate downstream system.'),
  Q('What is the role of OmniStudio in Salesforce Communications Cloud?',
    ['A) OmniStudio is not used in Communications Cloud','B) OmniStudio provides the guided interaction layer: OmniScripts for agent-assisted and self-service ordering, FlexCards for customer account views, and Integration Procedures for BSS/OSS system integration','C) OmniStudio is used only for billing integrations','D) OmniStudio replaces all Apex in Communications Cloud'],
    'B','Communications Cloud is built on OmniStudio. Agent ordering uses OmniScripts (guided product selection, bundle configuration, porting workflows). FlexCards display customer service summaries. Integration Procedures orchestrate BSS/OSS system calls for provisioning and billing.'),
  Q('What is "Service Account" in Salesforce Communications Cloud?',
    ['A) The Salesforce billing account for Communications Cloud licences','B) An account representing a customer\'s service relationship — containing subscribed products/services, service locations, billing details, and linked to individual subscriber contacts under the account','C) An Experience Cloud account for self-service portal access','D) A service level agreement (SLA) agreement record'],
    'B','Service Accounts in Communications Cloud represent enterprise customer accounts with multiple services, locations, and subscribers. They are the organisational level for managing all services a B2B customer has with the CSP, linked to individual service lines and billing accounts.'),
  Q('What is the "Trouble Ticket" management capability in Communications Cloud?',
    ['A) A Salesforce Ideas forum for customers to report product issues','B) Service-cloud-based management of network faults, service outages, and customer complaints — linking trouble tickets to affected services, tracking resolution steps, SLA compliance, and communicating status to customers','C) An internal IT helpdesk ticketing system for CSP employees','D) A ticket for booking network maintenance windows'],
    'B','Trouble Ticket management in Communications Cloud extends Salesforce Case management with telecom-specific attributes: affected services, outage type, network element, SLA tracking per service contract, and integration with OSS fault management systems.'),
  Q('How does Salesforce Communications Cloud handle "Number Portability" (porting a customer\'s phone number from another carrier)?',
    ['A) Number portability is handled entirely outside Salesforce','B) A dedicated porting OmniScript workflow captures the porting request, validates the number, submits to the national portability clearinghouse via integration, tracks porting status, and triggers provisioning upon successful port','C) Via a manual process by a back-office team','D) Through a standard Salesforce approval process'],
    'B','Porting workflows in Communications Cloud use OmniScript for the guided agent/customer porting capture, Integration Procedures to interact with the porting clearinghouse (e.g., NPAC in the US), status tracking, and provisioning triggers when porting is complete.'),
  Q('What is "Field Service Integration" in Salesforce Communications Cloud used for?',
    ['A) Integrating Salesforce Financial Services Cloud with Communications Cloud','B) Coordinating field technician visits for installations, service repairs, and infrastructure work — using Field Service Lightning for scheduling and dispatch, linked to Communications Cloud work orders and service accounts','C) A tool for integrating data from field research into product planning','D) Managing IT field operations for the CSP\'s internal systems'],
    'B','Communications Cloud integrates with Salesforce Field Service for technician dispatch: customer orders for physical installation (broadband installation, enterprise circuit activation) generate Work Orders routed to FSL for scheduling, dispatch, and completion tracking.'),
],

'b2b-commerce-for-administrators.html': [
  Q('What does the Salesforce B2B Commerce for Administrators Accredited Professional validate?',
    ['A) Ability to code custom LWC components for B2B Commerce','B) Ability to configure and administer a B2B Commerce storefront: product catalog management, pricing and entitlements, buyer groups, shipping configuration, and storefront settings — without writing code','C) Advanced B2B Commerce API development','D) Salesforce B2C Commerce administration'],
    'B','The B2B Commerce Admin Accredited Professional validates declarative storefront administration: managing products and categories, configuring pricing and buyer groups, setting up shipping and tax options, managing buyer accounts, and configuring the Experience Builder site.'),
  Q('How does an administrator add a new product to a B2B Commerce storefront?',
    ['A) Create a product listing in Experience Builder directly','B) Create a Product2 record in Salesforce, add a Price Book Entry, assign to the catalog, and associate the catalog with the buyer group — the product then becomes visible on the storefront','C) Upload a product via the B2B Commerce Data Import Tool','D) Submit a case to Salesforce to add the product'],
    'B','B2B Commerce product setup: (1) Create Product2, (2) Add to Price Book with Price Book Entry, (3) Assign Product to Catalog (Category), (4) Assign Catalog to Buyer Group via Entitlement Policy — the storefront then shows it to buyers in that group.'),
  Q('What is a "Buyer Group" in B2B Commerce administration?',
    ['A) A Salesforce public group of internal admin users','B) A logical grouping of buyer accounts that share the same catalog access, price book, and shipping options — used to segment customers with different pricing or product availability','C) A partner community group for B2B buyers','D) A group of orders from the same buyer for bulk processing'],
    'B','Buyer Groups are the core access control entity in B2B Commerce. Admins assign: which catalog (product visibility), which price book (pricing), and which shipping options apply to all accounts in the group — enabling differentiated buyer experiences without code.'),
  Q('How does an administrator configure "Guest Browsing" on a B2B Commerce site?',
    ['A) Enable Public Access in Experience Cloud site settings','B) Configure the B2B Commerce store settings to allow Guest Browsing — the Guest User profile is granted Read access to the Catalog and Products, enabling unauthenticated product browsing (but not checkout)','C) Create a special "Guest" buyer account in the system','D) Publish the product catalog as a public URL outside Salesforce'],
    'B','B2B Commerce supports Guest Browsing for anonymous product catalog viewing. The admin enables it in store settings, and the Guest User profile is configured with appropriate catalog/product read access — allowing prospects to browse without account creation.'),
  Q('What is the role of "Entitlement Policy" in B2B Commerce administration?',
    ['A) Managing customer entitlements in Service Cloud','B) The bridge between a Buyer Group and its catalog/pricing — linking a Buyer Group to specific catalogs (product visibility) and price books (pricing), defining which products at which prices each buyer group sees','C) A policy for managing buyer account credit limits','D) An entitlement defining how many support cases a buyer can file'],
    'B','Entitlement Policies connect Buyer Groups to catalogs and price books. An admin creates an Entitlement Policy, assigns a Catalog and Price Book, then links it to a Buyer Group. All accounts in that group inherit the catalog and pricing from the Entitlement Policy.'),
],

'advanced-field-service-accredited.html': [
  Q('What is the Advanced Field Service Accredited Professional credential designed to validate?',
    ['A) Basic Field Service configuration skills','B) Advanced Field Service Lightning skills: complex scheduling policies, capacity-based scheduling, crew management, contractor management, asset tracking, inventory management, and advanced mobile app configuration','C) Salesforce Sales Cloud skills applied to field teams','D) Tableau analytics for field service data'],
    'B','The Advanced FSL Accredited Professional validates deeper Field Service expertise beyond the standard Consultant cert: advanced scheduling policies, resource capacity planning, complex service territories, inventory and asset management, and advanced mobile customisation.'),
  Q('What is "Capacity-Based Scheduling" in Advanced Field Service?',
    ['A) Scheduling based on the capacity of service vehicles','B) Scheduling work orders based on available resource time blocks (capacity) rather than individual appointment matching — ideal for scheduling types where exact time is less critical than ensuring daily/weekly capacity targets are met','C) A method for scheduling large equipment installations','D) A feature for managing the capacity of the Field Service dispatch console'],
    'B','Capacity-based scheduling in FSL allocates work based on total available hours/units per time period rather than matching specific time slots. It\'s used for non-fixed-time work (meter reads, routine maintenance) where work just needs to be completed within a window.'),
  Q('What is "Resource Absences" management in Field Service?',
    ['A) Tracking when field technicians are absent from Salesforce Training','B) Recording periods when a service resource is unavailable (vacation, sick leave, training, non-work hours) — used by the scheduling engine to avoid assigning appointments during unavailability periods','C) Logging missed service appointments by technicians','D) A compliance feature for tracking mandatory rest periods'],
    'B','Resource Absences in FSL define when a technician is not available for scheduling: annual leave, sick days, off-shift hours, or training days. The scheduling engine and Gantt console respect absences and will not assign appointments during these periods.'),
  Q('What is the "Territory Hierarchy" concept in Advanced Field Service?',
    ['A) The org hierarchy applied to field service managers','B) Nested service territories (Country > Region > City > District) that define progressively smaller geographic zones — used to control scheduling scope, resource assignment, and optimization rollup levels','C) A hierarchy for field service product categories','D) The approval hierarchy for field service work orders'],
    'B','Service Territory Hierarchy allows nesting territories within parent territories. Resources are assigned to specific-level territories; work orders are scoped to territories. Scheduling policies can operate at different hierarchy levels for optimal resource utilisation.'),
  Q('What is "Guided Scheduling" in the Field Service Dispatcher Console?',
    ['A) A tutorial for new dispatchers learning the console','B) AI-powered candidate slot suggestions — when a dispatcher manually searches for appointment options, the system suggests the top scheduling candidates based on the active scheduling policy goals (travel time, skill match, SLA)','C) A Salesforce Einstein recommendation for work order prioritisation','D) A guided Flow for dispatchers to follow a standard operating procedure'],
    'B','Guided Scheduling presents dispatchers with ranked appointment slot candidates based on the configured Scheduling Policy objectives. Instead of manual searching, dispatchers see scored recommendations and can select the optimal slot with one click.'),
  Q('Universal Containers tracks parts used during service visits for billing and inventory. Which Field Service objects manage this?',
    ['A) Products consumed are tracked via Case Comments','B) Product Consumed (records parts used per Work Order Line Item) and Product Request/Transfer (manages requesting and moving parts from inventory locations to technicians) — maintaining accurate inventory levels','C) A custom junction object between Work Order and Product2','D) Line items on the Service Report PDF only'],
    'B','Field Service inventory management: Product Consumed records each part used on a Work Order Line Item (with quantity and unit price for billing). Product Requests/Transfers manage moving stock between warehouses, mobile vans, and technicians — providing end-to-end inventory traceability.'),
],

'process-automation-accredited.html': [
  Q('What is the Salesforce Process Automation Accredited Professional credential focused on?',
    ['A) Managing Salesforce projects using Agile','B) Advanced Salesforce automation using Flow Builder — complex flows, subflows, scheduled paths, orchestration flows, error handling, and integrating automation with Apex for performance-critical scenarios','C) Traditional process management and BPM theory','D) Salesforce Workflow Rules and Process Builder administration'],
    'B','Process Automation Accredited Professional validates expertise in Salesforce Flow: advanced flow patterns, flow types (screen flows, record-triggered, scheduled, platform event-triggered, Apex-invoked), error handling, subflows, flow for Slack, and when to use Flow vs Apex.'),
  Q('What is the "Orchestration Flow" type in Salesforce and when is it used?',
    ['A) A Flow that orchestrates multiple Salesforce orgs simultaneously','B) A long-running, multi-step business process Flow that can pause, wait for human interactions (approvals, assigned work items), and resume — ideal for complex approval chains or sequential business workflows spanning days or weeks','C) An asynchronous Flow replacing Apex Batch jobs','D) A Flow type for orchestrating multiple API calls'],
    'B','Flow Orchestration (Orchestrator) enables multi-step, multi-user workflows: Stage 1 (legal review) → pause → Stage 2 (finance approval) → pause → Stage 3 (executive sign-off). Each stage can have assigned work items routed to specific users or queues.'),
  Q('What is a "Scheduled Path" in a Record-Triggered Flow?',
    ['A) A flow path that runs on a weekly schedule only','B) A path that executes at a configurable time offset from a record\'s date field — enabling time-based automation like "send follow-up if no response in 3 days" without a separate Scheduled Flow','C) A path for scheduling calls using Salesforce Scheduler','D) An alternative entry point for the same flow triggered by a different event'],
    'B','Scheduled Paths in Record-Triggered Flows fire at a time offset relative to a date field (e.g., 3 days after Lead Created Date, or 24 hours before Opportunity Close Date). They replace many Workflow time-based rules with a more powerful, unified tool.'),
  Q('What is the recommended approach for a Flow that processes 50,000 records daily?',
    ['A) A Record-Triggered Flow on each record save','B) A Scheduled Flow that queries and processes records in batches — or a Batch Apex class called from a Flow via an Invocable Method for very high volumes requiring parallel processing','C) A Screen Flow run manually by an admin daily','D) Process Builder chained workflow rules'],
    'B','For large-scale batch processing, Scheduled Flows with efficient SOQL and bulkified DML are appropriate for moderate volumes. For 50,000+ records requiring parallel processing or complex transformations, an Apex Batch job called via Flow\'s Invocable Method is more performant.'),
  Q('What is a "Fault Path" in Salesforce Flow?',
    ['A) A path taken when a flow is cancelled by the user','B) An error handling branch that executes when a flow element fails — capturing the error message, logging it, sending notifications, or gracefully ending the flow rather than presenting a generic error to the user','C) A path for handling invalid screen flow input','D) A debug path visible only in Flow Builder'],
    'B','Fault Paths handle runtime errors on specific elements (Save Records, Send Email, Apex Action). Without a fault path, any element failure stops the flow with a system error. Adding a fault path lets you log errors, alert admins, or execute recovery logic gracefully.'),
  Q('When should a developer choose Apex over Flow for automation?',
    ['A) Always — Apex is always preferable to Flow','B) When the logic requires complex data manipulation beyond Flow\'s capabilities, bulk processing exceeding Flow\'s governor limits, or fine-grained control over error handling and transaction boundaries','C) When the org has more than 100 users','D) When the automation needs to send an email'],
    'B','Choose Apex over Flow when: logic is too complex for Flow (advanced string manipulation, recursive structures), bulk processing needs Batch Apex\'s chunked execution model, or when you need precise transaction control. Flow should be the first choice for most automation.'),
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

print(f'\nBatch 4 done. {updated} pages updated.')
