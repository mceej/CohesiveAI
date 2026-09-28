# Access registry — what this machine can reach

Source of truth for every system Claude can touch from this folder, where each
credential lives, and the rules for using them.

Refresh with `python3 scripts/check_access.py` (read-only probes, ~20s).
Never paste a credential value into a chat, a ticket, a commit or a document.

<!-- STATUS:BEGIN -->
**Last verified 2026-09-25 13:48** (`python3 scripts/check_access.py`; Supabase not probed — add `--deep`)

| System | | Detail |
|---|---|---|
| Smartlead public API | ✅ | HTTP 200 |
| Smartlead smart-delivery | ✅ | HTTP 200, 3466b |
| Smartlead internal REST | ❌ | HTTP 401 — needs browser JWT, not on this machine |
| Smartlead Hasura GraphQL | ❌ | HTTP 503 — needs the same JWT |
| Scraping service (/jobs) | ⚠️ | 1204 jobs (completed 258, failed 47, running 90, scheduled 651, uploading_leads 158) · ⚠️ 229 with no whitelistedAreas · unauthenticated, writes not probed |
| Supabase production DB | 🔑 | credential present; not probed (use --deep) |
| ZapMail | ❌ | HTTP 401 — no ZAPMAIL_APP_TOKEN here |
| Linear | ✅ | authenticated as John (email-forward@cohesiveapp.com) |
| GitHub | ✅ | mceej |
| MCP servers (project) | ✅ | lead-vault, linear-john, obsidian-cohai |
| Azure blob (lead files) | ⚠️ | HTTP 200, 105798b — world-readable, no credential |
<!-- STATUS:END -->

---

## Systems

### Smartlead — public API ✅ primary tool
- `https://server.smartlead.ai/api/v1`, auth `?api_key=`
- Key: `memory/reference_smartlead_public_api_key.md` (prefix + suffix, assembled at call time)
- Read and write. Campaigns, leads, sequences, mailboxes, schedules, statistics.
- Deeper reference: `memory/reference_smartlead_*.md`

### Smartlead — smart delivery / spam tests ✅
- `https://smartdelivery.smartlead.ai/api/v1`, same API key
- Placement and spam testing. See `memory/reference_smart_delivery_api.md`

### Smartlead — internal REST ❌ no credential here
- `server.smartlead.ai/api/email-campaigns/...`, needs `SMARTLEAD_INTERNAL_API_TOKEN` (browser JWT)
- Returns 401 "Please login to continue" without it
- **This is what unsticks stalled campaigns** (`re-sync-staled-leads`, `reschedule-failed-leads`,
  `reallocate-mailboxes`). Anyone logged into Smartlead can do it from Campaign → Statistics.
- See `memory/reference_smartlead_internal_token.md`

### Smartlead — Hasura GraphQL ❌ no credential here
- `https://fe-gql.smartlead.ai/v1/graphql`, same JWT. Signature-only validation, so reads
  survive longer than the REST session does.

### Lead-generation (the scraping service) ⚠️ no authentication at all
- `https://cohesive-lead-generation-hkdjgqbthtgfe6ah.eastus-01.azurewebsites.net`
- `GET /jobs` — every job, with status, timestamps and `whitelistedAreas`
- `POST /schedule` — queues a scrape · `POST /schedule-restart` — restarts one
- **Verified 2026-09-25: the write path requires no key.** A restart with a fake ID went
  straight to the database update and failed only on "record not found".
- Recipes: `memory/reference_prospectr_workflow.md`, `memory/reference_lead_gen_restart_recipe.md`,
  `memory/reference_large_scrape.md`

### Azure blob — scraped lead files ⚠️ world-readable
- `https://cohesive.blob.core.windows.net/leads/<azureBlobKey>` (URL-encode the key — they contain spaces)
- No credential needed. Keys come from the unauthenticated `/jobs` response, so the chain
  `/jobs → azureBlobKey → full customer lead list` is open to anyone on the internet.

### Supabase — production database ⚠️ password in plain text
- Session pooler, `aws-0-us-west-1.pooler.supabase.com:5432/postgres`
- Credential sits in `memory/reference_interested_leads_billing_count.md` line 30
- `psql` is installed (Postgres.app). Connection verified 2026-09-25.
- Holds `lead_generation_jobs` — the queue behind the scraping service.
- Production reads may be blocked by the harness safety check; ask before running them.

### Linear ✅
- GraphQL via `LINEAR_API_KEY`, authenticates as **john** (`email-forward@cohesiveapp.com`)
- Also the `linear-john` MCP server. Route all writes through john, never kyle.
- Helper used in sessions: `lc.py` (read / comment / setstatus)

### Google Workspace ✅
- Gmail connector = `support@getcohesiveai.com` (client mail goes out from here)
- Drive connector = `ranniella@cohesiveapp.com` — documents created there are **private until shared**
- Calendar exposes `email-forward@` and `ranniella@`
- Note: the login drafts for whitelabel partners live in `john@cohesiveapp.com`, which is **not** reachable from here.

### Slack ✅ connector — read and post
### Obsidian COHAI vault ✅ `mcp__obsidian-cohai__*` — blocklists, onboarding templates, target industries
### Lead vault ✅ `mcp__lead-vault__*` — 790k+ leads, 379 campaigns. `export_leads` is dry-run by default.
### ZapMail ❌ 401, no `ZAPMAIL_APP_TOKEN` here. Mailbox provisioning is out of reach.
### GitHub ❌ for work purposes — `gh` is authenticated as the personal account `mceej`, 0 orgs, `cohesive-app` 404.

---

## Rules

1. **Never send client-facing email without John's explicit go-ahead.** Draft it, then ask.
2. **Never fire `POST /schedule` or `/schedule-restart` without explicit approval.** It spends
   scraping budget and is visible to customers. Show the payload first.
3. **Set `whitelistedAreas` explicitly on every scrape job.** Jobs with it unset scrape with no
   geographic limit — the root cause behind repeated out-of-area complaints (COH2-177091).
4. **Verify writes by re-reading live.** Write responses lie; the logs have been wrong before.
5. **Never print a credential.** Reference the file path instead.
6. Campaign edits: flat spintax only, no nested groups, guard every merge tag with `{{#if}}`,
   no fabricated physical presence ("drove past", "crew nearby"), no banned filler openers.

## Open security exposures (raise before using)

| # | Exposure | Consequence |
|---|---|---|
| 1 | Scraping service accepts unauthenticated writes | Anyone can queue or restart scrapes on production |
| 2 | Blob storage is world-readable, keys published by `/jobs` | Every customer's scraped lead data is downloadable without a login |
| 3 | Production DB password in a shared memory note | Whoever holds this folder holds the database |
