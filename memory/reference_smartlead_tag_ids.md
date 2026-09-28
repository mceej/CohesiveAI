---
name: Smartlead tag IDs the bot cares about
description: The numeric Smartlead tag IDs used across the provisioning + cron paths. Wrong tag → cross-customer email leakage or cron clobbering customer warmup settings.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
| ID | Name | Used by | Purpose |
|---|---|---|---|
| `258486` | Pre-Warmed Pool | `attach_prewarmed.py:TAG_PREWARMED` | Marks inboxes available for the pre-warmed pool that auto-attaches to customer campaigns. **Customer-provisioned inboxes MUST NOT carry this tag** — they'd get attached to other customers' campaigns. Cohesive-slack-bots PR #21 fixed `provision_inboxes.py` to stop accidentally setting it on customer inboxes; existing customer inboxes already tagged need a one-shot cleanup script. |
| `371065` | Pre-Warmed At Cap | `attach_prewarmed.py:TAG_PREWARMED_AT_CAP` | Marks pre-warmed inboxes that have hit `MAX_CAMPAIGNS` and shouldn't be attached again. |
| `318575` | Pre-Warmed MailIn | `mailin/process_domains.py` and the legacy MailIn flow | Marks SMTP/MailIn inboxes (older legacy stack, being phased out in favor of ZapMail). |
| `377271` | Pre-Warmed MailIn, Not Yet Ready | manual | Variant of 318575 for MailIn inboxes still warming / not yet ready to attach. Verified 2026-05-04 via `rachel.turner@premiumfacilities.net` lookup. Bulk-applied to ~9,137 inboxes across 200 .org domains from `~/Downloads/cohesive/*.csv`. Of those, 4,120 already promoted to 258486 (rep>99 + age>14d + healthy smtp/imap) on 2026-05-19; 4,262 remain held back as AADSTS500341 M365-deleted zombies. |
| `401623` | (cohort started warmup 2026-05-14) | manual | Tag for a separate cohort that started warmup 2026-05-14. Eligible for 258486 pool-switch ~2026-05-28 (14d warmup bar). See [[tag-401623-pool-migration-followup]]. |
| `269591` | Pre-Warmed, Not Ready Yet | manual / `cohesive-slack-bots/scripts/promote_prewarmed_ready.py` | **ZapMail (OUTLOOK) variant of 377271.** Holds fresh ZapMail inboxes still warming. The daily `checkPrewarmedZapmailInboxes` cron does NOT auto-promote out of this tag — operator runs `promote_prewarmed_ready.py` manually when warmup completes. Promotion criteria (operator-set 2026-05-07): warmup ACTIVE + rep≥95 + age≥14d + CONNECTED → swap to 258486. First sweep on 2026-05-07 promoted 145/174. |
| `386245` | Special — Ignore | `google-extension-cron/src/functions/updateDailySentCount.ts:TAG_SPECIAL_IGNORE` | Opt-out from the daily warmup/sent-count-rewriter cron. Customer-owned inboxes should carry this tag so the cron doesn't overwrite operator-tuned warmup settings. PR #6 on `google-extension-cron` fixed the cron's silent-skip bug when the tag fetch fails. |

**Tag creation:** All tags must be created in the Smartlead UI (Settings → Tag Manager); no API endpoint to create tags.

**Tag application APIs (public):**
- Apply: `POST /api/v1/email-accounts/tag-mapping?api_key=...` with `{"email_account_ids": [...], "tag_ids": [<id>]}` (max 25 accounts per batch)
- Remove: `DELETE` to same endpoint with same body
- List on account: `POST /api/v1/email-accounts/tag-list?api_key=...` with `{"email_ids": ["<email>", ...]}` (email STRINGS, not numeric IDs)
  - Response shape (verified 2026-05-10 via live probe): `{success, data: [{email_account_id, email_id, tags: [{tag_id, tag_name}]}]}`
  - **Tag objects use `tag_id` / `tag_name`, NOT `id` / `name`.** Filtering with `t.id === <num>` silently returns nothing — every account passes the filter. This caused the `fixSendLimitsForCampaign` special-ignore guard to never skip anyone until fixed on 2026-05-10.
