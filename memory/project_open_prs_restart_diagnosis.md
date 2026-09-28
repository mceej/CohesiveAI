---
name: Open PRs — port triage bot restart-diagnosis logic to production
description: Two paired PRs awaiting merge that bring the cron's auto-restart up to par with the bot's restart skill. Includes BRIGHTDATA coverage + filter-wiped escalation.
type: project
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
**Status (updated 2026-05-04):**
- `google-extension-cron #7` MERGED 2026-05-04 15:23 UTC by nnguyen2496
- `lead-generation #5` SUPERSEDED — co-founder shipped a better version of the diagnosis logic. PR #5 is obsolete; don't refer to it as the source of truth for the production diagnosis path. Check lead-generation main for the current implementation if researching restart logic.

**Why:** the bot's `bots/investigation/skills/restart.py:_diagnose_restart_method` had sophisticated logic (BRIGHTDATA auto-detection, filter-wiped escalation, 5 log error patterns, late-stage FROM_FILTERING fast-path) that the production cron didn't share. Cron was filtering `platform=cohesive` so BD jobs never auto-restarted. PRs port the bot logic into the lead-gen API so every caller benefits + drop the cron filter.

## PR #1: lead-generation #5

URL: https://github.com/cohesive-dev/lead-generation/pull/5
Branch: `feat/port-triage-bot-restart-logic`
Title: "Port triage bot restart-diagnosis logic into auto-restart endpoint"

Files changed:
- NEW `src/services/leads/restart-diagnostics.ts` (~244 lines) — TS port of bot's diagnosis. Exports `diagnoseRestartMethod` returning a discriminated union (`restart` / `escalate` / `post-enrichment`)
- `src/services/leads/jobs.ts` — `autoScheduleRestartLeadGenerationJob` calls diagnosis FIRST. On any throw, falls through to legacy per-platform handlers (no regression risk)
- `src/services/leads/types.ts` — extended `AutoScheduleRestartLeadGenerationJobResult` with optional `escalationReason` + `diagnosisReason` fields

Diagnosis rules ported exactly from bot:
1. BRIGHTDATA detection via no-US-ZIPs heuristic
2. Enrichment-stuck → FROM_ENRICHMENT with `startRow`
3. Filter-wiped escalation → ESCALATE (refuse to restart)
4. Log error pattern → recommended stage (5 patterns: Redis hset, Smartlead upload failure, Prisma timeout, blob missing, mass 0-business DB failure)
   - 4a. Late-stage transient + ≥10k rows → FROM_FILTERING fast-path
5. Default → `job.startStage` with computed startRow

Plus (NEW vs bot): post-enrichment phases routed to legacy handlers (BOUNCEBAN, UPLOADING_LEADS).

One small behavioral diff vs bot: `getContactsFromJob` dedupes by `googleMapsUrl` for BD/COHESIVE/OPENWEBNINJA jobs. So `totalRows` is slightly lower than the bot's raw TSV count → FROM_FILTERING fast-path triggers slightly less often (more conservative, not destructive).

## PR #2: google-extension-cron #7

URL: https://github.com/cohesive-dev/google-extension-cron/pull/7
Branch: `feat/auto-restart-cover-bd-and-escalations`
Title: "auto-restart cron: cover BRIGHTDATA + surface escalations to Slack"

Files changed:
- `src/functions/autoScheduleRestart.ts` — drops `eq('platform', 'cohesive')` filter; reads new `escalationReason` from results and posts to `#smartlead-monitoring` via `sendingSlackMessageViaSmartleadMonitoringBot`

## Recommended merge / deploy order

1. **Merge lead-gen #5 first** — backwards compatible, nothing changes in production behavior because cron filter still excludes BD jobs
2. Watch lead-gen logs for `[autoScheduleRestart] Diagnosis failed for job X, falling back to legacy` — non-zero rate = diagnosis bug, fix before step 3
3. **Pre-deploy SQL check** for cron #7:
   ```sql
   SELECT id, name, "useBrightData", "businessDataSource", status,
          EXTRACT(EPOCH FROM (NOW() - "updatedAt"))/60 AS stale_min
   FROM lead_generation_jobs
   WHERE status = 'running'
     AND "smartleadCampaignId" IS NOT NULL
     AND "createdAt" >= NOW() - INTERVAL '7 days'
     AND "updatedAt" < NOW() - INTERVAL '1 hour'
     AND ("useBrightData" = true OR "businessDataSource" = 'BRIGHTDATA')
   ORDER BY "updatedAt" ASC;
   ```
   Review any rows before letting the cron loose on them
4. **Merge cron #7** — BD jobs flow through, escalations post to Slack
5. After 1-2 weeks of clean operation, optionally remove the legacy fallback in lead-gen #5

## Risk summary

- **Low overall** — fallback wrapper preserves today's behavior on diagnosis bugs
- **Medium on cron #7** — first time BD jobs hit auto-restart. Review SQL output before merging. First few cron ticks post-deploy could surface unexpected behavior
- Optional fields on result type are safe (TypeScript structural typing — existing consumers ignore them)
