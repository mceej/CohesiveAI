---
name: Large scrape mechanism (QueryAction.IGNORE)
description: Operator-vocab "large scrape" / "big list" / "do nothing" maps to /schedule with queryAction=IGNORE. Bypasses chunking and runs the entire query string in one job.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Operators say "**large scrape**" / "**big list**" / "**run everything**" / "click '**do nothing**'" when they want a one-shot high-volume scrape that bypasses the normal chunked refill cadence.

**Mechanism:** `POST /schedule` on lead-generation API with `queryAction: "IGNORE"`.

**The three QueryAction values** (`lead-generation/src/services/leads/types.ts:4`):
- `OVERRIDE` — replaces the saved query in `lead_generation_queries`, then runs **first chunk** only. Subsequent refills work through the rest.
- `APPEND` — adds to saved query, then runs **first chunk** only.
- `IGNORE` — **does NOT touch saved query**, runs the **`query` parameter as-is** (full string, no chunking).

**The chunking gate** (`lead-generation/src/services/leads/jobs.ts:247`):
```ts
if (smartleadCampaignId && queryAction !== QueryAction.IGNORE) {
  // CHUNKS via storeQueryStringAndExtractFirstBatchOfQueries
  queryInput = firstBatchQuery;   // first chunk only
}
// else: queryInput = query (the FULL string)
```

**What this means in practice:**
- A 41760-entry query with `OVERRIDE` runs maybe ~500 entries on the first pass; refills work through the rest over days/weeks.
- The same query with `IGNORE` runs all 41760 entries in one job. Much higher volume per call, much higher Azure / BrightData cost.

**Bot status (as of 2026-05-03):** the bot has NEVER invoked `IGNORE`. ADJUST_TARGETING uses `OVERRIDE`; service-area expand uses `APPEND`. Adding "large scrape" as a capability requires a new code path.

**Where `query` comes from for a large scrape:**
- **Default: reuse the campaign's existing saved query** (read from `lead_generation_queries.queryUrl` Azure blob, pass as-is). This is "run everything we have."
- Rare: generate a fresh broader query (same `_generate_query_string` flow as ADJUST_TARGETING radius regen). This is "expand and run everything."

**dataSource: `BRIGHTDATA`** (confirmed default). It's expensive — that's exactly why operator only recommends large scrapes when truly out of leads. Triage skill should treat large scrape as a **high-cost recommendation** that requires more evidence than other suggestions: never propose unless the inbox/filter/recent-action guards all pass AND the lead-pool exhaustion signal is unambiguous. When in doubt, propose ADJUST_TARGETING or inbox provisioning first (both cheap).

**Triage trigger heuristics (when to recommend a large scrape):**
The operator's gut signal is "truly out of leads." Mechanically:
- Smartlead `status=STARTED` count is low (campaign has nearly cycled through its lead pool)
- Recent refills aren't adding much (delta in last N days is small — refill scope exhausted)
- Customer is sending at full inbox capacity (demand > supply)

Don't recommend a large scrape if:
- Inbox health is bad (sending capacity is the bottleneck, not lead supply — recommend reconnect / provision instead)
- Filter state is suspect (more leads at the same bad targeting won't help — recommend ADJUST_TARGETING first)
- Campaign was JUST scheduled with OVERRIDE/APPEND (refill chunks haven't worked through yet)

**Linear ticket vocabulary that maps to "large scrape":**
- "run a big list" (Allora SAC tickets — COH2-167728, COH2-168204)
- "do a really big scrape for them" (Jan Pro NorCal — COH2-167962)
- "scrape a big list so we can send more new emails" (eMaids SD — COH2-167340)
- "click 'do nothing' so all queries are going to be run" (True Colors — COH2-168130)
- "massive scrape query like we did for First Choice" (Allora SAC — COH2-167728)

**Pairing:** large scrapes often pair with provisioning more inboxes (Jan Pro example) — more leads + more sender capacity. Triage should propose both when sending is at-cap AND lead pool is exhausted.
