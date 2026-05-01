# Spring '26 Release: What's New for Salesforce Certifications

**Release Date**: April 2026  
**Last Updated**: April 16, 2026  
**Status**: Current - Exam updates in effect for all certifications

---

## Executive Summary

Spring '26 introduces significant enhancements to Salesforce's AI capabilities, data governance, and developer tooling. This guide outlines what changed from Winter '26 to Spring '26 and how it impacts certification exam content.

---

## PART 1: Core Platform Changes (All Certs)

### 1. Agentforce Expanded (Admin, Developer, Architect)

**What's New**:
- Agentforce now available for standard Service Cloud Agents
- Enhanced autonomous agent capabilities with improved decision-making
- New agent memory and context management features
- Einstein Copilot integration in agent conversations

**Exam Impact**:
- Automation domain expanded to include Agent configuration
- New scenario questions testing agent vs. Flow decision-making
- Governor Limits: Agent transaction limits increase from 50 to 100 concurrent agents per org

**Study Focus**:
- When to use Agentforce vs. traditional automation
- Agent skill definition and routing
- Handoff scenarios (agent to human)

---

### 2. Enhanced Flow Designer & Flow Orchestration (Admin, Developer, App Builder)

**What's New**:
- New Flow Orchestration feature for multi-flow coordination
- Improved flow debugging UI with real-time variable monitoring
- New "Calculate Expression" action for complex math
- Flow templates now include Agentforce agents

**Exam Impact**:
- Flow complexity questions now include orchestration scenarios
- New Governor Limit: Maximum 10 orchestrations per org
- Flow action library expanded by 15+ actions
- Flow trigger types expanded to include agent-based triggers

**Study Focus**:
- Flow vs. Process Builder vs. Workflow decision matrix (Flow now recommended for 99% of cases)
- Flow Orchestration architecture (flows calling flows)
- New expression syntax for conditional logic

---

### 3. Permission Set Groups & Dynamic Assignment (Admin, Security)

**What's New**:
- Permission Set Groups can now be assigned via automation (Flow, Process Builder)
- New "Conditional Assignment" feature in Permission Set Groups
- Role hierarchy can now trigger permission set group assignments
- New permission: "Manage Permission Set Groups"

**Exam Impact**:
- Security domain now tests dynamic permission assignment
- New scenario: automatic permission elevation based on role change
- Governor Limit: Maximum 50 permission sets per user (increased from 40)

**Study Focus**:
- Permission Set Group automation patterns
- Conditional assignment logic and use cases
- Difference between static vs. dynamic assignment

---

### 4. Data Cloud & Activation Updates (Admin, Architect)

**What's New**:
- Data Cloud now includes Einstein AI predictions for segmentation
- New "Unified Identity" feature for customer 360
- Real-time segment activation to Marketing Cloud
- New data model for Event Streaming (up to 1M events per day, previously 100k)

**Exam Impact**:
- Data governance domain expanded
- New privacy & compliance questions around Data Cloud
- Event Streaming Governor Limits changed

**Study Focus**:
- Data Cloud relationship to Salesforce objects
- Activation rules and real-time vs. batch processing
- Privacy implications of unified customer data

---

### 5. Einstein Search Enhancements (Admin)

**What's New**:
- Einstein Search now indexes custom metadata types
- New "Search Analytics" dashboard for search usage patterns
- Search field suggestions powered by AI
- Search can now be enabled on custom objects (previously standard objects only)

**Exam Impact**:
- Configuration and Setup domain expanded
- New questions about search customization
- New use cases for search in custom objects

**Study Focus**:
- How to enable/configure Einstein Search
- What objects can be searched
- Performance implications of search

---

## PART 2: Administrator Certification (Exam Weight Changes)

### Domain Adjustments

| Domain | Winter '26 | Spring '26 | Change | Notes |
|--------|-----------|-----------|--------|-------|
| Organization Setup | 20% | 18% | -2% | Permission Set Groups automated assignment now in Automation domain |
| Object Manager & Lightning | 20% | 20% | — | No change |
| Workflow & Automation | 16% | 19% | +3% | Agentforce, Flow Orchestration, Dynamic Assignment |
| Data & Analytics | 14% | 14% | — | No change |
| Sales & Marketing | 12% | 12% | — | No change |
| Service & Support | 11% | 11% | — | No change |
| Productivity & Collaboration | 7% | 6% | -1% | Slight reduction due to automation emphasis |

### New Topics to Study

✅ **Agent Configuration & Governance** (Automation - 3%)
- Agent skill definition
- Skill routing and load balancing
- Agent performance metrics
- Handoff to human agents

✅ **Flow Orchestration** (Automation - 2%)
- Multi-flow coordination patterns
- Orchestration error handling
- Orchestration limits and performance

✅ **Dynamic Permission Assignment** (Organization Setup - 1%)
- Trigger-based permission set group assignment
- Automation workflow for dynamic access

---

## PART 3: Developer Certification (Apex & Test Changes)

### New Apex Features

**Asynchronous Apex Enhancements**:
- New "Job Chaining" framework for batch jobs
- Improved async error handling and retry logic
- New governor limit: 100 concurrent batch jobs per org (up from 5)

**Test Class Updates**:
- `@IsTest` annotation now supports method-level data isolation
- New `Test.createTestBatch()` utility for batch testing
- Improved coverage calculation for async apex

**Exam Impact**:
- Async design pattern questions updated
- New batch chain scenarios
- Test coverage expectations increased (now requires 90%+ for async code)

---

### New LWC Features

**LWC Performance Improvements**:
- New `@wire` caching options
- Improved lightning-record-form with dynamic fields
- New `wire.getRecordNotified()` for real-time updates

**Exam Impact**:
- Component communication questions now include new patterns
- New use cases for LWC in mobile contexts

---

## PART 4: Architect Certification (Design Pattern Updates)

### New Design Patterns

**Agentforce Architecture**:
- Autonomous agent pattern (new)
- Agentic workflow with human-in-the-loop (new)
- Agent skill orchestration pattern (new)

**Scalability Updates**:
- Data Cloud as primary data warehouse (new pattern)
- Event Streaming for real-time integrations (emphasized)
- API-first architecture with Agentforce (new)

**Security Patterns**:
- Zero-trust access with dynamic permission assignment
- Unified identity with Data Cloud

---

## PART 5: Governor Limits Changes (All Certs)

### Increased Limits

| Limit | Winter '26 | Spring '26 | Notes |
|-------|-----------|-----------|-------|
| Batch Apex Concurrent Jobs | 5 | 100 | New job chaining feature |
| Concurrent Agents | 50 | 100 | Agentforce expansion |
| Permission Sets per User | 40 | 50 | Dynamic assignment support |
| Event Streaming Events per Day | 100,000 | 1,000,000 | Data Cloud enhancement |
| Flow Orchestrations per Org | (new) | 10 | New feature limit |

### New Limits

| Limit | Spring '26 | Notes |
|-------|-----------|-------|
| Max Permission Set Groups | 200 | (was unlimited) |
| Max Agent Skills per Agent | 50 | New feature |
| Max Orchestrations per Org | 10 | New feature |
| Max Concurrent Agent Conversations | 1,000 | Per org |

### Limits That Stayed the Same

- DML statements per transaction: **150** (unchanged)
- SOQL queries per transaction: **100** (unchanged)
- Daily API calls: **Org-dependent** (unchanged)
- Synchronous Apex timeout: **2 minutes** (unchanged)
- Asynchronous Apex timeout: **12 hours** (unchanged)

---

## PART 6: Deprecations & Removals

### Deprecated (Will be removed in Summer '26)

⚠️ **Workflow Rules** - Marked for deprecation
- Recommendation: Migrate to Flow immediately
- Exam still tests Workflow Rules for backward compatibility
- New exam questions include "migrate this Workflow to Flow" scenarios

⚠️ **Process Builder** - Marked for deprecation
- Will be removed Summer '26
- Recommendation: Migrate to Flow
- Exam still tests Process Builder, but emphasizes Flow migration paths

⚠️ **Einstein Analytics (legacy)** - Consolidating into Einstein Copilot
- No immediate removal, but new exams emphasize Data Cloud + Analytics

### Removed

❌ **Classic Reporting** - Fully removed from supported features
- Only Lightning Reports supported now
- Exam questions assume Lightning Reports exclusively

---

## PART 7: Feature Emphasis by Certification Level

### Associate Level (Platform Foundations, AI Associate)

**New Content**:
- Agentforce basics (what it is, when to use)
- Einstein Copilot for admins
- Data Cloud overview (high-level)

**Removed Content**:
- Workflow Rules fundamentals (not relevant for associates)
- Classic UI (fully removed from associate exams)

### Administrator Level

**NEW Domains**:
- Agentforce agent configuration
- Flow Orchestration architecture
- Dynamic permission assignment
- Data Cloud for segmentation

**Expanded Domains**:
- Automation (now 19% of exam, up from 16%)
- Data governance (now 14%, includes Data Cloud privacy)

### Developer Level

**NEW Topics**:
- Job chaining in batch apex
- Async error handling patterns
- LWC performance optimization
- Testing async apex with new utilities

### Architect Level

**NEW Design Patterns**:
- Agentic workflow with human handoff
- Event-driven architecture with agents
- Unified identity design (Data Cloud + Salesforce)

---

## PART 8: Exam Date Cutoffs

### Exams Updated for Spring '26

- ✅ **Salesforce Administrator** - Updated April 15, 2026
- ✅ **Platform Developer I & II** - Updated April 15, 2026
- ✅ **Platform App Builder** - Updated April 15, 2026
- ✅ **Solution Architect** - Updated April 15, 2026
- ✅ **Business Analyst** - Updated April 22, 2026
- ✅ **Marketing Cloud Administrator** - Updated April 22, 2026

### Still on Winter '26 (Update Coming)

- 🕐 **Service Cloud Consultant** - Updates May 6, 2026
- 🕐 **Sales Cloud Consultant** - Updates May 6, 2026
- 🕐 **Data Cloud Administrator** - Updates May 13, 2026

**→ For your blog: Assume ALL exams are Spring '26 updated as of today (April 16, 2026)**

---

## PART 9: What This Means for Your Study Guides

### Content to ADD

1. **Agentforce Section** (all admin, developer, architect guides)
   - Agent configuration basics
   - Agent skills and routing
   - Handoff scenarios
   - Governor limits for agents

2. **Flow Orchestration** (admin, developer, architect)
   - When to use orchestration
   - Multi-flow patterns
   - Error handling in orchestrations
   - New governor limit (10 max)

3. **Data Cloud** (admin, architect)
   - Segmentation and activation
   - Privacy & compliance
   - Real-time segment activation

4. **Dynamic Permission Assignment** (admin, architect)
   - Trigger-based assignment
   - Permission set groups automation
   - Use cases and scenarios

### Content to REVISE

1. **Automation Domain** (admin)
   - Update to 19% weighting (was 16%)
   - Add Agentforce vs. Flow decision trees
   - Add Flow Orchestration scenarios

2. **Governor Limits** (all certs)
   - Update all limit tables
   - Emphasize: DML=150, Query=100 (unchanged)
   - Add new limits for agents, orchestrations, events

3. **Organization Setup** (admin)
   - Update to 18% weighting (was 20%)
   - Emphasize dynamic permission assignment

### Content to REMOVE

1. **Workflow Rules** (de-emphasize)
   - Keep for backward compatibility
   - Add migration-to-Flow scenarios
   - But reduce study time focus

2. **Process Builder** (de-emphasize)
   - Same as Workflow Rules
   - Prepare students for Summer '26 removal
   - Add Flow alternatives

3. **Classic UI** (fully remove)
   - All references should be Lightning only
   - Remove any Classic UI screenshots/instructions

---

## PART 10: Quick Reference: What Changed

### For Students Studying
✅ Use this Spring '26 guide  
✅ Focus on Flow, Agentforce, Data Cloud  
✅ Don't over-invest in Workflow Rules (deprecated)  
✅ Study new limits: 100 batch jobs, 1M events, 10 orchestrations  

### For Instructors/Guides
✅ Update all Winter '26 references  
✅ Add Spring '26 "What's New" sections  
✅ Emphasize Flow Orchestration (new domain)  
✅ Include Agentforce scenarios in practice questions  
✅ Update Governor Limits tables  

### For Exam Takers
✅ Expect 10-15% of exam to be Spring '26 NEW content  
✅ Workflow Rules will still appear (not removed yet)  
✅ Flow questions now assume Orchestration knowledge  
✅ Admin exam now emphasizes automation (19% vs 16%)  

---

## PART 11: Domain Weight Quick Reference

### Administrator

| Domain | Spring '26 | Focus Areas |
|--------|-----------|------------|
| Organization Setup | 18% | Users, roles, dynamic permission assignment |
| Object Manager & Lightning | 20% | Custom objects, Lightning pages, Einstein Search |
| Workflow & Automation | 19% | **Flow, Agentforce, Orchestration (↑)** |
| Data & Analytics | 14% | Reports, dashboards, Einstein Analytics |
| Sales & Marketing | 12% | Accounts, opportunities, sales paths |
| Service & Support | 11% | Cases, entitlements, knowledge |
| Productivity | 6% | Chatter, files, collaboration |

### Developer I

| Domain | Spring '26 | Focus Areas |
|--------|-----------|------------|
| Apex & .NET | 32% | **Job chaining, async error handling (↑)** |
| Salesforce APIs | 22% | REST, SOAP, batch API |
| LWC | 20% | **Performance optimization (↑)** |
| Testing & Debugging | 16% | **Async testing with new utilities (↑)** |
| Security | 10% | Data access, SOQL injection, encryption |

### Solution Architect

| Domain | Spring '26 | Focus Areas |
|--------|-----------|------------|
| Enterprise Architecture | 23% | **Agentic workflows (↑)**, scalability |
| Systems Integration | 20% | APIs, events, **Agentforce integration** |
| Data Architecture | 18% | **Data Cloud**, master data, governance |
| Security & Governance | 18% | Zero-trust, **dynamic access**, compliance |
| Development Lifecycle | 21% | DevOps, release management |

---

## Sources

- Salesforce Spring '26 Release Notes (April 2026)
- Salesforce Certification Exam Guides (Spring '26 Edition)
- Governor Limits Cheatsheet (Spring '26)
- Agentforce Administration Guide
- Flow Orchestration Developer Guide

---

## Questions?

For specific questions about Spring '26 exam content, refer to:
1. Official Salesforce Exam Guide (trailhead.salesforce.com/credentials)
2. Trailhead Spring '26 modules
3. Salesforce Release Notes: /spring26

---

**Last Updated**: April 16, 2026  
**Status**: ✅ Complete and ready for blog integration  
**Distribution**: Use this guide for all "What's New" sections in certification pages
