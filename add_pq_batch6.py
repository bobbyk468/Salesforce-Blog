"""
Batch 6: Core Architect domains + Designers + Advanced Admin + Sales Foundations + Platform Foundations
Unique, scenario-based questions per cert.
"""
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import time

creds = Credentials.from_authorized_user_file('token.json')
service = build('blogger', 'v3', credentials=creds)
BLOG_ID = '2970751047681084253'

def Q(n, q, opts, ans, exp):
    opts_html = ''.join(f'<p style="margin:4px 0 4px 12px;font-size:0.88rem;color:#374151;">{o}</p>' for o in opts)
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

'salesforce-advanced-administrator.html': {
  'name': 'Salesforce Advanced Administrator',
  'qs': [
    {'q':'Universal Containers uses Person Accounts and the support team needs to log Cases against individual consumers. An admin notices Cases cannot be related to Person Accounts via the standard UI. What is the correct approach?',
     'opts':['A) Enable Cases on Person Account using a custom lookup','B) Enable Person Accounts on the Case object via Setup > Person Account Settings','C) Cases natively support Person Accounts — verify the page layout includes the Account Name field referencing Person Account','D) Use a Junction object between Case and Person Account'],
     'ans':'C','exp':'Cases do support Person Accounts natively. The Case layout must include the Account Name field, which on Person Account records resolves to the person. No custom lookup is needed.'},
    {'q':'A company\'s customer portal uses Community licenses. Admins find that portal users can see records owned by internal users via reports. Which OWD configuration caused this?',
     'opts':['A) Account OWD set to Public Read Only for High Volume Portal Users','B) Report folder shared with All Internal Users','C) Org OWD set to Public Read/Write for the object','D) Community member profile has View All permission on the object'],
     'ans':'C','exp':'If the org-wide default for an object is Public Read/Write, all users including portal users gain read access to all records. Setting OWD to Private then opening access via sharing rules is the correct pattern for portals.'},
    {'q':'A large org needs to delegate administration of a single department\'s users to a non-sysadmin. The delegated admin must be able to reset passwords, assign permission sets, and manage users only within that department. What is the right tool?',
     'opts':['A) Grant the user Manage Users permission globally','B) Configure Delegated Administration and specify the user role subtree and permission sets they can assign','C) Create a custom profile cloned from System Administrator','D) Use a permission set with Manage Users scoped to a department record type'],
     'ans':'B','exp':'Delegated Administration allows an admin to delegate user management rights scoped to specific role subtrees and restrict which permission sets can be assigned — without giving full System Admin access.'},
    {'q':'Which statement about Territory Management 2.0 is TRUE?',
     'opts':['A) Territories replace Role Hierarchy for record access completely','B) A user can belong to multiple territories, and territory assignment rules drive Account-level access','C) Territory 2.0 applies to all objects by default','D) Opportunity splits require Territory Management 2.0'],
     'ans':'B','exp':'In Territory Management 2.0, users can belong to multiple territories. Assignment rules run against Accounts and the territory structure grants Opportunity access based on Account territory membership.'},
    {'q':'An Advanced Admin needs to build a report showing users who have never logged in. Which approach works?',
     'opts':['A) Standard Login History report filtered by count = 0','B) Users report with a cross-filter "without Login History" records','C) Query the User object with LastLoginDate = null in a custom report type','D) User report filtered by LastLoginDate = BLANK'],
     'ans':'D','exp':'The User standard report type includes LastLoginDate. Filter LastLoginDate equals BLANK (empty) to identify users who have never logged in. No cross-filter or custom report type is needed.'},
    {'q':'Universal Containers wants to automatically assign the correct record type when a Case is created via Email-to-Case based on the incoming email address. What is the correct automation?',
     'opts':['A) Assignment Rules set the Record Type','B) Email-to-Case routing address configuration maps to a specific Queue and Record Type via the routing address settings','C) A before-save Flow triggered on Case creation checks the SuppliedEmail field','D) A Workflow Rule sets the Record Type on creation'],
     'ans':'B','exp':'Each Email-to-Case routing address can be configured with a default Queue, Case origin, and Record Type. Cases created via that address automatically inherit those values — no Flow or Workflow needed.'},
    {'q':'A health company stores Protected Health Information (PHI) and must ensure that field audit data is retained for 7 years. Which Salesforce feature addresses this?',
     'opts':['A) Data Archive with custom retention policy','B) Field History Tracking (standard, 18-month retention)','C) Shield Field Audit Trail with configurable retention up to 10 years','D) Custom audit object with trigger-based logging'],
     'ans':'C','exp':'Salesforce Shield\'s Field Audit Trail extends retention beyond the standard 18-month Field History limit and can be configured up to 10 years, satisfying HIPAA and other regulatory requirements.'},
    {'q':'An admin must ensure that Opportunity records edited by the Integration user (using an API integration) do not generate workflow email alerts sent to sales reps. What is the simplest approach?',
     'opts':['A) Deactivate all workflow email alert actions','B) Create a workflow rule criteria that excludes records last modified by the Integration User','C) Use the "Do Not Send Email Notifications" option in Data Loader','D) Remove Email Alert actions and replace with Flow-based emails that check LastModifiedById'],
     'ans':'B','exp':'Workflow Rule criteria can include CONTAINS(LastModifiedBy.Name, "Integration User") = FALSE, so the rule only fires when a human rep edits the record, not the integration user.'},
    {'q':'Universal Containers has 5 million Case records and needs to archive Cases older than 3 years. Which approach minimises impact on active users?',
     'opts':['A) Bulk-delete via Data Loader during off-hours','B) Use Big Objects to archive Case data and reference from the active object','C) Move Cases to a custom Archive_Case__c object via batch Apex','D) Enable Salesforce Shield Data Mask on old Cases'],
     'ans':'B','exp':'Big Objects provide scalable, long-term data storage with indexing. Archiving old Case data to a related Big Object keeps the Case object lean while preserving history for compliance queries.'},
    {'q':'An admin needs to prevent a specific set of 12 users from seeing the "Competitor" field on Opportunities, while all other users can see it. What is the most efficient solution?',
     'opts':['A) Edit the Page Layout to hide the field for those 12 users','B) Remove field visibility via FLS on their shared Profile or Permission Set','C) Create a Restriction Rule on the Opportunity object filtering by OwnerId','D) Use a Sharing Rule to limit access to the field'],
     'ans':'B','exp':'Field-Level Security controls Read/Edit visibility at the Profile or Permission Set level. If the 12 users share a Profile (or a Permission Set can be assigned to them), removing the Visible FLS is the most targeted fix.'},
  ]
},

'salesforce-identity-access-management.html': {
  'name': 'Salesforce Identity & Access Management Architect',
  'qs': [
    {'q':'A company uses Microsoft Azure AD as IdP. Salesforce is the SP. Users must log in once and access both Salesforce and a third-party SaaS app. Which protocol and flow should the architect use?',
     'opts':['A) OAuth 2.0 Client Credentials to Salesforce, then SCIM to the SaaS app','B) SAML 2.0 SP-Initiated SSO from Salesforce with Azure AD as IdP; OAuth 2.0 for the SaaS app via Salesforce as IdP','C) OpenID Connect from Salesforce to Azure AD; OAuth Device Flow for the SaaS app','D) Kerberos ticket-granting for both applications'],
     'ans':'B','exp':'SAML SP-initiated SSO lets users start at Salesforce, get redirected to Azure AD for authentication, and return. Salesforce can then act as an IdP issuing OAuth tokens or SAML assertions for downstream SaaS apps — a hub-and-spoke IAM architecture.'},
    {'q':'A Connected App uses the OAuth 2.0 JWT Bearer flow for server-to-server integration. The integration user\'s profile has "API Only User" checked. What additional requirement must be met?',
     'opts':['A) The integration user must have a Salesforce Platform license','B) A pre-authorised OAuth policy must be set on the Connected App to allow the JWT subject without user interaction','C) The JWT must include a refresh_token claim','D) IP restrictions must be set to "No Restrictions" on the profile'],
     'ans':'B','exp':'The JWT Bearer flow requires the Connected App\'s OAuth policy to be set to "Admin approved users are pre-authorized" (or "All users may self-authorize"). The JWT is exchanged for an access token without user interaction — no browser redirect or refresh token needed.'},
    {'q':'Universal Containers uses My Domain and wants to enforce SSO so that users cannot log in with username/password directly to Salesforce. What setting achieves this?',
     'opts':['A) Set Login Page Branding to redirect to the IdP URL','B) In My Domain settings, set "Prevent Login with Salesforce Credentials" and configure the SSO handler as the only login service','C) Deactivate all user passwords via a mass update','D) Remove the login.salesforce.com endpoint in the network firewall'],
     'ans':'B','exp':'My Domain settings include an option to "Prevent login with Salesforce credentials (requires SSO)". Combined with configuring an Authentication Service (SAML or Social Sign-On), users are forced to authenticate via the IdP.'},
    {'q':'A health portal requires patients (external users) to authenticate using a government eID (OIDC). After authentication, the system must provision a new Community user if one doesn\'t exist. Which Salesforce feature handles this?',
     'opts':['A) SCIM 2.0 provisioning from the eID provider','B) Registration Handler Apex class in the Auth Provider configuration','C) Just-in-time (JIT) SAML provisioning on the connected app','D) External Identity license auto-creation via the Community profile'],
     'ans':'B','exp':'Auth Providers (configured in Setup) support OIDC and call a Registration Handler Apex class on each login. The handler checks for an existing user, creates one if absent, and maps eID claims to Salesforce user fields.'},
    {'q':'Which Named Credential type should be used when a Salesforce Org calls an external REST API that requires OAuth 2.0 Client Credentials (machine-to-machine, no user context)?',
     'opts':['A) Named Credential with "No Authentication" + custom header Apex','B) Named Credential configured with OAuth 2.0, Client Credentials grant type','C) External Credential with Per-User principal and OAuth Client Credentials','D) Named Credential with Basic Auth and the client_id as username'],
     'ans':'B','exp':'Named Credentials support OAuth 2.0 with Client Credentials grant. The client_id and client_secret are stored securely; Salesforce handles token refresh automatically, and the token is injected into outbound callouts.'},
    {'q':'An architect is asked to enforce that all API access to Salesforce uses certificates, not username/password. Which approach supports mutual TLS (mTLS) for API clients?',
     'opts':['A) Configure the Connected App to require a certificate and use the OAuth 2.0 JWT Bearer or Client Credentials with a client certificate assertion','B) Enable IP restrictions on the profile to only allow corporate IPs','C) Issue Named Credentials to all integration users','D) Enable Shield Encryption on all API endpoints'],
     'ans':'A','exp':'OAuth 2.0 supports certificate-based client assertions (JWT signed with a private key, or mTLS client certificate). Configuring the Connected App to require a certificate + JWT Bearer flow ensures that only clients with the valid cert can obtain tokens.'},
    {'q':'A company wants to use Salesforce as a SAML IdP for an on-premise application. The on-prem app is the Service Provider. What must be configured in Salesforce?',
     'opts':['A) SAML Single Sign-On Settings (as SP)','B) Connected App with SAML 2.0 enabled, configured with the SP\'s Entity ID and ACS URL','C) Auth Provider with SAML type pointing to the on-prem app','D) My Domain Login URL forwarded to the on-prem app'],
     'ans':'B','exp':'When Salesforce acts as an IdP, a Connected App is created with SAML 2.0 enabled. You supply the SP\'s Entity ID, ACS (Assertion Consumer Service) URL, and attribute mappings. Salesforce issues signed SAML assertions to the SP.'},
    {'q':'The security team requires all Salesforce sessions to expire after 4 hours of inactivity and must prevent concurrent logins from different IP addresses. Which settings address both requirements?',
     'opts':['A) Session Timeout = 4 hours in Session Settings; Lock sessions to IP in Session Settings','B) Profile session timeout = 4 hours; Permission Set restricts IP ranges','C) Flow timer = 4 hours; Network-based session pinning','D) Shield Event Monitoring alert on session age; IP restriction profile'],
     'ans':'A','exp':'Setup > Session Settings controls both: "Timeout Value" sets inactivity expiry, and "Lock sessions to the IP address from which they originated" prevents the same session token from being used from a new IP address.'},
  ]
},

'salesforce-integration-architect-exam.html': {
  'name': 'Salesforce Integration Architect',
  'qs': [
    {'q':'Universal Containers needs real-time event propagation from Salesforce to an external ERP whenever an Opportunity is Closed Won. The ERP subscribes to events. The integration must survive ERP downtime and replay events after recovery. Which Salesforce capability fits best?',
     'opts':['A) Outbound Message (SOAP) on Workflow','B) Platform Events published via Apex trigger, with ERP subscribing via CometD with ReplayId','C) Scheduled batch Apex polling Opportunity for Stage changes','D) REST callout from Apex trigger to ERP endpoint'],
     'ans':'B','exp':'Platform Events are durable: events are retained for 3 days by default. An ERP consumer can reconnect and use ReplayId=-2 to replay missed events after a downtime. Outbound Messages and REST callouts do not provide built-in durability.'},
    {'q':'A Salesforce org must integrate with an ERP using a request/reply pattern. The ERP response time is up to 45 seconds. Which Apex pattern handles this without hitting callout timeout limits?',
     'opts':['A) Synchronous Apex callout with a 120-second timeout','B) Continuation (async callout) using the Continuation class','C) Queueable Apex with a future callout chained 3 times','D) Scheduled Apex polling the ERP REST endpoint every minute'],
     'ans':'B','exp':'The Continuation class enables async callouts from Visualforce and LWC. The callout timeout can be up to 120 seconds. While the callout is in progress, it doesn\'t hold a Salesforce server thread — the platform resumes the page callback on response.'},
    {'q':'An architect must choose between REST and SOAP for a new integration. The external system supports both. Which factor most strongly favours SOAP?',
     'opts':['A) The integration requires stateless resource-based operations','B) The external system\'s contract must be formally defined with WSDL and supports WS-Security headers for message-level encryption','C) The payload is JSON and latency is critical','D) The external system uses webhook callbacks'],
     'ans':'B','exp':'SOAP excels when WSDL-based contracts are required, message-level security (WS-Security) is needed, or the external system is already SOAP-only. For stateless JSON REST APIs, REST is generally preferred.'},
    {'q':'Universal Containers wants Salesforce to act as a pass-through API gateway — exposing its endpoints externally but routing to a backend system. Which feature allows Salesforce to expose custom APIs without custom code?',
     'opts':['A) External Services with a registered OpenAPI spec','B) Salesforce Connect with an OData adapter','C) Apex REST with @RestResource annotations','D) Platform Cache partitions exposed via HTTP'],
     'ans':'A','exp':'External Services import an OpenAPI (Swagger) spec from an external REST API and auto-generate invocable Apex actions. These can then be exposed via Salesforce APIs or used in Flows — enabling low-code integration without writing Apex callout code.'},
    {'q':'A middleware platform sends high-volume transactional data to Salesforce via REST bulk upserts. Records sometimes arrive faster than Salesforce can process them, causing "UNABLE_TO_LOCK_ROW" errors on a shared parent record. What is the recommended solution?',
     'opts':['A) Use async Apex to spread upserts over time','B) Use Salesforce Bulk API 2.0 in serial mode for the affected object','C) Apply record-level pessimistic locking via SOQL FOR UPDATE in an Apex trigger','D) Throttle the middleware to 1 record/second'],
     'ans':'B','exp':'Bulk API 2.0 in serial mode processes batches sequentially, eliminating row-lock contention on shared parent records. Parallel mode (default) can cause lock conflicts when many batches touch the same parent simultaneously.'},
    {'q':'An org uses Change Data Capture (CDC) to replicate Salesforce Account changes to a data warehouse. The data warehouse team asks how far back they can replay missed events if their consumer goes offline. What is the CDC event retention period?',
     'opts':['A) 24 hours','B) 3 days','C) 7 days','D) 30 days'],
     'ans':'B','exp':'Salesforce retains CDC events in the event bus for 3 days. Subscribers can use ReplayId to replay any event within that window. Events older than 72 hours are purged.'},
    {'q':'Universal Containers integrates Salesforce with an external system via Named Credentials and Apex callouts. During testing, the team receives a "Read timed out" error after 10 seconds. The external API can take up to 20 seconds. What change resolves this?',
     'opts':['A) Set the Named Credential timeout to 20 seconds','B) Increase the Apex callout timeout to 20,000 ms using req.setTimeout(20000)','C) Move the callout to a Platform Event subscriber','D) Use the Continuation class to bypass all timeouts'],
     'ans':'B','exp':'The default HttpRequest timeout is 10 seconds. Calling req.setTimeout(milliseconds) before making the callout sets a custom timeout up to 120,000 ms (120 seconds). Named Credentials don\'t control callout timeout independently.'},
    {'q':'An architect must integrate Salesforce with a system that can only receive data once per day at midnight via a file drop in SFTP. Which pattern best fits?',
     'opts':['A) Platform Events consumed by the SFTP system','B) Scheduled Apex job generating a batch export file, passed to MuleSoft which writes to SFTP','C) Streaming API subscription polling the SFTP hourly','D) Outbound Messages triggered by daily record changes'],
     'ans':'B','exp':'Scheduled Apex + MuleSoft (or another middleware) is the classic ETL pattern for file-based integrations. Apex collects changed records, generates CSV/JSON, and a middleware adapter writes to SFTP on the nightly schedule.'},
  ]
},

'salesforce-sharing-visibility-architect.html': {
  'name': 'Salesforce Sharing & Visibility Architect',
  'qs': [
    {'q':'An org has Account OWD = Private. A sales rep needs to see all Accounts in their geographic region (stored as a custom field "Region__c"). What is the most scalable sharing solution?',
     'opts':['A) Manual sharing on every Account record','B) Criteria-based Sharing Rule matching Region__c','C) Grant the rep Read All access via a Permission Set','D) Move the rep higher in the Role Hierarchy'],
     'ans':'B','exp':'Criteria-based Sharing Rules fire automatically when field values match, granting access to a Role, Role & Subordinates, or Public Group. This is more scalable than manual sharing and less permissive than "View All".'},
    {'q':'A company has Opportunities with OWD = Private. A manager needs to see Opportunities owned by all their direct reports, but NOT by other managers\' teams. Which mechanism handles this without sharing rules?',
     'opts':['A) Role Hierarchy — managers see subordinates\' records automatically','B) Manual Sharing from each rep to their manager','C) Criteria-based sharing rule matching the manager\'s role','D) Owner-based sharing rule granting access to Public Groups'],
     'ans':'A','exp':'The Role Hierarchy automatically grants managers (and above) read access to records owned by users below them in the hierarchy, when the object\'s OWD is set to allow hierarchical access.'},
    {'q':'An architect finds that a custom object with Lookup to Account has OWD = Private. Users report seeing related custom records on Account detail pages even though they don\'t own those records. What explains this?',
     'opts':['A) The related list on the Account layout overrides FLS','B) Lookup relationships do not restrict related record visibility — only Master-Detail triggers cascade security','C) "Controlled by Parent" sharing model is in effect','D) The users have View All Data enabled implicitly'],
     'ans':'B','exp':'With a Lookup relationship and a Private OWD on the child object, related list visibility is NOT automatically restricted by OWD. Users who can see the Account parent can also see the related list rows unless additional sharing restrictions are applied.'},
    {'q':'A financial services org needs to ensure that a user in Role A can NEVER see records owned by users in Role B — even if both roles report to the same parent role. What is required?',
     'opts':['A) Set OWD to Private and do NOT create sharing rules that grant cross-role access','B) Restrict the Role Hierarchy using Territory Management','C) Create a Restriction Rule on the object scoped to Role A','D) Use Shield Platform Encryption to encrypt records owned by Role B'],
     'ans':'A','exp':'Private OWD + no upward role hierarchy crossing is the baseline. If both roles report to the same VP role, the VP would see both, but lateral peers (Role A vs Role B) at the same level cannot see each other\'s records by default.'},
    {'q':'Universal Containers uses Communities. External partner users must see only Accounts they are directly related to as Contact records. Which sharing mechanism is designed for this?',
     'opts':['A) Account Owner sharing rule','B) Sharing Sets configured for the Community profile','C) Territory Management extension to Community users','D) Public Read Only OWD for Accounts'],
     'ans':'B','exp':'Sharing Sets grant Community (Experience Cloud) users access to records associated with their Account or Contact. You define the access path (e.g., User.AccountId = Account.Id) and the object/access level.'},
    {'q':'An architect needs to share a single high-priority Case record with an external consultant who is not a Salesforce user. Which approach gives temporary, secure, view-only access without creating a Community user?',
     'opts':['A) Export the Case to PDF and email it','B) Use Experience Cloud Guest User access with the Case linked','C) Generate a Salesforce Content Delivery from a Case PDF file for read-only access','D) Grant Login Access to the consultant\'s Salesforce org'],
     'ans':'C','exp':'Salesforce Files Content Delivery creates a secure, time-limited URL to share a file (e.g., a Case PDF export) externally without creating a Community user or giving org access.'},
    {'q':'When an Apex with-sharing class calls a without-sharing class, what sharing context applies to the SOQL queries in the without-sharing class?',
     'opts':['A) The calling user\'s sharing rules (inherited from the calling class)','B) System mode — sharing rules are ignored','C) The running user\'s role hierarchy access only','D) The profile\'s OWD setting for each object'],
     'ans':'B','exp':'A "without sharing" class runs in system mode regardless of who invoked it. SOQL in a without-sharing class returns records ignoring the running user\'s sharing rules, even if called from a with-sharing class.'},
    {'q':'Which Salesforce feature allows an admin to narrow record visibility BELOW what sharing rules and role hierarchy would normally grant, without writing Apex?',
     'opts':['A) Sharing Sets','B) Restriction Rules (Shield feature)','C) Criteria-based Sharing Rules with negative criteria','D) Profile-level "View All" removal'],
     'ans':'B','exp':'Restriction Rules (part of Salesforce Shield) allow admins to add an additional filter condition that further restricts which records a user can see — effectively subtracting from sharing that would otherwise be granted.'},
  ]
},

'salesforce-development-lifecycle.html': {
  'name': 'Salesforce Development Lifecycle & Deployment Architect',
  'qs': [
    {'q':'Universal Containers has 5 dev teams working simultaneously on different feature branches. All branches must eventually merge to a Release branch before production. Which source-driven DevOps model best fits?',
     'opts':['A) Org-based development with change sets between sandboxes','B) Git-based trunk development with feature branches and pull request merge gates to a release branch','C) Salesforce DX with a single scratch org shared across all teams','D) A deployment pipeline that pushes directly from dev sandboxes to production weekly'],
     'ans':'B','exp':'Git-based feature branching (Gitflow or trunk-based) with protected release branches and automated CI checks on pull requests is the standard for multi-team Salesforce DX development. Each team works in isolation until merge-ready.'},
    {'q':'A team is deploying metadata from a Full Sandbox to production. They notice that metadata deployed successfully in sandbox is now failing validation in production due to different picklist values. What is the root cause?',
     'opts':['A) The metadata API version is different between orgs','B) The Full Sandbox contains sandbox-only custom picklist values not present in production — metadata is environment-specific','C) Change Sets do not support picklist metadata','D) The sandbox was refreshed after the feature was built, reverting the picklist'],
     'ans':'B','exp':'Sandboxes and production can diverge. Picklist values added only in sandbox are not automatically in production. Metadata deployments for dependent components fail if referenced picklist values don\'t exist in the target org.'},
    {'q':'Which Salesforce DX command validates a metadata deployment against the target org WITHOUT making any changes?',
     'opts':['A) sf project deploy start --dry-run','B) sf project deploy validate --manifest package.xml --target-org prod','C) sf org status --source-dir force-app','D) sf project deploy preview'],
     'ans':'B','exp':'sf project deploy validate runs a check-only deploy against the target org, including running specified tests, without committing any changes. Successful validation creates a deployment ID that can be quick-deployed within 10 days.'},
    {'q':'An architect wants to enforce code coverage requirements and run destructive changes safely in a CI pipeline. Which approach is recommended for running Apex tests before production deploy?',
     'opts':['A) Run tests manually in Developer Console after each deploy','B) Include --test-level RunLocalTests in the deployment command and fail the pipeline if coverage drops below 75%','C) Use workbench to check coverage post-deployment','D) Run tests only in scratch orgs, not in the deploy validation step'],
     'ans':'B','exp':'CI pipelines should include --test-level RunLocalTests (or RunAllTestsInOrg for thorough coverage) in the validation step. The pipeline fails if coverage < 75%, preventing broken deploys from reaching production.'},
    {'q':'Universal Containers uses Unlocked Packages to modularise their Salesforce metadata. A shared utility library is used by 3 other packages. How should the dependency be modelled?',
     'opts':['A) Copy the utility code into each of the 3 dependent packages','B) Create the utility as a separate Unlocked Package and list it as a dependency in the other packages\' sfdx-project.json','C) Use a Managed Package for the utility shared across Unlocked Packages','D) Include the utility in the org namespace and reference it without a package dependency'],
     'ans':'B','exp':'Unlocked Packages support versioned dependencies in sfdx-project.json. Listing the utility package as a dependency ensures the correct version is installed before the dependent packages during CI and scratch org setup.'},
    {'q':'What is the key operational difference between a Full Sandbox and a Partial Copy Sandbox?',
     'opts':['A) Full Sandbox has no production metadata; Partial Copy has all metadata','B) Full Sandbox copies all metadata and all data; Partial Copy copies all metadata but a configurable data subset','C) Partial Copy supports longer refresh cycles than Full Sandbox','D) Full Sandbox cannot run Apex tests; Partial Copy can'],
     'ans':'B','exp':'Full Sandbox = 100% metadata + 100% data (60-day refresh). Partial Copy = 100% metadata + up to 10,000 records per object per sandbox template (5-day refresh). Developer Sandbox has only metadata.'},
    {'q':'A team uses scratch orgs for development. After a sprint, scratch orgs are deleted and a new sprint begins. How should the team persist org configuration and metadata across scratch org lifecycles?',
     'opts':['A) Export all metadata from the scratch org manually each week','B) All configuration is tracked in source control (sfdx source format); scratch orgs are disposable and always created fresh from source','C) Use change sets from each scratch org to a developer sandbox as a backup','D) Refresh the scratch org instead of deleting it'],
     'ans':'B','exp':'The entire premise of Salesforce DX scratch orgs is that they are disposable. All metadata is source-controlled in sfdx format. Each new scratch org is created from source, so no metadata is lost when orgs are deleted.'},
    {'q':'An org has a deployment that includes destructive changes (removing a custom field used in an active Validation Rule). What must the architect do before deploying?',
     'opts':['A) Use --ignore-warnings to bypass the error','B) Remove or update the Validation Rule to remove the reference to the field before or in the same deployment as the destructive change','C) Delete the field manually in production before running the deployment','D) Archive the field instead of deleting it'],
     'ans':'B','exp':'Salesforce prevents deletion of fields referenced by active metadata (Validation Rules, Flows, Reports, etc.). The dependent metadata must be updated or removed in the same deployment package, ordered before the destructive change.'},
  ]
},

'salesforce-b2b-solution-architect-exam.html': {
  'name': 'Salesforce B2B Solution Architect',
  'qs': [
    {'q':'A B2B company wants a unified quote-to-cash process spanning Sales Cloud (CPQ), Revenue Cloud (Billing), and an ERP for inventory. An order placed in CPQ must flow to the ERP within 60 seconds. Which integration approach is recommended?',
     'opts':['A) Scheduled batch Apex export from CPQ to ERP nightly','B) Platform Events from Order activation trigger, consumed by MuleSoft which calls the ERP inventory API in near real-time','C) Salesforce Connect External Objects to bridge CPQ and ERP','D) A daily CSV export from Revenue Cloud via Reports'],
     'ans':'B','exp':'Platform Events + MuleSoft provide durable, near-real-time event-driven integration. MuleSoft can enrich the payload with ERP-specific fields and call the ERP API, meeting the 60-second SLA without batch latency.'},
    {'q':'Universal Containers uses Sales Cloud, Service Cloud, and Experience Cloud. A partner portal user needs to view Opportunities they are co-selling with internal reps. Which sharing mechanism grants this access without exposing all Opportunities?',
     'opts':['A) Opportunity OWD = Public Read Only for all users including partners','B) Sharing Set on the Opportunity object using the Partner Account relationship','C) Manual sharing on each Opportunity by the internal rep','D) Channel Manager user record grants automatic Opportunity access'],
     'ans':'B','exp':'Sharing Sets in Experience Cloud allow partner users to see records linked to their Account, such as Opportunities where their Account is the Partner Account. This is scalable and doesn\'t require manual sharing on each record.'},
    {'q':'A company runs CPQ for quoting and Revenue Cloud (Salesforce Billing) for invoicing. The CFO asks how to ensure invoice line items always match the approved quote lines — no manual re-entry. Which design ensures this?',
     'opts':['A) Export CPQ quote to PDF and email to the billing team for manual entry','B) Use the native CPQ-to-Billing integration: activated Orders auto-generate Order Products which Billing uses to create Invoice Lines','C) Create an Apex trigger that duplicates Quote Lines to a custom Billing Line object','D) Use a third-party middleware to translate CPQ objects to Billing objects'],
     'ans':'B','exp':'CPQ and Salesforce Billing share the Order and Order Product objects. When a CPQ Quote is contracted and an Order is activated, Billing auto-creates Invoices from Order Products — no re-entry, no middleware needed.'},
    {'q':'An architect is designing a multi-cloud B2B solution. The marketing team uses Pardot (Account Engagement) and needs Account and Contact data from Sales Cloud. What is the standard sync mechanism?',
     'opts':['A) REST API batch job from Pardot to Sales Cloud nightly','B) Pardot Connector (native) syncing Leads/Contacts and Accounts bi-directionally via the Connector Sync settings','C) Data Cloud activating a segment of Sales Cloud contacts to Pardot','D) Marketing Cloud Connect replacing the Pardot connector'],
     'ans':'B','exp':'The native Pardot–Sales Cloud connector syncs Leads, Contacts, and linked Accounts bi-directionally. Field-level sync rules in the connector control which fields sync and in which direction, without custom code or middleware.'},
    {'q':'Universal Containers requires approval of a complex multi-product deal that spans 3 departments (Sales, Legal, Finance). Each department must approve in sequence. CPQ is in use. Which Salesforce feature manages this?',
     'opts':['A) Chatter approval posts to each department','B) Approval Processes on the Quote with entry criteria and sequential steps for each department approver group','C) A Flow Orchestration with parallel branches for each department','D) Record-triggered Flow that emails each department lead'],
     'ans':'B','exp':'Multi-step sequential Approval Processes on the CPQ Quote object support the Sales → Legal → Finance sequence. Each step can target a role, queue, or dynamic approver. CPQ has native Approval Process integration with lock/unlock of quote lines.'},
    {'q':'An org using B2B Commerce and Sales Cloud wants the price shown on the commerce storefront to always match the Account-specific price book in Sales Cloud. Which data synchronisation approach is appropriate?',
     'opts':['A) Manually update B2B Commerce product prices when Sales Cloud price books change','B) Use a Flow triggered on PricebookEntry changes to update the B2B Commerce Price Book via Commerce APIs','C) Enable the native B2B Commerce–Sales Cloud price book sync in Commerce Setup','D) Import a CSV price list to B2B Commerce weekly'],
     'ans':'C','exp':'B2B Commerce has a native integration with Sales Cloud Price Books. In Commerce Setup, you can map a Sales Cloud Price Book to a buyer group, and prices are synchronised automatically to the storefront — no Flow or custom code needed.'},
    {'q':'A Solution Architect must recommend a data model for a company that sells products to both B2B accounts and B2C consumers in the same Salesforce org. Which design pattern handles both without duplicating core objects?',
     'opts':['A) Two separate orgs — one for B2B, one for B2C','B) Enable Person Accounts for B2C consumers while using Business Accounts for B2B — unified Account and Contact model','C) Create a custom Consumer__c object for B2C alongside the standard Account for B2B','D) Use Lead object for B2C consumers and Account for B2B'],
     'ans':'B','exp':'Person Accounts merge Account and Contact into a single record for individuals (B2C), while standard Accounts model organisations (B2B). Both share the Account and Contact objects, unified reports, and sharing rules in one org.'},
    {'q':'Universal Containers needs CPQ approval requests to automatically expire if not actioned within 48 hours and re-assign to a backup approver. Which CPQ/Salesforce feature handles expiration and re-assignment?',
     'opts':['A) Approval Process Initial Submitter re-submits manually after 48 hours','B) Approval Process with automated actions on the "Time-Based Action" step and a secondary approver listed per step','C) A scheduled Flow that checks pending approvals and reassigns after 48 hours','D) Approval Process Reminder setting with escalation to an alternate approver'],
     'ans':'D','exp':'Approval Processes include a Reminder setting that sends email reminders and optionally escalates (reassigns) to an alternate approver after a defined number of days — built-in expiration/escalation without custom Apex or Flow.'},
  ]
},

'salesforce-b2c-solution-architect-exam.html': {
  'name': 'Salesforce B2C Solution Architect',
  'qs': [
    {'q':'A retailer uses B2C Commerce, Marketing Cloud, and Service Cloud. A customer abandons a cart on the storefront. Within 1 hour, Marketing Cloud must send a personalised abandoned cart email. Which integration enables this?',
     'opts':['A) A nightly batch export of B2C Commerce cart data to Marketing Cloud via FTP','B) B2C Commerce Order Management webhooks to Service Cloud, then Service Cloud to Marketing Cloud','C) Real-time Commerce Cloud connector sending cart events to Marketing Cloud via API Event or Triggered Send','D) Google Analytics event forwarding to Marketing Cloud Advertising Studio'],
     'ans':'C','exp':'B2C Commerce supports real-time event-based triggers to Marketing Cloud. Cart abandonment events are sent via the Marketing Cloud Connector or REST Triggered Sends, enabling sub-hour personalised email delivery without batch processing.'},
    {'q':'A B2C architect needs to create a unified customer profile from B2C Commerce, Service Cloud, and Marketing Cloud. Purchase history from Commerce, support case history from Service Cloud, and email engagement from MC must all be linked. Which Salesforce product is designed for this?',
     'opts':['A) CRM Analytics (Tableau CRM) with multi-cloud data sources','B) Data Cloud (CDP) with connectors for B2C Commerce, Service Cloud, and Marketing Cloud','C) MuleSoft Anypoint Platform data federation','D) Salesforce Connect External Objects bridging all three systems'],
     'ans':'B','exp':'Data Cloud (formerly Customer Data Platform) is purpose-built to ingest, resolve identity, and unify customer profiles from multiple clouds. Native connectors for Commerce, Service, and Marketing Cloud enable a single, actionable customer profile.'},
    {'q':'Universal Containers runs B2C Commerce with multiple storefronts (US, UK, EU). Each storefront has its own pricing, promotions, and language. Which B2C Commerce architecture supports this?',
     'opts':['A) One Site with locale-based URL parameters for each region','B) Multi-site architecture with separate Sites per storefront, sharing one primary Realm','C) Three separate B2C Commerce organisations (ORGs) with no shared data','D) One storefront with custom Apex controllers switching content by geo-IP'],
     'ans':'B','exp':'B2C Commerce multi-site architecture allows multiple Sites within a shared Realm. Each Site has its own catalog, price book, promotions, and locale settings, while sharing inventory, customer, and order data across the Realm.'},
    {'q':'A B2C customer calls Service Cloud after placing an order on B2C Commerce. The service agent needs to see the order history, current order status, and loyalty points in one screen. Which design achieves this without agents switching systems?',
     'opts':['A) Agent manually searches B2C Commerce and Loyalty websites in separate browser tabs','B) Embedded Service SDK in B2C Commerce feeds case creation to Service Cloud','C) Service Cloud Console with External Objects (Salesforce Connect) surfacing B2C Commerce order data and a Loyalty data component on the Contact record','D) MuleSoft API serves a batch report refreshed hourly on the Service Cloud homepage'],
     'ans':'C','exp':'Salesforce Connect External Objects let Service Cloud display real-time B2C Commerce order data without data replication. Combined with a Loyalty Cloud (or Loyalty Management) component on the Contact, agents see a 360° view without leaving Service Cloud.'},
    {'q':'An architect is evaluating whether to use Marketing Cloud\'s Journey Builder or Marketing Cloud Engagement\'s (SFMC) Automation Studio for a post-purchase drip campaign with branching based on product category purchased. Which is recommended?',
     'opts':['A) Automation Studio — it supports branching and is triggered by API events','B) Journey Builder — it supports entry via API event, wait activities, decision splits based on data, and multi-step nurture sequences','C) Both are equivalent for this use case','D) Pardot Engagement Studio, as it integrates natively with B2C Commerce'],
     'ans':'B','exp':'Journey Builder is designed for multi-step, branching customer journeys triggered by events (API Event Entry Source). Decision Splits evaluate purchase data attributes (product category) and route contacts to different paths. Automation Studio is better for scheduled batch operations.'},
    {'q':'A retailer\'s B2C Commerce storefront must show personalised product recommendations to logged-in customers based on browse and purchase history. Which Salesforce solution provides this natively?',
     'opts':['A) CRM Analytics dashboards embedded in the storefront','B) Einstein Recommendations (Einstein Personalization) via the B2C Commerce Einstein Recommenders cartridge','C) Marketing Cloud Content Builder dynamic content blocks','D) Data Cloud segment-based product filtering via Commerce APIs'],
     'ans':'B','exp':'The Einstein Recommenders cartridge for B2C Commerce uses purchase history, browse behaviour, and collaborative filtering to serve personalised product recommendations directly in the storefront without external ML infrastructure.'},
    {'q':'A B2C retailer wants to unify online and in-store purchase data to create loyalty segments. In-store data resides in a POS system with no Salesforce connector. Which integration approach should the architect recommend?',
     'opts':['A) Manual CSV upload from POS to Salesforce Files weekly','B) MuleSoft or middleware ingesting POS events via POS webhook/API and writing to Data Cloud via Bulk Ingestion API or Data Stream','C) Salesforce Connect External Objects pointing to the POS database directly','D) SFTP file drop from POS to Marketing Cloud FTP folder for Automation Studio'],
     'ans':'B','exp':'MuleSoft (or any integration middleware) can subscribe to POS events or poll the POS API and ingest records into Data Cloud via the Bulk Ingestion API or a Data Stream. Data Cloud then unifies POS purchase data with online Commerce data for segmentation.'},
    {'q':'Universal Containers needs B2C Commerce to notify Service Cloud in real-time when an order is placed, so a proactive service case can be opened for high-value orders. Which pattern achieves this?',
     'opts':['A) B2C Commerce order hook → Platform Event published to Salesforce → Flow subscribes and creates the Case','B) Nightly Apex job querying B2C Commerce Order API for new high-value orders','C) Marketing Cloud Triggered Send notifying the Service team','D) B2C Commerce order confirmation email BCC\'d to Email-to-Case'],
     'ans':'A','exp':'B2C Commerce order hooks (custom hooks in the checkout pipeline) can call Salesforce REST API to publish a Platform Event. A Record-Triggered Flow or Process subscribes to the Platform Event and creates a Case for high-value orders in real-time.'},
  ]
},

'salesforce-b2c-commerce-architect-exam.html': {
  'name': 'Salesforce B2C Commerce Architect',
  'qs': [
    {'q':'A B2C Commerce architect needs to optimise page load time for a high-traffic product detail page. The page fetches real-time inventory from an external WMS via API on every page load. Which architectural change reduces latency most?',
     'opts':['A) Increase the WMS API timeout to 30 seconds','B) Cache the WMS API response in B2C Commerce System Object Cache with a 5-minute TTL, refreshed by a scheduled job','C) Replace the WMS API call with a nightly inventory import to a Custom Object','D) Add a CDN in front of B2C Commerce to cache the full HTML page'],
     'ans':'B','exp':'B2C Commerce\'s System Object Cache (or Custom Cache) can store the WMS response for a defined TTL. A scheduled pipeline or hook refreshes inventory asynchronously, eliminating the per-page WMS callout and dramatically reducing latency.'},
    {'q':'A retailer needs to support 10 brands, each with its own product catalog, checkout experience, and domain, while sharing the same customer database and order history. Which B2C Commerce architectural pattern achieves this?',
     'opts':['A) 10 separate B2C Commerce ORGs with MuleSoft syncing customer data','B) Multi-site architecture — one Realm with 10 Sites, each with its own Storefront, Catalog, and Price Book, sharing one Customer List','C) One Site with 10 Site Sections using URL path prefixes per brand','D) One Site with locale-based brand switching via custom ISML templates'],
     'ans':'B','exp':'Multi-site within a single Realm is the standard pattern for multi-brand retail. Sites are independent (catalog, checkout, domain, promotions) but share the Realm-level Customer List and Order data, enabling a unified customer view.'},
    {'q':'A development team wants to add a custom checkout step to capture gift messaging before payment. Where in the B2C Commerce SFRA architecture should this logic be implemented?',
     'opts':['A) Modify the core cartridge\'s CheckoutController.js directly','B) Create a custom cartridge that overrides the Checkout route and adds a new form step, placed before the core cartridge in the cartridge path','C) Add the gift messaging logic in the payment processor hook','D) Use a custom Site Preference to toggle gift messaging and add it to the confirmation page'],
     'ans':'B','exp':'SFRA\'s cartridge path allows custom cartridges to override controllers and templates without modifying core cartridges. Placing the custom cartridge before the core cartridge in the path ensures the override takes effect while the core remains upgradeable.'},
    {'q':'An architect must design a B2C Commerce integration that writes completed order data to an ERP in real-time. The ERP can handle 5 requests/second max. During a flash sale, orders may peak at 200/second. Which pattern handles this?',
     'opts':['A) Synchronous callout from the B2C Commerce order pipeline to the ERP API','B) B2C Commerce order hook writes to a message queue (via MuleSoft); ERP consumer reads from the queue at its own rate','C) Batch export of orders every 15 minutes via SFTP','D) B2C Commerce Jobs API polls the ERP endpoint every 30 seconds'],
     'ans':'B','exp':'A message queue (MuleSoft, RabbitMQ, or AWS SQS) decouples the B2C Commerce order spike from the ERP\'s rate limit. Orders are enqueued at Commerce speed and dequeued at ERP capacity (5/s), ensuring no orders are lost during peaks.'},
    {'q':'Which B2C Commerce object type is best suited for storing data that persists across sessions, is shared across all sites in the realm, and has a defined schema with indexed attributes?',
     'opts':['A) Session Variables','B) Custom Objects (System Object Extensions)','C) Custom Preferences (Site Preferences)','D) Business Objects (Custom Business Objects / Shared Library Objects)'],
     'ans':'D','exp':'Custom Business Objects (Library Objects when in shared content libraries, or Custom Object types scoped to Realm) persist across sessions and are shared realm-wide. They support defined schemas with indexed attributes, unlike Session Variables which are per-user/per-session.'},
    {'q':'A B2C Commerce architect is asked to ensure PCI DSS compliance for the checkout. Which approach must be used for credit card data?',
     'opts':['A) Store card numbers encrypted in a Custom Object for recurring orders','B) Use a PCI-compliant payment gateway that tokenises card data client-side (e.g., iFrame or JS library from the gateway) so Salesforce Commerce never touches raw PAN data','C) Implement Salesforce Shield Encryption on the Payment custom object','D) Use HTTPS to protect card data in transit — this is sufficient for PCI SAQ-A'],
     'ans':'B','exp':'PCI DSS SAQ-A compliance requires that raw card data (PAN) never passes through or is stored in the merchant\'s systems. Using a gateway-provided iFrame or JavaScript tokeniser means card data goes directly to the gateway\'s PCI-compliant environment, keeping B2C Commerce out of scope.'},
    {'q':'A company\'s B2C Commerce site is experiencing slow performance due to large numbers of product attribute comparisons on category pages. Which B2C Commerce feature is designed to optimise attribute filtering and search at scale?',
     'opts':['A) Increase the number of product slots per category page','B) Einstein Search & Recommendations with searchable refinement attributes indexed in the Search Index','C) Add custom ISML template caching on category pages','D) Split the catalog into multiple smaller catalogs per category'],
     'ans':'B','exp':'B2C Commerce integrates with Einstein Search (powered by Salesforce Einstein and indexed via the Search Index pipeline). Searchable product attributes are indexed for fast refinement (filtering). Einstein also adds personalised ranking to search results.'},
    {'q':'An architect needs to migrate a large B2C Commerce catalog (500,000 SKUs) from a legacy system. The legacy system can export XML. What is the recommended import approach?',
     'opts':['A) Use the Commerce Cloud admin UI to manually create each product','B) Use the B2C Commerce XML import/export framework with a Product catalog XML import job via the Commerce Cloud Business Manager','C) REST API product creation calls — 1 SKU per API call','D) SOAP Web Services catalog upload via the Business Manager WSDL'],
     'ans':'B','exp':'B2C Commerce\'s catalog XML import/export framework is purpose-built for large-scale catalog data migration. XML files conforming to the Catalog XSD are uploaded and processed by a scheduled Job that handles 500k+ SKUs efficiently.'},
  ]
},

'salesforce-heroku-architect-exam-guide.html': {
  'name': 'Salesforce Heroku Architect',
  'qs': [
    {'q':'A company runs a high-traffic web app on Heroku that needs to cache frequently read data to reduce database load. Which Heroku add-on is purpose-built for this?',
     'opts':['A) Heroku Postgres with connection pooling','B) Heroku Data for Redis (formerly Heroku Redis)','C) Heroku Private Spaces for network isolation','D) Heroku Shield for encrypted caching'],
     'ans':'B','exp':'Heroku Data for Redis (Heroku Redis) is a managed Redis add-on. It provides in-memory key-value caching, reducing repeated Postgres queries for frequently accessed data. It also supports pub/sub and session storage.'},
    {'q':'An architect is designing a Heroku app that scales web dynos during business hours and scales down at night. Which Heroku feature automates this?',
     'opts':['A) Heroku Autoscaling (available on Standard and Performance dynos)','B) Heroku Scheduler running a scale command via Heroku CLI at set times','C) Heroku Preboot enabling faster scaling during peak hours','D) Heroku Connect syncing dyno counts from Salesforce'],
     'ans':'A','exp':'Heroku Autoscaling (available on Standard-2X and Performance dynos) automatically scales web dynos up/down based on response time latency metrics, without manual Scheduler jobs. Scheduler-based scaling is a workaround, not the native autoscale feature.'},
    {'q':'Universal Containers uses Heroku Connect to sync Salesforce Accounts to a Heroku Postgres database for a customer-facing web app. An Account is updated in Salesforce. How long before the Heroku Postgres table reflects the change?',
     'opts':['A) Immediately via REST API push','B) Within seconds to minutes, depending on Heroku Connect polling interval (default ~2 minutes) and Salesforce streaming API events','C) On the next nightly full sync','D) Only after the Heroku app is restarted'],
     'ans':'B','exp':'Heroku Connect uses Salesforce Streaming API (Push Topics or CDC) for near-real-time Salesforce → Heroku sync, supplemented by polling. Changes typically appear in Postgres within seconds to a few minutes based on event delivery and polling interval.'},
    {'q':'A Heroku app processes long-running ML inference tasks (up to 5 minutes per job). These must not block web request handling. Which Heroku architecture pattern handles this?',
     'opts':['A) Run inference synchronously in a web dyno with a 5-minute request timeout','B) Use worker dynos subscribed to a queue (e.g., RabbitMQ or Redis Queue); web dyno enqueues jobs and returns job ID immediately','C) Increase the web dyno tier to Performance-L for longer timeouts','D) Split the app into two Heroku apps sharing a common Postgres database'],
     'ans':'B','exp':'Worker dynos process background jobs from a queue without the 30-second web request timeout. The web dyno enqueues the job and returns the job ID. The client polls or receives a webhook when the worker dyno completes the inference.'},
    {'q':'Which Heroku feature provides network isolation, private routing between dynos and data services, and compliance with regulations that prohibit internet-routable app components?',
     'opts':['A) Heroku Shield','B) Heroku Private Spaces','C) Heroku SSL Endpoint','D) Heroku Teams with 2FA enforcement'],
     'ans':'B','exp':'Heroku Private Spaces provide a dedicated, network-isolated runtime environment. Dynos communicate over private IP addresses, and outbound traffic can be routed through stable IPs for firewall whitelisting — ideal for PCI, HIPAA, and enterprise network compliance.'},
    {'q':'A company needs to connect their Heroku app to an on-premise Oracle database that is not internet-accessible. Which Heroku feature enables this secure connection?',
     'opts':['A) Heroku Connect with a JDBC connector','B) Heroku Private Spaces with a Private Space VPN or Trusted IP ranges pointing to a cloud VPN gateway in front of Oracle','C) Heroku Postgres Foreign Data Wrapper to Oracle','D) Expose Oracle via a public REST API and call it from Heroku'],
     'ans':'B','exp':'Heroku Private Spaces support VPN connections (IPSec site-to-site) and Trusted IP ranges, enabling secure private connectivity to on-premise systems like Oracle databases without exposing them to the public internet.'},
    {'q':'An architect designing a multi-tenant SaaS app on Heroku needs each tenant\'s data to be fully isolated. Which Postgres approach provides the strongest tenant isolation?',
     'opts':['A) Row-level security (tenant_id column + policy) in a shared Postgres database','B) Separate Heroku Postgres add-on per tenant','C) Separate schema per tenant in a shared Postgres database','D) Heroku Connect mapping each tenant to a Salesforce org'],
     'ans':'B','exp':'Separate Heroku Postgres add-ons per tenant provide the strongest isolation: each tenant has its own database server, credentials, and backup/restore operations. Row-level security and separate schemas share infrastructure and carry risk of misconfiguration.'},
    {'q':'A Heroku app must comply with HIPAA and needs end-to-end encryption, audit logs, and access controls beyond standard Heroku. Which Heroku offering provides this?',
     'opts':['A) Heroku Teams with SSO','B) Heroku Shield (Shield Dynos, Shield Postgres, Shield Private Space)','C) Heroku Standard Postgres with SSL enabled','D) Heroku SSL Endpoint with a custom certificate'],
     'ans':'B','exp':'Heroku Shield is a compliance-grade offering that includes Shield Dynos (encrypted ephemeral disk), Shield Postgres (encryption at rest, audit logs), and Shield Private Spaces. It is designed for HIPAA, PCI, and other regulated workloads.'},
  ]
},

'salesforce-certified-tableau-server.html': {
  'name': 'Tableau Server Administrator',
  'qs': [
    {'q':'A Tableau Server administrator needs to ensure that workbooks published by developers are not visible to general business users until reviewed. Which Tableau Server feature enables this approval workflow?',
     'opts':['A) Locked permissions on the Default project','B) Tableau Server publish permissions restriction — only Creators can publish; Viewers cannot see until moved to the Approved project','C) Content approval workflow using Tableau Server Projects with "Locked" permissions and a staging sub-project for review','D) Webhooks that notify managers on every publish event'],
     'ans':'C','exp':'Tableau Server supports a staged publishing workflow using a nested project structure: Creators publish to a "Staging" sub-project with locked permissions; after review, content is moved to a production project where Explorers and Viewers can access it.'},
    {'q':'Tableau Server jobs (extract refreshes, subscriptions) are running slower since the organisation added 50 new data sources. Which component should the administrator scale first?',
     'opts':['A) VizQL Server process — it renders views','B) Backgrounder process — it handles all extract refreshes, subscriptions, and scheduled tasks','C) Data Server process — it manages data source connections','D) Gateway process — it routes incoming HTTP requests'],
     'ans':'B','exp':'The Backgrounder process runs all scheduled tasks: extract refreshes, subscriptions, alerts, and flows. Adding more Backgrounder instances (or nodes) directly increases the parallel job throughput for a high-volume Tableau Server.'},
    {'q':'An admin needs to migrate Tableau Server from on-premises to Tableau Cloud. Which tool is recommended for this migration?',
     'opts':['A) Tableau Desktop File > Export to Tableau Cloud','B) Content Migration Tool (CMT) — migrates workbooks, data sources, and permissions between sites or servers','C) tabcmd publish commands scripted for each workbook','D) REST API export of all content to local TWBX files, then manual re-publish'],
     'ans':'B','exp':'The Content Migration Tool (CMT) is Tableau\'s purpose-built migration utility. It maps source to destination projects, handles permissions, and can be run iteratively (with dry runs) — the recommended approach for server-to-cloud migrations.'},
    {'q':'Tableau Server is experiencing high memory usage on the VizQL Server process. Which configuration change most directly reduces VizQL memory consumption?',
     'opts':['A) Reduce the number of Backgrounder threads','B) Lower the VizQL Server Cache maximum size and reduce the number of VizQL sessions (processes/threads)','C) Increase the Repository (Postgres) connection pool size','D) Disable the Data Engine (Hyper) process'],
     'ans':'B','exp':'VizQL Server caches rendered views in memory. Reducing the session cache size (vizqlserver.querylimit and session cache settings) and limiting the number of VizQL process instances reduces its memory footprint on the server.'},
    {'q':'An organization must ensure that Row-Level Security (RLS) is enforced on a published extract regardless of which user opens the workbook. Which Tableau Server approach achieves this?',
     'opts':['A) Require each user to filter the data by their own name in the workbook','B) Use User Filters (username() function) embedded in the data source, published as a locked data source with Embed Credentials disabled','C) Enable "Require Filter" on the dashboard so users cannot remove it','D) Set View permissions to only the user\'s assigned group in Tableau Server'],
     'ans':'B','exp':'User Filters using the USERNAME() function in the data source restrict rows to the current viewer. Publishing the data source with locked permissions and without embedded credentials ensures every workbook using that source enforces RLS dynamically.'},
    {'q':'A Tableau Server admin wants to automate the deletion of views that have not been accessed in over 90 days. Which approach is supported?',
     'opts':['A) Enable "Auto-archive" in Server Settings > Content Retention','B) Query the Tableau Server REST API for view usage stats and delete stale content programmatically','C) Use tabcmd removeusers to remove view owners, which auto-deletes their content','D) Set a 90-day content expiry in the project settings'],
     'ans':'B','exp':'Tableau Server does not have a native content retention/auto-delete setting. Admins use the REST API (or TSC library) to query view last-access timestamps from the Postgres repository and programmatically delete stale content based on a threshold.'},
    {'q':'An administrator needs to configure Tableau Server to authenticate users via SAML with an existing corporate IdP (Okta). After configuring SAML, users report they are prompted for Tableau Server credentials after successful IdP login. What is the likely cause?',
     'opts':['A) The Tableau Server certificate has expired','B) SAML is configured at the Site level but not set as the default authentication method for the Server, so the Server-level login page is still presented','C) The IdP assertion does not include the email attribute mapped to Tableau username','D) SAML requires all users to have the "Explorer" site role'],
     'ans':'C','exp':'If the SAML assertion\'s NameID or mapped attribute does not match a Tableau Server username (usually email), the server cannot map the SSO session to a user and falls back to prompting for credentials. Verify the attribute mapping in the IdP application configuration matches the Tableau Server username field.'},
    {'q':'Which Tableau Server process is responsible for storing workbook metadata, user permissions, and site configuration — and is a single point of failure if not backed up?',
     'opts':['A) Data Engine (Hyper)','B) File Store','C) Repository (PostgreSQL)','D) VizQL Server'],
     'ans':'C','exp':'The Repository is a PostgreSQL database storing all Tableau Server metadata: workbooks, data sources, users, permissions, subscriptions, and configuration. Regular backups (via tabadmin/tsm backup) are critical as it is the system of record for the entire deployment.'},
  ]
},

'salesforce-certified-platform.html': {
  'name': 'Salesforce Platform Foundations',
  'qs': [
    {'q':'A new Salesforce user can see all Account records but cannot edit them. Their profile has "Read" on Accounts. The OWD is Public Read/Write. Why can\'t they edit?',
     'opts':['A) The profile needs "Modify All" on Accounts','B) The profile has Read but not Edit on the Account object FLS','C) The Account page layout does not include the Edit button','D) The user\'s license does not include Account edit rights'],
     'ans':'B','exp':'Object-level security distinguishes Read from Edit. A Profile with Read-only on the Account object allows users to view records but not modify them, regardless of the OWD. The Edit permission must be granted on the Profile or via a Permission Set.'},
    {'q':'What is the maximum number of custom fields allowed on a standard object like Opportunity in a standard Salesforce org?',
     'opts':['A) 100','B) 250','C) 500','D) Unlimited'],
     'ans':'C','exp':'Salesforce allows up to 500 custom fields on most standard objects. The exact limit varies by object and org edition, but 500 is the general ceiling for standard objects like Opportunity, Account, and Contact.'},
    {'q':'A company wants to track conversations between an Account and their contacts in a social media-style feed on the Account record. Which Salesforce feature supports this?',
     'opts':['A) Activity Timeline','B) Chatter Feed on the Account record','C) Custom Notes related list','D) Salesforce Inbox'],
     'ans':'B','exp':'Chatter provides a real-time collaboration feed on any record. Team members can post updates, tag colleagues, share files, and follow record changes directly on the Account\'s Chatter feed — no custom development needed.'},
    {'q':'Which license type is appropriate for a user who only needs to log calls, view their tasks, and access a custom app — but does NOT need standard CRM functionality like Leads or Opportunities?',
     'opts':['A) Salesforce (full CRM license)','B) Salesforce Platform (App Subscription)','C) Chatter Free','D) Force.com (Customer Portal)'],
     'ans':'B','exp':'The Salesforce Platform (App Subscription) license allows access to custom apps, custom objects, and specified standard objects (like Tasks and Events), without full CRM access. It is lower-cost than a full Salesforce license.'},
    {'q':'An admin wants to display a real-time count of Open Cases on the Account page using a Lightning component. The count should update whenever a Case is created or closed. Which tool is best for building this without code?',
     'opts':['A) A Roll-Up Summary field on Account (if Account-Case is Master-Detail)','B) A custom formula field referencing a subquery','C) A record-triggered Flow that updates a counter field on Account on Case creation/closure','D) An Apex trigger maintaining the count field'],
     'ans':'C','exp':'A record-triggered Flow (Before Save or After Save) on the Case object can update a numeric field on the related Account whenever a Case is created or its Status changes to Closed — achieving a near-real-time count with no code.'},
    {'q':'What is the purpose of a Sandbox org in Salesforce?',
     'opts':['A) A read-only replica of production for backup purposes','B) An isolated copy of the production org (metadata and optionally data) used for development, testing, and training','C) A staging environment that shares the production database','D) A free trial org with limited features'],
     'ans':'B','exp':'Sandboxes are copies of the production org environment used for development and testing, completely isolated from production data and users. Changes in a Sandbox do not affect production until explicitly deployed.'},
    {'q':'A Formula field on Opportunity uses the function BLANKVALUE(DiscountPercent__c, 0). What does this return if DiscountPercent__c is null?',
     'opts':['A) An error — BLANKVALUE requires a text field','B) Null — the function only works on text','C) 0 — the default value specified in the second argument','D) The previous non-null value of DiscountPercent__c'],
     'ans':'C','exp':'BLANKVALUE(field, default) returns the field value if it is not blank/null, or returns the default value if it is blank. For a null number field, it returns 0 as specified.'},
    {'q':'Which type of Salesforce report would you use to compare the sum of Opportunity Amounts across multiple quarters side by side in a single view?',
     'opts':['A) Summary Report with a bucket field for quarter','B) Matrix Report with Close Date (grouped by quarter) as the column grouping and Amount as the summary field','C) Tabular Report with Quarter as the first column','D) Joined Report with one block per quarter'],
     'ans':'B','exp':'A Matrix Report allows row and column groupings. Grouping rows by Account or Stage and columns by Close Date (quarter) with a SUM of Amount produces a cross-tab view that compares amounts across quarters side by side.'},
  ]
},

'salesforce-certified-sales-foundations.html': {
  'name': 'Salesforce Sales Foundations',
  'qs': [
    {'q':'A sales rep wants to see all emails, calls, and meetings related to a Contact on one screen without switching tabs. Which Salesforce feature provides this unified view?',
     'opts':['A) Chatter Feed','B) Activity Timeline on the Contact record','C) Reports tab filtered by Contact','D) Einstein Activity Capture dashboard'],
     'ans':'B','exp':'The Activity Timeline on the Contact (or Lead, Opportunity) record shows all past and upcoming activities — emails, calls, tasks, and meetings — in chronological order on the record page, providing a complete interaction history in one place.'},
    {'q':'A manager wants to see the total expected revenue from all Opportunities owned by their team that are likely to close this quarter. Which Salesforce feature is purpose-built for this?',
     'opts':['A) Opportunity List View sorted by Close Date','B) Collaborative Forecasting showing team quotas vs. committed pipeline by time period','C) A Summary Report grouped by Owner and filtered by Close Date','D) The Home page Today\'s Tasks widget'],
     'ans':'B','exp':'Collaborative Forecasting aggregates pipeline by rep, role, and time period (quarter), showing quota, committed, best case, and pipeline amounts. Managers can view and adjust roll-ups for their entire team\'s forecast from a single screen.'},
    {'q':'A lead comes in from a trade show. The sales process requires that leads be qualified before being converted to Opportunities. Which Salesforce object stores the initial prospect information before qualification?',
     'opts':['A) Contact','B) Account','C) Lead','D) Campaign Member'],
     'ans':'C','exp':'Leads store prospect information before qualification. Once qualified, a Lead is converted — creating an Account, Contact, and optionally an Opportunity. This separation keeps the pipeline clean with only qualified prospects in the Opportunity stage.'},
    {'q':'A rep is working on a deal that involves 3 products with different prices and quantities. They need to generate a PDF quote to send to the prospect. Which Salesforce Sales Cloud feature supports this natively (without CPQ)?',
     'opts':['A) Opportunity Products + Quotes (standard quoting)','B) Price Books only — quotes require CPQ','C) Custom Quote object built by an admin','D) Reports exported to Excel'],
     'ans':'A','exp':'Sales Cloud includes standard Quotes. A rep adds Products (from a Price Book) to an Opportunity, creates a Quote from the Opportunity, and generates a PDF using a Quote Template — all without CPQ.'},
    {'q':'What is the purpose of a Sales Path in Salesforce?',
     'opts':['A) A picklist of Opportunity stages viewable in reports','B) A guided selling tool showing key fields and tips at each pipeline stage on the Opportunity record page','C) A Flow that moves Opportunities between stages automatically','D) A dashboard showing the number of deals per stage'],
     'ans':'B','exp':'Sales Path displays a visual step-by-step guide at the top of the Opportunity page, highlighting key fields to complete and best-practice guidance at each Stage, helping reps follow the company\'s sales process consistently.'},
    {'q':'A sales manager needs to know which accounts have had no activity (calls, emails, or meetings) in the last 30 days. Which approach provides this insight?',
     'opts':['A) Account report filtered by Last Activity Date < 30 days ago or = BLANK','B) Chatter notifications for inactive accounts','C) Einstein Lead Scoring flagging dormant leads','D) A validation rule preventing saves when no recent activity exists'],
     'ans':'A','exp':'The standard Account report includes the "Last Activity" date field. Filtering for Last Activity Date "less than 30 days ago" inverted (or blank) identifies accounts with no recent engagement — a key sales management metric.'},
    {'q':'Which feature enables reps to see recommended next actions on an Opportunity based on similar past deals — for example, "Send proposal after 3 days of demo stage"?',
     'opts':['A) Einstein Opportunity Scoring','B) Einstein Activity Capture','C) Einstein Deal Insights / Next Best Action with recommendations configured in Next Best Action','D) Sales Path with Guidance for Success notes'],
     'ans':'C','exp':'Einstein Next Best Action surfaces AI-driven or rule-based recommendations on records. Combined with Einstein Opportunity Insights, it can suggest the right action at the right stage based on deal patterns — going beyond static Sales Path guidance.'},
    {'q':'A company wants to track the marketing campaign that originally sourced each Opportunity. Which field on Opportunity captures this?',
     'opts':['A) Lead Source','B) Primary Campaign Source (Campaign lookup on Opportunity)','C) Campaign Member Status','D) Account Source'],
     'ans':'B','exp':'The "Primary Campaign Source" field (a Campaign lookup) on the Opportunity records which Campaign is credited for the opportunity. When a Lead is converted and was a Campaign Member, this field is auto-populated with the primary campaign.'},
  ]
},

'salesforce-certified-marketing-cloud_01694014658.html': {
  'name': 'Salesforce Marketing Cloud Engagement Foundations',
  'qs': [
    {'q':'A marketing team wants to send a one-time promotional email to 100,000 subscribers. They want to track open rates and click-through rates. Which Marketing Cloud Engagement tool handles this?',
     'opts':['A) Journey Builder with an Email Activity','B) Email Studio — create the email, define a Send Definition with a Data Extension audience, and use a User-Initiated Send or Automation Studio','C) MobileConnect for SMS broadcast','D) Advertising Studio for email ads'],
     'ans':'B','exp':'User-Initiated Sends (or Automation Studio Send Email Activity) are used for one-time mass emails. Email Studio tracks engagement via Tracking reports showing opens, clicks, bounces, and unsubscribes per send.'},
    {'q':'What is a Data Extension in Marketing Cloud Engagement?',
     'opts':['A) A field added to an existing Contact record','B) A table in Marketing Cloud that stores subscriber data, attributes, and related records used for email personalisation and audience targeting','C) An extension of the Salesforce Contact object synced via Marketing Cloud Connect','D) A custom report type in Marketing Cloud'],
     'ans':'B','exp':'Data Extensions (DEs) are relational tables in Marketing Cloud. They store subscriber data (email, name, attributes, purchase history) and serve as the data source for audiences, personalisation, and automated sends — the core data layer of SFMC.'},
    {'q':'A subscriber clicks "unsubscribe" in a Marketing Cloud email. What happens by default in Marketing Cloud?',
     'opts':['A) The subscriber is deleted from all Data Extensions','B) The subscriber\'s status is set to "Unsubscribed" in All Subscribers, preventing any further email sends to that address from the account','C) The subscriber is unsubscribed only from the specific list used for that send','D) An automated suppression workflow must be manually triggered'],
     'ans':'B','exp':'Marketing Cloud\'s All Subscribers list is the master suppression layer. When a subscriber unsubscribes, their status in All Subscribers is set to Unsubscribed, and no future emails are sent to that address from any send in the account — unless they re-opt-in.'},
    {'q':'A marketer wants to personalise email content with a subscriber\'s first name from a Data Extension. What language/syntax is used for this personalisation in Marketing Cloud?',
     'opts':['A) Merge fields: {{FirstName}}','B) AMPscript: %%=v(@FirstName)=%% or %%FirstName%%','C) Liquid template: {{ subscriber.FirstName }}','D) SSJS: Platform.Variable.GetValue("FirstName")'],
     'ans':'B','exp':'AMPscript is Marketing Cloud\'s native personalisation language. Subscriber attribute values from Data Extensions are referenced using %%FieldName%% (simple substitution) or the full AMPscript Lookup/Set functions for more complex logic.'},
    {'q':'Marketing Cloud Engagement is connected to Salesforce CRM via Marketing Cloud Connect. A new Lead is created in Sales Cloud. How does this Lead appear in Marketing Cloud?',
     'opts':['A) Automatically added as a subscriber in All Subscribers','B) Synced to a Synchronized Data Extension (SDE) in Marketing Cloud that mirrors the Salesforce Lead object','C) Appears in Contact Builder as a new Contact record immediately','D) Available only after a manual import from Salesforce Reports'],
     'ans':'B','exp':'Marketing Cloud Connect uses Synchronized Data Extensions (SDEs) to mirror Salesforce objects (Lead, Contact, Account, Campaign, etc.) into Marketing Cloud. The SDE is updated on a configured sync schedule (near-real-time or hourly).'},
    {'q':'Which Marketing Cloud Engagement feature is used to automate recurring sends — for example, sending a weekly newsletter every Monday at 8 AM?',
     'opts':['A) Journey Builder entry source with a recurring schedule','B) Automation Studio with a Scheduled Automation running the Email Send Activity weekly','C) Content Builder scheduled publish','D) CloudPages scheduled deployment'],
     'ans':'B','exp':'Automation Studio handles scheduled, recurring operational sends. A Scheduled Automation with an Email Send Activity (configured with audience, content, and send classification) runs on a defined schedule — ideal for recurring newsletters.'},
    {'q':'A marketer wants to test two subject line variants (A/B) for an email campaign to determine which generates a higher open rate. Which Marketing Cloud feature supports this?',
     'opts':['A) Content Detective A/B analysis','B) A/B Testing in Email Studio — define two subject line variants, a test percentage and winner metric (open rate), and Marketing Cloud automatically sends the winning variant to the remainder','C) Journey Builder split activity with 50/50 routing','D) Salesforce Reports comparing two separate sends'],
     'ans':'B','exp':'Email Studio\'s A/B Testing feature allows defining content, subject line, send time, or from name variants. After the test period, the winning variant (by opens, clicks, or conversions) is automatically sent to the remaining audience.'},
    {'q':'What is a Send Classification in Marketing Cloud Engagement, and why is it important?',
     'opts':['A) A category label applied to emails for reporting purposes only','B) A configuration that links a Sender Profile, Delivery Profile, and CAN-SPAM classification (Commercial or Transactional) to control how emails are sent and which unsubscribe rules apply','C) A permission setting controlling which Marketing Cloud users can send emails','D) A SFMC object that classifies the email as promotional or triggered'],
     'ans':'B','exp':'Send Classifications bundle a Sender Profile (From name/email), Delivery Profile (IP pool), and the CAN-SPAM type. Transactional classifications can bypass commercial unsubscribes (for receipts/notifications), while Commercial classifications respect all opt-out rules.'},
  ]
},

'salesforce-certified-business-analyst.html': {
  'name': 'Salesforce Business Analyst (Certified)',
  'qs': [
    {'q':'A Business Analyst is conducting requirements gathering for a new Case Management implementation. Stakeholders give conflicting requirements. Which technique helps visualise the process end-to-end and identify gaps?',
     'opts':['A) User Story Writing','B) Business Process Mapping / Process Flow Diagrams','C) A/B Testing','D) Competitive Benchmarking'],
     'ans':'B','exp':'Business Process Mapping (swim-lane diagrams, flow charts) helps visualise the current ("as-is") and desired ("to-be") process. It reveals handoffs, gaps, and conflicting stakeholder needs — a critical prerequisite for writing accurate user stories.'},
    {'q':'A stakeholder says "I want the system to be fast." How should a Business Analyst handle this requirement?',
     'opts':['A) Document it as-is and prioritise it in the backlog','B) Ask clarifying questions to define measurable acceptance criteria — e.g., "Page load time under 2 seconds for 95% of users"','C) Escalate to the technical architect to define performance targets','D) Mark it as a non-functional requirement with no further action'],
     'ans':'B','exp':'Vague requirements ("fast", "easy", "scalable") must be decomposed into measurable, testable acceptance criteria. A BA\'s role is to ask "how fast?", "measured how?", "for which users?" to transform fuzzy needs into actionable specifications.'},
    {'q':'A Business Analyst has completed requirements gathering and must communicate the Salesforce solution to both executive sponsors and technical developers in the same meeting. Which artifact bridges this gap?',
     'opts':['A) Technical Architecture Diagram','B) Business Requirements Document (BRD) with no visuals','C) Solution Design Document with a mix of business context, user stories, and data model diagrams','D) Release notes from a previous project'],
     'ans':'C','exp':'A Solution Design Document (SDD) or Functional Spec combines business context (for executives) with user stories, wireframes, and data model details (for developers). It serves as the single source of truth accessible to both audiences.'},
    {'q':'During a Sprint Review, a stakeholder says the delivered feature "doesn\'t look right" but approved the user story. What should the BA do going forward to prevent this?',
     'opts':['A) Add more detail to future user stories','B) Include low-fidelity wireframes or mockups in acceptance criteria so stakeholders can validate the visual design before build begins','C) Skip Sprint Reviews — they cause scope creep','D) Have the developer build both options and let the stakeholder choose'],
     'ans':'B','exp':'Visual acceptance criteria (wireframes, prototypes, Figma mockups) bridge the gap between written descriptions and stakeholder expectations. Including these in the Definition of Ready prevents "I know it when I see it" feedback during Sprint Review.'},
    {'q':'A BA is asked to evaluate whether to build a custom Salesforce solution or configure a third-party AppExchange app. Which framework guides this decision?',
     'opts':['A) MoSCoW prioritisation','B) Build vs. Buy analysis — comparing TCO, time-to-value, maintenance burden, and fit to requirements','C) Story Mapping','D) Risk Register'],
     'ans':'B','exp':'Build vs. Buy analysis weighs Total Cost of Ownership, implementation speed, AppExchange vendor support, upgrade risk, and how well the solution fits requirements. A BA typically owns the criteria matrix and stakeholder decision facilitation.'},
    {'q':'A Business Analyst discovers that an "Enhancement Request" in the backlog has no business value articulated — just a technical description. What should the BA do?',
     'opts':['A) Prioritise it low and let the sprint team decide during planning','B) Rewrite the item as a user story: "As a [user], I want [feature] so that [business outcome]" with clear acceptance criteria','C) Delete it from the backlog as it lacks value','D) Escalate to the project manager to assign a business value score'],
     'ans':'B','exp':'A BA\'s core responsibility is translating technical requests into user stories with clear business value statements. The "so that" clause articulates the business outcome, enabling the product owner and team to prioritise relative to other work.'},
    {'q':'Which Salesforce tool allows a Business Analyst to demonstrate a proposed user interface to stakeholders before any development begins?',
     'opts':['A) Salesforce Sandbox with Developer Pro license','B) Lightning App Builder prototype using existing standard components, or a Figma/Balsamiq wireframe shared for review','C) A PowerPoint slide deck of screenshots from a competitor\'s product','D) A full sandbox with real data populated for demos'],
     'ans':'B','exp':'Lightning App Builder (drag-and-drop) can quickly assemble a prototype UI using standard components in a dev/sandbox org, or Figma wireframes can be shared digitally. Both allow stakeholder validation before expensive development begins.'},
    {'q':'A BA is asked to prioritise 30 backlog items for a release with capacity for 10 items. Which prioritisation technique weighs value against effort to identify high-ROI items?',
     'opts':['A) MoSCoW (Must Have / Should Have / Could Have / Won\'t Have)','B) WSJF (Weighted Shortest Job First) — divides business value + time criticality + risk by job duration','C) Dot voting by stakeholder group','D) RICE scoring — Reach × Impact × Confidence ÷ Effort'],
     'ans':'D','exp':'RICE scoring (Reach × Impact × Confidence ÷ Effort) quantifies each backlog item\'s ROI. Items with high Reach (many users), high Impact, high Confidence, and low Effort score highest and are prioritised first — ideal for capacity-constrained releases.'},
  ]
},

'salesforce-platform-strategy-designer.html': {
  'name': 'Salesforce Platform Strategy Designer',
  'qs': [
    {'q':'A company is choosing between building a proprietary CRM versus adopting Salesforce. Which strategic framework is most appropriate for the Platform Strategy Designer to use in this decision?',
     'opts':['A) Agile Sprint Planning','B) Build vs. Buy analysis combined with Total Cost of Ownership (TCO) and Strategic Alignment assessment','C) SWOT analysis of the company\'s existing IT staff','D) A/B testing of both platforms with a pilot user group'],
     'ans':'B','exp':'Platform strategy decisions require Build vs. Buy + TCO analysis: comparing development cost, time-to-market, vendor lock-in risk, ecosystem benefits (AppExchange), and alignment with the company\'s strategic roadmap. A Platform Strategy Designer leads this evaluation.'},
    {'q':'An organisation wants to expand from Sales Cloud to a multi-cloud Salesforce deployment covering Service, Marketing, and Commerce. What is the first artefact a Platform Strategy Designer should produce?',
     'opts':['A) A detailed technical architecture diagram','B) A Platform Roadmap with phased cloud adoption aligned to business capability gaps and ROI milestones','C) A list of all AppExchange apps available per cloud','D) A Salesforce license cost comparison spreadsheet'],
     'ans':'B','exp':'A Platform Roadmap maps business capabilities to Salesforce clouds and prioritises them by ROI, dependencies, and organisational readiness. This strategic document precedes technical design and ensures cloud expansions are sequenced for maximum value.'},
    {'q':'A Platform Strategy Designer is asked to assess the health of an existing Salesforce implementation before recommending the next phase. Which assessment type is most relevant?',
     'opts':['A) A penetration test of the Salesforce org','B) A Salesforce Technical Health Check / Org Assessment evaluating technical debt, adoption metrics, governor limit headroom, and security posture','C) A user satisfaction survey only','D) A Gartner Magic Quadrant review of Salesforce vs. competitors'],
     'ans':'B','exp':'An Org Assessment (technical health check) reviews customisation complexity, technical debt (hard-coded IDs, legacy Apex), adoption metrics (logins, feature usage), and security settings. It provides the baseline for a strategic remediation and expansion plan.'},
    {'q':'A company uses Salesforce for CRM but its ERP (SAP) is the system of record for orders and inventory. A Platform Strategy Designer must decide where master data lives for Product. Which principle guides this?',
     'opts':['A) All master data should be consolidated in Salesforce as the customer-facing system','B) Master Data Management (MDM) principle: the system of record for each data domain should be identified, and data should flow from the authoritative source to consuming systems','C) Replicate Product data in both systems to avoid downtime dependency','D) Whichever system the most users access is the system of record'],
     'ans':'B','exp':'MDM principles dictate that each data domain (Product, Customer, etc.) has a designated system of record. Product/inventory data in SAP should be authoritative; Salesforce consumes it via integration. Customer data may be mastered in Salesforce. This prevents bidirectional conflicts.'},
    {'q':'An executive sponsor asks a Platform Strategy Designer to demonstrate the ROI of the Salesforce investment. Which quantitative metric most directly captures CRM platform value for a sales org?',
     'opts':['A) Number of custom objects created','B) Sales cycle reduction (days), win rate improvement (%), and average deal size increase after CRM adoption','C) Number of Salesforce training hours completed by reps','D) Reduction in Salesforce support tickets year-over-year'],
     'ans':'B','exp':'ROI for a CRM platform is best evidenced by measurable sales outcomes: shorter sales cycles, higher win rates, and larger deal sizes. These metrics directly tie the platform investment to revenue impact — the language executives understand.'},
    {'q':'A company is planning a large Salesforce implementation across 12 business units globally. Which governance model should a Platform Strategy Designer recommend to balance central control with BU autonomy?',
     'opts':['A) One global System Admin with full control; BUs submit requests via ticketing','B) A Centre of Excellence (CoE) model — central platform team sets standards and architecture; BU admins/developers have autonomy within guardrails','C) Full decentralisation — each BU manages its own Salesforce org independently','D) A strict waterfall governance with a change advisory board approving every config change'],
     'ans':'B','exp':'A Centre of Excellence (CoE) provides centrally defined standards (naming conventions, security model, release process) while empowering BUs to build within those guardrails. It prevents fragmentation while avoiding the bottleneck of fully centralised control.'},
    {'q':'A Platform Strategy Designer is evaluating an AppExchange ISV product for a critical business function. Which factor is MOST important for long-term platform strategy?',
     'opts':['A) The ISV\'s current AppExchange star rating','B) The ISV\'s financial stability, Salesforce partnership tier, roadmap alignment, and the product\'s ability to upgrade with Salesforce releases without breaking customisations','C) Whether the product has a free trial available','D) The number of AppExchange reviews mentioning the specific feature needed'],
     'ans':'B','exp':'For critical functions, ISV stability and upgrade compatibility are existential risks. A financially unstable ISV or a product that breaks on Salesforce major releases creates long-term technical debt. Partnership tier and roadmap visibility are key due-diligence factors.'},
    {'q':'Which Salesforce product is purpose-built for tracking the adoption and health of a company\'s Salesforce platform across multiple orgs?',
     'opts':['A) Salesforce Inspector browser extension','B) Salesforce Optimizer (in-org report) and/or Salesforce Shield Event Monitoring for usage analytics','C) The AppExchange listing for Salesforce Adoption Dashboards','D) CRM Analytics with custom org data datasets'],
     'ans':'B','exp':'Salesforce Optimizer analyses the org and generates a health report covering unused features, security gaps, and performance issues. Event Monitoring (Shield) provides granular usage logs. Together they give Platform Strategy Designers the data to assess adoption and technical health.'},
  ]
},

'salesforce-ux-designer-exam-guide.html': {
  'name': 'Salesforce UX Designer',
  'qs': [
    {'q':'A UX Designer is tasked with improving the onboarding experience for new Salesforce users. They want to understand the current pain points. Which research method is most appropriate for discovery?',
     'opts':['A) A/B testing of two onboarding flows','B) Contextual inquiry — observing users perform tasks in their real work environment and asking open-ended questions','C) A satisfaction survey with Likert scale questions','D) Analytics review of page load times'],
     'ans':'B','exp':'Contextual inquiry (a UX research method) involves observing users in their natural environment while they perform real tasks. This reveals workflow pain points, workarounds, and mental models that self-reported surveys often miss — ideal for discovery-phase research.'},
    {'q':'A Salesforce page has 15 fields on the layout, but users only interact with 4 of them regularly. What UX principle should guide the redesign?',
     'opts':['A) Progressive Disclosure — show the 4 key fields by default; reveal additional fields on demand','B) Information Architecture — add a search bar to find any field','C) Gestalt Principle of Similarity — group fields by colour','D) Fitts\' Law — make all 15 fields larger'],
     'ans':'A','exp':'Progressive Disclosure reduces cognitive load by presenting only the most essential information initially, with options to reveal more detail when needed. This matches how users actually work and reduces the visual noise of rarely-used fields.'},
    {'q':'A UX Designer has created wireframes for a new Salesforce Lightning page. Before presenting to stakeholders, they want to validate that the layout is usable. What is the most efficient early-stage usability test?',
     'opts':['A) Deploy to a full sandbox and run a week-long pilot with 100 users','B) Conduct a hallway usability test or guerrilla testing — show the wireframe to 3-5 users, ask them to perform key tasks, and observe where they struggle','C) Send a survey asking if the wireframe looks good','D) A/B test the wireframe against the current layout in production'],
     'ans':'B','exp':'Hallway/guerrilla usability testing with 3-5 participants on wireframes or prototypes is fast, low-cost, and reveals 80% of major usability issues before any development. It\'s ideal for early-stage validation before stakeholder commitment.'},
    {'q':'A company\'s CRM users complain that they spend too much time navigating between 5 different screens to complete a common daily task. Which Salesforce UX feature can consolidate this workflow?',
     'opts':['A) A custom Visualforce page with all 5 sections embedded','B) A Lightning App Page with multiple related components surfacing all 5 data points — or a Screen Flow guiding users through the task in a single modal','C) A dashboard combining data from all 5 screens','D) An Einstein recommendation widget on the Home page'],
     'ans':'B','exp':'A Lightning App Page (using Lightning App Builder) or a guided Screen Flow can consolidate multi-step tasks into a single, coherent experience. This reduces navigation friction and aligns with the UX principle of reducing the number of steps to complete a goal.'},
    {'q':'Which SLDS (Salesforce Lightning Design System) component should be used to display a list of related records in a compact, scannable format on a Lightning record page?',
     'opts':['A) Modal','B) Data Table','C) Pill Container','D) Card with a related list inside'],
     'ans':'B','exp':'The SLDS Data Table component renders tabular data with sortable columns, inline actions, and responsive layout — the standard for displaying lists of related records in Lightning pages. It provides a compact, scannable format aligned with SLDS guidelines.'},
    {'q':'A UX Designer is reviewing a proposed Salesforce form for creating Leads. The form has 22 fields. Research shows 70% of leads come from trade shows and require only 6 fields. What redesign approach is recommended?',
     'opts':['A) Keep all 22 fields but mark 16 as optional','B) Create separate Record Types with tailored page layouts — a "Trade Show Lead" layout with 6 fields and a full layout for other sources','C) Use conditional required field validation to show/hide fields','D) Train users to scroll past unnecessary fields'],
     'ans':'B','exp':'Record Types with targeted page layouts are the Salesforce-native pattern for showing context-appropriate fields. Trade show reps see a streamlined 6-field form; other sources see the full form. This reduces data entry friction without losing data for other scenarios.'},
    {'q':'What does "accessibility" mean in the context of Salesforce Lightning UX Design?',
     'opts':['A) Making sure the app loads quickly for users with slow internet','B) Designing for users with disabilities — including keyboard navigation, screen reader support (ARIA labels), colour contrast ratios, and focus management in compliance with WCAG 2.1 AA','C) Granting the correct Salesforce Profile permissions to each user','D) Ensuring mobile responsiveness on all device sizes'],
     'ans':'B','exp':'Accessibility in UX design refers to WCAG (Web Content Accessibility Guidelines) compliance — ensuring the interface is usable by people with visual, motor, or cognitive disabilities. SLDS components are built with ARIA roles and keyboard accessibility built-in.'},
    {'q':'A Salesforce UX Designer wants to present three design concepts to stakeholders for feedback before committing to one direction. Which deliverable is best suited for this?',
     'opts':['A) Three separate full Salesforce builds in a sandbox','B) Comparative wireframes or interactive prototypes (e.g., Figma) showing each concept, reviewed in a Design Studio session with stakeholders','C) Three PowerPoint decks emailed to stakeholders for async review','D) A/B/n test of all three concepts in production'],
     'ans':'B','exp':'Interactive prototypes in Figma (or similar tools) allow stakeholders to click through each design concept in a facilitated Design Studio session. This generates focused qualitative feedback quickly, before any expensive development begins.'},
  ]
},

}

# ──────────────────────────────────────────────
#  Fetch all pages then update matching slugs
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

print(f'\nBatch 6 done. {updated} pages updated.')
