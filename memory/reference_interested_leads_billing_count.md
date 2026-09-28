---
name: interested-leads-billing-count
description: Monthly billing recipe — count TRUE interested leads per customer where the first reply timestamp falls inside the billing window. lead_category_id=1 (current state) alone is insufficient because a lead marked Interested in a prior month would be double-counted; you must filter by first-REPLY date in message-history.
metadata: 
  node_type: memory
  type: reference
  originSessionId: e353d30e-9250-4f5c-95bf-cf7f9ed22406
---

Used to invoice per-response customers monthly. Operator runs this once a month — last execution 2026-04-16 for the Mar 15 → Apr 15 window across the Corporate Cleaning Group sub-orgs.

## The non-obvious bit (why this isn't just `lead_category_id = 1`)

`lead_category_id = 1` is the **current state** of a lead. If a lead was marked Interested in February and you re-pull in April for billing, they'd be counted again. Billing must use **the date of the first REPLY** from that lead's `message-history`, gated to the billing window. This is what makes the count "true" interested leads for the month.

## Recipe (see [ccg_lead_count.py](/Users/kevinzhang/Documents/Automation Projects/ccg_lead_count.py))

1. **Customer → org IDs.** Hardcode `ORG_MAP = {platformOrganizationId: human_name, ...}`. For multi-sub-account customers (CCG had ~19 sub-orgs in April), each sub-org is its own row.
2. **Org IDs → campaign IDs.** Supabase: `SELECT "platformOrganizationId", "campaignId" FROM smart_lead_campaigns WHERE "platformOrganizationId" IN (...)`. Connection string in the script.
3. **Per campaign, fetch interested leads.** `GET /campaigns/{campaign_id}/leads?lead_category_id=1&limit=100&offset=...` (paginate). 100/page.
4. **Per interested lead, fetch message history.** `GET /campaigns/{cid}/leads/{lead_id}/message-history`. Find the first message where `type == "REPLY"` and read `time`.
5. **Window filter.** Keep only leads whose first-reply timestamp ∈ `[WINDOW_START, WINDOW_END 23:59:59]`.
6. **De-dupe by email** across an org's campaigns (a lead in multiple sub-campaigns counts once).
7. **Output:** per-customer count + list of emails → feed into [perf_billing_colab.py](/Users/kevinzhang/Documents/Automation Projects/perf_billing_colab.py) (Stripe invoicing — separate step, takes CSV with `# Total Positive Replies`, `Positive Replies`, `# $40/Response`, `# $20/Response`, `# $30/Response`).

## Constants

- `SMARTLEAD_API = "https://server.smartlead.ai/api/v1"`
- API key in [CLAUDE.md](/Users/kevinzhang/Documents/Automation Projects/CLAUDE.md) (`SMARTLEAD_API_KEY`)
- Supabase: `postgresql://postgres.fmqarxhdczzjapcsulvj:!cohesiveteam1234@aws-0-us-west-1.pooler.supabase.com:5432/postgres`
- Category IDs: `1 = Interested`, `3 = Not Interested` (confirmed in [backend/services/smartlead/campaign.ts](/Users/kevinzhang/Documents/Automation Projects/cohesive-app/backend/services/smartlead/campaign.ts#L179))

## Output → Stripe pipeline

`ccg_lead_count_results.json` (per-org count + emails) → assembled into `perf_billing_<month>.csv` (manual: per-customer rate tiers go into `# $40/Response`, `# $20/Response`, `# $30/Response` columns) → `perf_billing_colab.py` creates Stripe invoices (Colab notebook; secret key embedded).

## Known mistakes from the April 2026 run — fix next time

- **Non-true leads leaked into the Stripe invoice.** The window-filter correctly trimmed the count, but the `Positive Replies` footer column / line items still included leads that didn't pass the first-reply-in-window gate. Result: invoice quantity matched the true count, but the emailed footer listed extra names that shouldn't have been billed.
  - **Fix:** when building `perf_billing_<month>.csv`, source BOTH the `# Total Positive Replies` quantity AND the `Positive Replies` text list from `ccg_lead_count_results.json["<name>"]["leads"]` (already gated). Don't pull the unfiltered list from Smartlead UI / a stale export.
  - **Sanity check before sending:** `count of newline-separated emails in "Positive Replies"` should equal `# Total Positive Replies` row-by-row. Spot-check 2-3 rows manually.

## Two mandatory validation passes before a count is billable

The raw "first-reply-in-window + category 1" count is NOT the billable number. Two filters on top:

1. **Lead-realness review.** Read each counted lead's actual reply text. Exclude auto-replies, OOO, bounces, "unsubscribe", and replies that aren't genuine interest. Genuine = asks for a quote/price, gives address/sqft/frequency, asks a qualifying question, says "yes send info".
2. **Client dispute check via #cohesiveai-support** (see [[support-email-slack-channel]]). Clients forward bad notifications to support@getcohesiveai.com with subjects like `[Cohesive AI Support Request] Not a lead not a real response` or `... We dont do art galleries`. **A counted lead the client disputed must be excluded from billing**, even if the reply text looks real. This is the filter that the April run missed.

### Slack access mechanics (verified 2026-05-17)
- Bot token: `SLACK_BOT_TOKEN` in `/Users/kevinzhang/Documents/Automation Projects/cohesive-slack-bots/environments/.env.dev`
- `#cohesiveai-support` channel ID: `C098UKRDWUE` (public). Bot may be `not_in_channel` — call `conversations.join` first (public, bot has the scope).
- Each support email posts as a "New Support Email" message with `*From:*`, `*Email:*`, `*Subject:*`; replies thread under it. Keyword-filter on customer name + each counted lead's email/domain. Disputes can land *after* the billing window closes — scan from window start through present.

### Worked example — Impeccable Cleaning, Apr 16 → May 15 2026 (test run 2026-05-17)
- Org `cm3qi47wn00cmfdzlzhiose2p`, campaigns `1962848` + `945794`. Notify email `impeccacleaning@gmail.com`.
- Raw in-window category-1 first-reply count: **3** — `rodney@art-bridge.org` (5/14), `paul@adsomo.co` (4/29), `zach@slatecafe.com` (4/22).
- `michael@hawkeco.com` excluded correctly: first reply 2026-03-08 (pre-window). Confirms the first-reply gate works.
- Support check: client emailed 2026-05-14 "We dont do art galleries" re `rodney@art-bridge.org` → **exclude**. (Also a 2026-05-13 "not a real response" complaint about a *different* lead not in the window count, and pre-window April complaints about pet-store/groomer/vet industries.)
- **Billable: 2** (paul, zach). The support pass changed 3 → 2.

### Recurring exclusion patterns (seen across customers)
- **Realness fails:** replies like "We don't fully understand your message, could you please clarify?" / "what is this?" — confused, not genuine interest. The categorizer marks them category-1 but they're not billable. Auto-replies/OOO/bounces likewise.
- **Client industry-exclusion support emails** (subjects: "Wrong lead", "Another invalid lead", "do not pass these through: …") list whole categories the client won't service (junk removal, pet/groomer/vet, art galleries, other cleaning companies). Map each counted lead's business against these lists — a counted lead in an excluded industry is NOT billable even if the reply is genuine and engaged. These lists are often truncated in the Slack mirror; the category keywords are still enough to match.
- Sun Pristine Maids Apr 16→May 15 2026 (test run 2026-05-17): raw 4 → billable **2**. Excluded `dreamteamjunkremoval@hotmail.com` (client excluded junk-removal cos, support 2026-04-16) and `info@michiehouse.com` ("don't understand your message" — not real interest). Billed `mark@javamadness.com`, `studio22pilatesri@gmail.com`.

### Geo-outlier pass (adopted 2026-05-17)
Smartlead lead object carries `location` (full address) and `custom_fields.informalAddress` (city) — already populated by the scraper, no geocoding needed for obvious cases. Per customer, the service-area = the dominant city cluster of their own in-window leads. Flag (don't auto-drop) any counted lead whose city is a different metro/region; operator confirms. Caught `info@goldenstatefloors.com` (Anaheim) for Got Mess We Clean (Bay-Area-only) — 7/8 leads were Oakland/Berkeley/Hayward, 1 Anaheim. Blank location → human glance, not auto-exclude.

### Resumable runner (built 2026-05-17 — operator has flaky data, crashes mid-run)
Durable state dir: `Automation Projects/perf_billing_may2026_state/` (NOT /tmp — survives drops):
- `perf_billing_run.py` — phases: `resolve` (roster→org/campaigns via Supabase, cached to `roster_resolved.json`), `count [Name...]` (resumable pull+count), `status`. Every Smartlead call cached to disk the instant it succeeds: `cache/leads/<campaign>.json` (category-1 list) + `cache/history/<campaign>__<leadid>.json` (per-lead message-history — the key anti-loss layer; hundreds of flaky calls). Checkpoints `progress.json` per-customer AND per-campaign. Crash → just rerun: done customers `[skip]`, cached calls reused, zero re-pull. `atomic_write` (tmpfile+os.replace) so a kill mid-write can't corrupt state.
- `cache/history/` is the expensive asset — never delete it; it makes re-runs free.
- `decisions.json` — `email → [verdict, reason_code, reason_detail]`; absent = BILL/real_in_area. The realness/dispute/geo reasoning lives here, decoupled from the pull.
- `perf_billing_build_ledger.py` — builds `perf_billing_may2026_ledger.json` from counted/ + decisions.json + per-customer tier (rate $20/$30). Rule change = edit `decisions.json`, rerun this; never touches Smartlead.
- `counted/<slug>.json` — per-customer in-window candidate set (the resumable unit).
- Migrated the first 4 customers (Impeccable/Sun Pristine/Got Mess/Liberty) into this state; status: 4 done / 36 pending; running total raw 18 → billable 11 → $220 (all $20 tier so far).

### Durable ledger (required)
Every run writes `Automation Projects/perf_billing_<month>_ledger.json` (this cycle = `perf_billing_may2026_ledger.json`, covering Apr 16→May 15; note naming lags one month like `perf_billing_apr2026.csv` covered Mar 15→Apr 15). One row per raw in-window lead: email, name, company, campaign, first_reply, city, location, reply_text, `verdict` (BILL/EXCLUDE), `reason_code`, `reason_detail`, `flagged`. Build script: `/tmp/build_billing_ledger.py`. **Rule changes re-filter this JSON — never re-pull Smartlead or recompute.**

### 2026-05-17 test-run results (3 customers, Apr 16→May 15)
- Impeccable Cleaning: raw 3 → **2** (excl rodney@art-bridge.org: client_dispute art gallery)
- Sun Pristine Maids: raw 4 → **2** (excl dreamteamjunkremoval: client_dispute junk-removal; info@michiehouse.com: not_real_confused)
- Got Mess We Clean: raw 8 → **5** (excl info@goldenstatefloors.com: geo Anaheim; sales.carbusters: not_real_mismatched; scott@fentonscreamery.com: not_real_confused. w2cocky@gmail.com "Sure" → BILLED per new rule)
- Cumulative: raw 15 → billable 9.

Related: [[billing-two-pass-gate]] for the operator-confirmed gate rules. [[reply-rate-is-the-signal]] for the diagnostic counting convention (any reply, not just interested) — billing uses a stricter definition. [[support-email-slack-channel]] for the dispute-check source. [[smartlead-public-api-key]] — the public key rotates; 401 mid-run means get a fresh suffix.
