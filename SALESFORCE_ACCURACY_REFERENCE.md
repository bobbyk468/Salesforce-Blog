# Salesforce Accuracy Reference Guide

**Purpose**: Quick reference for verifying facts in practice questions  
**Source**: Official Salesforce documentation  
**Updated**: Winter '26 (April 2026)

---

## PART 1: GOVERNOR LIMITS (Most Commonly Tested)

### Critical Limits for Admin Certification

| Limit | Value | Notes | Source |
|-------|-------|-------|--------|
| **DML Statements per Transaction** | 150 | Applies to Insert, Update, Delete, Upsert | Official |
| **SOQL Queries per Transaction** | 100 | Includes queries in Apex and flows | Official |
| **Daily API Calls** | Org-dependent (typically 1M) | Varies by edition; can be increased | Official |
| **Concurrent API Requests** | 25 | Per org simultaneously | Official |
| **Synchronous Apex Timeout** | 2 minutes | Hard limit for sync execution | Official |
| **Asynchronous Apex Timeout** | 12 hours | For batch jobs and scheduled apex | Official |
| **Batch Apex Concurrent Jobs** | 5 | Can have max 5 running simultaneously | Official |
| **Scheduled Apex Jobs** | 100 | Can schedule up to 100 jobs | Official |
| **Email API Calls (per 24h)** | 5,000 | Mass email limit per org | Official |
| **Metadata API Calls (per 24h)** | 50,000 | Per org per 24 hours | Official |
| **Database Storage** | Edition-dependent | Typically 1-40 GB depending on edition | Official |
| **File Storage** | Edition-dependent | Typically 0.6-2 GB per user | Official |

### What NOT to Make Up

❌ **Don't invent:**
- "Maximum of 500 custom fields per object" (varies by object)
- "Maximum of 1,000 records per batch" (depends on context)
- "Maximum of 100 sharing rules per object" (not a real limit)
- "Governor Limit of 10,000 API calls per hour" (hourly limits are not standard)

---

## PART 2: SALESFORCE OBJECTS & FIELDS (Standard)

### Standard Objects Admins Must Know

| Object | Purpose | Key Fields | Notes |
|--------|---------|-----------|-------|
| **Account** | Companies/organizations | Name, Type, Ownership, Industry | Core object |
| **Contact** | People | FirstName, LastName, Email, Phone | Related to Account |
| **Lead** | Prospective customers | FirstName, LastName, Company, Email | Pre-conversion |
| **Opportunity** | Sales deals | Name, Amount, CloseDate, StageName | Revenue tracking |
| **Case** | Customer issues | Subject, Status, Priority, Description | Support tickets |
| **Task** | Activities/to-dos | Subject, WhoId, WhatId, DueDate | Activity |
| **Event** | Calendar events | Subject, StartDateTime, EndDateTime, WhoId | Calendar |
| **User** | System users | Name, Username, Email, ProfileId | Who can log in |
| **Profile** | Permission set | Name | Defines what users can do |
| **Permission Set** | Additional permissions | Name | Extends profile permissions |
| **Role** | Org hierarchy | Name | Hierarchy position |
| **RecordType** | Classification | Name, SObjectType | Variants of an object |

### Key Field Relationships

- Account → Contact (Lookup)
- Account → Opportunity (Lookup)
- Contact → Task (WhoId)
- Account → Case (Related)
- User → Role (Lookup)
- User → Profile (Lookup)

---

## PART 3: SECURITY & SHARING MODEL

### Org-Wide Defaults

| Setting | Access Level | Typical Use |
|---------|--------------|-------------|
| **Private** | Only owner + hierarchy above | Sensitive data |
| **Public Read Only** | See but not edit | Reference data |
| **Public Read/Write** | See and edit | Collaborative data |
| **Controlled by Parent** | Depends on parent record | Child objects |

### Sharing Model Hierarchy

1. **Org-Wide Default** → Sets baseline access
2. **Role Hierarchy** → Increases access (never decreases)
3. **Sharing Rules** → Grant access to specific criteria
4. **Manual Sharing** → One-off exceptions
5. **Teams** → Temporary sharing

**Important**: Role hierarchy ALWAYS increases access. It cannot restrict access below the org-wide default.

### Permission Levels (for fields & objects)

- No Access
- Read Only
- Read/Write
- Edit (for fields)

---

## PART 4: AUTOMATION TOOLS

### Automation Comparison

| Feature | Validation Rule | Process Builder | Flow | Apex |
|---------|-----------------|-----------------|------|------|
| Prevent Save | ✅ Yes | ❌ No | ❌ No | ✅ Yes (try-catch) |
| Update Records | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |
| Complex Logic | ❌ No | ⚠️ Limited | ✅ Yes | ✅ Yes |
| External API Call | ❌ No | ❌ No | ✅ Yes | ✅ Yes |
| Governor Limit Safe | ✅ Yes | ⚠️ Uses DML | ⚠️ Uses DML | ⚠️ Varies |
| Ease of Use | Easy | Medium | Medium | Hard |

### When to Use Each

- **Validation Rules**: "Block this record from saving if..."
- **Process Builder**: "When this happens, do this action"
- **Flows**: "Complex multi-step process with decisions"
- **Apex**: "Need to integrate with external system or complex logic"

---

## PART 5: PERMISSION SETS & PROFILES

### Key Differences

| Aspect | Profile | Permission Set |
|--------|---------|-----------------|
| **Required** | Yes (every user needs one) | Optional |
| **Count** | Multiple types | Many granular sets |
| **Assignment** | One per user | Multiple per user |
| **Purpose** | Define base access | Add permissions to profile |
| **Page Layouts** | Yes | No |
| **Record Types** | Yes | No |

### Permission Set Groups (Winter '26 Feature)

- Group multiple permission sets together
- Assign group instead of individual sets
- Makes bulk assignments easier
- Useful for role-based access

---

## PART 6: RECORD TYPES

### When to Use Record Types

✅ **Use Record Types when:**
- Different page layouts needed
- Different picklist values needed
- Different business processes needed
- Different reporting dimensions needed

❌ **Don't use Record Types when:**
- Only difference is field visibility (use profiles instead)
- Need to restrict data access (use sharing instead)

### Record Type + Process Combination

- Different Record Types → Different Page Layouts
- Different Record Types → Different Picklists
- Different Record Types → Different Business Processes
- Picklist values can be Record Type-specific

---

## PART 7: CUSTOM METADATA TYPES vs CUSTOM SETTINGS

### When to Use Each

| Feature | Custom Object | Custom Metadata Type | Custom Setting |
|---------|---------------|----------------------|-----------------|
| **Data Storage** | ✅ Yes | ✅ Yes | ✅ Yes |
| **Queryable** | ✅ Yes | ✅ Yes (limited) | ✅ Yes |
| **Deployable** | ❌ No | ✅ Yes (with data) | ⚠️ Partial |
| **Purpose** | Business data | Configuration | Org settings |
| **Use Case** | Accounts, Opportunities | Feature flags, Lookup tables | Org defaults |

### Custom Metadata Benefits

- Deploys with package
- Configuration as code
- Record Type protection
- API access

---

## PART 8: WINTER '26 SPECIFIC FEATURES

### Major Winter '26 Changes for Admin Exam

1. **Enhanced Flow Designer**
   - Improved UI
   - Better debugging
   - New flow types

2. **Updated Permission Model**
   - Permission Set Groups emphasis
   - Easier bulk assignment
   - New assignment flows

3. **Assignment Rules Update**
   - Performance improvements
   - New rule types
   - Enhanced routing

4. **Email-to-Case Changes**
   - Updated support
   - New routing options
   - Improved reliability

5. **Data Cloud Features**
   - New segmentation options
   - Enhanced activation
   - Better governance

### What DIDN'T Change

- DML limit is still 150
- Query limit is still 100
- Role hierarchy still increases access
- Org-wide defaults still control baseline

---

## PART 9: COMMON HALLUCINATIONS (Red Flags)

### Limits That Get Made Up

❌ "Maximum 500 custom fields per object"  
✅ Actual: Varies by object, typically 500+ but depends

❌ "Maximum 10,000 records per import"  
✅ Actual: Data Loader and UI have different limits; no fixed 10,000

❌ "Maximum 100 sharing rules per object"  
✅ Actual: No hard limit, but more than 100 becomes unwieldy

❌ "API rate limit of 10,000 calls per hour"  
✅ Actual: Daily limits only, no hourly limits (typically 1M per 24h)

### Features That Don't Exist

❌ "Instant Sharing" feature  
❌ "Quick Sync" for Salesforce-to-external sync  
❌ "Automatic Data Backup" tool (there's backup capability, not a named tool)  
❌ "Profile Restrictions" (use permission sets instead)  
❌ "Field-Level Validation" (validation rules apply to records, not fields)

### Wrong Feature Names

❌ "Process Flow" (it's "Process Builder")  
❌ "Assignment Rules Engine" (it's "Assignment Rules")  
❌ "Permission Set Assignment Rules" (these don't exist as rules; assignment is manual)  
❌ "Instant Flows" (all flows are instant unless scheduled)

---

## PART 10: VERIFICATION CHECKLIST

### Before Accepting a Question as "Accurate"

- [ ] All numeric limits verified against official docs
- [ ] Feature names spelled exactly as Salesforce spells them
- [ ] Objects and fields exist in standard Salesforce
- [ ] Relationships between concepts are correct
- [ ] No invented features or limits
- [ ] Winter '26 features are current
- [ ] Older features that were deprecated are noted
- [ ] Explanation doesn't introduce new errors
- [ ] Scenario is realistic and matches exam-style questions

### Quick Verification Steps

1. **Numeric Value**: Search official docs for exact number
2. **Feature Name**: Check Salesforce UI for exact spelling
3. **Concept**: Verify in Help documentation
4. **Real-World**: Ask "Would this actually work in production?"
5. **Exam-Style**: Ask "Is this the kind of question Salesforce asks?"

---

## PART 11: ADMIN CERTIFICATION DOMAINS (Winter '26)

### Official Domains & Weightings

1. **Organization Setup** (~20%)
   - Org settings, user management, profiles, roles
   - This domain tests fundamental setup

2. **Security & Data Quality** (~20%)
   - Sharing, encryption, validation, permissions
   - This domain tests data protection

3. **Standard Objects & Fields** (~15%)
   - Accounts, contacts, leads, opportunities, cases
   - This domain tests understanding of standard org

4. **Customization & Configuration** (~20%)
   - Record types, page layouts, flows, automation
   - This domain tests ability to customize without code

5. **Data Management & Performance** (~15%)
   - Imports, exports, reporting, data quality
   - This domain tests data handling

6. **Governance & Change Management** (~10%)
   - Maintenance, troubleshooting, release management
   - This domain tests operational knowledge

---

## HOW TO USE THIS GUIDE

When auditing a question:

1. **Question mentions a limit?**
   → Check against PART 1 (Governor Limits)

2. **Question mentions a standard object?**
   → Check against PART 2 (Objects & Fields)

3. **Question mentions sharing or security?**
   → Check against PART 3 (Security & Sharing)

4. **Question mentions automation?**
   → Check against PART 4 (Automation Tools)

5. **Question mentions permissions?**
   → Check against PART 5 (Permission Sets & Profiles)

6. **Question mentions a feature you haven't heard of?**
   → Check against PART 9 (Common Hallucinations)

7. **Question has a numeric value?**
   → Verify it's in PART 1 or note it as suspicious

---

## SOURCES

All information sourced from:
- [Salesforce Developer Documentation](https://developer.salesforce.com/docs)
- [Salesforce Governor Limits](https://developer.salesforce.com/docs/atlas.en-us.salesforce_app_limits_cheatsheet.meta/salesforce_app_limits_cheatsheet/salesforce_app_limits_overview.htm)
- [Salesforce Admin Guide](https://help.salesforce.com/)
- [Winter '26 Release Notes](https://releasenotes.salesforce.com)
- [Salesforce Certification Exam Guides](https://developer.salesforce.com/certifications)

---

## When in Doubt

If you find a fact in a practice question that:
- Seems unusual or specific
- You can't verify in official docs
- Sounds like it might be made up
- Contradicts something else you read

**→ Mark it RED and rewrite it.**

Better safe than sorry. Your blog's credibility depends on 100% accuracy.
