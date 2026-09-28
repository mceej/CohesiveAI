---
name: reply-rate-is-the-signal
description: "Operator's diagnostic priority order — the leading metric is REPLY RATE (any reply category), not positive reply rate. Once replies start flowing, positives follow naturally."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

When diagnosing campaign performance, the **leading metric is total reply rate** (any `lead_category_id` set — Interested, Meeting, Not Interested, OOO, Wrong Person, etc.), not the positive-reply rate.

**Why:** Operator explicitly framed this 2026-05-13 during CleanMD diagnosis: "The most important thing is getting replies. Once we start getting replies, we'll eventually get interested." The reasoning: replies are the proof-of-delivery signal. If recipients are seeing the email, *some* will reply (positive or negative). Once you have a stream of any replies, the positive-to-negative mix can be optimized via copy/targeting iteration. But if you have zero replies of any type, you have zero delivery — and copy iteration won't help because nobody is seeing it.

**How to apply:**
- In diagnostic tables, lead with **Reply Rate** (any reply), not Positive Rate
- Treat positive rate as a **secondary** signal that becomes actionable only once reply rate is non-zero across recent windows
- For per-inbox attribution, count `any_reply = lead_category_id IS NOT NULL` rather than `interested + meeting`
- Stack ranking inboxes/domains by reply rate identifies the workhorses regardless of positive sentiment
- When evaluating a copy/template change, watch reply rate first — positives lag

Related: [[zero-replies-means-deliverability]] is the corollary — zero replies of ANY type = deliverability, not copy. [[compare-trend-windows]] for how to slice it.
