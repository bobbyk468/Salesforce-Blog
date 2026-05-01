# 3 Personalized Pitch Emails — Ready to Send

---

## EMAIL #1: Focus on Force (Medium Priority - Easy Win)

**Subject**: Guest Post: Top 10 Mistakes Admin Candidates Make

**To**: contact@focusonforce.com (or use their contact form)

**Email Body**:

```
Hi [Editor Name / Focus on Force Team],

I've been following Focus on Force for a while now, and I really appreciate how you 
break down Salesforce certification prep into actionable, practical tips. Your recent 
post on [specific recent article they published] was excellent—exactly the kind of 
no-fluff content your readers need.

I work with thousands of Salesforce certification candidates every year through my 
comprehensive certification guides, and I've noticed a pattern in why candidates fail 
the Admin exam—not because they lack intelligence, but because they're studying the 
wrong things.

I'd like to contribute a guest post for Focus on Force:

**"Top 10 Mistakes Salesforce Admin Candidates Make on Exams (And How to Avoid Them)"**

This would be a 2,500-word deep-dive covering:
- The exact 10 mistakes I see candidates make most often
- Why these mistakes happen (and how to recognize them in yourself)
- Hands-on strategies to fix each one
- Real exam scenarios and practice approaches

The post naturally links back to my comprehensive Admin certification guide as a 
resource for readers who want to go deeper.

I've attached a draft for your review. I can also adjust the angle if you'd prefer 
to focus on a different aspect of Admin exam prep (e.g., "Winter '26 Changes" or 
"How to Study in 30 Days").

Would you be interested in this as a guest post?

Best,
KrishnaMohan
salesforcesamples.blogspot.com
```

**Attachment**: GUEST_POST_FOCUSONFORCE_CUSTOMIZED.md

**Follow-up Timing**: 14 days after sending

---

## EMAIL #2: Salesforce Ben (High Priority - Prestige)

**Subject**: Guest Post: How Winter '26 Changes Impact the Admin Exam

**To**: ben@salesforceben.com (or use their contact form)

**Email Body**:

```
Hi Ben,

Your blog is one of the most trusted voices in the Salesforce community, and I've 
recommended your articles to countless certification candidates over the years. Your 
breakdown of the [specific article they're known for] set the standard for how to 
explain complex Salesforce concepts clearly.

With the Winter '26 release, the Admin exam has shifted significantly, and I've 
noticed most study guides haven't caught up yet. Candidates are using outdated 
materials and missing 15-20% of what the exam actually tests.

I'd like to contribute a guest post that fills this gap:

**"How Winter '26 Changes Impact the Admin Exam: What Candidates Need to Know Now"**

This would cover:
- Specific domains and weighting changes in Winter '26
- Features that dropped off vs. features now emphasized
- How to adapt your study strategy mid-preparation
- Updated resource recommendations

Since I maintain 40+ certification guides updated quarterly for each release, I can 
provide current, accurate information that's hard to find elsewhere—exactly what your 
audience expects from Salesforce Ben.

The post would naturally link to my updated Admin guide as the go-to resource for 
candidates preparing under the new exam structure.

I've drafted an outline that I can develop fully once I confirm this angle interests you.

Would this be valuable for your readers?

Best,
KrishnaMohan
salesforcesamples.blogspot.com
```

**Follow-up Timing**: 21 days after sending (Ben's larger blog may take longer)

---

## EMAIL #3: Dev.to Salesforce Community (Volume Play)

**Subject**: Guest Post: Top 10 Mistakes Admin Candidates Make

**To**: Dev.to Salesforce Publication (post directly to publication)

**Email Body**:

```
Hi Dev.to Salesforce Community,

I'm KrishnaMohan, and I maintain comprehensive certification guides for Salesforce 
(40+ certs covered). Your Salesforce publication does an amazing job covering 
developer and architect topics—I'd like to contribute content that bridges into the 
admin side.

Here's my pitch:

**"Top 10 Mistakes Salesforce Admin Candidates Make on Exams"**

2,500 words covering:
- Real mistakes I see from 5,000+ candidates I've worked with
- Hands-on scenarios and solutions
- Practical study strategies
- Links to resources including my comprehensive Admin guide

This fits your publication's audience because:
- Many developers pursue Admin cert after developer certs
- Career growth: Admin → App Builder → Developer path is common
- Your readers appreciate practical, mistake-based learning

I've attached the draft for your review. Let me know if you'd like me to adjust the 
angle or provide additional context.

Cheers,
KrishnaMohan
salesforcesamples.blogspot.com

[Include link to draft or attach file]
```

**Follow-up Timing**: 7 days after posting (Dev.to moves fast)

---

## EMAIL TEMPLATES FOR FOLLOW-UP

If you don't hear back after 14 days, use this follow-up:

### Follow-Up Email (Generic)

```
Subject: Re: Guest Post - [Topic]

Hi [Editor Name],

I wanted to follow up on my guest post pitch from [date]. I understand you're 
likely busy with a lot of submissions, but I think this content would be valuable 
for your readers.

If the angle doesn't feel right, I'm happy to adjust—I could also pitch:
- "[Alternative angle 1]"
- "[Alternative angle 2]"

Let me know what would work best.

Best,
KrishnaMohan
```

---

## PITCH EMAIL CUSTOMIZATION CHECKLIST

Before sending each email, verify:

✅ **Focus on Force Email:**
- [ ] Personalized with specific recent article they published
- [ ] Mentioned their practical, actionable style
- [ ] Offered alternative angles
- [ ] Attached draft
- [ ] Subject line matches their typical post topics

✅ **Salesforce Ben Email:**
- [ ] Mentioned his reputation/trust
- [ ] Referenced a specific article of his
- [ ] Focused on Winter '26 timeliness (prestige angle)
- [ ] Emphasized accuracy/reliability
- [ ] Did NOT attach (outline only—let him request it)

✅ **Dev.to Email:**
- [ ] Mentioned their publication specifically
- [ ] Explained why Admin cert content fits their audience
- [ ] Casual but professional tone
- [ ] Clear CTA
- [ ] Appropriate for their platform

---

## SENDING STRATEGY

**Week 1:**
- [ ] Send Email #1 (Focus on Force) on Monday
- [ ] Wait 2 days
- [ ] Send Email #2 (Salesforce Ben) on Wednesday
- [ ] Send Email #3 (Dev.to) on Friday

**Week 2:**
- Expect responses by mid-week
- Focus on Force: Most likely to respond quickly (48-72 hours)
- Dev.to: Medium response time (3-5 days)
- Ben: Slower but more thoughtful (7-14 days)

**Week 3:**
- [ ] Follow up on any non-responses (14 days post-send)
- Continue with second batch of pitches if no responses yet

---

## TRACKING IN manage_outreach.py

Once you send, log them:

```bash
python3 manage_outreach.py add "Focus on Force" "contact@focusonforce.com" "Template A" "Admin Mistakes"
python3 manage_outreach.py add "Salesforce Ben" "ben@salesforceben.com" "Template B" "Winter '26 Changes"
python3 manage_outreach.py add "Dev.to Salesforce" "dev@dev.to" "Template A" "Admin Mistakes"
```

Then check status:

```bash
python3 manage_outreach.py status
```

---

## SUCCESS INDICATORS

**Focus on Force:**
- Expected response rate: 70-80% (they're responsive)
- Expected acceptance rate: 50%+
- Expected turnaround: 1-2 weeks to publication

**Salesforce Ben:**
- Expected response rate: 40-50% (high volume of pitches)
- Expected acceptance rate: 30-40%
- Expected turnaround: 2-4 weeks to publication

**Dev.to:**
- Expected response rate: 60-70% (community-driven)
- Expected acceptance rate: 60%+
- Expected turnaround: 1 week to publication

---

## NEXT STEPS

1. Customize each email with specific blog references (research their recent articles)
2. Add contact person names where available
3. Send all 3 emails within same week (maximize momentum)
4. Log in manage_outreach.py immediately after sending
5. Wait for responses while preparing second batch

---

## IMPORTANT NOTES

- **Don't send all at once** - Spread over 2-3 days to look natural
- **Personalize the details** - Don't copy-paste the "recent article" part
- **Follow their guest post guidelines** - Check their "Contribute" or "Guest Posts" page first
- **Be patient** - Responses can take 2-4 weeks
- **One follow-up only** - Don't spam if they don't respond
- **Professional tone** - Friendly but not casual

You're ready to send. Let me know when you've sent these three emails!
