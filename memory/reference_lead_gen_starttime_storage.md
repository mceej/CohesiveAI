---
name: lead-gen LeadGenerationJob.startTime is epoch-ms stored as TEXT
description: startTime column is a stringified milliseconds-since-epoch, not a timestamp. Manual SQL or DB updates must produce the right shape or downstream Number() parses return NaN and filters silently drop the row.
type: reference
originSessionId: 8f3c1aea-d0a7-498c-936d-a4e08f17b0d8
---
**Storage**: `LeadGenerationJob.startTime` is a Postgres `text` column (per Prisma schema) but the value is always epoch milliseconds as a string, e.g. `"1747076400000"`. Code reads it with `Number(job.startTime)` (see `google-extension-cron/src/functions/checkAndStartLeadGenerationJob.ts:23`, also `refillCampaigns.ts:253`, also `lead-generation/src/services/leads/refill.ts:411`).

**Wrong manual update**:
```sql
UPDATE lead_generation_jobs SET "startTime" = now()::text WHERE id = '...';
```
This produces `"2026-05-12 21:00:00+00"`. `Number(that)` is `NaN`. Filters like `startTime.isBefore(now)` evaluate against an Invalid Date and silently exclude the row. The job appears in queries but is ignored by every cron filter — looks like a deeper bug but is actually a type mismatch.

**Correct manual update**:
```sql
UPDATE lead_generation_jobs
SET "startTime" = floor(extract(epoch from now()) * 1000)::text,
    "updatedAt" = now()
WHERE id IN (...) AND status = 'scheduled';
```

`updatedAt` bump is important when remediating "stuck scheduled" jobs because `checkAndStartLeadGenerationJob` filters `updatedAt >= now() - 72h` before the JS filter runs — if `updatedAt` is older than 72h, the row never reaches the in-memory startTime check.

**How to derive this from code without re-discovering**: look at any consumer doing `Number(job.startTime)`. If the field is treated as a number after parsing, the stored string has to be numeric.

**Related**: the `checkAndStartLeadGenerationJob` cron has a 20-minute window filter (`startTime > now - 20min && startTime < now`) that compounds with the 72h `updatedAt` cap to make "scheduled-but-never-started" jobs effectively unreachable once they miss one tick. Diagnosis context: 8 jobs from Marj's 2026-05-07 triage stuck for 5 days.
