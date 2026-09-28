---
name: Lead-generation job restart recipe
description: How to restart a stuck lead_generation_jobs row at the correct stage via POST /schedule-restart, with the diagnostic logic for picking stage/args.
type: reference
originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---
When a `lead_generation_jobs` row gets stuck (status=`running` but `updatedAt` hasn't advanced), restart it via `POST /schedule-restart` on the lead-generation API (prod or `localhost:4000`). Reference impl: `/Users/kevinzhang/Documents/Data logs (April)/auto_restart_stuck.py`.

**As of 2026-05-03 the cron's auto-restart calls smart diagnosis** in `lead-generation/src/services/leads/restart-diagnostics.ts` (TS port of the bot's `restart.py:_diagnose_restart_method`). The cron at `google-extension-cron/src/functions/autoScheduleRestart.ts` no longer filters `platform=cohesive` — BD jobs are also picked up and routed through diagnosis, which auto-detects BRIGHTDATA via no-US-ZIPs heuristic. Filter-wiped jobs return `escalationReason` instead of restart args; the cron posts those to Slack via `sendingSlackMessageViaSmartleadMonitoringBot`. On any error inside diagnosis the code falls back to the legacy per-platform handlers — preserving today's behavior on bugs.

**Branch status (2026-05-03):** changes built locally on lead-generation + google-extension-cron, both `tsc --noEmit` clean. NOT yet committed/deployed pending operator confirmation.

**Payload shape:** `{ leadGenerationJobId, dataSource, stage, args? }`
- `dataSource` MUST match how the job was originally fired — `"COHESIVE"` or `"BRIGHTDATA"`. Read `useBrightData` (or `businessDataSource`) from the DB row to choose; mismatched dataSource is the most common silent failure mode.
- `stage` is a human-readable string, NOT an enum value. Two stages used: `"Restart from the beginning"` and `"Restart from enrichment"`.

**Diagnostic signals (pull these for the stuck job):**
1. TSV at `https://cohesive.blob.core.windows.net/leads/<azureBlobKey>` — count rows, find the last unique value in the `query` column, count rows where `email` is non-empty.
2. The `log[]` column on the job row — `log[-1]` indicates phase. `"Executed queries"` = scrape phase done, `"Enriched"` = mid-enrichment.

**Decision tree:**
- `total_rows == 0` → `stage="Restart from the beginning"`, `args={}` (scrape never produced anything).
- `"Enriched"` in last log, OR `rows_with_email > 0` and `"Executed queries"` not in last log → `stage="Restart from enrichment"`, `args={ startRow: rows_with_email }`.
- Mid-scrape (rows exist, pre-enrichment) → `stage="Restart from the beginning"`, `args={ startQuery: last_query }`.
- Fallback → `stage="Restart from the beginning"`, `args={}`.

**Known bug in `auto_restart_stuck.py` (as of April 2026 run):** `fire_restart` hardcodes `"dataSource": "COHESIVE"`, so every BRIGHTDATA job restart fails with `Failed to restart the lead generation process: I…`. Symptom: all `BRIGHTDATA_*` jobs end up in `status=failed` after the auto-restart loop touches them. Fix by selecting dataSource from the job's filename prefix (`BRIGHTDATA_*`) — NOT from `useBrightData` (which can be `False` even on legitimate BD jobs) and NOT from `businessDataSource` (which can be corrupted by prior restarts; see bug below).

**Bug chain that causes BD jobs to thrash forever** (Prospectr April 2026 investigation):
1. `scheduleRestartLeadGenerationJob` at `lead-generation/src/services/leads/jobs.ts:657` unconditionally writes `businessDataSource: dataSource` from the restart payload — silently mutating the DB column. There is no preservation of the original value.
2. The original `auto_restart_stuck.py` hardcoded `dataSource: "COHESIVE"`, so every restart of a BD job flipped the DB column to COHESIVE.
3. Once `businessDataSource=COHESIVE`, `getLeadsFromGoogleMapsHelper` (`enrichment.ts:652`) routes scrapes through the Cohesive Google Maps scraper, which can't process BrightData-format state-code queries (e.g. `architect in WY`) → job fails.
4. Recovery loop catches the failure and restarts again with COHESIVE → eternal cycle.
5. Even after fixing #2, BD jobs can still cycle because `updatedAt` doesn't advance during long `getLeadsFromGoogleMaps` runs (20-30 min between DB writes), so the recovery loop fires a *concurrent* second restart that races the in-flight one → generic `"Invalid argument type"` error.

**Fixes ranked by impact:**
1. Patch `jobs.ts:657` to refuse `businessDataSource` overwrite (or require an explicit override flag).
2. Use `array_length(log)` growth as the liveness signal in `auto_restart_stuck.py`, not just `updatedAt`.
3. Add periodic `updatedAt` heartbeat in the lead-gen worker during the long scrape phase.

**Diagnosing under-enriched "completed" jobs (April 2026 finding):** A job marked `status=completed` can still have an abnormally low email-to-raw-rows ratio. Healthy enrichment hits **25-40% email ratio** (rows_with_email / total_rows). Anything <10% almost certainly means enrichment didn't fully run — common cause is **SERPER rate limit** (Cohesive uses SERPER for guessing emails from business URLs; when rate-limited, large fractions of contacts come back with no email but the job is still finalized as completed).

To fix: fire `stage="Restart from enrichment"` (args={}) — re-runs MillionVerifier + BounceBan against the existing TSV rows, no new scrape cost. Detect candidates via:

```sql
-- per-job email coverage (flag <10% as suspicious)
WITH stats AS (
  SELECT id, name,
    -- you'd compute this from blob, not a SQL aggregate; this is illustrative
    ...
  FROM lead_generation_jobs WHERE status='completed' AND ...
)
```

(In practice, download each blob TSV and compute `rows_with_email / total_rows`.)

**Where to query stuck jobs (Supabase, lead-generation DB):**
```sql
SELECT id, name, "azureBlobKey", log, "useBrightData",
       EXTRACT(EPOCH FROM (NOW() - "updatedAt"))/60 AS stale_min
FROM lead_generation_jobs
WHERE "platformOrganizationId" = :org
  AND status = 'running'
  AND "updatedAt" < NOW() - INTERVAL '15 minutes'
ORDER BY "updatedAt" ASC;
```
DB URL is in `cohesive-slack-bots/environments/.env.dev` as `SUPABASE_DB_URL`.
