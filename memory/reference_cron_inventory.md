---
name: google-extension-cron Azure Functions inventory
description: Corrected inventory of all 19 cron functions — what each one actually does (most do auto-actions, not just alerts). Read before proposing any new cron — many obvious ideas already exist.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Repo: `Automation Projects/google-extension-cron`. Each `src/functions/*.ts` is an `app.timer(...)` schedule.

**Honest correction (2026-05-05):** an earlier version of this memory labeled some of these as "alert-only." After actually reading each file, most of the daily/weekly crons take MUTATING actions — Slack messages are summary audit, not the only thing they do. Updated below.

## Auto-action crons (mutate state — Slack output is summary audit)

### Lead generation pipeline

| Cron | Schedule | Trigger | Auto-action |
|---|---|---|---|
| `autoScheduleRestart` | every 30 min | `lead_generation_jobs` running >1h since last `updatedAt` | Calls `/auto-schedule-restart` API. As of 2026-05-04, that endpoint runs the smart diagnosis (BRIGHTDATA detection, filter-wiped escalation, log-pattern matching, FROM_FILTERING fast-path) — see `reference_lead_gen_restart_recipe.md`. Cron #7 also dropped the `platform=cohesive` filter so BD jobs flow through |
| `checkAndStartLeadGenerationJob` | every 10 min | jobs with `status='scheduled'` AND `updatedAt > now-72h` | `restartJob()` if pending, else `startJob()`. Slack-notifies per job |
| `checkAndFinalizeLeadGenerationJob` | every 15 min | jobs ready for finalization | `finalizeApifyAndBouncebanJobs()` — closes out completed jobs |
| `refillCampaigns` | Wed + Sat 1 AM EST | `totalLeads - contactedLeads ≤ MINIMUM_REMAINING_LEADS_THRESHOLD_FOR_CAMPAIGN` AND org doesn't already have ≥X interested leads in last 21 days | **Auto-refill via `/refill` API**. Already does the "lead exhaustion → refill" pattern operators sometimes ask for as a new build |

### Email accounts / inboxes / warmup

| Cron | Schedule | Trigger | Auto-action |
|---|---|---|---|
| `updateDailySentCount` | 4 AM daily | `warmup_reputation` tier (90/95/99% boundaries, SMTP vs OAuth) | **Throttle send capacity to 1-25 daily** + correspondingly amp `enableOrUpdateEmailAccountWarmUp` config. See `reference_warmup_throttle_cron.md` for full tier table |
| `getCampaignAnalyticsReport` | 3 AM daily | `goodEmailAccounts < 6 OR sends ≤ 100` per campaign | **Auto-attach more inboxes via `attachEmailAccountsToCampaign`** using embedding-similarity domain match. Also **auto-rotates ESP** via `updateSmartleadCampaignESPSettings` when Gmail leads run low. Writes daily TSV to Azure blob |
| `checkAndExportZapMailMailboxesToSmartlead` | every 6h | New ZapMail mailboxes / INACTIVE warmup accounts | **Exports ZapMail mailboxes to Smartlead** via `exportZapMailMailboxes` + auto-enables warmup on INACTIVE accounts |
| `checkPrewarmedInboxes` | 5 AM daily | MailIn pre-warmed pool gaps / cap state | Persona rotation, MailIn add/delete via REST, warmup config updates. 523 lines — full pool management |
| `checkPrewarmedZapmailInboxes` | 6 AM daily | ZapMail pre-warmed pool gaps / cap state | Similar — manages tag IDs `258486` (pool), `371065` (at-cap), `285542` (bad-rep). Updates warmup config |
| `checkEmailAccounts` | 4 AM daily | Disconnected accounts with high warmup reputation, accounts needing initial connect (>2 wks orphaned) | **Slack-only alerts** (this one really IS alert-only — no auto-action) |
| `checkEmailAccountsWithHighBounce` | 7 AM daily | Per-mailbox bounce rate >5% | Slack alerts, no auto-action |

### Customer-facing communication

| Cron | Schedule | Trigger | Auto-action |
|---|---|---|---|
| `processScheduledCampaignPauses` | 5 AM daily | Today matches a `scheduled-campaign-pauses.json` blob entry | **Auto-pauses campaigns via `updateCampaignStatus`** + un-links from `smart_lead_campaigns` table. Powers the operator-scheduled pause/resume tickets |
| `checkProspexInterestedLeads` | Sunday 4 AM | INTERESTED leads in past week for Prospex whitelabel customers | **Auto-emails the leads to customers** via `sendEmail()` |
| `checkMaverickInterestedLeads` | Sunday 4 AM | Same for Maverick whitelabel | Same pattern |
| `checkAndStartAutoFollowUpJob` | 12 PM ET daily | `auto_follow_up_jobs` with `status='scheduled'` AND created in last 240h | `startAutoFollowUpJob()` for each — sends auto-follow-up emails |
| `checkAndStartAutoResponseJob` | every 10 min | `auto_response_jobs` with `status='scheduled'` AND created in last 72h | `startAutoResponseJob()` for each — sends AI-generated responses |

### Deliverability / templates

| Cron | Schedule | Trigger | Auto-action |
|---|---|---|---|
| `createManualSpamTests` | Saturday 9 AM ET | Every active smart_lead_campaign | **Auto-creates + finalizes a spam test for EVERY active campaign weekly** via `SmartleadClient.createManualSpamTest` + `addEmailAccountsToSpamTest` + `finalizeAndRunSpamTest`. THIS is where the weekly tests come from. **But: nothing reads the results back** |
| `refreshCampaignTemplates` | Friday 4 AM UTC | Hardcoded list `["1710854"]` (one campaign id) | Calls `refreshCampaignTemplates` API → `rewriteTemplateBody` (GPT-4o, temp=0.9). **Vestigial** — never expanded beyond the pilot campaign. See `project_template_fingerprint_signal.md` for proposed replacement |

### Misc / billing

| Cron | Schedule | Trigger | Auto-action |
|---|---|---|---|
| `resetCreditUsage` | 1st of month, 4 AM UTC | New billing month | Reset `credit_usage` table counters |

## Slack channels for cron output

- `sendingSlackMessageViaSmartleadMonitoringBot` — main channel for: `checkEmailAccounts`, `checkEmailAccountsWithHighBounce`, `getCampaignAnalyticsReport`, `refillCampaigns`, `processScheduledCampaignPauses`, `createManualSpamTests`, `checkPrewarmedInboxes`, `checkPrewarmedZapmailInboxes`, the new auto-restart escalations
- `sendingSlackMessageViaCohesiveJobBot` — used by `refreshCampaignTemplates`, `checkAndExportZapMailMailboxesToSmartlead`, `checkAndStartLeadGenerationJob`

## Known gaps — what's NOT automated despite seeming obvious

These were verified as missing by reading every file (2026-05-05):

1. **Smart-delivery results are unconsumed.** `createManualSpamTests` creates and runs tests every Saturday, but nothing reads the results. No DKIM/SPF auth-failure alerts. No placement-decline detection. No fingerprinting trigger. **Most leveraged gap.**
2. **Auto-enable warmup on CONNECTED + warmup-OFF mailboxes** (fresh provisions where warmup never got toggled on at create time). `checkAndExportZapMailMailboxesToSmartlead` only handles immediate post-export INACTIVE accounts; doesn't catch later-discovered warmup-off cases. Script `enable_warmup_for_active_inboxes.py` validated 2026-05-04 but not yet a cron.
3. **Zombie Smartlead record cleanup** (Smartlead account exists, ZapMail mailbox doesn't). Discovered in same probe — ~95% of warmup-off accounts are zombies.
4. **ZapMail churn-recapture** (capture warmed inboxes from churning customers before ZapMail deletes them at billing rollover). Memory `reference_zapmail_expiry_recapture.md` documents the API; nothing acts on it.
5. **Under-enriched completed jobs** (<10% email yield = SERPER rate limit, restart from enrichment). Recipe in `reference_lead_gen_restart_recipe.md`; not yet a cron.
6. **Higher-frequency refills** between `refillCampaigns` runs (Wed+Sat). A campaign exhausting Sunday waits 3-4 days for refill.
7. **Trend-based triggers** — anything requiring history (reply-rate decline, fingerprinting detection, persistence-based escalation, intervention validation). Needs the customer-health time-series build first.

## Build-on-top guidance

Before proposing a new cron:
1. **Check this list first.** Most "we should auto-X" ideas exist as auto-X crons already. The genuinely-missing automations are narrower than they first appear.
2. **Distinguish "act on current state" (mostly done) from "act on trends" (needs time-series).** Existing crons cover the former well.
3. **Don't duplicate auto-actions.** `getCampaignAnalyticsReport` already auto-attaches inboxes; adding a second cron that does similar work creates race conditions.
4. **Read the cron SOURCE, not just titles.** This memory was wrong before because it relied on names. File names like `checkX.ts` often hide auto-action behavior beyond mere "checking."
