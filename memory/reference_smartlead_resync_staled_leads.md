---
name: reference-smartlead-resync-staled-leads
description: Smartlead internal-API endpoint to resync stale leads on a campaign with a configurable day threshold (discovered 2026-05-21).
metadata: 
  node_type: memory
  type: reference
  originSessionId: 3837207d-3558-4f20-a0e0-f0dc86673c0f
---

Smartlead internal REST endpoint for the "resync stale leads" button (Campaign → Statistics → Re-sync staled leads):

- `GET https://server.smartlead.ai/api/email-campaigns/{campaign_id}/re-sync-staled-leads?days={N}`
- Auth: `Authorization: Bearer <SMARTLEAD_INTERNAL_API_TOKEN>` (same JWT used by other internal endpoints)
- Note the spelling: `re-sync-staled-leads` (with hyphens AND `staled` not `stale`). All other guesses (`reschedule-stale-leads`, `restart-stale-leads`, `re-sync-stale-leads`, etc.) return 404.
- `days` is the look-back window — leads stalled longer than this are re-queued.

Naturally pairs with the two existing helpers in `cohesive-slack-bots/shared/smartlead_internal.py`:
- `reallocate_mailboxes(campaign_id)` → `GET /email-campaigns/{id}/reallocate-mailboxes`
- `reschedule_failed_leads(campaign_id)` → `GET /email-campaigns/{id}/reschedule-failed-leads`

Add a third helper `resync_staled_leads(campaign_id, days=5)` mirroring the same `_internal_get` pattern.

Related: [[reference_smartlead_internal_token]] (token mechanics).
