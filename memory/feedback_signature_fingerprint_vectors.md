---
name: signature-fingerprint-vectors
description: "On sub-1% reply campaigns (deliverability problem), strip unique repeated high-entropy strings from email signatures — company name, license"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 4e1c8875-3c4d-4e2a-bcba-994bfafcb666
---

When a campaign shows sub-1% any-reply rate, audit the signature block for repeated unique strings that appear identically across every send and strip them. The bigger the entropy of the string, the stronger the fingerprint signal:
- License numbers (e.g. "California License #785700") — high entropy, strongest signal
- Phone numbers (e.g. "(408) 592-1763") — high entropy, strong signal even when formatting is spintaxed
- Company names ("J&D Painting") — moderate signal; punctuation variants like "J&D" vs "J and D" usually normalize to the same n-grams, so spelling tricks don't help

**Why:** Spam classifiers ingest token n-grams across high-volume cold sends. A constant high-entropy string is exactly the kind of feature filters latch onto. Domain-cluster reputation can be intact while content fingerprinting still tanks placement — this is the case where smart-delivery placement is bad but warmup reputation reads healthy (see [[reference_domain_redirects_deliverability]] for the related signal). The 2026-05-15 strip on J&D Painting campaigns 3339424 + 3339423 was applied for exactly this reason.

**How to apply:**
1. Triage trigger: any-reply rate < 1% on fresh leads/healthy warmup → deliverability is the issue (see [[feedback_zero_replies_means_deliverability]]); audit the signature first since it's the easiest lever.
2. Drop license # and company name entirely — they're persona-nice-to-haves but unrecoverable as fingerprint contributors. Don't try to vary license # (fake numbers = misrepresentation).
3. Drop phone # too if the funnel is email-reply-driven. Keep only if recipients actively call back as a primary conversion path.
4. Spintax variant formatting helps only when the *underlying value* changes (e.g. different greetings rotating). Spintaxing `(408) 592-1763` vs `408-592-1763` doesn't help — same digits, same token.
5. Keep this distinct from conversion-lever edits (see [[feedback_low_friction_quote_cta]]). Deliverability fixes = less fingerprint surface; don't bundle them with CTA/persona changes that need separate A/B signal to evaluate.

**Tested approach:** Smartlead update via POST /campaigns/{id}/sequences with existing IDs to update in place (see [[reference_smartlead_campaign_creation_pipeline]]). Smartlead GET returns `delayInDays` but POST requires `delay_in_days` — must rename. Despite passing existing step IDs, Smartlead may still issue new IDs (replace rather than update); structure stays intact (same step count, same variant count) so this is fine.
