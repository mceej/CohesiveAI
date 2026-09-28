# lead-vault

An MCP server that harvests leads out of recently onboarded Smartlead campaigns,
sorts them by **vertical** and **geo**, and exports a filtered slice into another
Smartlead campaign (or a CSV).

The problem it solves: every onboarding scrape produces good leads that only ever
get used by one client's campaign. A "Direct Commercial" campaign in particular is
a grab bag — its leads are really medical centres, gyms, schools, property
managers. This keeps a local, queryable copy so a new client in the same vertical
and metro can be launched off inventory you already paid to scrape.

## Install / wiring

Already registered in `Clode COHAI/.mcp.json` as `lead-vault`. Needs Node ≥ 22
(uses the built-in `node:sqlite`, hence the `--experimental-sqlite` flag).

```bash
cd .mcp-servers/lead-vault
npm install
npm run smoke      # 21-step end-to-end test over real stdio MCP (never writes to Smartlead)
npm run validate   # classifier accuracy probe across 7 live campaigns
node --experimental-sqlite scripts/seed.js       # first-run sync + inventory report
node --experimental-sqlite scripts/reclassify.js # re-parse after taxonomy edits
```

**API key** resolution order:

1. `SMARTLEAD_API_KEY` env var
2. `.smartlead_key` (one line, gitignored) in this directory
3. `Clode COHAI/memory/reference_smartlead_public_api_key.md` — stable prefix +
   the `Suffix as of <date>` value

Option 3 means it keeps working when the key rotates as long as that note is
updated. The key is never echoed into a tool response; errors run through a
redactor.

Storage is a single SQLite file at `data/leads.db` (gitignored, WAL mode).

## Tools

| Tool | What it does |
|---|---|
| `vault_stats` | Totals, vertical + state breakdown, clients held, recent exports. |
| `taxonomy` | The 31 canonical vertical slugs and how many leads sit in each. |
| `list_campaigns` | Campaigns from Smartlead (`source: "smartlead"`, the onboarding feed) or already synced (`source: "vault"`). |
| `sync_campaigns` | Pull leads from recent campaigns into the vault, classifying as it goes. Resumable. |
| `browse_verticals` | Vertical rollup, optionally narrowed by geo. "What inventory do I have?" |
| `browse_geos` | Rollup by state / city / zip, optionally narrowed by vertical. |
| `search_leads` | Count + preview a vertical × geo filter. |
| `export_leads` | Same filter → CSV and/or push into a target campaign. **Dry run by default.** |
| `set_campaign_vertical` | Override a mis-detected campaign vertical; sticky across re-syncs. |
| `reclassify_vault` | Re-run classification over stored leads after editing the taxonomy. |

## Typical run

```
list_campaigns  { source: "smartlead", days: 14 }
sync_campaigns  { days: 14, max_campaigns: 10, max_leads_per_campaign: 1000 }
browse_verticals {}
browse_geos     { level: "state", verticals: ["re_pm"] }
search_leads    { verticals: ["re_pm"], states: ["NY"], require_name: true }
export_leads    { verticals: ["re_pm"], states: ["NY"], target_campaign_id: 123456 }
export_leads    { ..., dry_run: false }        # only this last step writes
```

## How classification works

Two signals feed one taxonomy (`src/classify.js`):

- **Campaign name tail** — `"Charlie's Cleaning Company - RE/PM"` → `re_pm`.
  Names split on a hyphen with whitespace on at least one side (operators write
  ` - `, ` -`, and `- ` interchangeably, so `"CreativeTech IT Services -Real
  Estate Brokerage"` splits correctly while `"Mid-Atlantic"` never does). The last
  segment is the vertical, everything before it is the client — contact parens are
  stripped so `"Client (Jane Tann)"` and `"Client (Bob)"` group together.
- **Per-lead industry** — `custom_fields.informalIndustry` (`"hvac contractor"`,
  `"property management company"`). This **wins** when it resolves, because a
  catch-all campaign's leads span many real industries.

Fallback order: lead industry → company name → campaign vertical → `unclassified`.
Every lead stores which signal was used (`vertical_source`), so you can tell a
confident classification from an inherited one.

Geo comes from Smartlead's `location` string (`"6302 Texaco Dr, Eau Claire, WI
54703"` → city/state/zip), with `custom_fields` city/state/zip as fallback.
Placeholder values (`"--"`, `"N/A"`) are normalised to null rather than stored.

Measured on 768 live leads across 7 campaigns (`npm run validate` →
`scripts/validate_classifier.js`): **0% unclassified**, 90% geo resolved, 77%
classified from the lead-level industry signal.

## Dedupe — the part that matters

Sending a business the same pitch twice from two of your clients is the real risk
here, so `export_leads` stacks several guards:

- Leads already in the **target campaign** are always excluded.
- `exclude_target_client` (**default true**) also drops any lead already touched
  by *any* campaign belonging to the target's client.
- `verify_target_live` (**default true**) fetches the target's current leads
  before computing the diff, so the vault's view can't be stale. Capped by
  `max_verify_leads` (default 5000) — it warns when the cap truncates the check.
- `exclude_contacted` drops leads worked in any sequence anywhere
  (`STARTED/INPROGRESS/COMPLETED/PAUSED/STOPPED/BLOCKED`). Note this is
  aggressive: leads pulled from an ACTIVE campaign are all "contacted", so this
  filter is mainly useful once the vault holds DRAFTED-campaign inventory.
- `exclude_replied` drops anyone who has a reply category anywhere.
- Unsubscribes are excluded unless you pass `exclude_unsubscribed: false`.

`search_leads` and `export_leads` share one filter builder (`buildFilter` in
`src/db.js`), so a dry-run count and the real export can't disagree.

## Limits worth knowing

- Smartlead caps `/leads` pages at **100** (higher `limit` returns HTTP 400) and
  add-leads at **100 per call**. Requests are throttled to ~4/s with retry on
  429/5xx.
- The account has ~4,650 campaigns; `/campaigns` is one ~3 MB unpaginated
  response, cached in-process for 10 minutes.
- Sync is capped per call (`max_campaigns`, `max_leads_per_campaign`) so a tool
  call doesn't run for minutes. It's resumable — call again with the same filter
  and it continues from the stored offset.
- Newly onboarded DRAFTED campaigns are often still empty; a 0-lead sync result
  usually means the scrape hasn't landed yet, not a failure.
