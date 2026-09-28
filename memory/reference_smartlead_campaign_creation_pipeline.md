---
name: Smartlead campaign creation pipeline (4-step API recipe)
description: Complete API sequence for creating a new Smartlead campaign from scratch. Covers create → schedule → attach inboxes → save sequences, plus paginated inbox search and the DRAFTED-vs-PAUSED distinction.
type: reference
originSessionId: 3a74b985-9a40-4b4e-be68-6107d4331e2e
---
When operator asks to create a Smartlead campaign, this is the working 4-step recipe. Cohesive does NOT use `client_id` in Smartlead — always pass `null` or omit.

## Step 1: Create campaign
```
POST /campaigns/create?api_key=...
{ "name": "<Customer> - <Vertical>", "client_id": null }
```
Returns `{ ok, id, name, created_at }`. The new campaign starts in status `DRAFTED`.

**`DRAFTED` ≠ `PAUSED`:**
- `DRAFTED` = never started; default for newly created campaigns. Safe — won't send.
- `PAUSED` = was active, then paused. Resumes on `ACTIVE`.
- Both block sending. For new campaigns, `DRAFTED` is fine; no need to explicitly set `PAUSED`.

## Step 2: Set schedule
```
POST /campaigns/{id}/schedule?api_key=...
{
  "timezone": "America/Chicago",            // Customer's TZ
  "days_of_the_week": [1,2,3,4,5],         // Mon-Fri (0=Sun, 6=Sat)
  "start_hour": "09:00", "end_hour": "17:00",
  "min_time_btw_emails": 10,
  "max_new_leads_per_day": 30
}
```

## Step 3: Attach inboxes
```
POST /campaigns/{id}/email-accounts?api_key=...
{ "email_account_ids": [...], "auto_adjust_warmup": false }
```

**Finding customer inboxes** — `?username=foo` filter is unreliable. Paginate through all accounts and filter client-side on `from_email`:
```python
for offset in range(0, MAX, 100):
    r = requests.get(f"{BASE}/email-accounts/", params={"api_key": KEY, "offset": offset, "limit": 100})
    accounts = r.json()
    if not accounts: break
    matches.extend(a for a in accounts if "<customer>" in a.get("from_email","").lower())
```
A Cohesive customer typically has 18 inboxes (6 lookalike domains × 3 personas — see ZapMail provisioning memory).

**Partial-attach pattern** — when attaching a subset (e.g. ~2/3) of available inboxes, distribute evenly across domains for balanced sender rotation. For 18 inboxes across 6 domains, pick 2 per domain = 12 total.

## Step 4: Save sequences
```
POST /campaigns/{id}/sequences?api_key=...
{ "sequences": [
    { "seq_number": 1, "seq_delay_details": {"delay_in_days": 1},
      "seq_variants": [
        { "subject": "...", "email_body": "<div>...</div>", "variant_label": "A" },
        { "subject": "...", "email_body": "<div>...</div>", "variant_label": "B" }
      ]
    },
    { "seq_number": 2, "seq_delay_details": {"delay_in_days": 4},
      "subject": "",                          // blank subject = same-thread bump
      "email_body": "<div>...</div>"          // step without variants uses top-level subject/email_body
    }
] }
```

**Updating existing sequences** — fetch via `GET /campaigns/{id}/sequences` first to get `id` for each step and each `sequence_variants[].id`. Pass these IDs in the POST payload to update in place rather than create duplicates. Without IDs, Smartlead creates new rows alongside existing ones.

## Required body conventions (see related memories)
- Every body must wrap greeting in `{{#if emailType '==' "personal"}}...{{/if}}` conditional — see `feedback_smartlead_emailtype_conditional.md`.
- No spintax option may end with a `{{merge_tag}}` — see `reference_smartlead_spintax_quirks.md`.
- Drop preamble phrases ("quick question", "wanted to reach out") — see `feedback_email_copy_no_preamble.md`.

## Verification
```
GET /campaigns/{id}                    # status, name
GET /campaigns/{id}/sequences          # confirm steps + variant counts
GET /campaigns/{id}/email-accounts     # confirm attached inbox count
```

**Tested:** 2026-05-03 building campaign 3275146 (Bryan Keith Music - Religious Institutions). 4-step pipeline + partial-attach pattern worked first try after fixing spintax/conditional issues separately.
