"""
Batch 7: Marketing Cloud tracks, MuleSoft variants, Slack Developer, Sales Professional,
Media Cloud, Communications Cloud, and remaining pages.
All questions are unique and cert-specific.
"""
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import time

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

def Q(n, q, opts, ans, exp):
    opts_html = ''.join(
        f'<p style="margin:4px 0 4px 12px;font-size:0.88rem;color:#374151;">{o}</p>'
        for o in opts)
    return f'''<div style="margin-bottom:18px;padding:16px 20px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;">
<p style="font-weight:700;color:#1e3a8a;margin:0 0 8px;font-size:0.92rem;"><strong>Q{n}.</strong> {q}</p>
{opts_html}
<details style="margin-top:10px;">
<summary style="cursor:pointer;font-size:0.85rem;color:#1e4db7;font-weight:600;padding:6px 10px;background:#eff6ff;border-radius:6px;list-style:none;">&#9658; Show Answer</summary>
<div style="margin-top:8px;padding:12px 16px;background:#ecfdf5;border-left:4px solid #10b981;border-radius:0 6px 6px 0;">
<p style="margin:0;font-size:0.88rem;color:#065f46;">&#10003; <strong>Correct: {ans}</strong> &#8212; {exp}</p>
</div>
</details>
</div>'''

def make_pq_html(cert_name, qs):
    body = '\n'.join(Q(i+1, q['q'], q['opts'], q['ans'], q['exp']) for i,q in enumerate(qs))
    return f'''<div style="margin:32px 0;">
<h2 style="font-size:1.1rem;font-weight:700;color:#1e3a8a;border-left:4px solid #1e4db7;padding-left:12px;margin:0 0 6px;">Practice Exam Questions — {cert_name}</h2>
<p style="font-size:0.85rem;color:#64748b;margin:0 0 18px;">Scenario-based questions mirroring the actual exam style. Expand each answer only after attempting the question.</p>
{body}
</div>'''

PAGES = {

'salesforce-marketing-cloud-engagement.html': {
  'name': 'Marketing Cloud Engagement Administrator',
  'qs': [
    {'q':'A Marketing Cloud admin needs to prevent a specific business unit from sending emails to contacts in the parent business unit\'s suppression list. Which configuration ensures this?',
     'opts':['A) Add the suppression list to each child BU\'s All Subscribers list manually','B) Configure a Publication List at the Enterprise (parent) level and apply it as a suppression list across all BUs','C) Set the child BU to "Lock" mode so it cannot override the parent unsubscribes','D) Use a Data Extension filter in each child BU to exclude suppressed contacts'],
     'ans':'B','exp':'An Enterprise-level Publication List acts as a master suppression source. When applied across BUs, any unsubscribe or suppression entry in the parent list is respected by all child BU sends without requiring manual list maintenance per BU.'},
    {'q':'An admin wants to ensure that Marketing Cloud automatically retries failed email sends due to temporary SMTP errors. Which send management feature addresses this?',
     'opts':['A) Configure a Retry policy in the Delivery Profile','B) Enable "Send Throttling" in Email Studio settings','C) Marketing Cloud automatically handles soft bounce retries via its MTA; admins should monitor Bounce Management settings for retry attempts and frequency','D) Set up an Automation Studio job to re-send to bounced addresses daily'],
     'ans':'C','exp':'Marketing Cloud\'s MTA (Message Transfer Agent) automatically retries soft bounces for a configurable period. Admins configure Bounce Management settings (retry duration, frequency) in Email Studio rather than building manual retry automations.'},
    {'q':'A Marketing Cloud admin must ensure that transactional emails (order confirmations) can be sent to contacts who have unsubscribed from commercial emails. How is this configured?',
     'opts':['A) Set the subscriber status to "Active" using the API before each transactional send','B) Use a Send Classification set to "Transactional" — transactional sends bypass commercial opt-out rules','C) Remove unsubscribed contacts from the All Subscribers list before sending','D) Create a separate Marketing Cloud account (BU) for transactional sends only'],
     'ans':'B','exp':'Send Classifications with a "Transactional" CAN-SPAM classification bypass commercial unsubscribe lists. Order confirmations, password resets, and receipts must be sendable to opted-out contacts. The Transactional classification enables this legally.'},
    {'q':'Which Marketing Cloud Engagement permission model controls which users can view and modify specific Data Extensions within a business unit?',
     'opts':['A) Profile & Subscriber attributes at the Subscriber level','B) Folder permissions in Content Builder','C) Data Extension permissions set in Email Studio > Admin > Data Management, controlling access by Marketing Cloud user role','D) Salesforce Connected App permissions delegated via Marketing Cloud Connect'],
     'ans':'C','exp':'Marketing Cloud uses Role-Based Access Control (RBAC). Data Extension access is controlled by Marketing Cloud user roles (Admin, Analyst, Content Creator, etc.). Admins can further restrict DE access by assigning users to specific business units.'},
    {'q':'A Marketing Cloud admin is troubleshooting a send that completed but shows 0 opens after 48 hours. Open tracking is enabled. What is the most likely cause to investigate first?',
     'opts':['A) The email was blocked by all recipient email servers','B) The tracking pixel (1×1 image) was blocked by recipient email clients that disable remote image loading by default','C) The Send Definition used the wrong Data Extension','D) The Sender Authentication Package (SAP) is misconfigured'],
     'ans':'B','exp':'Open tracking relies on a 1×1 invisible tracking image. Many email clients (Outlook, iOS Mail with MPP) block or pre-cache images, registering 0 or inflated opens. This is a systemic industry issue, not necessarily a Marketing Cloud error.'},
    {'q':'An admin needs to deduplicate contacts in a Data Extension before a send — removing all but the most recent record per email address. Which Marketing Cloud tool handles this most efficiently?',
     'opts':['A) Automation Studio with a SQL Query Activity','B) Contact Builder deduplication settings','C) Data Filter with a unique email filter','D) Journey Builder entry source with deduplicate enabled'],
     'ans':'A','exp':'A SQL Query Activity in Automation Studio can run a ROW_NUMBER() OVER (PARTITION BY EmailAddress ORDER BY CreatedDate DESC) query to select only the most recent record per email, writing the deduplicated output to a target DE before the send.'},
    {'q':'Universal Containers wants Marketing Cloud sends to come from their corporate domain (marketing@universalcontainers.com) with proper SPF, DKIM, and DMARC authentication. Which Salesforce product must be provisioned?',
     'opts':['A) Marketing Cloud Connect DNS records','B) Sender Authentication Package (SAP) — includes private domain, SAP-validated IP, and branded tracking/unsub links','C) Marketing Cloud Administrator profile with domain manager access','D) SSL Certificate on the Marketing Cloud instance'],
     'ans':'B','exp':'The Sender Authentication Package (SAP) includes: a Private Domain for From addresses, a branded tracking domain, a dedicated IP pool, and DKIM signing. Together, these enable proper SPF, DKIM, and DMARC alignment — critical for deliverability.'},
  ]
},

'salesforce-marketing-cloud-email.html': {
  'name': 'Marketing Cloud Email Specialist',
  'qs': [
    {'q':'A Marketing Cloud email campaign has a 5% hard bounce rate after the first send to a new list. What is the most appropriate next step?',
     'opts':['A) Immediately re-send to the bounced addresses','B) Remove all hard bounced addresses permanently from the sending list and investigate list quality/acquisition source','C) Switch from Bulk to Transactional send classification','D) Reduce the email frequency to reduce bounce rate'],
     'ans':'B','exp':'Hard bounces (invalid addresses) must be suppressed permanently. Continuing to send to them damages sender reputation and IP health. The list acquisition source should be audited to prevent future invalid addresses from entering the system.'},
    {'q':'An email has a high click rate but the landing page shows almost no form completions. The email content and call-to-action copy are consistent. Which factor should the specialist investigate?',
     'opts':['A) The email subject line is misleading subscribers','B) The email open rate is too low','C) The landing page experience — load time, mobile responsiveness, form complexity, or content mismatch with email promise','D) The send classification is set to Transactional instead of Commercial'],
     'ans':'C','exp':'High clicks but low conversions indicate the drop-off is at the landing page, not the email. Investigate: page load speed, mobile layout, form friction (too many fields), and whether the page content matches the email\'s value promise ("click scent" continuity).'},
    {'q':'Which AMPscript function retrieves a field value from a related Data Extension lookup by matching a key?',
     'opts':['A) AttributeValue()','B) Lookup("DE_Name", "ReturnField", "LookupField", "LookupValue")','C) DataExtensionRowCount()','D) RetrieveDE()'],
     'ans':'B','exp':'The AMPscript Lookup() function retrieves a single field value from a named Data Extension by matching a lookup field/value pair: Lookup("Products", "ProductName", "ProductID", @ProductID). It\'s the core personalisation function for related DE data.'},
    {'q':'A dynamic email uses AMPscript IF/ELSE logic to show different product images based on subscriber gender stored in a Data Extension. Which AMPscript block syntax is correct?',
     'opts':['A) %%[if @gender == "F" then output("female_image") else output("male_image") endif]%%','B) %%[ IF @gender == "F" THEN ]%% <img female> %%[ ELSE ]%% <img male> %%[ ENDIF ]%%','C) {{#if gender == "F"}}<img female>{{else}}<img male>{{/if}}','D) <sfmc:if condition="gender=F"><img female></sfmc:if>'],
     'ans':'B','exp':'AMPscript uses %%[ ]%% blocks for logic and %%variable%% for output. The correct IF/THEN/ELSE/ENDIF syntax places HTML between the logic tags: %%[IF @gender == "F" THEN]%% HTML for female %%[ELSE]%% HTML for male %%[ENDIF]%%.'},
    {'q':'A specialist needs to send a time-zone-optimised email campaign so each subscriber receives the email at 10 AM in their local time. Which Marketing Cloud feature enables this?',
     'opts':['A) Schedule the send for 10 AM UTC and accept the global time difference','B) Send Time Optimisation (STO) via Einstein — schedules delivery at the optimal time per subscriber based on past engagement','C) Create 24 separate sends, one per time zone, triggered by an Automation','D) Use Journey Builder with a Wait activity per time zone'],
     'ans':'B','exp':'Einstein Send Time Optimisation (STO) analyses each subscriber\'s historical engagement patterns and schedules email delivery at the time they are most likely to open, automatically handling time zones — without manual multi-send complexity.'},
    {'q':'What is the difference between a "Soft Bounce" and a "Hard Bounce" in email deliverability?',
     'opts':['A) Soft bounces are bounces from Gmail; hard bounces are from corporate domains','B) Soft bounces are temporary delivery failures (mailbox full, server unavailable) — Marketing Cloud retries; hard bounces are permanent failures (invalid address) — address is auto-suppressed','C) Both types are handled the same way by Marketing Cloud','D) Hard bounces trigger an unsubscribe; soft bounces do not'],
     'ans':'B','exp':'Soft bounces = temporary issues (full inbox, server timeout) — SFMC retries for ~72 hours. Hard bounces = permanent failures (invalid/non-existent address) — SFMC immediately flags the address and suppresses future sends to protect sender reputation.'},
    {'q':'A specialist wants to ensure the email renders correctly across Gmail, Outlook 2019, and Apple Mail before sending to 500,000 subscribers. Which Marketing Cloud feature supports this pre-send check?',
     'opts':['A) Send Preview in Email Studio','B) Litmus or Email on Acid integration via Content Builder inbox preview — renders the email across 100+ email client environments','C) Test Send to 5 internal addresses in different email clients','D) Preview in the Marketing Cloud mobile app'],
     'ans':'B','exp':'Marketing Cloud Content Builder integrates with Litmus and Email on Acid for inbox previews. These services render screenshots of the email across 100+ email client/OS combinations, enabling pre-send rendering validation at scale.'},
  ]
},

'salesforce-marketing-cloud-engagement_22.html': {
  'name': 'Marketing Cloud Engagement Consultant',
  'qs': [
    {'q':'A client wants to migrate from batch-and-blast email campaigns to personalised, trigger-based journeys. Which Marketing Cloud feature is the foundation for this transformation?',
     'opts':['A) Automation Studio scheduled sends','B) Journey Builder with event-driven entry sources (API Event, Data Extension entry, Salesforce entry)','C) Content Builder dynamic content blocks','D) Einstein Content Selection'],
     'ans':'B','exp':'Journey Builder is the MC engine for event-triggered, multi-step customer journeys. Triggered entry sources (purchase event, form submission, CRM update) replace scheduled batch sends, enabling 1:1 contextual communication at scale.'},
    {'q':'A consultant is designing a re-engagement journey for subscribers who haven\'t opened any email in 6 months. After 3 attempts with no engagement, subscribers should be suppressed. Which Journey Builder activities implement this?',
     'opts':['A) Email → Wait 1 week → Decision Split (opened?) → Email → Wait 1 week → Decision Split → Email → Update Contact (suppress)','B) Three separate Automation Studio sends, filtered by last open date','C) A Data Extension filter that auto-removes non-openers weekly','D) An Engagement Split in Journey Builder that routes non-openers to a suppression Data Extension update'],
     'ans':'A','exp':'Journey Builder\'s Engagement Split (or Decision Split on Email Open) evaluates engagement after each email. After 3 no-engagement paths, an Update Contact activity sets the subscriber\'s status to Unsubscribed or updates a suppression DE — all within one automated journey.'},
    {'q':'A retail client wants to send abandoned cart emails via Marketing Cloud triggered by B2C Commerce events. Which integration architecture is recommended?',
     'opts':['A) Export B2C Commerce cart data nightly to an SFTP file; Automation Studio imports and sends','B) B2C Commerce order hook triggers a Marketing Cloud API Event, launching a Journey Builder journey with cart personalisation via AMPscript','C) Set up a Marketing Cloud Advertising Studio campaign targeting cart abandoners on social media instead','D) Use Marketing Cloud Connect to sync B2C Commerce orders to Salesforce, then trigger via Salesforce entry'],
     'ans':'B','exp':'Real-time cart abandonment requires an event-driven trigger. B2C Commerce hooks call the MC REST API to fire an API Event, launching a Journey for the specific contact with cart data passed as journey attributes for AMPscript personalisation.'},
    {'q':'A consultant is asked to implement a preference center so subscribers can choose which email types they receive. Which Marketing Cloud objects support subscription-level preference management?',
     'opts':['A) Data Extensions with a boolean field per email type','B) Publication Lists — subscribers can opt in/out of specific lists; preferences are tracked at the List Subscriber level','C) All Subscribers status (Active/Unsubscribed) per email type','D) Profile Attributes with picklist values for email type preferences'],
     'ans':'B','exp':'Publication Lists represent distinct email programs (newsletters, promotions, product updates). A CloudPages preference center lets subscribers manage their Publication List subscriptions. Status per list is stored at the List Subscriber level independently from All Subscribers.'},
    {'q':'A financial services client needs to ensure Marketing Cloud emails are never sent to contacts that have opted out in their CRM (Salesforce). What is the recommended suppression approach?',
     'opts':['A) Export CRM opt-outs daily to an SFTP file and import to a Marketing Cloud suppression list','B) Use Salesforce Marketing Cloud Connect — the native sync creates a Salesforce Data Extension; a suppression list query filters out opted-out contacts before each send','C) Manually check CRM opt-outs before each campaign','D) Set CRM opt-outs as "Unsubscribed" in All Subscribers via a nightly Automation'],
     'ans':'B','exp':'Marketing Cloud Connect syncs Salesforce contact opt-out fields to a Synchronized Data Extension. A SQL Query in Automation Studio or a Journey Builder filter can exclude contacts where the opt-out field is True before any send — no manual exports needed.'},
    {'q':'A client\'s transactional email open rate suddenly dropped from 35% to 8% after migrating to a new IP address. What is the most likely cause?',
     'opts':['A) The email content triggered spam filters','B) The new IP has no sending reputation (cold IP) and is being throttled or filtered by ISPs — IP warming is required','C) The Send Classification was accidentally changed from Transactional to Commercial','D) The Sender Authentication Package was not migrated to the new IP'],
     'ans':'B','exp':'A new IP address starts with zero reputation. ISPs throttle or filter mail from cold IPs. IP warming — gradually increasing send volume over 4-8 weeks — builds reputation by demonstrating consistent sending patterns and high engagement rates.'},
    {'q':'A Marketing Cloud consultant needs to report on the revenue directly generated by email campaigns. Which Marketing Cloud feature enables this attribution?',
     'opts':['A) Email Studio Tracking reports showing clicks','B) Einstein Engagement Scoring per campaign','C) Marketing Cloud Intelligence (Datorama) with revenue data connected from B2C Commerce or a custom data stream','D) UTM parameter tracking with Google Analytics integration and revenue import via a Data Extension'],
     'ans':'C','exp':'Marketing Cloud Intelligence (formerly Datorama) connects email engagement data with revenue data from commerce platforms. Attribution models (first touch, last touch, multi-touch) can be applied to measure campaign revenue contribution — far beyond basic click tracking.'},
  ]
},

'salesforce-marketing-cloud-engagement_97.html': {
  'name': 'Marketing Cloud Engagement Developer',
  'qs': [
    {'q':'A developer needs to create a triggered email send via the Marketing Cloud REST API when a user submits a form on an external website. Which API endpoint and payload structure is used?',
     'opts':['A) POST /messaging/v1/email/definitions/{definitionKey}/send with subscriber and attribute data','B) POST /v1/contacts/actions/delete with the email address','C) GET /email/v1/message/{messageKey} to retrieve and re-send','D) PATCH /messaging/v1/email/definitions to update the send definition inline'],
     'ans':'A','exp':'The Transactional Messaging REST API endpoint POST /messaging/v1/email/definitions/{definitionKey}/send triggers a single transactional email. The payload includes the subscriber key, email address, and any personalisation attributes to inject via AMPscript.'},
    {'q':'A developer needs to retrieve all subscribers who opened a specific email send in the last 30 days using the SOAP API. Which API object and retrieve filter is used?',
     'opts':['A) Query the OpenEvent object filtered by SendID and EventDate within last 30 days','B) Retrieve the EmailSendDefinition object with an open count filter','C) Call the REST Tracking API /email/v1/tracking/opens','D) Run a SQL Query Activity against the _Open data view in Contact Builder'],
     'ans':'A','exp':'The SOAP API\'s OpenEvent tracking object stores per-subscriber open records. Retrieving OpenEvent with a filter on SendID and EventDate >= (today - 30 days) returns all openers for that send. The _Open data view (in SSJS/SQL) is the equivalent approach for Automation Studio.'},
    {'q':'A developer is building a CloudPages landing page that must look up a subscriber\'s purchase history from a related Data Extension and display their last 3 purchases. Which AMPscript function retrieves multiple rows?',
     'opts':['A) Lookup() — returns a single field value from one matching row','B) LookupRows() — returns a rowset of all matching rows; iterate with Row() and Field()','C) DataExtensionRowCount() — counts matching rows','D) RetrieveDE() — returns all DE records paginated'],
     'ans':'B','exp':'LookupRows("PurchaseHistory_DE", "SubscriberKey", @subKey) returns a rowset of all matching records. Use RowCount() to get the total, then FOR i=1 TO 3 DO ... Row(rowset, i) ... NEXT @i to iterate and display the last 3 purchase rows.'},
    {'q':'A developer must post a custom event to Journey Builder from an external system to move a contact into a journey when they make a purchase. Which API is used?',
     'opts':['A) POST /interaction/v1/events with the EventDefinitionKey and contact data','B) POST /journeys/v1/contacts with a journey ID and contact details','C) PATCH /contacts/v1/contactevents to trigger an event','D) GET /interaction/v1/journeys to retrieve available journeys and then POST to the first one'],
     'ans':'A','exp':'The Interactions REST API endpoint POST /interaction/v1/events fires a Journey Builder API Event. The payload includes the EventDefinitionKey (configured in the Journey) and contact data (ContactKey, email, attributes). This entry source launches the contact into the journey.'},
    {'q':'A developer is writing SSJS (Server-Side JavaScript) in a CloudPage to interact with Marketing Cloud data. Which SSJS Platform method retrieves rows from a Data Extension?',
     'opts':['A) Platform.Load("Core","1.1.1"); then var de = DataExtension.Init("DE_Name"); var rows = de.Rows.Retrieve(filter)','B) SQL.Execute("SELECT * FROM DE_Name WHERE SubscriberKey=@key")','C) HTTP.Get("/dataextension/rows?name=DE_Name")','D) Core.DataExtension.GetRows("DE_Name", filter)'],
     'ans':'A','exp':'SSJS uses the Platform.Load("Core","1.1.1") library. DataExtension.Init("DE_Name") initialises the DE object, and de.Rows.Retrieve(filter) returns matching rows as an object array. This is the standard SSJS pattern for reading DE data in CloudPages.'},
    {'q':'A developer needs to build a real-time preference centre that updates subscriber attributes and Publication List subscriptions when a user submits a form. Which combination is required?',
     'opts':['A) A CloudPages form + AMPscript UpsertDE() + AMPscript SetSubscriberField("Status","unsubscribed") per list','B) A static HTML form emailed to subscribers with a mailto link','C) An Automation Studio Data Import to overwrite the All Subscribers list daily','D) A Journey Builder Update Contact activity triggered by a weekly batch'],
     'ans':'A','exp':'A CloudPages form with AMPscript handles real-time preference updates. UpsertDE() updates custom profile attributes in the Profile Attribute DE. SetSubscriberField() or LogUnsubEvent() updates Publication List subscription status instantly on form submission.'},
    {'q':'A developer must call an external REST API from inside a Marketing Cloud Script Activity in Automation Studio. The API requires OAuth 2.0 client credentials. Which SSJS approach handles this?',
     'opts':['A) var req = HTTP.Get("https://api.external.com/token?client_id=x&client_secret=y")','B) Use HTTP.Post() to get an access token from the OAuth token endpoint with client_id and client_secret, extract the token, then HTTP.Get/Post the resource endpoint with Authorization: Bearer header','C) Store the token in a Data Extension and retrieve it with Lookup()','D) Use the SSJS Credential object to auto-inject OAuth tokens'],
     'ans':'B','exp':'SSJS in Automation Studio uses HTTP.Post() to call the OAuth token endpoint with client_id, client_secret, and grant_type=client_credentials. The response token is parsed (Platform.Function.ParseJSON or Stringify), then used in subsequent HTTP calls with the Bearer token header.'},
  ]
},

'salesforce-marketing-cloud-account.html': {
  'name': 'Marketing Cloud Account Engagement (Pardot) Consultant',
  'qs': [
    {'q':'A B2B company uses Account Engagement (Pardot) and Sales Cloud. A prospect submits a high-intent form and scores above threshold. What is the recommended automated next step?',
     'opts':['A) Email the prospect a brochure automatically','B) Completion action assigns the prospect to a Sales Cloud queue via Salesforce connector sync and notifies the rep via Salesforce task','C) Move the prospect into a nurture email drip campaign','D) Increase the prospect grade without any automated action'],
     'ans':'B','exp':'In Account Engagement, a high-intent form completion action can assign the prospect to a Sales Cloud user or queue and create a Salesforce task for the rep. This ensures hot prospects are immediately routed for follow-up — the core B2B lead handoff pattern.'},
    {'q':'A marketing team wants to nurture cold prospects over 6 months with a series of emails, with branching based on email opens and form submissions. Which Account Engagement feature manages this?',
     'opts':['A) Completion Actions on individual emails','B) Engagement Studio — a visual journey builder with listen/action/trigger logic for nurture sequences','C) Automation Rules with re-evaluation enabled','D) Pardot Email Templates in the Drafts folder'],
     'ans':'B','exp':'Engagement Studio is Pardot\'s multi-step nurture automation tool. It supports email sends, wait steps, decision forks (opened email? submitted form?), and action steps — enabling complex 6-month nurture sequences with branching logic.'},
    {'q':'What is the difference between a Pardot Score and a Pardot Grade?',
     'opts':['A) Score and Grade measure the same thing — both track prospect engagement','B) Score measures prospect engagement level (implicit interest via clicks, form fills, page views); Grade measures profile fit (explicit match to the ideal customer profile based on job title, industry, company size)','C) Score is set manually by sales; Grade is calculated by Marketing Cloud','D) Grade is the score normalised to a letter value; they are directly correlated'],
     'ans':'B','exp':'Score (0-100+) is activity-based: page views, email clicks, form submissions increase it. Grade (A-F) is profile-based: matching a prospect\'s attributes (job title, industry, location) to the ICP. A great prospect has both a high score AND a high grade.'},
    {'q':'Account Engagement is connected to Sales Cloud. A prospect is already a Salesforce Lead. The rep converts the Lead to a Contact. What happens to the Pardot prospect record?',
     'opts':['A) The prospect is deleted and must be re-created as a Contact in Pardot','B) Account Engagement automatically re-maps the prospect to the new Contact record via the Salesforce connector sync','C) The prospect remains linked to the Lead indefinitely; Contacts are not synced','D) A duplicate prospect is created linked to both the Lead and Contact'],
     'ans':'B','exp':'Account Engagement\'s connector maps prospects to both Leads and Contacts. When a Lead is converted, the sync detects the new Contact record and re-links the Pardot prospect to the Contact, preserving all activity history. No manual intervention is needed.'},
    {'q':'A Pardot admin wants to automatically add prospects who visit the pricing page 3+ times in 30 days to a "Hot Prospects" list. Which automation handles this?',
     'opts':['A) Completion Action on the pricing page asset','B) Segmentation Rule (static, one-time evaluation)','C) Automation Rule with criteria "page views of /pricing > 3 in last 30 days" and action "Add to List: Hot Prospects" (re-evaluate daily)','D) Dynamic List with a page view filter'],
     'ans':'C','exp':'Automation Rules continuously re-evaluate prospects against criteria. An Automation Rule checking cumulative /pricing page views > 3 within 30 days, with re-evaluation enabled, will add qualifying prospects to the Hot Prospects list as they cross the threshold.'},
    {'q':'A Pardot consultant needs to track email links so that link clicks increment the prospect\'s score and appear in activity history. What must be done to links in Pardot emails?',
     'opts':['A) Manually copy the Pardot tracking domain into each link href','B) Nothing — all links in Pardot emails are automatically tracked via Pardot\'s click tracking redirect when sent through the Account Engagement email builder','C) Add ?utm_source=pardot to every link in the email template','D) Use the HML merge field for links to enable tracking'],
     'ans':'B','exp':'Account Engagement automatically wraps all links in Pardot emails with click tracking redirects when sent via the platform. No manual UTM parameters or special link syntax is needed — Pardot records each click as an activity and increments the score.'},
    {'q':'Which Account Engagement report shows how many prospects passed through each stage of an Engagement Studio program and where drop-offs occurred?',
     'opts':['A) Lifecycle Report','B) Engagement Studio Program Report showing step-level email metrics and branching flow statistics','C) Pipeline Report grouped by nurture stage','D) Custom Salesforce report joining Pardot activities to Campaign Members'],
     'ans':'B','exp':'The Engagement Studio Program Report provides step-level analytics: how many prospects reached each step, email open/click rates per step, and which branch paths were taken. This makes drop-off points and underperforming steps immediately visible.'},
  ]
},

'salesforce-marketing-cloud-account_22.html': {
  'name': 'Marketing Cloud Account Engagement Specialist',
  'qs': [
    {'q':'A Pardot specialist sets up a Landing Page with a Form. After publishing, the form submissions are not being captured. What should be checked first?',
     'opts':['A) The landing page URL is not indexed by Google','B) The Pardot tracking code is missing from the landing page — form submissions require the Pardot tracking JavaScript to be present','C) The form has too many required fields','D) The Pardot account is in maintenance mode'],
     'ans':'B','exp':'Pardot Forms require the Pardot tracking JavaScript (piTracker) to be loaded on the page to capture submissions. If the tracking code is absent (e.g., embedded on an external page without the snippet), form activity will not be recorded.'},
    {'q':'A specialist needs to create a gated asset — a whitepaper that prospects can download only after completing a form. Which Pardot feature combination is used?',
     'opts':['A) Landing Page + Form + Completion Action "Redirect to file download URL"','B) Email link to the PDF file attached to a Prospect record','C) Salesforce Content delivery link set to require login','D) A CloudPages form linked to a Pardot campaign'],
     'ans':'A','exp':'Create a Pardot Landing Page with an embedded Form. The form\'s Completion Action redirects the prospect to the file URL (hosted on Pardot Files or an external URL) after successful submission. The asset is only accessible after form completion.'},
    {'q':'Pardot Scoring is set up with default rules. A prospect visits 5 pages (+5 each = +25), opens 3 emails (+3 each = +9), and submits 1 form (+50). What is the approximate default score?',
     'opts':['A) 75','B) 84','C) 50','D) 100'],
     'ans':'B','exp':'Default Pardot scoring: page views +5 each (5×5=25), email opens +3 each (3×3=9), form submission +50 (50). Total = 25+9+50 = 84. Understanding default scoring weights is essential for the specialist exam.'},
    {'q':'A specialist wants to send a one-off email to a specific list of 200 prospects who attended a webinar. Which Pardot feature is appropriate?',
     'opts':['A) Engagement Studio program with a one-time entry','B) List Email send — create an email, select the webinar attendee list, and send once','C) Automation Rule to send email when webinar tag is applied','D) Salesforce Campaign email send via CRM'],
     'ans':'B','exp':'A List Email (formerly one-time email blast) in Pardot sends a single email to a static or dynamic list. It\'s the appropriate tool for a targeted, non-nurture one-time communication to a specific segment like webinar attendees.'},
    {'q':'A Pardot specialist needs to prevent prospects from a specific competitor\'s email domain from entering any Pardot nurture programs. What is the correct approach?',
     'opts':['A) Create a Segmentation Rule excluding the competitor domain','B) Add the competitor\'s email domain to the Pardot Blacklist — all activity from that domain is ignored and prospects are not created','C) Use a Completion Action to remove prospects from lists if their email matches the domain','D) Set a Grade rule that downgrades competitor email domains to F'],
     'ans':'B','exp':'Pardot\'s Blacklist (Prospect Filters) allows blocking entire email domains or IP addresses. Prospects with blacklisted email addresses are not created in Pardot and their tracking activity is discarded — the cleanest way to exclude competitor or internal domains.'},
    {'q':'Which Pardot metric best indicates the quality of a landing page\'s form conversion?',
     'opts':['A) Unique visitors to the landing page','B) Number of email clicks driving traffic to the page','C) Conversion Rate — percentage of landing page visitors who submitted the form','D) Time spent on the landing page before bouncing'],
     'ans':'C','exp':'Landing page Conversion Rate (form submissions ÷ unique visitors × 100%) is the primary KPI for a gated content page. It measures how effectively the page persuades visitors to exchange their information for the offered asset.'},
    {'q':'A Pardot specialist is asked to sync a custom Salesforce field "Preferred Product" from the Contact to the Pardot prospect profile. What must be configured?',
     'opts':['A) Create a Pardot custom field matching the Salesforce field API name, then map it in the Salesforce–Pardot connector field mapping','B) Pardot automatically syncs all Salesforce Contact fields with no configuration','C) Create a Pardot Profile Attribute and enable "Sync from CRM" in the field settings','D) Export the Salesforce Contact list and import to Pardot with the Preferred Product column'],
     'ans':'A','exp':'Custom field sync requires: (1) creating a matching Pardot Custom Field, (2) mapping it to the Salesforce field in the Connector\'s Field Sync Settings. The mapping controls sync direction (Pardot→SF, SF→Pardot, or both) and conflict resolution.'},
  ]
},

'salesforce-mulesoft-developer-exam.html': {
  'name': 'MuleSoft Developer I (Mule-Dev-201)',
  'qs': [
    {'q':'A MuleSoft developer needs to expose an API that accepts customer orders in JSON and transforms them to XML before forwarding to a backend SOAP service. Which DataWeave pattern handles this transformation?',
     'opts':['A) Use the JSON to XML Transformer from the Core module with default mappings','B) Write a DataWeave script in a Transform Message component mapping the JSON payload fields to the XML schema structure','C) Configure the HTTP Listener to auto-convert JSON to XML','D) Use the MEL expression language to convert field types'],
     'ans':'B','exp':'DataWeave is MuleSoft\'s transformation language. A Transform Message component with a DataWeave script maps JSON input fields to XML output structure: %dw 2.0 output application/xml --- root: { field: payload.field }. No generic transformer handles complex custom mappings.'},
    {'q':'Which Anypoint Studio component is used to iterate over a collection (array) and apply a sub-flow to each element without blocking the main thread?',
     'opts':['A) For Each scope (synchronous iteration over collection)','B) Parallel For Each scope (concurrent processing of collection elements)','C) Until Successful scope with a retry count equal to array length','D) Scatter-Gather router sending to multiple endpoints'],
     'ans':'A','exp':'For Each iterates over a collection (array) sequentially, processing each element through its inner components. Parallel For Each processes elements concurrently. For typical ordered sequential processing, For Each is the correct choice.'},
    {'q':'A Mule application calls an external REST API that occasionally times out. The team wants to retry the call up to 3 times with a 2-second delay between attempts. Which component implements this?',
     'opts':['A) Until Successful scope — retries the enclosed flow components on failure, with configurable max retries and retry interval','B) For Each scope with a counter variable','C) Error Handler with On Error Continue and a Set Variable counter','D) Choice Router with a timeout condition branch'],
     'ans':'A','exp':'The Until Successful scope retries its enclosed processors a configured number of times (maxRetries) with a configurable delay (millisBetweenRetries) whenever they throw an error. It is purpose-built for retry logic on unreliable API calls.'},
    {'q':'A developer needs to read a message from an Amazon SQS queue and process it in a Mule flow. Which Anypoint connector handles SQS integration?',
     'opts':['A) HTTP Listener polling an SQS endpoint','B) Amazon SQS Connector — provides a Message Listener source that polls the queue and triggers the flow on new messages','C) JMS Connector configured with an Amazon SQS endpoint','D) File Connector reading from an S3 bucket as a proxy for SQS'],
     'ans':'B','exp':'The Amazon SQS Connector has a dedicated Message Listener event source that polls the SQS queue and triggers the Mule flow for each message. It handles SQS-specific features like visibility timeout and message deletion after processing.'},
    {'q':'In MuleSoft\'s API-led connectivity model, which layer is responsible for exposing business processes that orchestrate multiple System API calls?',
     'opts':['A) Experience API layer — formats data for the consuming app','B) System API layer — proxies the backend system directly','C) Process API layer — orchestrates system API calls to implement a business process','D) Gateway layer — handles authentication and throttling'],
     'ans':'C','exp':'The Process API layer sits between Experience and System layers. It implements business logic by orchestrating calls to multiple System APIs and combining responses, without exposing backend system details directly to consuming applications.'},
    {'q':'A Mule flow must route messages to different sub-flows based on the value of a "region" field in the JSON payload. Which Mule router implements this condition-based routing?',
     'opts':['A) Round Robin router distributing messages evenly','B) Choice Router evaluating DataWeave or MEL conditions on the payload field','C) Scatter-Gather sending to all routes simultaneously','D) First Successful router retrying until one route succeeds'],
     'ans':'B','exp':'The Choice Router evaluates conditions (DataWeave expressions or MEL) in sequence and routes the message to the first matching route. payload.region == "APAC" → APAC sub-flow; payload.region == "EMEA" → EMEA sub-flow; otherwise → Default route.'},
    {'q':'A developer configured a Mule HTTP Listener on port 8081. During local testing, the application fails to start with "Address already in use" error. What is the most likely cause and fix?',
     'opts':['A) The application requires a TLS certificate for port 8081','B) Another process (or a previously running Mule instance) is already bound to port 8081 — stop the conflicting process or change the HTTP Listener port','C) The Mule Runtime requires port 8082 for management and 8081 is reserved','D) The HTTP Listener domain is not configured in the global config'],
     'ans':'B','exp':'"Address already in use" means the OS socket on port 8081 is already bound by another process. Run lsof -i :8081 (Mac/Linux) to identify it. Either stop the conflicting process or change the Mule HTTP Listener to an available port (e.g., 8082).'},
  ]
},

'salesforce-mulesoft-developer-ii-exam.html': {
  'name': 'MuleSoft Developer II (Mule-Dev-301)',
  'qs': [
    {'q':'A MuleSoft developer needs to implement OAuth 2.0 client credentials security on a Mule API to ensure only registered clients with valid tokens can call it. Which policy should be applied in API Manager?',
     'opts':['A) Basic Authentication — Simple policy','B) OAuth 2.0 Access Token Enforcement policy pointing to an external OAuth provider or Anypoint Platform as the token validator','C) Client ID Enforcement policy with a static client ID list','D) IP Whitelist policy restricting access to corporate IP ranges'],
     'ans':'B','exp':'The OAuth 2.0 Access Token Enforcement policy in API Manager validates Bearer tokens against a configured OAuth provider (Anypoint, Okta, etc.). This ensures only clients with valid OAuth tokens (obtained via client credentials grant) can call the API.'},
    {'q':'In Anypoint Platform, which component tracks API versions, manages access policies, and allows consumers to discover and request access to APIs?',
     'opts':['A) Anypoint Studio','B) Anypoint Exchange — publishes API specs; API Manager — manages versions and policies; Access Management — controls user permissions','C) Runtime Manager for all API lifecycle functions','D) CloudHub for API deployment and governance'],
     'ans':'B','exp':'API Manager is where API versions are created, policies are applied (rate limiting, OAuth, etc.), and client applications request API access. Anypoint Exchange is the API catalog where consumers discover and consume API specs.'},
    {'q':'A Mule developer must implement a cache to avoid repeated calls to an expensive external API. Cached responses should expire after 10 minutes. Which Mule component provides this?',
     'opts':['A) Object Store with a TTL of 600 seconds configured as a caching layer in a Choice Router','B) Cache Scope with an Object Store caching strategy and an expiration time of 600 seconds','C) HTTP Listener cache headers (Cache-Control: max-age=600)','D) Until Successful scope holding the response for 10 minutes'],
     'ans':'B','exp':'The Cache Scope wraps components whose results should be cached. A caching strategy backed by an Object Store (with TTL of 600 seconds) returns the cached response on subsequent identical requests without invoking the downstream API.'},
    {'q':'A MuleSoft integration sends customer updates to 3 downstream systems simultaneously. All 3 must succeed; if one fails, the others should not be committed. Which pattern achieves this?',
     'opts':['A) For Each scope iterating over 3 target endpoints sequentially with error handling','B) Scatter-Gather with XA transaction across all 3 systems','C) Try scope with 3 sequential HTTP calls and On Error Continue on each','D) Three separate Mule flows triggered by a Platform Event'],
     'ans':'B','exp':'Scatter-Gather sends the message to all 3 routes concurrently and aggregates results. XA (distributed) transactions coordinate commit/rollback across all transactional resources — if one fails, all are rolled back. Note: all 3 systems must support XA transactions.'},
    {'q':'A developer needs to implement rate limiting on an API to allow 100 requests per minute per client application. Where is this policy configured in Anypoint Platform?',
     'opts':['A) In the Mule flow using a Throttling component','B) In API Manager on the API instance — apply the Rate Limiting (by client ID) SLA-based policy','C) In the HTTP Connector configuration with a max requests setting','D) In CloudHub worker settings limiting concurrent requests'],
     'ans':'B','exp':'SLA-based Rate Limiting is configured in API Manager. The policy enforces a per-client-ID request rate (100/minute) using the client_id sent in the request. Clients exceeding the limit receive a 429 Too Many Requests response.'},
    {'q':'A Mule application needs to connect to an on-premises Oracle database from CloudHub. The database is behind a corporate firewall with no inbound internet access. Which solution enables this connectivity?',
     'opts':['A) Open a firewall rule allowing CloudHub IP ranges to reach Oracle directly','B) Anypoint Runtime Fabric deployed on-premises to run the Mule app closer to Oracle','C) Anypoint VPN or Anypoint Private Cloud — or deploy to CloudHub and use a Dedicated Load Balancer with VPN to the corporate network','D) Use the Oracle JDBC driver with a public RDS proxy endpoint'],
     'ans':'C','exp':'CloudHub can connect to on-premises systems via Anypoint VPN (site-to-site IPSec tunnel from CloudHub VPC to the corporate network) or via a Dedicated Load Balancer with VPN. This avoids opening inbound firewall rules to CloudHub IPs.'},
    {'q':'What is the purpose of the Anypoint MQ connector in a Mule integration, and when should it be chosen over a VM connector?',
     'opts':['A) Anypoint MQ is for in-memory message passing within a single Mule application; VM connector is for cross-application','B) VM connector is synchronous; Anypoint MQ is asynchronous — choose Anypoint MQ for cross-application/cross-worker messaging, persistence, and durability; VM for in-app async within a single instance','C) Both are equivalent — choose based on the number of queues needed','D) Anypoint MQ connects to external MQ brokers (RabbitMQ, ActiveMQ); VM is the native Anypoint queue'],
     'ans':'B','exp':'VM queues are in-memory and single-instance — not suitable for multi-worker CloudHub deployments or cross-application messaging. Anypoint MQ is a fully managed, cloud messaging service with persistence, cross-application delivery, and CloudHub multi-worker support.'},
  ]
},

'salesforce-mulesoft-hyperautomation.html': {
  'name': 'MuleSoft Hyperautomation Developer',
  'qs': [
    {'q':'A company wants to automate a manual data entry process where an employee copies data from a PDF report into Salesforce. No API or direct integration exists. Which MuleSoft Hyperautomation component handles this?',
     'opts':['A) MuleSoft Composer connecting two SaaS systems','B) Anypoint RPA (Robotic Process Automation) — bots that mimic user interactions with desktop applications and web UIs without an API','C) A Mule flow with a PDF connector extracting structured data','D) MuleSoft Catalyst methodology for process redesign'],
     'ans':'B','exp':'Anypoint RPA automates UI-based tasks that lack APIs — clicking buttons, reading from screens, and entering data. It\'s the hyperautomation answer for legacy systems and desktop applications where no API integration is feasible.'},
    {'q':'MuleSoft Composer is best suited for which type of integration use case?',
     'opts':['A) Complex multi-system orchestration with custom DataWeave transformations','B) Connecting two SaaS applications (e.g., Salesforce and Slack) with pre-built connectors in a no-code/low-code flow, built by business users without developer support','C) On-premises ERP integration requiring JDBC database connections','D) High-volume batch processing of millions of records between systems'],
     'ans':'B','exp':'MuleSoft Composer is designed for business users to build point-to-point SaaS integrations using pre-built connectors and a visual flow builder — without writing code. It\'s ideal for simple SaaS-to-SaaS automation like Salesforce → Slack notifications.'},
    {'q':'A hyperautomation architect needs to decide between MuleSoft Composer and Anypoint Platform for a new integration. The integration requires custom DataWeave transformations, calls to 5 systems, and must handle 10,000 records per hour. Which should be chosen?',
     'opts':['A) MuleSoft Composer — it has no record volume limits','B) Anypoint Platform (Mule Developer) — for complex transformations, multi-system orchestration, and high-volume batch processing requiring full developer tooling','C) Salesforce Flow — it natively handles 10,000 records via batch elements','D) Both are equivalent; choose based on team preference'],
     'ans':'B','exp':'MuleSoft Composer is limited to simpler, low-code SaaS flows. Complex DataWeave transformations, multi-step orchestration, and high-volume batch processing require the full Anypoint Platform with Mule runtime. Composer cannot handle this complexity.'},
    {'q':'An Anypoint RPA bot needs to extract data from a PDF and enter it into a web browser form. Which RPA component type handles browser-based UI interaction?',
     'opts':['A) Desktop Recorder — captures keyboard and mouse actions on desktop apps','B) Web Recorder — captures interactions with web browser elements (clicks, form inputs, element extraction)','C) API Connector — calls the web form\'s underlying REST API instead of the UI','D) DataWeave Transformer — parses the PDF and generates form POST requests'],
     'ans':'B','exp':'Anypoint RPA\'s Web Recorder captures and replays browser-based UI actions: clicking buttons, filling form fields, extracting text from web elements. Desktop Recorder handles native desktop application automation.'},
    {'q':'Which Salesforce feature integrates natively with MuleSoft Composer to trigger a Composer flow when a Salesforce record changes?',
     'opts':['A) Platform Events published from a Salesforce Apex trigger','B) Salesforce New/Updated Record trigger in MuleSoft Composer — natively polls Salesforce for record changes and triggers the Composer flow','C) Salesforce Connect External Object change events','D) Scheduled Apex batch job calling MuleSoft Composer API'],
     'ans':'B','exp':'MuleSoft Composer has a built-in "New or Updated Record" trigger for Salesforce. It polls Salesforce for new or modified records matching a filter condition and triggers the Composer flow — no custom code or Platform Events required.'},
  ]
},

'salesforce-certified-slack-developer.html': {
  'name': 'Salesforce Slack Developer',
  'qs': [
    {'q':'A Slack developer is building an app that must respond to a slash command within 3 seconds or Slack will show an error. The processing takes up to 8 seconds. What is the correct pattern?',
     'opts':['A) Increase the Slack API timeout limit in the app configuration','B) Respond immediately with HTTP 200 and an acknowledgement, then use the response_url to post the actual result asynchronously after processing','C) Process synchronously but optimise the code to run in under 3 seconds','D) Use a Slack workflow to extend the timeout to 30 seconds'],
     'ans':'B','exp':'Slack requires an HTTP 200 ACK within 3 seconds of a slash command. For longer processing, respond immediately (200 + optional "Processing..." message), then use the response_url webhook to post the final result asynchronously — the standard deferred response pattern.'},
    {'q':'A developer wants to display a structured, interactive message in Slack that includes buttons, a dropdown, and a text input. Which Slack API framework should be used?',
     'opts':['A) Slack Incoming Webhooks with markdown formatting','B) Block Kit — Slack\'s UI framework for composing rich, interactive messages with action elements (buttons, selects, inputs) using JSON block structures','C) Slack Rich Text Format (RTF) with embedded HTML','D) Slack App Home with a tab-based layout'],
     'ans':'B','exp':'Block Kit is Slack\'s composable UI framework. Messages are built from JSON "blocks" (section, actions, input, context, divider) containing "elements" (buttons, static_select, plain_text_input). The Block Kit Builder tool lets developers preview layouts visually.'},
    {'q':'A Slack app needs to access a user\'s Slack data (DMs, channels) on their behalf. Which OAuth 2.0 grant type must the app use?',
     'opts':['A) Client Credentials — machine-to-machine, no user context','B) Authorization Code — redirects the user to Slack for login, then exchanges an auth code for a user-scoped access token','C) Resource Owner Password Credentials — user supplies username/password directly to the app','D) Implicit — app receives token directly in the redirect URL'],
     'ans':'B','exp':'Accessing user-specific Slack data requires a user token obtained via the OAuth 2.0 Authorization Code flow. The user authenticates with Slack, approves the requested scopes, and the app exchanges the auth code for a token. Slack does not support Implicit or ROPC flows.'},
    {'q':'A developer wants the Slack app to receive notifications when a specific event happens in Slack (e.g., a message is posted in a channel). Which Slack API mechanism handles this?',
     'opts':['A) Polling the Slack REST API /conversations.history endpoint every 30 seconds','B) Events API — subscribe to event types in the app configuration; Slack delivers HTTP POST payloads to the app\'s Request URL when subscribed events occur','C) Slack Streaming API via a persistent WebSocket connection','D) Slack Webhooks pushing events to the app\'s database'],
     'ans':'B','exp':'The Slack Events API is the recommended event-driven approach. The app registers event subscriptions and a Request URL; Slack POSTs event payloads (message.channels, app_mention, etc.) to that URL in real-time. Socket Mode is an alternative for firewalled environments.'},
    {'q':'A Slack developer needs to open a modal dialog when a user clicks a button in a Slack message. Which API method and trigger type are required?',
     'opts':['A) chat.postMessage with a modal payload','B) views.open called with the trigger_id from the block_actions interaction payload','C) conversations.open followed by a modal message post','D) dialog.open with the action_id as the trigger'],
     'ans':'B','exp':'When a user clicks an interactive element (button), Slack sends a block_actions payload with a trigger_id (valid for 3 seconds). The app calls views.open with the trigger_id and a View payload (type: modal) to open the modal. The trigger_id is the authentication token for opening the modal.'},
    {'q':'A Slack app must store user-specific settings (e.g., preferred notification frequency) that persist between sessions. Where should this data be stored?',
     'opts':['A) In Slack message metadata fields — Slack stores and retrieves app data from message metadata','B) In the app\'s own external database or storage (e.g., Heroku Postgres, AWS DynamoDB) — Slack does not provide persistent app-specific data storage','C) In Slack user profile custom fields via the users.profile.set API','D) In a Slack channel topic as serialised JSON'],
     'ans':'B','exp':'Slack does not provide a built-in database for app data. User settings must be stored in the app\'s own backend (database, cache). Slack user profile custom fields can store small amounts of visible profile data, but are not appropriate for app configuration storage.'},
  ]
},

'salesforce-sales-professional.html': {
  'name': 'Salesforce Sales Professional Credential',
  'qs': [
    {'q':'A sales professional using Salesforce wants to quickly see all tasks due today, recent account activities, and their pipeline status in one place. Which Salesforce feature serves as the daily command centre?',
     'opts':['A) The Opportunities tab filtered by Close Date = today','B) The Salesforce Home Page with the Today\'s Tasks component, Recent Activity, and a Pipeline Report dashboard component','C) The Reports tab with saved pipeline reports','D) The Chatter feed filtered to show only account updates'],
     'ans':'B','exp':'The Salesforce Home Page (customised by admins or via user personalisation) combines Today\'s Tasks, the Activity Timeline, and embedded dashboard components like the pipeline chart — giving sales reps a single-screen daily briefing without tab-switching.'},
    {'q':'A sales rep needs to track a deal involving stakeholders from 5 different departments at the prospect company. Which Salesforce feature maps decision-makers, influencers, and blockers on a single Opportunity?',
     'opts':['A) Account Hierarchy showing parent/child accounts','B) Opportunity Contact Roles — assigns roles (Decision Maker, Champion, Economic Buyer, etc.) to Contacts related to the Opportunity','C) Chatter group for the deal team','D) Custom "Stakeholder" object with a lookup to Opportunity'],
     'ans':'B','exp':'Opportunity Contact Roles (native Salesforce feature) let reps associate multiple Contacts with an Opportunity and assign each a role (Decision Maker, Champion, Blocker, etc.). This maps the buying committee without custom objects.'},
    {'q':'A sales manager wants to identify which sales reps are falling behind on their quarterly quota. Which Salesforce feature provides this view without building a custom report?',
     'opts':['A) The Forecasting module with quota and forecast columns per rep','B) The Activities tab filtered by rep name','C) The Leads tab grouped by Lead Owner','D) A Chatter post asking reps to share their pipeline'],
     'ans':'A','exp':'Collaborative Forecasting shows each rep\'s quota, committed pipeline, best case, and open pipeline side by side for the current period. Managers instantly see who is behind quota and by how much, directly from the Forecasts tab.'},
    {'q':'A prospect asked for a proposal with 3 product options at different price points. The rep needs to attach the list price, a custom discount, and the final price for each product. Which Salesforce Sales Cloud feature stores this information?',
     'opts':['A) Opportunity Products with Price Book pricing (no discount tracking)','B) Quotes linked to the Opportunity, with Quote Lines for each product including Unit Price, Discount, and Net Price fields','C) A custom Proposal PDF attached as a Chatter file','D) A manually created Contact Note with the pricing details'],
     'ans':'B','exp':'Sales Cloud Quotes allow reps to create a formal quote from an Opportunity, add Quote Lines (products from a Price Book), apply per-line discounts, and generate a PDF. Multiple quote versions can be compared before one is synced back to the Opportunity.'},
    {'q':'A rep closed a deal and the customer signed the contract. The Opportunity Stage should now reflect the final status. Which Stage is conventionally used for a won deal?',
     'opts':['A) Closed','B) Closed Won','C) Contracted','D) Delivered'],
     'ans':'B','exp':'"Closed Won" is the standard Salesforce Opportunity Stage for successfully closed deals. It triggers revenue recognition in Forecasting, activates automated workflows (e.g., create onboarding Case), and removes the deal from the open pipeline.'},
    {'q':'Einstein Activity Capture is enabled for the sales team. What is the primary benefit for sales reps using Salesforce?',
     'opts':['A) Einstein scores each email and recommends replies','B) Emails and calendar events from Gmail or Outlook are automatically logged to the relevant Salesforce records, eliminating manual data entry','C) Einstein blocks emails from competitors from reaching the rep\'s inbox','D) Calendar events are converted to Salesforce Tasks automatically'],
     'ans':'B','exp':'Einstein Activity Capture (EAC) automatically captures emails and calendar events from Gmail or Outlook and logs them to the relevant Salesforce Lead, Contact, Account, and Opportunity records — without reps manually logging each activity.'},
  ]
},

'media-cloud-accredited-professional.html': {
  'name': 'Salesforce Media Cloud Accredited Professional',
  'qs': [
    {'q':'A media company uses Salesforce Media Cloud for advertising sales. A salesperson is building a proposal for a TV ad campaign with multiple flights (date ranges) across different dayparts. Which Media Cloud object represents a single flight within the campaign?',
     'opts':['A) Opportunity Product','B) Media Plan Line Item — represents a specific inventory unit, flight dates, and pricing within a Media Plan','C) Quote Line','D) Campaign Member'],
     'ans':'B','exp':'Media Cloud introduces the Media Plan and Media Plan Line Item objects. Each Line Item represents a specific inventory unit (e.g., Prime Time TV, 30-second spot) with flight dates, rate, and quantity — replacing generic Opportunity Products for media-specific deals.'},
    {'q':'A digital publisher needs to track the performance of ad impressions, clicks, and revenue across multiple campaigns in Salesforce Media Cloud. Which feature provides this post-campaign reporting?',
     'opts':['A) Standard Salesforce Reports on the Opportunity object','B) Media Cloud Ad Performance data — imported from the ad server and linked to Opportunity/Media Plan Line Items for reconciliation and billing','C) CRM Analytics dashboards built on custom objects','D) Salesforce Marketing Cloud Intelligence (Datorama) ad performance connectors'],
     'ans':'B','exp':'Media Cloud includes ad performance data reconciliation capabilities. Actual delivery data from ad servers (impressions, clicks) is imported and matched to planned Line Items, enabling billing reconciliation and campaign performance reporting within Salesforce.'},
    {'q':'A broadcasting company wants to manage rights and content licensing for their library of 50,000 video assets in Salesforce. Which Media Cloud feature handles rights and availability windows?',
     'opts':['A) Salesforce Files with custom metadata fields for rights dates','B) Rights and Availability Management in Media Cloud — tracks rights windows, territories, exclusivity, and platform availability per content asset','C) A custom Rights__c object with formula fields for expiry calculation','D) Salesforce Content Management System (CMS) with content scheduling'],
     'ans':'B','exp':'Media Cloud\'s Rights and Availability Management is purpose-built for content licensing. It tracks rights windows (start/end dates), territories, exclusivity terms, and distribution platforms per asset — enabling sales teams to instantly check what can be sold.'},
    {'q':'A media company\'s subscription management team needs to handle subscriber renewals, upgrades, and cancellations in Salesforce. Which Salesforce product, combined with Media Cloud, manages subscription lifecycle?',
     'opts':['A) CPQ (Configure Price Quote) for subscription quoting only','B) Salesforce Revenue Cloud (Billing) managing subscription orders, billing cycles, amendments, and renewals natively within Salesforce','C) A custom Subscription__c object with process automation','D) Marketing Cloud Journey Builder for renewal email sequences only'],
     'ans':'B','exp':'Salesforce Revenue Cloud (Billing) manages subscription lifecycle: initial order, recurring billing, amendments (upgrades/downgrades), prorations, and renewals — all natively within Salesforce. Media Cloud provides the media-specific objects while Billing handles the recurring revenue model.'},
    {'q':'A sports broadcaster wants to sell sponsorship packages that include TV spots, digital banner ads, and social media posts as a bundled product. Which CPQ/Media Cloud capability supports bundled product selling?',
     'opts':['A) Create separate Opportunities for each media type','B) Salesforce CPQ Product Bundles — a parent product containing child components (TV, digital, social) with pricing rules applied at the bundle level','C) A custom "Package" object linked to multiple Line Items','D) Standard Opportunity Products with a manual discount applied'],
     'ans':'B','exp':'CPQ Product Bundles group related products (TV spots, digital banners, social posts) under a parent bundle product. Bundle-level pricing rules (discounts, volume tiers) apply across the package, enabling salespeople to configure and price cross-media sponsorships from a single product selection.'},
  ]
},

'salesforce-communications-cloud.html': {
  'name': 'Salesforce Communications Cloud Accredited Professional',
  'qs': [
    {'q':'A telecommunications company wants to manage product offers, pricing, and bundles for mobile plans and internet services in Salesforce Communications Cloud. Which data model represents a telecom product offer?',
     'opts':['A) Standard Salesforce Price Book Entry','B) Product Catalog Management objects — including Product (commercial offer), Price (pricing rules), and Offering (bundle) in the TM Forum-aligned catalog','C) CPQ Product with option groups','D) Opportunity Products with telecom-specific custom fields'],
     'ans':'B','exp':'Communications Cloud uses a TM Forum-aligned Product Catalog with Offerings (commercial bundles), Products (individual services like mobile data plan), and Prices (pricing structures). This replaces standard Price Book for complex telecom product hierarchies.'},
    {'q':'A telecom CSR needs to add an international calling add-on to an existing subscriber\'s mobile plan without disrupting the base plan. Which process in Communications Cloud handles this?',
     'opts':['A) Create a new Opportunity for the add-on and close it independently','B) Account-Based Ordering (ABO) — amend the existing active order to add the new product, automatically handling proration and order decomposition','C) Cancel the existing order and create a new one including the add-on','D) Manually update the Opportunity Product line with the add-on included'],
     'ans':'B','exp':'Account-Based Ordering (ABO) is the Communications Cloud pattern for managing existing customer subscriptions. Amending an active order (Add product) triggers automated order decomposition and proration — without requiring the customer to lose their existing services.'},
    {'q':'A broadband provider needs to model the physical address and connection point where a service is delivered for a customer. Which Communications Cloud object represents this?',
     'opts':['A) Account Billing Address','B) Service Account — represents the location/premises where a service is installed, distinct from the billing Account','C) Asset with a Service Address field','D) Case with a Site Address custom field'],
     'ans':'B','exp':'Communications Cloud introduces the Service Account object (also called Service Location or Premises in TM Forum models) to represent the physical location where a service is delivered. This separates billing address (Account) from service delivery address (Service Account).'},
    {'q':'A telecom company\'s order management system must decompose a bundle order (broadband + TV + phone) into separate provisioning tasks for each service line. Which Communications Cloud feature handles this?',
     'opts':['A) Salesforce Flow with a decision element per product','B) Order Management with Order Decomposition — automatically splits a commercial order into technical order line items per product, routed to the appropriate provisioning system','C) CPQ order lines split manually by the CSR','D) A custom Apex trigger that creates individual work orders per product'],
     'ans':'B','exp':'Communications Cloud Order Management uses Order Decomposition to split commercial bundles into technical order items (Orchestration Plan Items). Each item is routed to the relevant provisioning system (network provisioning, billing, logistics) automatically.'},
    {'q':'A telecom operator wants to enforce that a mobile handset can only be sold with a qualifying mobile plan (not as a standalone purchase). Which product catalog configuration enforces this?',
     'opts':['A) A validation rule on the Opportunity preventing handset-only orders','B) Compatibility Rules in the Product Catalog — define eligibility relationships requiring the handset product to have a qualifying mobile plan in the same order','C) A CPQ configuration rule hiding the handset if no plan is selected','D) A Flow that deletes the handset line if no plan is present at save'],
     'ans':'B','exp':'Communications Cloud Product Catalog Compatibility Rules define which products can or must be sold together. An eligibility/compatibility rule requiring a qualifying mobile plan when a handset is ordered enforces the commercial policy at the catalog level.'},
  ]
},

}

# ──────────────────────────────────────────────
all_pages = []
token = None
while True:
    resp = service.pages().list(
        blogId=BLOG_ID,
        fields='items(id,title,url,content),nextPageToken',
        fetchBodies=True, pageToken=token).execute()
    all_pages.extend(resp.get('items', []))
    token = resp.get('nextPageToken')
    if not token:
        break

slug_map = {p['url'].split('/')[-1]: p for p in all_pages}

updated = 0
for slug, info in PAGES.items():
    print(f'\n── {info["name"]} ({slug})')
    page = slug_map.get(slug)
    if not page:
        print('   NOT FOUND'); continue
    content = page.get('content', '')
    if 'Practice Exam Questions' in content:
        print('   Already has PQs, skipping'); continue
    pq_html = make_pq_html(info['name'], info['qs'])
    faq_pos = content.find('<div style="margin:28px 0;">')
    if faq_pos > 0:
        content = content[:faq_pos] + pq_html + '\n' + content[faq_pos:]
    else:
        content = content.rstrip() + '\n' + pq_html
    service.pages().update(blogId=BLOG_ID, pageId=page['id'],
                           body={'content': content}).execute()
    print(f'   New size: {len(content):,} chars\n   Pushed')
    updated += 1
    time.sleep(1)

print(f'\nBatch 7 done. {updated} pages updated.')
