---
name: Throttle send capacity, don't detach inboxes
description: When an inbox has bad deliverability/reputation, the operator pattern is to set its send capacity to 1 (NOT detach it from the campaign). Keeps state clean + lets warmup keep working + signals the campaign that the mailbox is "in recovery."
type: feedback
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
When an inbox has bad warmup_reputation OR bad smart-delivery placement_score, the correct triage move is:

**Set `max_email_per_day = 1`** (or 5, depending on threshold tier — see `reference_warmup_throttle_cron.md` for the tiers used by the existing cron) **AND simultaneously increase warmup activity** (`max_count=25`, `reply_rate=80%`).

Do NOT remove the mailbox from its campaigns.

**Why:**
- **Cleaner state.** Campaigns don't gain/lose inboxes from auto-decisions, which would create churn in `email_accounts_on_campaigns` and confuse operators looking at "what inboxes are on this campaign."
- **Warmup keeps working.** Warmup is independent of campaign sending — staying attached doesn't block the recovery loop.
- **The throttle IS the signal.** A mailbox at `max_email_per_day=1` is recognizable as "in recovery." Operators can see this immediately without needing a separate state column.
- **Reverting is one-click.** When reputation recovers, the cron lifts the throttle back up. If we'd detached, we'd need to remember to re-attach AND re-balance which campaigns it goes on.

**How to apply:**
- Any auto-action that says "pull inbox from campaigns" → translate to "throttle to 1/day + amp warmup"
- The existing `updateDailySentCount.ts` cron implements this for warmup_reputation. Future automations triggered by smart-delivery signals should use the same pattern.
- Detach only when there's an explicit operator decision (e.g., domain rotation, customer churned and inbox is being recaptured for someone else).
