---
name: Blocked-ticket sheet sync
description: Keeps the "John Automation Blocked" Google Sheet mirroring Linear - a row per blocked ticket, removed once the ticket is Done. Linear is the source of truth; the sheet is a projection.
type: procedure
originSessionId: 5c26d58d-9916-46d9-8c10-4dacd95d9dbb
---
Script: `scripts/blocked_sheet_sync.py`. Sheet: **John Automation Blocked**,
`1gQWs19UNVsefZC082tOLVX_tmpYEViLGc5ppVHcuTVs`, columns `Ticket | Why is it Blocked`.

## Design

**The sheet is a mirror, never a second source of truth.** Every run recomputes the whole desired
state from Linear and diffs it, so a missed or failed run self-heals on the next one rather than
drifting. Rows are matched on the `COH2-\d+` identifier however the cell is formatted, so a human
reformatting a cell into a hyperlink does not create a duplicate.

## What counts as blocked

A ticket is blocked when its comment history carries `<!-- automation-blocked -->` (written by
`prospect_assignment.py` and `clerk_onboarding.py` when they stop and flag), or one of the legacy
flag headers, **and** the ticket is not in a closed state.

It leaves the sheet when:
* the state reaches **Done**, Canceled or Duplicate, or
* a **later** comment supersedes the flag - currently `created clerk` or `CHECK SCRAPE:`.

Latest comment wins, so a ticket that is flagged, resolved, then flagged again is correctly back on
the sheet. Nothing is inferred from prose: if no script flagged it, it is not blocked.

## Recording a block by hand

`--add COH2-175438 "reason"` posts the flag comment **to Linear**, not to the sheet, so the block
lives where the work lives and the sheet picks it up on the next sync. `--clear COH2-175438` posts a
resolution comment. This keeps the invariant that the sheet is only ever a projection.

## Credentials - the one thing not provisioned

A standalone script cannot use the Claude Google connector, so it needs its own credential. As of
2026-09-28 **none exists on this machine** - no service-account key, no `client_secret.json`, no
`gcloud`. The Python libraries are installed (`google-api-python-client`, `google-auth`,
`google-auth-oauthlib`).

Either works:
* **Service account (preferred for cron):** set `GOOGLE_APPLICATION_CREDENTIALS` to the JSON key path.
* **OAuth desktop:** drop `client_secret.json` beside the script; a token caches as
  `scripts/sheets_token.json` after the first browser consent.

**No sharing step is needed.** Permissions on this file are `{"role":"writer","type":"anyone"}` -
anyone with the link can edit - so any Google identity can write to it. A credential is still
required because the Sheets API needs OAuth for writes; an API key only does public reads.

## Access verified 2026-09-28

* **Read:** yes, via the Drive connector.
* **Edit:** yes. Proven by writing `WRITE-TEST-DELETE-ME` into A2 through the browser as
  john@cohesiveapp.com, confirming "Saved to Drive", then deleting it. The CSV export returned to
  exactly 24 bytes (`Ticket,Why is it Blocked`), so the sheet was left as found.
* **Owner:** john@cohesiveapp.com.

⚠ **The sheet is world-editable by link.** `type: anyone, role: writer` means anyone who has or
guesses the URL can change or delete rows, with no sign-in. If the sheet is ever going to hold
customer names alongside blocking reasons, that link sharing should be tightened to named editors.

Without either, the script still computes the full diff and writes it to
`blocked_sheet_pending.csv` rather than failing - nothing is lost, it just cannot push.

## Usage

```
blocked_sheet_sync.py                      # dry run, show the diff
blocked_sheet_sync.py --apply              # write the sheet, then re-read to verify
blocked_sheet_sync.py --csv out.csv        # desired state only, no Google needed
blocked_sheet_sync.py --add COH2-175438 "Geography ambiguous - no city list in the brief"
blocked_sheet_sync.py --clear COH2-175438
```

Scans tickets assigned to **john** (`email-forward@cohesiveapp.com`) updated in the last 120 days,
paginated. For "always", run it on a schedule once credentials exist, e.g. hourly:

```
0 * * * * cd "/Users/johncarlomorre/Desktop/Clode COHAI" && \
  LINEAR_API_KEY=... GOOGLE_APPLICATION_CREDENTIALS=... \
  /usr/local/bin/python3 scripts/blocked_sheet_sync.py --apply >> /tmp/blocked_sheet.log 2>&1
```

## Verified 2026-09-28

Detection tested against eight synthetic comment histories - all pass: open+flagged on the sheet;
Done, Canceled, `created clerk` and `CHECK SCRAPE:` all remove it; re-flagging after a resolution
puts it back; legacy headers without the marker still detected; never-flagged tickets ignored.
A bug was caught in that pass: `first_line()` returned the flag header instead of the reason for
manually added blocks - fixed, all three comment shapes now yield the real reason.
