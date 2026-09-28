---
name: Prospectr April data order
description: Prospectr is a Cohesive AI data client. The April 2026 order required scrape queries built from xlsx account lists and queued into the cohesive-data localhost server.
type: project
originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---
Prospectr is a data client of Cohesive AI (separate from the Modern Edge "Prospex" whitelabel — easy to confuse the names).

**April 2026 order layout** — `/Users/kevinzhang/Downloads/cohesivedataaprilorder/`:
- `Cleaning accounts /` (note trailing space) — ~95 xlsx files, one per cleaning-services account/territory (e.g. `JanProAtlanta.xlsx`, `CorvusJanitorialCO.xlsx`, `DBSBuildingSolutionsCT.xlsx`).
- `Other Accounts/` — ~27 xlsx files for non-cleaning accounts (e.g. `CertaProCharlotte.xlsx`, `AppellStripingOhio.xlsx`, `FosterFinishes.xlsx`).

**What we built / did:** generated scrape queries from each xlsx and queued them into the `cohesive-data` localhost server (`/Users/kevinzhang/cohesive-data/`), which runs Puppeteer-based Apollo / Google Maps / sales-nav scrapers via the WebScrapingOverlay UI. Output TSVs land in `/Users/kevinzhang/Downloads/Cohesive AI - Data Delivery/<Month>_<Year>/<batch>/` (e.g. `April_2025/41-50/JanProRaleigh_Apr24.tsv`). TSV schema includes `query, businessName, businessUrl, fullName, firstName, lastName, guessedEmail, guessedEmailStatus, email, ...`.

**Why:** recurring monthly data delivery for Prospectr — each xlsx represents a territory/account that needs leads scraped and emailed back as a TSV.

**Workspace for the April run:** `/Users/kevinzhang/Documents/Data logs (April)/`
- `generate.py` — reads xlsxs from `cohesivedataaprilorder/`, picks an industry pool by vertical (cleaning vs painting vs striping vs etc.), subtracts March's 339 industries for returning accounts (via `/tmp/march_industry_registry.json`), caps 10k queries per account, writes `<account>.txt` (semicolon-delimited) to `output_txt/Queued/`, prefixes `BRIGHTDATA_` for non-US or no-ZIP accounts. Also chunks to 7500/file in `output_txt/chunked_7500/`.
- `output_txt/Queued/` — 122 query text files (the actual scrape inputs), e.g. `AppellStripingTwinCities.txt` containing `shopping center in 55001;shopping center in 55003;...`.
- `queue_scrapes.py` — orchestrator: maintains `MAX_CONCURRENT=3` jobs in target org, polls `/jobs?platformOrganizationId=...` every 30s, fires next account via `POST /schedule` when a slot opens. State persisted in `queue_state.json` so it's safe to kill/resume. Logs to `queue_log.txt`. `--status` flag prints progress without firing.
- `auto_restart_stuck.py` — recovery loop: every 3min, finds jobs `status=running` + `updatedAt > 15min` ago, reads TSV blob + last DB log line, decides restart strategy (from beginning, mid-scrape with `startQuery`, or enrichment with `startRow`), POSTs `/schedule-restart`. Imports DB engine from `cohesive-slack-bots/shared/db.py`.
- `restart_in_batches.py`, `restart_dead_cohesive.py` — variants for batch / dead-job restarts.
- `queue_state.json`, `queue_log.txt`, `auto_restart_log.txt`, `restart_log.txt`, `summary.json` — runtime state.

**API target (the actual lead-gen backend, NOT cohesive-data localhost):**
- Repo: `/Users/kevinzhang/Documents/Automation Projects/lead-generation/` (Node + TS, Prisma, Azure Blob, runs on port 4000 locally).
- Prod URL: `https://cohesive-lead-generation-hkdjgqbthtgfe6ah.eastus-01.azurewebsites.net`
- Local URL: `http://localhost:4000`
- Org ID for this client: `cmit7hio511dqrd0tga7gdzsm`
- Endpoints used: `POST /schedule` (queue a job), `POST /schedule-restart` (restart stuck), `GET /jobs?platformOrganizationId=...` (status).
- `/schedule` payload fields: `platformOrganizationId, clientPlatformOrganizationId, jobName, query, queryAction="IGNORE", autoUploadingLeads=False, includeGenericEmails=True, scrapingMode=["standard"], deduplicateConfigs=[], dataSource ("BRIGHTDATA" or "COHESIVE"), multipleContacts=False, excludeOutlook=False`.
- `dataSource=BRIGHTDATA` (filename prefix `BRIGHTDATA_`) for non-US or zip-less accounts; otherwise `COHESIVE`.
- `queue_scrapes.py` fires PROD by default; `auto_restart_stuck.py` fires LOCAL by default (toggle `RESTART_API` between `LOCAL_API`/`PROD_API`).

**How to apply:** when the user references "the Prospectr work" or "the April order", they mean this pipeline. Start by checking the xlsx folder for what's still pending, the cohesive-data server for queued/in-progress jobs, and the Data Delivery folder for what's been produced. Don't confuse with the Modern Edge `Prospex` whitelabel referral work in the cohesive-app repo.

**Xlsx → query construction:**
- Each xlsx has columns: `Job_Title, [Industry,] State, zip_code, City, TitleLevel`. The Other Accounts files include an `Industry` column; Cleaning Accounts files don't (industry is implicitly cleaning/janitorial).
- Queries are built as `<industry/category> in <zip_code>` (e.g. `shopping center in 55001`, `commercial cleaning services in 80001`) and joined with `; ` so a single textarea paste fans out to one search-per-zip on the backend.
- Output TSVs (in `Cohesive AI - Data Delivery/`) have a `query` column that confirms the format — e.g. `AppellStripingTwinCities - April 2026.tsv` rows show `shopping center in 55001`.
- When constructing new queries from an xlsx, use the row's actual zip and pick the right industry phrasing for what the account sells to (cleaning service xlsxs scrape facility/industry buyers; the "Other Accounts" Industry column maps to the buyer category).
