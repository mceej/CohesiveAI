---
name: Customer health snapshot — final design (consolidated)
description: Per-(org, campaign, day) snapshot writing daily to either Postgres model or Azure blob jsonl, capturing warmup deltas + smart-delivery placement + DKIM/SPF + throttle state. Schema-aware: doesn't duplicate org/campaign metadata that already exists in Postgres.
type: project
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
**Status (2026-05-04):** designed but not yet built. Waiting on go-ahead before writing the cron.

## Why this exists

The existing crons (auto-restart, daily analytics, warmup throttle) operate on **point-in-time signals only**. They can detect "right now this is bad" but cannot detect "this has been getting worse for 14 days." Time-series gives us:
- Persistence-based human escalation triggers ("score < 60 for 7 consecutive days")
- Trend detection (decline rate, recovery speed)
- Intervention validation (did the action work?)
- Cross-customer benchmarking (is this customer below peer median?)
- Audit trail of cron actions (since `updateDailySentCount.ts` doesn't persist its decisions — see `reference_warmup_throttle_cron.md`)

## Storage decision: Postgres (NOT blob)

Earlier I leaned blob-jsonl-first. Then I read the Prisma schemas and revised: every query we'd run will JOIN with existing tables (`platform_organizations`, `smart_lead_campaigns`, `lead_generation_queries`, `campaign_triage_jobs`). Blob storage forces a "pull blobs + load to dataframe + can't easily join" workflow that's strictly worse than Postgres given:

- Prisma migrations are well-managed in this codebase
- A permissive `data Json` column gives all the schema flexibility we need without commitment
- Promote frequently-queried JSONB fields to typed columns later via `GENERATED ALWAYS AS ... STORED`

## Recommended Prisma model (dual-level)

```prisma
model CustomerHealthSnapshot {
  // Per-(org, campaign, day) — campaign-level rollups + non-mailbox signals
  id                     String                @id @default(cuid())
  snapshotDate           DateTime              @db.Date
  createdAt              DateTime              @default(now())

  platformOrganizationId String
  platformOrganization   PlatformOrganization  @relation(fields: [platformOrganizationId], references: [id], onDelete: Cascade)

  smartleadCampaignId    String?               // null = org-level rollup row
  smartLeadCampaign      SmartLeadCampaign?    @relation(fields: [smartleadCampaignId], references: [campaignId], onDelete: Cascade)

  data                   Json                  // metrics, lead_pool, scrape, tags, config + AGGREGATES of warmup/deliverability

  @@unique([platformOrganizationId, smartleadCampaignId, snapshotDate])
  @@index([platformOrganizationId, snapshotDate(sort: Desc)])
  @@index([snapshotDate])
  @@map("customer_health_snapshots")
}

model MailboxHealthSnapshot {
  // Per-(mailbox, day) — captured once even if mailbox is on N campaigns,
  // joined to campaigns at query time via email_accounts_on_campaigns
  id                String   @id @default(cuid())
  snapshotDate      DateTime @db.Date
  fromEmail         String
  smartleadAccountId Int?
  data              Json     // raw warmup_details + per-mailbox smart-delivery results

  @@unique([fromEmail, snapshotDate])
  @@index([snapshotDate])
  @@index([fromEmail, snapshotDate(sort: Desc)])
  @@map("mailbox_health_snapshots")
}
```

**Why dual-level:** mailboxes are M:N with campaigns via `email_accounts_on_campaigns`. Storing raw mailbox data N times (once per attached campaign) wastes ~18× per customer. Dual-level avoids this.

## Snapshot `data` JSONB shape (CustomerHealthSnapshot)

```json
{
  "metrics": {
    "daily_sent_count": 184,
    "open_count_today": 45,
    "reply_count_today": 2,
    "positive_reply_count_today": 1,
    "bounce_count_today": 4,
    "total_sent_lifetime": 18420,
    "total_replied_lifetime": 312,
    "total_positive_lifetime": 41
  },

  "lead_pool": {
    "total_count": 9527,
    "by_status": { "STARTED": 216, "INPROGRESS": 2353, "COMPLETED": 87, "BLOCKED": 48 },
    "by_category": { "": 9420, "Interested": 35, "Not Interested": 44 }
  },

  "scrape": {
    "latest_job_id": "cm...",
    "latest_job_status": "completed",
    "latest_job_age_hours": 73,
    "any_stuck_jobs": false,
    "is_brightdata": false,
    "query_entries_count": 41760
  },

  "inboxes": {
    // CAMPAIGN-LEVEL rollup of attached mailboxes (raw per-mailbox in MailboxHealthSnapshot)
    "attached_count": 18,
    "connected_count": 16,
    "disconnected_count": 2,
    "warmup_active_count": 17,
    "in_recovery_mode_count": 3,    // derived: max_email_per_day < 14
    "at_cap_count": 2,
    "high_bounce_count": 0,
    "avg_warmup_reputation": 96.5,
    "total_max_per_day": 540,
    "send_capacity_utilization_pct": 0.34
  },

  "deliverability": {
    "latest_test_id": 413194,
    "latest_test_at": "2026-05-04T18:58:04Z",
    "latest_test_age_days": 0,
    "test_recurrence_days": null,
    "is_warmup_mode": true,
    "campaign_aggregate": {
      "inbox_count": 75,
      "spam_count": 1,
      "tab_count": 0,
      "total": 76,
      "placement_pct": 98.7,
      "any_dkim_failures": false,
      "any_spf_failures": false
    },
    "by_esp": {
      "GMAIL":   { "placement_pct": 96.0, "dkim_pass_pct": 100.0, "spf_pass_pct": 100.0, "mailbox_count": 8 },
      "OUTLOOK": { "placement_pct": 95.2, "dkim_pass_pct": 97.6,  "spf_pass_pct": 100.0, "mailbox_count": 6 }
    }
  },

  "tags": {
    "has_special_ignore": false,
    "tag_ids_present": [318575]
  },

  "config_at_snapshot": {
    // Capture mutable org config so historical queries don't depend on current state
    "is_paused": false,
    "is_recategorize": false,
    "available_data_sources": ["COHESIVE", "BRIGHTDATA"],
    "whitelabel_partner": "cohesiveapp.com"
  }
}
```

## MailboxHealthSnapshot `data` JSONB shape

```json
{
  "smartlead_account_id": 18328786,
  "type": "OUTLOOK",
  "is_smtp_success": true,
  "is_imap_success": true,

  "warmup": {
    "status": "ACTIVE",
    "reputation_pct": 98,
    "max_email_per_day": 25,
    "warmup_max_count": 15,
    "warmup_min_count": 5,
    "warmup_reply_rate": 40,
    "is_in_recovery_mode": false,
    "is_blocked": false,
    "blocked_reason": null,
    "total_sent_cumulative": 1245,
    "total_spam_cumulative": 3,
    "sent_delta_24h": 38,
    "spam_delta_24h": 0,
    "spam_rate_24h": 0.0
  },

  "deliverability_per_esp": [
    {
      "esp": "GMAIL",
      "from_test_id": 413194,
      "placement_pct": 96.0,
      "dkim_pass_pct": 100.0,
      "spf_pass_pct": 100.0,
      "inbox_count": 72,
      "spam_count": 3,
      "total": 75
    }
  ]
}
```

## What goes in metrics from APIs (and what's a JOIN)

**Captured from APIs at snapshot time:**
- Smartlead campaign analytics (sends, replies, etc.)
- Smartlead email-account state (warmup_details, etc.)
- Smart-delivery test results (only when test_id has changed since last snapshot — see optimization below)
- ZapMail mailbox existence (for warmup zombie detection — see `reference_warmup_reenable.md`)

**Available via JOIN at query time, NOT stored in snapshot:**
- Org metadata (name, domain, parentOrgId, whitelabelPartner) — `JOIN platform_organizations`
- Campaign metadata (name, smartLeadCreationDate, status_at_creation) — `JOIN smart_lead_campaigns`
- Filter strings (whitelistedAreas/Industries/blocklistedIndustries) — `JOIN lead_generation_queries`
- Triage action history (which CampaignTriageJob touched this campaign when) — `JOIN campaign_triage_jobs`
- Inbox attachment (which inboxes are on which campaigns) — `JOIN email_accounts_on_campaigns`

The `config_at_snapshot` block exists because some org-level config (`paused`, etc.) DOES change over time — capturing the value at snapshot time avoids "what was their state then?" questions later.

## Optimization: smart-delivery cache

Smart-delivery tests run weekly. Most days the snapshot's deliverability block hasn't changed:

```python
yesterday_snapshot = get_yesterday_snapshot(campaign_id)
yesterday_test_id = yesterday_snapshot.data["deliverability"]["latest_test_id"]

current_latest = list_tests_for_campaign(campaign_id)[0]["spam_test_id"]

if current_latest == yesterday_test_id:
    # Reuse yesterday's deliverability block (no API call needed)
    today.deliverability = yesterday_snapshot.data["deliverability"]
    today.deliverability["latest_test_age_days"] += 1
else:
    # New test! Fetch fresh
    today.deliverability = fetch_full_test(current_latest)
```

Saves ~6000 API calls per snapshot run on the typical day (only ~14% of campaigns will have a new test on any given day).

## Cron implementation plan

New TS function in `google-extension-cron/src/functions/writeCustomerHealthSnapshot.ts`:
- Schedule: 4:30 AM UTC daily (after `getCampaignAnalyticsReport` at 3 AM, parallel-ish with `updateDailySentCount` at 4)
- For each active org:
  - For each campaign:
    - Build CustomerHealthSnapshot data (metrics + lead_pool + scrape + inboxes + deliverability + tags + config_at_snapshot)
    - Build MailboxHealthSnapshot for each unique attached mailbox (deduped across campaigns)
  - Insert via Prisma `createMany` with `skipDuplicates`
- Slack summary: "Health snapshot: N campaigns / M orgs / K mailboxes persisted"

Estimated runtime: 30-60 min for ~1000 customers with smart-delivery cache (most days). 2-3 hours on weeks where many tests refresh simultaneously.

## What this snapshot does NOT capture (genuine gaps)

These are gaps that CANNOT be filled by adding fields — they're missing source data entirely:

- Customer-side conversion outcomes (we see "Interested" reply but not "became a deal")
- Customer NPS / satisfaction signals (no survey integration)
- Inbox-placement-at-real-recipients (smart-delivery tests at seed inboxes, not actual customer recipients)
- Reply-quality classification (Smartlead's category set is coarse)
- Bot's own recommendation→outcome lineage (no `BotRecommendation` model exists)

Worth keeping these in mind for v2 — they're each addressable with new tables + integrations, just not in v1.

## Decision still pending before build

1. Do we want `BotRecommendation` model alongside the snapshots? Without it, the bot can't self-evaluate ("did my reply-rate-decline → ADJUST_TARGETING recommendation actually help?"). Worth ~1 day of additional schema work.
2. Granularity: confirmed both per-campaign AND per-org rollup rows in `CustomerHealthSnapshot` (nullable `smartleadCampaignId`). Operator confirmed this matches their query patterns.
3. Retention: default to "keep forever" (storage is cheap). Cap if needed.
