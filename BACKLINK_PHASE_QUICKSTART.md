# Backlink Phase — Quick Start Guide

**Phase**: Off-Page SEO (Dofollow Backlinks)  
**Timeline**: 6 months (1 post per month)  
**Goal**: Secure 5-10 dofollow backlinks from authority sites  
**Expected Outcome**: Pages 3-6 → Pages 1-3 for mid-competitive terms

---

## What You Now Have

### 📋 Strategy Document
**File**: `GUEST_POST_STRATEGY.md`

Contains:
- ✅ 5 proven pitch templates
- ✅ 15+ target blogs with domain authority & contact info
- ✅ Monthly outreach calendar
- ✅ Expected ranking impact estimates
- ✅ Pre-outreach checklist

**Use this to**: Understand the full strategy and choose which blogs to target.

---

### 📝 Sample Guest Post
**File**: `SAMPLE_GUEST_POST_TEMPLATE.md`

A **complete, ready-to-customize 2,500-word guest post** about "Top 10 Mistakes Admin Candidates Make"

Includes:
- ✅ Full article text (you just customize it)
- ✅ All 10 mistakes with detailed explanations
- ✅ Backlinks to your admin guide (in intro + resources)
- ✅ Author bio ready to use
- ✅ Notes on customizing for other certs

**Use this to**: Draft your first guest post in <2 hours (instead of 8+ hours from scratch).

---

### 🔧 Outreach Tracker
**File**: `manage_outreach.py`

A CLI tool to track your guest post outreach pipeline

Commands:
```bash
# Add a new outreach
python3 manage_outreach.py add "Focus on Force" "contact@focusonforce.com" "Template A" "Admin Mistakes"

# Check status
python3 manage_outreach.py status

# See who needs follow-up
python3 manage_outreach.py follow-up

# Export to spreadsheet
python3 manage_outreach.py export
```

**Use this to**: Stay organized and never lose track of outreach attempts.

---

## Your 30-Day Action Plan

### Week 1: Planning & Preparation

**Days 1-2: Read the Strategy**
- [ ] Read `GUEST_POST_STRATEGY.md` completely
- [ ] Identify 3 "high-priority" target blogs you want to pitch to
- [ ] Review their existing guest post/contributor pages
- [ ] Note the contact method (email, form, social media)

**Days 3-5: Prepare Your Assets**
- [ ] Update your top 5 cert guides (ensure expert takes are live ✅)
- [ ] Create a short author bio (50-100 words)
- [ ] Set up a "guest posts" tracking spreadsheet or use `manage_outreach.py`
- [ ] Verify all backlinks from your blog are working

**Days 6-7: Draft First Post**
- [ ] Copy `SAMPLE_GUEST_POST_TEMPLATE.md`
- [ ] Customize for Admin exam (or your preferred cert)
- [ ] Add your real examples and insights
- [ ] Have someone (friend/colleague) read it for flow

**Outcome**: You have 1 custom guest post ready to pitch + 3 target blogs identified.

---

### Week 2-3: First Outreach

**Days 8-12: Send Pitches**
- [ ] Write 3 personalized pitch emails using templates from `GUEST_POST_STRATEGY.md`
- [ ] Reference specific articles from target blogs (shows you read them)
- [ ] Keep subject lines short and clear
- [ ] Add your guest post as an attachment OR link to Google Docs draft

**Example pitch email:**
```
Subject: Guest Post Idea: Top 10 Mistakes Admin Candidates Make

Hi [Editor Name],

I noticed your blog covers Salesforce certification prep in depth (especially loved your 
[specific article] post).

I'd like to contribute a guest post: "Top 10 Mistakes Salesforce Admin Candidates Make 
(And How to Avoid Them)" — a 2,500-word deep-dive covering the most common exam failures 
I see in the certification community.

Since I maintain a comprehensive [Admin certification guide](link), this post would naturally 
link back as a resource for readers.

Do you accept guest posts? I've attached a draft for your review.

Best,
KrishnaMohan
salesforcesamples.blogspot.com
```

**Days 13-14: Track & Wait**
- [ ] Log all 3 pitches in `manage_outreach.py`
- [ ] Set calendar reminders for 2-week follow-up if no response
- [ ] Continue with Week 4 tasks (don't just wait)

**Outcome**: 3 pitches sent, tracking began.

---

### Week 4: Iteration & Second Round

**Days 15-18: Assess Response**
- [ ] Check email for responses
- [ ] Run `python3 manage_outreach.py status` to see where you are
- [ ] If accepted: celebrate! Begin coordination on publication
- [ ] If rejected: note feedback and adjust pitch
- [ ] If no response: prepare follow-up email

**Example follow-up:**
```
Subject: Re: Guest Post Idea - Top 10 Mistakes Admin Candidates Make

Hi [Editor Name],

Just following up on my guest post pitch from [date]. I understand you're likely busy, 
but I think this content would resonate with your readers.

Let me know if you'd like me to adjust the angle or focus on a different topic.

Best,
KrishnaMohan
```

**Days 19-21: Start Round 2**
- [ ] Draft second guest post (use same template, different cert)
- [ ] Send to 2-3 new target blogs
- [ ] Continue following up on Week 2 pitches if needed

**Days 22-28: Publish & Promote**
- [ ] If first post is accepted, coordinate publication
- [ ] Review final edits with editor
- [ ] Publish on their site
- [ ] Share on your blog, Twitter, LinkedIn
- [ ] Track referral traffic with Google Analytics

**Outcome**: 1 post published + 2-3 new pitches sent + momentum building.

---

## Success Metrics

### Track Weekly
- **Pitches Sent**: Target 1-2 per week
- **Responses Received**: Expected 30-50% response rate
- **Acceptance Rate**: Target 50%+ of responses (depends on pitch quality)
- **Traffic Generated**: Monitor with Google Analytics

### Track Monthly
- **Dofollow Backlinks Acquired**: Target 1-2 per month (aim for 5-10 in 6 months)
- **Referral Traffic**: Target 500-1,000 visits per post
- **Ranking Improvements**: Use Google Search Console to monitor

### Sample Tracking Sheet

```
Month 1:
- Pitches sent: 3
- Responses: 2
- Acceptances: 1
- Posts published: 1 (Focus on Force)
- Traffic driven: 450 visits
- Backlinks acquired: 1

Month 2:
- Pitches sent: 2
- Responses: 1
- Acceptances: 1
- Posts published: 1 (Medium Salesforce publication)
- Traffic driven: 320 visits
- Backlinks acquired: 1

[Continue pattern...]

Month 6 Target:
- Total pitches: 10-12
- Total responses: 3-6
- Total acceptances: 2-3
- Total published: 2-3
- Total referral traffic: 2,000-3,000 visits
- Total dofollow backlinks: 5-10
```

---

## Common Pitfalls to Avoid

### ❌ Don't
- Copy-paste the same pitch to every blog (personalize each!)
- Send generic pitches ("I'm reaching out to potentially collaborate")
- Pitch without reading their blog first (they'll notice)
- Use clickbait headlines ("This One Weird Trick...")
- Over-optimize anchor text (keep links natural)
- Pitch to blogs that don't accept guest posts
- Give up after 1-2 rejections (rejection is normal)

### ✅ Do
- Reference specific articles from target blog
- Explain why YOUR post is perfect for THEIR audience
- Follow their guest post guidelines exactly
- Provide 2-3 headline options
- Make your bio helpful (not salesy)
- Check their website for "Contribute" or "Guest Posts" page
- Keep pitching even if first few are rejected

---

## FAQ

### Q: How long should a guest post be?
**A**: 2,500-3,500 words is ideal. Long enough to add real value, short enough to get published.

### Q: How many backlinks do I need?
**A**: 5-10 high-quality backlinks from authority sites (DA 40+) can move you from Pages 3-6 to Pages 1-3 for competitive terms.

### Q: What if they say no to guest posts?
**A**: Ask if they accept resource page insertions or recommend other blogs. Some blogs don't do guest posts but will add your guide to a "resources" page.

### Q: How do I know if a backlink is "dofollow"?
**A**: Use a tool like [SEO Quake](https://www.seoquake.com/) or check the `<a>` tag in HTML:
- Dofollow: `<a href="...">link</a>` (no rel attribute)
- Nofollow: `<a href="..." rel="nofollow">link</a>`

### Q: Can I pitch the same topic to multiple blogs?
**A**: Yes, but adjust the angle for each blog. Blog A gets "Mistakes Admins Make," Blog B gets "How to Pass Admin Exam in 30 Days," Blog C gets "Admin Exam vs. Advanced Admin: Which First?"

### Q: When should I start linking to my guides in the post?
**A**: After 2-3 paragraphs of introduction, then again in the resources section. Don't force it—keep links natural.

### Q: What if they want to change my post?
**A**: Collaborate! Most editors will ask for minor edits. Don't be precious about it. The goal is publication + backlink.

---

## Next: After Your First Guest Post

Once your first post is published and live:

1. **Monitor Traffic**
   - Google Analytics: Track visits from that blog's domain
   - Google Search Console: Monitor new backlink
   - Ranking tracking: See if keywords move

2. **Promote It**
   - Link to it from your blog's most relevant post
   - Share on Twitter, LinkedIn, Reddit (certification communities)
   - Mention it in future pitches ("As featured in [Blog]")

3. **Build on Success**
   - Use their blog as case study for other pitches
   - Ask editor if they want future posts (regular contributor?)
   - Offer to cover their latest release or feature

4. **Refine Your Pitch**
   - What worked? What didn't?
   - Use data from first post to improve second pitch
   - Gradually increase pitch quality/selectivity

---

## Resources to Succeed

- **GUEST_POST_STRATEGY.md**: Full strategy + templates + target list
- **SAMPLE_GUEST_POST_TEMPLATE.md**: Complete draft to customize
- **manage_outreach.py**: CLI tracking tool
- **Google Analytics**: Monitor referral traffic
- **SEO Quake**: Verify dofollow backlinks
- **Google Search Console**: Monitor backlinks & ranking changes

---

## You're Ready

You have everything you need to execute the backlink phase:
- ✅ Proven pitch templates
- ✅ Target blog list with contact info
- ✅ Sample guest post to customize
- ✅ Tracking system for organization
- ✅ Expected timelines & outcomes

**Start with Week 1 actions today. By the end of 30 days, you'll have sent your first pitches and published your first guest post.**

The on-page SEO work is done (and was best-in-class). Now it's just execution.

Good luck! 🚀
