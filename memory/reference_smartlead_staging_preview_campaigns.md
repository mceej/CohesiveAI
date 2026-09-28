---
name: smartlead-staging-preview-campaigns
description: "Operator-preferred regen review workflow — create DRAFTED PREVIEW-* clone campaigns for UI review before touching live campaigns. Naming convention, API flow, and the slackbot-parity expectation."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4e1c8875-3c4d-4e2a-bcba-994bfafcb666
---

When regenerating Smartlead campaign templates/variants, the operator wants a **staging campaign** created first for UI review — NOT a direct push to the live campaign, and NOT just a text preview in chat. This mirrors the regenerate-template Slack bot behavior.

**Naming convention:** `PREVIEW-<customer-slug>-<YYYYMMDD>-<HHMMSS>-<source_campaign_id>` (e.g. `PREVIEW-vertical-roofing-co-20260517-180954-2996970`). The trailing source campaign id lets you trace which live campaign it maps to.

**API flow (review-only, no sending):**
1. `POST /campaigns/create` `{name, client_id:null}` → new campaign starts `DRAFTED` (safe, won't send — see [[reference_smartlead_campaign_creation_pipeline]]).
2. `POST /campaigns/{new_id}/sequences` with the regenerated steps. **Drop the source step/variant `id` fields** — they belong to the source campaign; omit so Smartlead creates fresh rows. Keep `seq_number`, `seq_delay_details` (use `delay_in_days`, not the GET's `delayInDays`), `subject:""`, `email_body:""`, and `seq_variants[]`.
3. Skip schedule + inbox attach — not needed for a DRAFTED review clone.
4. Hand back `https://app.smartlead.ai/app/email-campaign/{new_id}/sequence` links.

**Why:** Operator reviews copy in the Smartlead UI (rendered, variant tabs) far more easily than raw spintax in chat. DRAFTED status means zero send risk while reviewing. Pre-existing `PREVIEW-vertical-roofing-co-*` campaigns in the account confirm this is the established pattern.

**How to apply:** Default to this for any multi-variant regen on a live customer campaign. Only push to the live campaign after explicit operator approval of the staging clone (see [[feedback_never_merge_prs]] / [[feedback_explicit_confirms]] — same spirit: gate irreversible/visible changes on explicit human review). Copy-quality rules still apply to the staged copy: flat spintax only ([[reference_smartlead_nested_spintax_bug]]), no spintax option ending in a merge tag ([[reference_smartlead_spintax_quirks]]), emailType conditional greeting ([[feedback_smartlead_emailtype_conditional]]), casual lowercase subjects ([[feedback_subject_lines_internal_casual]]).
