---
name: Prospectr monthly data delivery — end-to-end workflow & lessons learned
description: How the Prospectr/Cohesive AI monthly data order pipeline works from xlsx inputs to deduped CSV deliverables, plus key learnings from the April 2026 run (18 EXTRA rounds, BD/whitelist tactics, yield-decay patterns, common bugs).
type: reference
originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---
## Pipeline overview (monthly cadence)

1. **Inputs:** Per-account xlsx files in `/Users/kevinzhang/Downloads/cohesive<month>order/{Cleaning accounts /, Other Accounts/}` — each xlsx has `Job_Title, [Industry,] State, zip_code, City, TitleLevel`. ~120 accounts/month.
2. **Query generation:** `Documents/Data logs (<Month>)/generate.py` reads each xlsx, picks an industry pool by vertical (cleaning vs painting vs striping etc.), subtracts prior-month industries for returning accounts, caps 10K queries/account, writes `<account>.txt` (`;`-delimited) to `output_txt/Queued/`. BRIGHTDATA prefix for non-US or no-ZIP accounts.
3. **Orchestration:** `queue_scrapes.py` fires `POST /schedule` against the lead-generation API (PROD: `cohesive-lead-generation-hkdjgqbthtgfe6ah.eastus-01.azurewebsites.net`). Maintains `MAX_CONCURRENT=3`, polls `/jobs?platformOrganizationId=<org>` every 30s. Org for Prospectr: `cmit7hio511dqrd0tga7gdzsm` ("A&E Glow (Now Prospectr)").
4. **Per-job lifecycle:** `scheduled` → `running` (scrape phase) → `running_bounceban` (email validation) → `completed`. Output TSV stored in Azure Blob `cohesive.blob.core.windows.net/leads/<azureBlobKey>`.
5. **Recovery:** `auto_restart_stuck.py` monitors stuck/failed jobs, restarts via `POST /schedule-restart`. See restart recipe memory.
6. **Dedupe & cleanup:** Once jobs complete, dedupe TSVs against historical (`combined_deduped.csv`), cross-account dedupe (smallest-first), filter competitors (informalIndustry contains 'cleaning'/'janitorial'/'cleaner'), within-file dedupe, then convert to CSV per cleanup procedure memory.

## /schedule payload anatomy

```json
{
  "platformOrganizationId": "<org>",
  "clientPlatformOrganizationId": "<org>",
  "jobName": "<account> - <Month> 2026",
  "query": "industry in 12345;industry in 12346;...",
  "queryAction": "IGNORE",
  "autoUploadingLeads": false,
  "includeGenericEmails": true,
  "scrapingMode": ["standard"],
  "deduplicateConfigs": [],
  "dataSource": "BRIGHTDATA" | "COHESIVE",
  "multipleContacts": false,
  "excludeOutlook": false,
  "whitelistedAreas": "12345;12346;..."   // optional but important — see below
}
```

## Iterative "fill-to-1K" rounds (April 2026 = EXTRA1–18)

When some accounts come back under the per-account email floor (typically 1K), fire additional `EXTRAN` scrape jobs (`<account> EXTRAN - <Month> 2026`). Each round adds new emails after dedupe. **Yields decay sharply each round** as the running log fills up:

| Round | Yield (emails per query) | Note |
|---|---|---|
| EXTRA1 | ~0.9/q | Initial fill, lots of new ground |
| EXTRA2 | ~0.30/q | After cross-account dedupe applied |
| EXTRA3 | ~0.21/q | More duplicates |
| EXTRA4 | ~0.23/q | Stable |
| EXTRA5 | **~0.08/q** | Pool exhausted for that account's geo |
| EXTRA6+ | ~0.05–0.15/q | Switch tactics (BD, cities, fresh pools) |

When yields crash, mix in tactics — don't just keep grinding the same approach.

## Tactical levers (when standard COHESIVE+ZIP scrapes plateau)

1. **Switch to BrightData** (`dataSource=BRIGHTDATA`). Different proxy IPs surface businesses Cohesive's scraper missed. Worth ~2-3x yield bump on a stale account. Org needs `BRIGHTDATA` in `availableDataSources`.
2. **City queries instead of ZIPs.** `<industry> in <city>, <state>` — broader radius, ~2-5x more businesses per query. **Combine with `whitelistedAreas`** (`;`-delimited zip list) so the post-scrape LLM filter (`testGeography` in `utils.ts` — uses gpt-4o-mini) drops out-of-area businesses. Without the whitelist, BD/city queries yield mostly out-of-territory leads.
3. **Fresh industry pools.** Track `EXTRA1-N` industries per-account; pick from pool that excludes already-used. Categories that work late: niche food (vietnamese/ethiopian/lebanese), specialty trades (plumber/electrician/HVAC), niche health (orthopedic/cardiology/oral surgeon), beauty (nail salon/brow bar/lash bar), recreation (paintball/climbing gym/pickleball), pet services, financial specialty (mortgage broker/wealth management).
4. **Split big jobs.** Jobs with >1500-query payloads sometimes hit `Invalid argument type` on Prisma update. Split into N sub-jobs of ~300-500 queries each (`<account> EXTRAN_1 - <Month> 2026`, `_2`, etc.).
5. **Fire fresh `/schedule` instead of `/schedule-restart`** when a job repeatedly fails restart. Sometimes the existing job state is corrupted; a new one bypasses it.

## Known bugs / sharp edges

- **`businessDataSource` silent overwrite** (`lead-generation/src/services/leads/jobs.ts:657`): `/schedule-restart` writes `businessDataSource: dataSource` from the payload unconditionally. Original `auto_restart_stuck.py` hardcoded `"COHESIVE"`, so every restart of a BD job flipped its data source. Symptom: BD jobs fail in scrape phase with `searchGoogleMapsBusinessesUsingCategoryAndZipCode` not handling state-code queries. Fix: pick dataSource from filename prefix (`BRIGHTDATA_*`), not from `useBrightData` (often False) or `businessDataSource` (corruptable).
- **0-byte blob after re-restart-with-startQuery**: When `Restart from the beginning` with `args.startQuery` is fired AFTER a job already completed, `getLeadsFromGoogleMapsHelper` loads the existing TSV, finds 0 new businesses past `startQuery`, and `uploadLeads` overwrites the blob with a stale/empty in-memory list. Fix: re-fire `Restart from the beginning` with `args={}` (no startQuery) — re-scrapes fresh.
- **`Invalid argument type` on /schedule-restart**: Generic Prisma error. Causes: large query payloads (>1500q), concurrent restart attempts racing in-flight execution, transient DB issues. Workarounds: split into smaller sub-jobs, fire fresh `/schedule` instead, retry once with same args.
- **`updatedAt` doesn't advance during long scrape phase**: Jobs in `running` can go silent for 20-30min during `getLeadsFromGoogleMaps`. Old `auto_restart_stuck.py` triggered on `updatedAt > 15min` → false positives. Fix: also check `array_length(log)` growth; treat job as actually-stuck only if log hasn't grown either.
- **CRLF in TSV blobs**: Output TSVs from the lead-gen worker are CRLF. `data.split('\n')` leaves `\r` at the end of each line — header.index('informalIndustry') returns -1 because actual column is `informalIndustry\r`. Always `data.splitlines()` or `.rstrip('\r')` before column lookups.

## Filename conventions

- Scrape job name: `<Account> - <Month> <Year>` (or `BRIGHTDATA_<Account> - <Month> <Year>` for BD-orchestrator-flagged accounts).
- EXTRA round name: `<Account> EXTRA<N> - <Month> <Year>` (or `EXTRA<N>_BD`, `EXTRA<N>_<sub>`).
- Final delivery file: `<Account>.csv` — matches the original xlsx filename. **Drop the `BRIGHTDATA_` prefix on delivery.** Kevin's clients receive `AssuredDentalLab.csv`, not `BRIGHTDATA_AssuredDentalLab.csv`.

## Cross-account dedupe (smallest-first)

After all per-account dedupes, run a global pass: process accounts in ascending order of size; each account claims emails it scraped that no smaller account already claimed; larger accounts forfeit duplicates. **Why smallest-first:** small territories are the most fragile — without priority, they lose all their popular emails to bigger accounts. Each email ends up assigned to exactly one account.

## Running log

`/Users/kevinzhang/Downloads/Cohesive AI - Data Delivery/combined_deduped.csv` is the cumulative "have we delivered this email before" master. Format: single `email` column, one row per unique. Update at end of each monthly run by unioning new month's emails. Backed up to `combined_deduped_pre_<month>_backup.csv` before overwrite.

## Verification checklist before delivery

```python
import csv, glob
EXPECTED_COLS = ['businessAddress','businessDescription','businessSummary','businessName',
    'businessUrl','businessIndustry','businessRating','businessReviewCount','businessPhone',
    'googleMapsUrl','fullName','firstName','lastName','emailType','email',
    'informalAddress','informalIndustry']
for fp in sorted(glob.glob('<delivery_csv_dir>/*.csv')):
    with open(fp) as f:
        rdr = csv.DictReader(f)
        assert rdr.fieldnames == EXPECTED_COLS, f"{fp}: bad header"
        for row in rdr:
            email = (row.get('email') or '').strip()
            assert email and '@' in email, f"{fp}: bad email row"
```

All accounts ≥1K? `wc -l <delivery_dir>/*.csv | sort -n` and check minimum.
