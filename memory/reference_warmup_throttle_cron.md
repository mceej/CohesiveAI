---
name: updateDailySentCount cron — existing throttle/amp warmup logic
description: The 4 AM daily cron at google-extension-cron/src/functions/updateDailySentCount.ts already implements the throttle-while-amplifying-warmup pattern based on warmup_reputation. Knows nothing about smart-delivery. Slack-only persistence (no per-mailbox audit trail).
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Cron: `google-extension-cron/src/functions/updateDailySentCount.ts`
Schedule: `0 4 * * *` (4 AM UTC daily, ~12 AM ET)

## What it does

For every Smartlead email account with `warmup_details`:

1. Reads `warmup_reputation` (e.g., `"98%"` → 98)
2. Looks up account `type` (SMTP vs OAuth/Gmail/Outlook)
3. Derives a new `daily_send` value via threshold table:

```
SMTP:
  reputation ≤ 90%  → daily_send = 1   (recovery mode)
  reputation ≤ 95%  → daily_send = 5
  reputation ≤ 99%  → daily_send = 10
  reputation > 99%  → daily_send = 14   (steady state)

OAuth (Gmail/Outlook):
  reputation ≤ 90%  → daily_send = 1
  reputation ≤ 95%  → daily_send = 5
  reputation ≤ 99%  → daily_send = 15
  reputation > 99%  → daily_send = 25
```

4. Updates the mailbox's `max_email_per_day` via `POST /email-accounts/{id}/save`
5. **In parallel**, adjusts WARMUP CONFIG to compensate — when sending is throttled, warmup activity is amped UP:

```
new daily_send ≤ 5   → warmup max_count=25, reply_rate=80%, count 10-25  (heavy recovery)
new daily_send ≤ 15  → warmup max_count=15, reply_rate=65%, count 5-15
new daily_send > 15  → warmup max_count=15, reply_rate=40%, count 5-15   (light steady)
```

via `enableOrUpdateEmailAccountWarmUp`.

## What this means in practice

- Mailboxes don't get DETACHED from campaigns when reputation is low — they stay attached but throttled to 1/day
- Recovery mode = 1 real send + 25 warmup interactions per day with 80% reply rate target
- Steady state = ~25 real sends + ~15 warmup interactions with 40% reply rate
- Operator's "amp warmup, don't detach" principle is already implemented

**See `feedback_throttle_dont_detach.md` for the principle this encodes.**

## What it does NOT do

- Reads `warmup_reputation` ONLY — does not consider smart-delivery `placement_score`
- Cannot detect content fingerprinting (warmup looking fine while real-world placement tanks)
- Cannot distinguish auth issues (DKIM/SPF) from content issues
- Has no view of which campaign(s) the mailbox is attached to — applies threshold globally per mailbox

## What it persists (audit trail gap)

**Slack-only summary, no per-mailbox record.** The cron posts a Slack message at the end:
> 📊 Daily Sent Count Update Summary
> ✅ Successfully Updated: N email accounts
> ❌ Failed Updates: M

That's it. There is **NO** persistent record of:
- Which mailbox got throttled FROM what TO what
- Why (reputation value at decision time)
- When recovery mode was entered/exited

**Implication for time-series snapshot design:** the snapshot becomes the only audit trail of cron actions. Detect throttle events via snapshot delta:
```
day_N.max_email_per_day = 1
day_N-1.max_email_per_day = 25
→ "throttle_event_detected" derived field
```

## Strategic gap (what to add)

The cron is doing the right kind of thing but on incomplete signal. Three additions would make it dramatically more useful:

1. **Layer in smart-delivery placement_score** as a second signal (catches fingerprinting that warmup misses)
2. **Layer in DKIM/SPF axis** (distinguishes auth issues from content issues — different fixes)
3. **Persist its decisions** (per-mailbox-per-day audit row) so we can audit the threshold tuning

The "layer in" path is doable WITHOUT replacing the cron — just extend its decision tree to consider the additional signals when they're available.
