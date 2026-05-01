# Practice Question Audit Template

**Purpose**: Verify that AI-generated practice questions are accurate and don't contain hallucinations  
**Risk Level**: 🔴 CRITICAL (inaccurate questions → bounce → ranking damage)  
**Scope**: Sample 5-10 questions per cert, verify against official sources

---

## Audit Checklist for Each Question

### Question Review Form

```
CERT: ________________
PAGE: ________________
QUESTION #: __________
DATE AUDITED: ________
AUDITOR: _____________
```

### 1. QUESTION CLARITY ✓
- [ ] Question is clear and unambiguous
- [ ] Question matches real exam scenarios
- [ ] Question doesn't have multiple valid answers
- [ ] Question is appropriate difficulty for cert level

**Issues found**: ___________________________________

---

### 2. ANSWER OPTIONS ACCURACY ✓
- [ ] Correct answer is actually correct
- [ ] Wrong answers are plausible but wrong
- [ ] Wrong answers teach something (not nonsensical)
- [ ] No two answers are equally correct

**Issues found**: ___________________________________

---

### 3. GOVERNOR LIMITS (if mentioned) ✓
- [ ] All numeric limits are accurate
- [ ] Limits match current Winter '26 documentation
- [ ] DML limits correct (150 per transaction)
- [ ] Query limits correct (100 per transaction)
- [ ] API limits correct
- [ ] Timeout limits correct
- [ ] No made-up limits

**Limits mentioned in question:**
- [ ] DML limit: _________ ✓ Correct / ❌ WRONG
- [ ] Query limit: _________ ✓ Correct / ❌ WRONG
- [ ] Other: _________ ✓ Correct / ❌ WRONG

**Issues found**: ___________________________________

---

### 4. FEATURE DESCRIPTIONS (if mentioned) ✓
- [ ] Features described accurately
- [ ] Feature names are correct (not misspelled)
- [ ] Feature capabilities are accurate
- [ ] Feature limitations are mentioned if relevant
- [ ] No invented features

**Features mentioned:**
1. _________________ ✓ Accurate / ❌ INACCURATE
2. _________________ ✓ Accurate / ❌ INACCURATE
3. _________________ ✓ Accurate / ❌ INACCURATE

**Issues found**: ___________________________________

---

### 5. DOMAIN/CONCEPT ACCURACY ✓
- [ ] Concept is accurately explained
- [ ] Terminology is correct
- [ ] Relationships between concepts are correct
- [ ] Domain-specific details are accurate

**Domain tested**: _________________________________

**Issues found**: ___________________________________

---

### 6. REAL EXAM ALIGNMENT ✓
- [ ] Question type matches real exam (multiple choice)
- [ ] Difficulty matches cert level
- [ ] Scenario is realistic (not made up)
- [ ] Question tests actual exam domain

**Issues found**: ___________________________________

---

### 7. EXPLANATION ACCURACY ✓
- [ ] Explanation explains why correct answer is right
- [ ] Explanation explains why wrong answers are wrong
- [ ] Explanation is clear and helpful
- [ ] Explanation doesn't introduce new errors
- [ ] No hallucinated facts in explanation

**Issues found**: ___________________________________

---

## Quick Red Flags (Check These First!)

When reviewing a question, immediately flag:

🚩 **Numeric Limits**
- Are Governor Limits correct? (DML 150, Query 100, API varies, Timeout 2min sync/12hr async)
- Are field/object limits correct?
- Are any numbers suspiciously round or invented-sounding?

🚩 **Feature Names**
- Do features actually exist in Salesforce?
- Are names spelled correctly?
- Are they from the right product (Sales Cloud vs Service Cloud)?

🚩 **Salesforce Objects/Fields**
- Do standard objects exist (Account, Contact, Opportunity, etc.)?
- Are field names correct?
- Are object relationships accurate?

🚩 **Permissions & Security**
- Are permission types correctly named?
- Are security features accurately described?
- Do sharing rules/hierarchies work as described?

🚩 **Process/Workflow**
- Does the workflow described actually work?
- Are step sequences accurate?
- Are limitations mentioned if relevant?

🚩 **Multiple Valid Answers**
- Could another answer also be correct?
- Does the question disambiguate?

🚩 **Made-Up Concepts**
- Does this feature/limit actually exist?
- Or does it sound like something the LLM invented?

---

## How to Verify Facts

### Governor Limits Reference
**Source**: [Salesforce Governor Limits](https://developer.salesforce.com/docs/atlas.en-us.salesforce_app_limits_cheatsheet.meta/salesforce_app_limits_cheatsheet/salesforce_app_limits_overview.htm)

**Critical Limits for Admins:**
| Limit | Value | Source |
|-------|-------|--------|
| DML statements per transaction | 150 | Official |
| SOQL queries per transaction | 100 | Official |
| Daily API calls | Org-dependent (1M typical) | Official |
| Concurrent API requests | 25 | Official |
| Synchronous timeout | 2 minutes | Official |
| Asynchronous timeout | 12 hours | Official |
| Batch Apex jobs limit | 5 concurrent | Official |
| Scheduled Apex jobs | 100 concurrent | Official |
| Email API calls | 5,000 per 24 hours | Official |
| Metadata API calls | 50,000 per 24 hours | Official |

### Feature/Object Verification
**Source**: [Salesforce Documentation](https://developer.salesforce.com/docs)

Check:
- [ ] Object exists in Salesforce (search docs)
- [ ] Field exists on that object
- [ ] Feature is available in the user's edition
- [ ] Feature name is spelled correctly

### Exam Domain Verification
**Source**: [Official Salesforce Exam Guides](https://developer.salesforce.com/certifications)

Check:
- [ ] Domain is in the official exam guide
- [ ] Domain percentage weighting is correct
- [ ] Topics mentioned are in that domain
- [ ] Features tested match Winter '26 release

---

## Scoring Each Question

### ✅ GREEN (Fully Accurate)
- All facts verified
- No errors or hallucinations
- Clear, helpful explanation
- Ready to publish

**Action**: Keep as-is

### 🟡 YELLOW (Minor Issues)
- Small factual error (easily fixable)
- Unclear wording
- Explanation could be better
- Limit is off by small amount

**Action**: Make edits and re-review

### 🔴 RED (Critical Issues)
- Hallucinated limit/feature
- Fundamentally inaccurate concept
- Misleading explanation
- Multiple valid answers

**Action**: Rewrite or delete entirely

---

## Audit Workflow

### Step 1: Select Questions to Audit
- Pick 2-3 certs (admin, developer, consultant)
- Pick 5 practice questions from each
- Total: 10-15 questions

### Step 2: Quick Red Flag Check (5 min per question)
- Scan for hallucinations
- Flag any suspicious numbers/names
- Mark for deeper review if needed

### Step 3: Detailed Audit (10 min per question)
- Use this template
- Verify each section
- Score: GREEN / YELLOW / RED

### Step 4: Document Issues
- List all YELLOW and RED findings
- Note the fix required
- Prioritize fixes

### Step 5: Fix & Reverify
- Edit/rewrite as needed
- Re-run quick check
- Re-score until GREEN

---

## Sample Audit (Example)

### EXAMPLE: Admin Certification - Question 3

**CERT**: Salesforce Administrator  
**PAGE**: complete-salesforce-administrator-certification-guide  
**QUESTION #**: 3  
**DATE AUDITED**: 2026-04-16  
**AUDITOR**: KrishnaMohan

---

**QUESTION**: "A company has 100,000 Accounts with complex permission requirements. Their org-wide default is Private. They need Sales managers to see all Accounts in their territory without modifying the profile. Which is the most efficient approach?"

**A)** Create a permission set for each manager  
**B)** Use a role hierarchy to grant access  
**C)** Set up a sharing rule based on territory  
**D)** Manually share each Account

---

### 1. QUESTION CLARITY ✓
- [x] Question is clear and unambiguous
- [x] Question matches real exam scenarios
- [x] Question doesn't have multiple valid answers
- [x] Question is appropriate difficulty for cert level

**Issues found**: None

---

### 2. ANSWER OPTIONS ACCURACY ✓
- [x] Correct answer is actually correct (B - role hierarchy)
- [x] Wrong answers are plausible but wrong
  - A: Permission sets work but less efficient
  - C: Sharing rules work but territory-based is trickier
  - D: Manual sharing is impractical at scale
- [x] Wrong answers teach something
- [x] No two answers are equally correct

**Issues found**: None

---

### 3. GOVERNOR LIMITS (if mentioned) ✓
- N/A (No Governor Limits in this question)

**Issues found**: None

---

### 4. FEATURE DESCRIPTIONS ✓
- [x] Features described accurately (role hierarchy, sharing rule, permission set, org-wide default)
- [x] Feature names are correct
- [x] Feature capabilities are accurate
- [x] Feature limitations mentioned

**Features mentioned:**
1. Role hierarchy ✓ Accurate
2. Sharing rule ✓ Accurate
3. Permission set ✓ Accurate
4. Org-wide default ✓ Accurate

**Issues found**: None

---

### 5. DOMAIN/CONCEPT ACCURACY ✓
- [x] Concept accurately explained (sharing model)
- [x] Terminology correct
- [x] Relationships between concepts correct
- [x] Domain-specific details accurate

**Domain tested**: Sharing Model (Data Security)

**Issues found**: None

---

### 6. REAL EXAM ALIGNMENT ✓
- [x] Question type matches real exam
- [x] Difficulty matches Admin cert (medium)
- [x] Scenario is realistic
- [x] Tests actual exam domain

**Issues found**: None

---

### 7. EXPLANATION ACCURACY ✓
- [x] Explains why B is correct
  - "Role hierarchy automatically grants access based on reporting structure; most efficient for territory-based access"
- [x] Explains why others are wrong
  - A: "Permission sets require individual assignment; not scalable"
  - C: "Sharing rules work but less intuitive for territory structure"
  - D: "Manual sharing impractical at 100,000 scale"
- [x] Explanation is clear
- [x] No new errors introduced

**Issues found**: None

---

### FINAL SCORE: ✅ **GREEN**

**Status**: Fully accurate, ready to publish  
**Actions**: None  
**Notes**: Excellent question, good scenario-based testing

---

## Where to Document Findings

Create a file: `PRACTICE_QUESTION_AUDIT_RESULTS.md`

Include:
- Questions audited (cert, page, question #)
- Summary (X GREEN, Y YELLOW, Z RED)
- Details of each RED question
- Details of each YELLOW question
- Fix prioritization
- Timeline for fixes

---

## Red Flag Examples (What to Look For)

### ❌ OBVIOUS HALLUCINATION
**Bad**: "The maximum number of custom fields per object is 500."  
**Good**: "The maximum is 500."  
**Why**: 500 is correct, but exam might test if you know limits vary by object type.

### ❌ INVENTED FEATURE
**Bad**: "Use the 'Instant Sharing' feature to grant temporary access."  
**Good**: "Use the 'Share' button to grant manual access" or "Use permission sets for dynamic access."  
**Why**: "Instant Sharing" isn't a real Salesforce feature.

### ❌ WRONG LIMIT
**Bad**: "You hit the DML limit after 200 statements."  
**Good**: "You hit the DML limit after 150 statements."  
**Why**: 150 is the correct limit. 200 is a hallucination.

### ❌ INCORRECT PROCESS
**Bad**: "To create a role hierarchy, go to Setup > Roles > Create Hierarchy."  
**Good**: "To view roles, go to Setup > Users > Roles."  
**Why**: The exact path matters, and exam might test it.

### ✅ GOOD QUESTION
**Good**: Clear scenario, multiple plausible wrong answers, teaches a concept, all facts verified, matches real exam.

---

## Pre-Audit Checklist

Before you start auditing questions:

- [ ] Have official Salesforce docs open
- [ ] Know the current release (Winter '26)
- [ ] Have the exam guide handy
- [ ] Understand the cert's domains
- [ ] Know common hallucinations to look for
- [ ] Have this template ready to fill out

---

## Timeline Estimate

| Activity | Time | Notes |
|----------|------|-------|
| Set up audit environment | 15 min | Gather docs, templates |
| Audit 5 questions (quick check) | 25 min | ~5 min each |
| Audit 5 questions (detailed) | 50 min | ~10 min each |
| Document findings | 15 min | Create results file |
| Fix critical issues | 30-60 min | Depends on issues found |
| Re-verify fixes | 20 min | Quick check on edits |
| **TOTAL** | **2-2.5 hours** | For 5-10 questions |

---

## Success Criteria

✅ All questions audited and scored  
✅ No RED (critical) issues found (or all fixed)  
✅ All YELLOW (minor) issues documented and fixed  
✅ All facts verified against official sources  
✅ No hallucinations remaining  
✅ Results documented in audit results file  

**Outcome**: Practice questions are 100% accurate and trustworthy
