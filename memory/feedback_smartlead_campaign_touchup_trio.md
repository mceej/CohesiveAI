---
name: feedback-smartlead-campaign-touchup-trio
description: Smartlead campaign-touch maintenance is a TRIO that must always fire together — reallocate-mailboxes + reschedule-failed-leads + re-sync-staled-leads?days=5. Never just two of the three.
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 10e91e5a-84a0-4903-b25e-3ad2fb6a8369
---

Anytime code calls `reallocate-mailboxes` or `reschedule-failed-leads` on a Smartlead campaign, it MUST also call `re-sync-staled-leads?days=5`. The three are a unit.

**Why:** Operator framing 2026-05-21 — "ANYTIME we reallocate failed mailboxes, we should also resync stale leads." The mental model is one bundled "campaign touch-up" action, not three independent ones. Pairs that drop the third action leave the campaign with leads stuck in-progress >5 days while the other two cleanups run.

**How to apply:**
- New code path that touches a campaign after attach/detach/edit/reconnect → fire all three.
- Reviewing a PR that adds only `reallocate_mailboxes` + `reschedule_failed_leads`? Flag the missing `resync_staled_leads`.
- Helpers exist:
  - Python: `shared.smartlead_internal.resync_staled_leads(campaign_id, days=5)` (slack-bots)
  - Python: `email_engine.smartlead_variants.resync_staled_leads(campaign_id, days=5)` (mirror in email-engine)
  - TS: inline `querySmartLeadInternalRestEndpoint({ endpoint: ...re-sync-staled-leads?days=5, method: GET })` — no dedicated wrapper in google-extension-cron yet
- The `_cmd_refill` chord in cohesive-slack-bots does NOT fire any of the three (the preceding triage already did). That's by design — operator confirmed 2026-05-21. Don't add it there.
- Endpoint: `GET https://server.smartlead.ai/api/email-campaigns/{id}/re-sync-staled-leads?days=N` (internal REST, JWT bearer). 404 + "no … found" message = no-op success.

Related: [[reference-smartlead-internal-token]] (auth), [[reference-warmup-reenable]] (similar campaign-touch-up pattern).
