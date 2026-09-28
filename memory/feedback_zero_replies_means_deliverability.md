---
name: zero-replies-means-deliverability
description: "When a customer/campaign shows ~zero replies (positive AND negative) — especially on fresh territory or new leads — deliverability is the primary diagnosis, not targeting or copy."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

When a customer has **~0 replies of any kind** (not just zero positives — zero "Not Interested", zero OOO, essentially zero reply categories) on a freshly-launched campaign in new territory with new leads, the diagnosis is **deliverability first, full stop**. Targeting and copy are downstream of placement.

**Why:** If targeting were the problem, recipients would still see the email and reply "Not Interested" or "Wrong Person." If copy were the problem, recipients would still see it and either ignore (no reply) or reply negatively. **Zero replies of any type** means nobody is seeing the email — i.e. spam folder. This is *especially* true when the customer has just expanded into virgin territory where their prior sequences haven't burned anyone.

Operator explicitly flagged this 2026-05-13 during EnviroMaster SF Bay diagnosis. I led with targeting/copy hypotheses when the actual signature was unambiguous deliverability. Operator wrote: "We launched 2 new campaigns, and they basically have 0 replies. Not even not interested = almost certainly deliverability issues."

**How to apply:**
- Diagnostic decision order on underperformance: (1) check smart-delivery placement, (2) check inbox health (smtp/imap, warmup *real* reputation, churned-customer history), (3) check shared-pool customer overlap, then *only after* deliverability is cleared, look at targeting/copy
- Warmup reputation ≥95% is NOT a deliverability green light. Pre-warmed and churned-customer inboxes can show 100% warmup reputation while their *real* placement is bad. Smart-delivery placement is the only deliverability-of-real-sequence-content signal that matters.
- Smart-delivery only tests **Gmail + Outlook** seed inboxes (not Yahoo/AOL/B2B providers). The test-level `inbox_count / adjusted_total_email_count` IS the placement rate on Gmail+Outlook — don't conflate it with per-mailbox lifetime aggregates from `mailboxes-summary` (those carry history across all past tests for that mailbox).
- Standard deliverability-rescue playbook for stuck customers: (1) detach all current inboxes from campaigns, (2) re-attach customer's actual branded inboxes + fresh pre-warmed inboxes that haven't been used yet OR churned-customer inboxes from high-performing campaigns (triage bot can locate these), (3) regenerate templates
- Bounce rate is a *separate* axis from spam placement. A 2% bounce rate is fine; 50% spam-folder rate is catastrophic. Don't read bounce rate as a deliverability proxy.

Related: [[domain-redirects-deliverability]] (removing bad domains via ZapMail forwarding had ~50pt swing on J&D Direct Commercial), [[warmup-throttle-cron]] (current cron only triggers on warmup reputation < 85, misses cases where reputation is high but placement is bad), [[customer-health-snapshot-design]] (Postgres design captures placement, not just warmup).
