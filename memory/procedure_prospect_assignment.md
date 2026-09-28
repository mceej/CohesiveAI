---
name: Cohesive prospect assignments, one per campaign
description: Playwright automation for extension.cohesiveapp.com/agents/prospect. Spec-file driven so per-campaign targeting is resolved in the open, never guessed at runtime. Dry run by default; Submit queues a real scrape.
type: procedure
originSessionId: 5c26d58d-9916-46d9-8c10-4dacd95d9dbb
---
Procedure text is `ONBOARDING.md` §10b. Script `scripts/prospect_assignment.py`, specs in
`campaign_specs/`. DOM facts below were read live on 2026-09-28.

## Why a spec file

Rule 1 makes the onboarding ticket the source of truth; rule 16 says never guess. Parsing
per-campaign verticals, areas and type out of free-text ticket prose is exactly where a guess
creeps in, so that judgement happens once in a reviewable JSON file rather than silently inside a
browser run.

`--scaffold TICKET` pulls campaign names and ids out of the ticket's `| Name | id |` tables and
leaves every targeting field `null`. **Any null is a hard stop** and flags the ticket, naming the
exact missing fields. `--run TICKET` validates then executes. `--apply` submits.

## The flow

`New Assignment` → job type **Google Maps** → `Skip` on "Create a new campaign" → **Generate Task**
modal → tab **Area Search** → `Expand Query` → subtask gate → `Continue` → **Launch Assignment** →
`Submit`.

## Selectors - the app has no test hooks

No `data-testid`, `name` or `id` anywhere. Everything anchors on placeholder and label text, so a
UI copy change breaks the run loudly (rule 16: a missing element is a stop) rather than silently
doing the wrong thing. Re-check these after any front-end release.

| Field | Hook |
|---|---|
| Areas | placeholder `e.g: 'New York, NY; San Francisco, California; Seattle, WA'` |
| Industries | placeholder `e.g: cleaning services; hair salons; restaurants` |
| Subtask (Generate Task) | third `textarea` in the modal, empty placeholder |
| Job name | placeholder `Enter job name...` |
| Subtasks (Launch) | placeholder `Enter your query here...` |
| Linear ticket URL | placeholder `Enter your Linear ticket URL (optional)` |
| Whitelisted areas | placeholder `Enter your whitelisted areas here (optional)` |
| Whitelisted industries | placeholder `Enter your whitelisted industries (optional)` |
| Blocklisted industries | placeholder `Enter your blocklisted industries (optional)` |
| Dropdown search | placeholder `Search...` (the page's own search is `Search assignment...`) |
| Campaign option rows | `label.cursor-pointer`, text `Organization — Campaign Name` |

**The areas field wants `City, ST` semicolon separated** — the same format the global geo rule
already produces, so a geo list can go straight in.

## Toggles are react-toggle, not checkboxes

True state lives in a hidden `input.react-toggle-screenreader-only`; the visible control is the
`.react-toggle` wrapper. Read the hidden input, click the wrapper, then re-read to confirm.

**Defaults on a fresh form:** Include generic emails **ON**, Exclude Outlook emails **ON**,
Auto Upload Leads **ON**, Get multiple contacts per company **OFF**, Deduplicate leads **ON**.

So `Exclude Outlook emails` **always** needs flipping off — it is never already correct. Multiple
contacts is turned on only for `repm` and `movein_moveout`.

**`Outlook: ✅` in the list's Config column means the exclusion is OFF** - i.e. Outlook emails are
allowed, which is what we want. Confirmed empirically 2026-09-28: four assignments were submitted
with `Exclude Outlook emails` verified toggled OFF in the form, and all four render `✅`. An earlier
note here inferred the opposite from the `(Jesper)` vs `(triage)` rows; that inference was wrong.

## Dropdowns

Both campaign dropdowns render **every** campaign - 3,378 checkboxes on the page, unvirtualized - so
searching is mandatory, not optional. Options are `Organization — Campaign Name`; the script splits
on the em dash and **refuses if the organization side does not match** the expected org, which is
what stops another client's similarly named campaign being selected.

## Blocklist rules

Only for `campaign_type == "commercial"`. Client exclusions from the ticket plus the vault niche
note, deduplicated case-insensitively, joined `{a}; {b}; {c}`. Vault notes are read straight off
`~/Documents/Obsidian Vault/COHAI/Blocklists/` - cleaning 28 terms, roofing 46. A `blocklist_niche`
with no note raises rather than returning empty: a missing note is a gap, not "exclude nothing".

## Posting the job names back

When the run finishes, one comment goes on the onboarding ticket:

```
CHECK SCRAPE:
(CJ) campaign one
(CJ) campaign two
```

One comment per ticket, not per campaign, and **only jobs that actually submitted are listed** — a
flagged campaign must not appear or somebody chases a scrape that was never queued. Nothing
submitted means no comment.

Lines are joined with `"  \n"` (two trailing spaces = CommonMark hard break). Linear already treats
a bare newline as a line break so it changes nothing there, but without it a stricter renderer
collapses the whole thing into one run-on line. The trailing spaces are invisible.

## One addition beyond the written spec

The Launch page has an undocumented **`Enter your Linear ticket URL (optional)`** field. The script
fills it with the onboarding ticket URL so every assignment is traceable back to its ticket. Harmless
and reversible; drop the `set_text(..., PH_LINEAR, ...)` line if it is unwanted.

## Safety

`Submit` queues a real scrape, which is hard rule 2 territory. Dry run is the default, `--apply` is
required, and every field is read back and compared before Submit is clicked. Verified 2026-09-28:
an unfilled scaffold refuses and names the missing fields; a filled spec produces the correct
`(CJ) name`, semicolon formats, commercial-only blocklist and per-type contact setting.

## Interactive-driving gotchas, learned the hard way 2026-09-28

These cost a full rebuild of a filled form, and they will bite an unattended run harder.

* **The two campaign pickers are different widgets.** `Campaigns to dedup against` is a `<div>`
  trigger opening a checkbox list (`label.cursor-pointer`, multi-select, `Search...` box).
  `Select campaign whose query will be stored or overriden` is a **`<button>` that is REPLACED by a
  typeahead `<input>` when clicked** - its placeholder is the same string as the button label.
  Options then render as `div.cursor-pointer` holding the bare campaign name, no `—` org prefix.
  Looking for `label.cursor-pointer` there makes a working click look like a dead control.
* **Never `document.body.click()`** to dismiss a dropdown - it silently discards the dedup
  selections while leaving the form looking fine. Click the dropdown's own trigger instead.
* **Never send `Escape`** - it destroys the entire Launch Assignment modal and everything typed.
* **Coordinate frames differ.** The browser tool reported a 1536x784 frame against a 1680x858 CSS
  viewport - a 0.914 factor. `getBoundingClientRect()` values must be scaled before they are
  clickable, or clicks land tens of pixels off.
* React-controlled fields need the native setter plus `input` + `change` events; a plain
  `el.value = x` does not register.

## First live run

2026-09-28, COH2-177214 True North Craftsmen, 4 assignments submitted and confirmed
`uploading_leads`. Subtask sizes 9,987 / 7,225 / 13,193 / 14,697 chars. Dedup matched 4 campaigns
each, org-verified - searching "True North" alone also returns **True North Cleaning**, a different
client, so the org check is load-bearing. `CHECK SCRAPE:` posted with all four job names.
