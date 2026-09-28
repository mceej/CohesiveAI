---
name: cross-customer-inbox-baseline
description: "When diagnosing per-inbox reply rate, ALWAYS pull the same inbox's reply rate on OTHER customers' campaigns as a baseline. The differential isolates customer-specific issues (template/list/audience) from inbox-deliverability issues (infrastructure)."
metadata: 
  node_type: memory
  type: reference
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

When analyzing per-inbox reply rate for a customer, the single most important diagnostic comparison is **same inbox, same time window, but other customers' campaigns**. The differential between customer-specific reply rate and other-customers' baseline tells you:

- **Same inbox at ~2% for other customers but 0% for this customer** → customer-specific issue (template hits spam, list quality, audience mismatch). Don't detach the inbox.
- **Same inbox at ~0% across ALL customers** → inbox infrastructure issue (deliverability/reputation collapse on the inbox itself). Detach or throttle.
- **Inbox only attached to this customer** (CleanMD-branded etc.) → can't compare; have to use the customer's own historical baseline.

## Hasura query pattern

```graphql
query getCrossCampaign($ids: [Int!]!, $cutoff: timestamptz!) {
  email_campaign_leads_mappings(
    where: { email_account_id: {_in: $ids}, created_at: {_gte: $cutoff} }
  ) {
    email_account_id
    email_campaign_id     # filter in Python: in customer's campaigns = "this customer"; not in = "other customers"
    status
    lead_category_id      # any non-null = reply happened
  }
}
```

Then group by `email_account_id` and bucket each row as "this customer" or "other customer" based on `email_campaign_id`.

## Why this matters

Established 2026-05-13 during CleanMD diagnosis. Initial conclusion based on customer-only data was "detach the shared pool — they're at 0.65% reply rate (poisoned)." Cross-customer view showed the same inboxes at 2% reply rate for other customers on the same days — so detaching would have been wrong. Real issue was CleanMD-specific (content/list), not infrastructure.

Without this baseline, the EnviroMaster-style "blanket detach the shared pool" recommendation would be applied where it's wrong — costing real volume on inboxes that are actually delivering for other customers.

## Decision matrix

| This customer reply % | Other customers reply % | Diagnosis | Action |
|---|---|---|---|
| ~0% | ~0% | Inbox dead | Detach |
| ~0% | normal (1-3%+) | Customer-specific issue | Don't detach; fix content/list/audience |
| normal | normal | Healthy | Keep |
| ~0% | N/A (no other customers) | Indeterminate | Use customer's own historical baseline; if reputation collapse, smart-delivery test |

Related: [[zero-replies-means-deliverability]] applies when there's no cross-customer baseline available. [[reply-rate-is-the-signal]] for the leading metric. [[customer-health-snapshot-design]] is the planned schema that would persist these comparisons.
