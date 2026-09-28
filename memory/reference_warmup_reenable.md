---
name: Auto-enable warmup for fresh-provision Smartlead inboxes
description: How to safely re-enable warmup on Smartlead accounts that are CONNECTED but have warmup OFF — including the ZapMail zombie guard.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
**Symptom:** Smartlead inboxes that are CONNECTED (`is_smtp_success=True AND is_imap_success=True`) but have `warmup_details=null`. They send mail without rebuilding sender reputation. Common cause: fresh ZapMail provisions where warmup never got toggled on at create time.

**Action API:** `POST /email-accounts/{id}/warmup?api_key=...` with body `{"warmup_enabled": true}`. Smartlead applies its own defaults (warmup_max_count=40, warmup_min_count=35, reply_rate=20%). Same call shape as `provision_inboxes.py:1635`.

**The zombie guard (CRITICAL):** Some warmup-off accounts exist because the underlying mailbox was deleted from ZapMail but Smartlead's record wasn't cleaned up. Re-enabling warmup on those wastes credits sending from dead auth. **Always cross-check ZapMail mailbox existence before enabling.**

```python
# Pattern from scripts/enable_warmup_for_active_inboxes.py
def mailbox_exists_in_zapmail(email: str, provider: str) -> bool:
    domain = email.split("@", 1)[-1]
    data = _zm_get("mailboxes/list", {"contains": domain, "limit": 25}, provider=provider)
    for d in (data.get("data") or {}).get("domains", []):
        if d.get("domain") != domain:
            continue
        for m in d.get("mailboxes", []):
            if (m.get("email") or "").lower() == email.lower():
                return True
    return False
```

**Empirical rate (2026-05-04, updated after wider scan):**
Smartlead's `/email-accounts` endpoint paginates non-deterministically — different 10000-subsets are returned across calls. Two scans on the same day:
- First scan (last night): 37 actionable, ~70% zombies (the recently-Siobhan-provisioned subset)
- Second scan (morning): **5734 actionable in the visible 10000-cap**, indicates true scale is much larger. Zombie ratio in oldest-first 200: **98% zombies, 4 real targets**

So the headline rate is: **~95-98% of warmup-off accounts are ZapMail zombies.** The zombie guard is essential. Real targets are sprinkled throughout — sort actionable by `id ASC` to bias toward older (slightly higher real-target ratio than newest-first).

Cleanup-this-session totals: 6 Siobhan + 4 (Alexandria + 3 Owen Lea) = **10 real customer accounts had warmup turned back on**.

**Bigger separate finding:** with 5700+ actionable but only ~2-13% being real, there are **thousands of zombie Smartlead records** (recently-provisioned, deleted from ZapMail, never cleaned up in Smartlead). Worth a separate cleanup cron that detects and DELETES Smartlead records when ZapMail confirms the mailbox no longer exists.

**Other guardrails to apply:**
- Skip Special-Ignore tagged accounts (tag id 386245 — see `reference_smartlead_tag_ids.md`). NOTE: `GET /email-accounts/tag-list?tag_id=N` returns 400 with that param shape; correct call signature TBD. Until fixed, the filter silently no-ops.
- Skip if `warmup_details.status === "PAUSED"` (might be intentional)
- Stick to CONNECTED accounts only — don't enable warmup on disconnected ones (would burn credits)

**Verification after enable:**
- Re-fetch the account
- `warmup_details.status` should flip from null → `"ACTIVE"`
- `warmup_details.created_at` should be the time of the POST
- `is_warmup_blocked` should be false

**Cron candidate:** The `scripts/enable_warmup_for_active_inboxes.py` script has the full logic. Promote to a daily Azure Function cron (~1.5 days):
- Daily 8 AM UTC (after `getCampaignAnalyticsReport` at 3 AM)
- Slack summary: "Enabled warmup on N inboxes, skipped M zombies"
- Bonus alert when zombie count > threshold → flags cleanup work
