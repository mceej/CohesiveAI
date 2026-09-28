---
name: prewarmed-null-warmup-is-ok
description: "When filtering pre-warmed Smartlead inboxes (tag 258486), do NOT reject on null warmup_reputation or null warmup_details.status. Many healthy pre-warmed inboxes have warmup paused after completing initial warm-up — they're still attachable."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

When sourcing pre-warmed inboxes from Smartlead (tag `258486 = "Pre-Warmed"`), the `warmup_reputation` and `email_warmup_details.status` fields may be **null** even on healthy, attachable inboxes. Pre-warmed inboxes can have their warmup paused after the warm-up phase completes, leaving no current rep number. **Do NOT reject candidates on null warmup_status / null warmup_rep.**

**Why:** I rejected 87 valid pre-warmed candidates in EnviroMaster SF Bay sourcing (2026-05-13) for `warmup_status_None`, concluding the pool was "exhausted." Operator named a specific inbox (`megan@localpremierservices.com`, id 18064773 — `mpd=25`, SMTP+IMAP OK, tag `Pre-Warmed`, `warmup_rep=None`) that I'd wrongly excluded. After relaxing the filter, 18 valid candidates surfaced.

**How to apply:**
- Required rejection criteria for pre-warmed candidates: in poisoned-domain/ID set, SMTP/IMAP broken, tag `371065` (at-cap), tag `386245` (Special-Ignore), tag `377271` ("Pre-Warmed MailIn, Not Yet Ready"), already attached to target campaigns, on ≥2 active campaigns (MAX_CAMPAIGNS hygiene)
- Do NOT reject on: `warmup_status=null`, `warmup_status=INACTIVE`, `warmup_reputation=null`. These are common steady-state for pre-warmed inboxes whose warmup phase ended.
- Sort order: prioritize by `message_per_day` desc, then `warmup_reputation` desc (treat null as bottom), then `active_campaigns` asc
- Note: the production `attach_prewarmed.py` bot filter uses `minWarmupReputation=95, maxWarmupReputation=100` as a query-time filter against the internal REST API. That filter is stricter than necessary and may explain why the bot's pool selection seems narrow.

Related: [[reference_smartlead_tag_ids]] for the tag-ID catalog; [[zero-replies-means-deliverability]] for the broader context this sourcing serves.
