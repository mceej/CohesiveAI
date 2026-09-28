---
name: fake-name-twin-campaign-pattern
description: "Cohesive A/B-test pattern — duplicate a customer's source campaign with \"(Fake Name)\" suffix, run new copy on the same leads, optionally with different inboxes. Used to test deliverability/copy lifts without disrupting the source campaign."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 97ebcbe2-035f-412d-8006-beb127146c81
---

**Pattern**: For each source campaign `<Customer> - <Vertical>`, create a twin named `<Customer> - <Vertical> (Fake Name)`. Same leads, fresh templates, optionally different inboxes. Both run in parallel; compare reply rate + bounce rate + smart-delivery placement.

Used by: Yaalee Cleaning Services (campaigns 2954246 + 3079241), J&D Painting (3339423 + 3339424, created 2026-05-14). Likely others.

**Why operators do this:**
- Test new copy without touching the source campaign's running send schedule
- Isolate copy vs deliverability variables (same leads, fresh templates → copy alone is what changes)
- Test on a SUBSET of inboxes / new inboxes for deliverability experiments
- "Fake name" framing because the sender persona is different from the customer's real owner — so no "I own" claims, no "Owner of [Customer]" in signature

**Standard constraints when generating fake-name templates:**
- No "I own" / no "Owner, [Customer]" / no "Founder," anywhere
- "We are a [Bay Area / local] [vertical] team" framing — never first-person ownership claim
- Company name appears ONLY in signature (anti-fingerprint). License # and phone kept in sig.
- `{{#if emailType '==' "personal"}}...{{first_name}}{{else}}...{{/if}}` conditional greeting on every variant (per [[feedback_smartlead_emailtype_conditional]])
- Professional business-email body register per [[feedback_body_professional_tone]]
- Lowercase 1-3 word subjects per [[feedback_subject_lines_internal_casual]]
- No nested spintax (per [[reference_smartlead_nested_spintax_bug]])
- No merge tag as LAST option of a `{...|...}` spintax block (per [[reference_smartlead_spintax_quirks]])
- Low-friction quote CTA (per [[feedback_low_friction_quote_cta]]) — "I would be glad to share an estimate" beats "swing by for a walk-through"

**Variant identities** (consistent across all steps so A/B reads cleanly):
- A — Qualifying-question opener ("Could you share whether you typically handle X in-house or use vendors?")
- B — Declarative + direct quote offer ("We are a [vertical] team specializing in X. If you have projects coming up, I would be glad to prepare an estimate.")
- C — Conditional / hypothesis opener ("If you have X coming up, we may be able to help.")
- D — Concise (still full sentences, just shorter)

**Workflow** (recipe used 2026-05-14 for J&D, ~10 min end-to-end):
1. `POST /campaigns/create` with `{"name": "<Customer> - <Vertical> (Fake Name)"}` → new cid
2. Build the 4-step × 4-variant sequence dict with the variant identities above
3. `POST /campaigns/{cid}/sequences` with `{"sequences": [...]}` — overwrites all sequences
4. Attach inboxes via `POST /campaigns/{cid}/email-accounts` with `{"email_account_ids": [...]}`. Source-campaign mirror is `GET /campaigns/{source}/email-accounts`.
5. Copy leads via `POST /campaigns/{cid}/leads` with `{"lead_list": [...]}` (NO `settings` field — Smartlead rejects most settings flags). Skip leads where `lead_category_id` is set on source (already engaged/bounced/DNC). Batch of 100. Preserve `custom_fields` so emailType + informalIndustry + informalAddress render correctly.
6. Leave DRAFTED for operator to review then flip ACTIVE in UI.

**Gotcha — Smartlead lead-add rejects settings flags:** Empirically, `settings.duplicate_check_email_per_account` returns HTTP 400 "not allowed". Drop the `settings` block entirely; just send `{lead_list: [...]}`. Smartlead's account-level dedupe still runs (reports as `duplicate_count` in response).

**Gotcha — inbox capacity math:** Attaching the same inbox pool to source + fake-name twin halves each campaign's send velocity. If the goal is a deliverability test (not a parallel double-send), pause the source while the twin runs, or use a separate inbox pool for the twin.
