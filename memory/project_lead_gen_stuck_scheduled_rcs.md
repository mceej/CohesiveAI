---
name: Lead-gen "stuck at scheduled" root-cause picture
description: Why lead-gen jobs end up at status='scheduled' forever despite passing their scheduledAt. Cascading failures across /start fire-and-forget, narrow cron window, slot crowding, and Wed/Sat refillCampaigns cadence. Diagnosed from Marj's 2026-05-07 triage batch.
type: project
originSessionId: 8f3c1aea-d0a7-498c-936d-a4e08f17b0d8
---
**Problem class**: lead-gen jobs created via `/refill` end up at `status='scheduled'` forever despite their `scheduledAt` being in the past. Surfaces in the triage UI as rows "queued" for days/weeks. Real customers' campaigns don't get fresh leads.

**Root causes (in order of leverage)**:

1. **`/start` is fire-and-forget without recovery for the pre-`running` window.** `lead-generation/src/index.ts:165-180` calls `startLeadGenerationJobById(jobId)` without await. Returns 200 immediately. The eventual `generateNewLeads` path *does* flip status to `running` early and wraps most pipeline errors as `failed` — so the silent-death surface is narrower than "any uncaught error." Specifically: anything that prevents `startLeadGenerationJobById` from reaching the first `running` write (OOM during init, exception in pre-`running` setup, container restart mid-await) leaves the row at `scheduled` with no log. **Still load-bearing** because that pre-`running` window is unprotected by any other safety net.

2. **The starter cron has a 20-min lower-bound window** (`google-extension-cron/src/functions/checkAndStartLeadGenerationJob.ts:24`): `scheduledAt > now - 20min && scheduledAt < now`. Single missed tick = permanent invisibility to this cron. Combined with (1), one fire-and-forget death + one missed cron tick = forever stuck. **Also: the cron's per-tick loop has no per-job try/catch** — if `startJob`/Slack throws on job N, jobs N+1, N+2... in the same eligible batch are skipped. That's a separate Pattern-A pathway.

3. **`pickStartTimes` silently overloads** (`lead-generation/src/services/leads/refill.ts:18`). Under heavy *pre-existing* recent `running`/`scheduled` load, plus a new burst, assigns bucketIndex 100+, producing `scheduledAt` 10+ days in the future. No cap, no warning, no escalation. Looks like "succeeded" but is a deferred failure. Note: 47 jobs alone don't produce 10-day deferral — that implies substantial pre-existing load was already in the system. The 1h placement / 2h assignment mismatch in the algorithm makes the math non-obvious.

4. **`refillCampaigns.ts` runs only Wed/Sat.** Currently the only thing that rewrites past-due `scheduledAt` forward. Missed cron pickup → 3-4 day wait minimum → another chance, but if it fires fire-and-forget and dies again, another 3-4 days, etc. Compounding. **Side effect to be aware of**: the `scheduledAt` rewrite *resets the age signal* — a job stuck for 5 days looks like a job created 6 hours ago by `scheduledAt`. So watchdogs and UI should age-check on `createdAt`, not `scheduledAt`, or risk hiding the real stuck-time.

5. **No stuck-job watchdog.** Nothing detects `status='scheduled' AND scheduledAt < now - 1h` and alerts.

**Why most jobs work fine despite this**: pure luck on timing + low burst load. When 1-2 jobs are created at once, `pickStartTimes` slots them into bucket 0 (null) or bucket 1 (now+2h), `/start` runs without burst contention, status flips fine. The failure mode only surfaces under heavy concurrent load OR when `startLeadGenerationJobById` hits a deterministic data condition that crashes it.

**Prevention plan (priorities)**:

- **P0** (lead-gen): Top-level try/catch in `startLeadGenerationJobById` + atomic `scheduled→running` row claim. Makes silent deaths impossible. One change closes 80% of the failure surface.
- **P1** (google-extension-cron): Widen eligibility to `scheduledAt <= now`. Needs P0 first to avoid double-starts. **Also wrap each iteration of the eligible-jobs loop in per-job try/catch** so one bad `startJob`/Slack response doesn't abort the rest of the batch — separate Pattern-A pathway that's worth fixing in the same PR.
- **P2** (lead-gen): Cap `pickStartTimes` bucket assignment, fail visibly past N hours.
- **P3** (google-extension-cron): Stuck-job watchdog cron. Age on `createdAt` (not `scheduledAt`) so `refillCampaigns` rewrites can't hide an old stuck row.
- **P4** (cohesive-app): Triage UI distinguishes "queued 5 min" vs "queued 5 days".

**Evidence base**: Marj's 2026-05-07 triage at `/agents/support/cmow3vlnm19ivt30ue384sfwh`. 47 jobs created in 2 minutes (vs 23 expected from her batch — concurrent load from other sources). Result distribution at investigation time (2026-05-13):
- Many jobs: `failed` after running 4-24h later (chain worked end-to-end, but pipeline hit a real error)
- 5 jobs: `scheduled` with `scheduledAt` rewritten by refillCampaigns to 5/12 03:37/05:37 UTC, never picked up since (Pattern A: cron+`/start` losing work)
- 2 jobs: `scheduled` with original `scheduledAt` 5/17 (Pattern B: pickStartTimes overload)
- 3 jobs: `completed` (the lucky bucket-0 path)
