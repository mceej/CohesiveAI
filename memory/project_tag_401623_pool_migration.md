---
name: tag-401623-pool-migration-followup
description: "Smartlead tag 401623 cohort started warmup 2026-05-14; eligible for pool-switch (add 258486, remove 401623) ~2026-05-28. Same readiness pipeline as the 377271 migration earlier this session."
metadata: 
  node_type: memory
  type: project
  originSessionId: 429d432c-f121-4d9c-86c3-59e1c13f70f8
---

Operator (2026-05-19) flagged: a "ton of mailboxes" carry Smartlead tag **401623** that started warmup on **2026-05-14**. They'll be ready later, and we'll want to switch them into the pre-warmed pool (tag **258486**, the one the triage bot auto-attaches to customer campaigns).

**Target switch date:** 2026-05-28 (≥14 days of warmup) — match the threshold operator used for the 377271 batch this session.

**Readiness criteria (proven this session):**
- warmup reputation > 99%
- age > 14 days
- warmup status `ACTIVE` → switch immediately
- warmup status `INACTIVE` + smtp+imap healthy → re-enable warmup with explicit profile (see below), then switch
- warmup status `INACTIVE` + broken smtp/imap → DO NOT switch; these are dead mailboxes (AADSTS500341 = M365 user deleted). Leave tagged.

**Explicit warmup profile to use on re-enable** (matches existing ACTIVE pool config):
```json
{"warmup_enabled": true, "total_warmup_per_day": 5, "daily_rampup": 5, "reply_rate_percentage": 45}
```
(Bare `{warmup_enabled: true}` leaves `total_warmup_per_day`/`reply_rate` at Smartlead defaults — don't use bare.)

**Pipeline reference:** `/tmp/switch_active_14.py` (this session) — scans all email accounts, filters by domain set OR tag, buckets by readiness, applies tag-mapping POST/DELETE in batches of 25. Adapt the `target_domains` filter to a tag filter for 401623, or precompute the email set carrying 401623 by paging through `/email-accounts/tag-list` per account.

There's no public "list accounts by tag" endpoint — to find the 401623 cohort, either:
(a) maintain a CSV of provisioned emails (as we did for the 377271 .org cohort from `~/Downloads/cohesive/`), or
(b) page all `/email-accounts/` and POST `/email-accounts/tag-list` per account (slow — ~36k calls).

See [[smartlead-tag-ids-reference]] for the canonical tag table.
