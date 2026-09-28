# Onboarding ticket procedure — authoritative

**Set by John, 2026-09-27.** These are the permanent operating rules for processing onboarding
tickets. They apply automatically to every onboarding ticket, without the user restating them.
Only an explicit higher-priority instruction overrides a rule; a newer instruction that changes one
rule leaves all the others in force. Do not silently drop these between tickets.

**The no-guessing rule outranks completion.** If something needed to finish an action safely is
missing or ambiguous, stop that action, name exactly what is missing, and leave it incomplete.
Finish every other part of the ticket. Never fabricate or infer domains, mailboxes, campaign
numbers, campaign names, verticals, geolocation, client details or campaign settings.

---

## 1 · Source of truth

Read the **whole** onboarding ticket first. The onboarding ticket and **the ticket directly connected
to it** are the primary sources for all client-specific information.

Before acting, confirm you have each of these from those two tickets: client name · client type ·
connected ticket · mailboxes · domains · campaign requirements · verticals · geolocation · campaign
settings · any other stated onboarding requirement.

**Never** pull information from an unrelated ticket, client or campaign.

## 2 · Mailboxes and domains

Attach mailboxes using **only the domains explicitly provided in the connected ticket**.

Do not: use domains from an unrelated ticket · use another client's domains · invent or infer a
domain · substitute a similar-looking domain · reuse domains because a previous onboarding used them.

If the connected ticket has no domain information, **flag it and stop that step**. Do not guess.

### Finding the connected ticket

Linear relations frequently do **not** link it, so search the COH2 team by the client's name. The
mailbox-purchase ticket uses one of these title shapes:

| Shape | Worked example |
|---|---|
| `Purchase mailboxes — <persona>, <client>` | COH2-175494 · Star Summit Services |
| `Purchase mailboxes (N Google + N Outlook) — <client> (<persona>)` | COH2-177215 · True North Craftsmen |
| `Purchase N Outlook and N Gmail (N inboxes) for <persona>, <client>` | COH2-175439 · Star Building Services |

The domains sit in the ticket **description** as a `Zapgmail Google:` / `Zapmail Outlook:` list, and
are restated in the assignment comment with the per-domain usernames.

### Why this rule exists

- **Generic / pre-warmed pool boxes carry a different persona.** The campaign then sends under two
  names and one prospect gets mail from two people.
- **Bases collide between clients.** `tnservices` is True North *Craftsmen*; `tncservices` is True
  North *Cleaning*. Mixing them makes every future persona or fleet lookup return the wrong client.
- **Pool boxes are heavily shared** — some sit on up to 19 campaigns, or across unrelated clients.

If the client's own fleet is still warming up, **say so and ask.** Do not silently launch on generic
boxes, and do not silently swap them out. A branded fleet is usable roughly 14 days after warm-up
starts; boxes with no reputation yet are held at 1 email/day by the nightly limit cron.

### API

`POST /campaigns/{id}/email-accounts` `{"email_account_ids":[…]}` to attach ·
`DELETE` same path and body to detach · then re-read `GET /campaigns/{id}/email-accounts` and confirm
every id landed.

## 3 · Campaign settings — sending schedule

Every campaign created for an onboarding ticket:

| Setting | Value |
|---|---|
| Start time | **07:00** |
| End time | **21:00** |
| Active days | **Sunday, Monday, Tuesday, Wednesday, Thursday** |
| Inactive days | **Friday and Saturday** |
| Timezone | the client's own local zone |

**Smartlead numbers days `0 = Sunday` … `6 = Saturday`, so this is `days: [0, 1, 2, 3, 4]`.**
`[1,2,3,4,5]` is Monday–Friday and is wrong — it is the usual drift, because it looks like the
obvious "weekdays" answer.

Set with `POST /campaigns/{id}/schedule`. There is **no GET** on that path — read the result back
from `GET /campaigns/{id}` (`scheduler_cron_value`). **Never assume an existing campaign's schedule
is correct; verify after configuring.**

Timezones from live accounts: Houston → `America/Chicago` · Bay Area → `America/Los_Angeles` ·
Hamilton County IN → `America/Indiana/Indianapolis` · Mount Pocono PA → `America/New_York`.

Leave `max_leads_per_day` and `follow_up_percentage` alone unless the ticket says otherwise — 300/day
and 50% are the estate norm (sampled 28 active campaigns 2026-09-27), as are 33- and 40-minute gaps.
The Sun–Thu 07:00–21:00 window is the only schedule value that is standardised.

## 4 · Obsidian references

The COHAI vault (`mcp__obsidian-cohai__*`) is an approved reference for onboarding templates, client
information, verticals and related documentation. **Check it before creating any content.**

Folders and notes that matter: `Onboarding Email Template` · `Onboarding Email Template/Whitelabel
Clients` · `Onboarding Email Template/Whitelabel Clients/Redbird Leads Client` · `Target Industries`.

Use the most relevant approved note. Never use an unrelated template or another client's note when
the right reference exists. If a note is empty or missing, **say so explicitly** — an empty note
means "not filled in yet", not "nothing applies".

## 5 · Gmail drafts

Always build the onboarding email from the applicable template in `Onboarding Email Template`. Never
write it from memory when a template exists, and never reconstruct it from a previously sent email.

Use the template as the structural basis · customise for the current client · replace every
client-specific field with this onboarding's values · preserve the template's structure and purpose ·
never carry over another client's information · verify the finished draft before calling it done.

**Create a draft only. Do not send unless explicitly instructed** (this is also hard rule 1 in
`CLAUDE.md`, and it covers whitelabel partners).

Editing a Gmail draft can change its `threadId` and break threading — when a draft must change,
delete it and recreate with `replyToMessageId`.

## 5b · Clerk user creation

The client's platform login is created in Clerk **after** the onboarding draft exists, because
the credentials come out of that draft and nowhere else.

`python3 scripts/clerk_onboarding.py COH2-XXXXXX` — **dry run by default**, `--apply` creates.
Playwright is installed; the script attaches to a Chrome already signed in to Gmail and Clerk, so
start Chrome with `--remote-debugging-port=9222` first.

**The core rule: never create a Clerk user until the username has passed the duplicate check** at
`cohesiveactions.streamlit.app/link_campaigns`. A duplicate, a failed check, an unavailable page or
an ambiguous result all stop the run and flag the ticket. A failed check is never "no duplicate".

**Credentials** come only from this onboarding's Gmail draft — never generated, guessed, modified,
or taken from another client. Both vault templates render them as `- Email:` / `- Password:` under
"Your temporary login is:". If the draft is missing, ambiguous (more than one match), or either
value cannot be read, the run stops and flags. **The draft is never sent.**

**The organization is a navigation step, not a form field.** Clerk's create-user modal has only
Email, Password and two override checkboxes — there is no organization picker, so the user lands in
whichever application you are currently viewing. The script therefore navigates by **app and
instance ID** from `scripts/clerk_partner_orgs.json` and then re-checks the rendered application
name before creating. Two apps are both called `Cohesive AI`; only the ID keeps them apart.

| Partner | Clerk application |
|---|---|
| Cohesive Direct | `Cohesive AI` — the one **without** a logo icon (`app_2jO3S7hp…`) |
| RedBird | `Redbird Leads` |
| Simplex360 | `Simplex360` |
| Workhorse GP | `Work Horse` |
| Local Comets | `Local Comets` |
| House Pro Digital | `House Pro Digital` |
| ModernEdge | **unconfirmed** — see below |

⚠ **ModernEdge is deliberately blocked.** The written spec maps it to an organization spelled
`Propex`. No Clerk application by that spelling exists; the closest is **`Prospex`**. That is a
one-letter difference on a name, which is exactly what rule 6 says never to act on, so the config
carries `needs_confirmation: true` and the script refuses ModernEdge tickets until a human clears
it.

**Duplicate matching is exact, not substring.** The dropdown options read `Org Name (login@email.com)`
and filtering on a bare domain returns every organization on it — four, for `brothersgutters.com`.
The script parses the email out of the parentheses and compares it exactly, case-insensitively.
Treating "an option appeared" as a duplicate would block legitimate onboardings; treating any match
as a miss would create a real duplicate account.

**Passwords never surface.** They are wrapped in a `Secret` that renders as `********` through
`str`, `repr` and f-strings, so leaking one into a console line, a traceback or a Linear comment has
to be deliberate. Nothing is hard-coded.

**Only after** the user is created *and* re-read from the Clerk user list *and* confirmed to be in
the right application does the script comment **`created clerk`** on the ticket. Submission
completing is not success. Anything short of that posts a flag comment explaining the stop instead.

## 6 · New whitelabel clients

When the onboarding is for a **new whitelabel client**, create a note in `Onboarding Email
Template/Whitelabel Clients` using the **Redbird Leads Client** note as the structural and content
basis.

Tailor it to the new client · replace every client-specific field · remove everything specific to
Redbird Leads · keep the relevant sections and formatting · verify before calling it done.

**Never modify or overwrite the original Redbird Leads Client note** — it is a template only, never
the new client's actual information. Never leave Redbird Leads details behind in the new note.

## 7 · Verticals

Take the verticals from the onboarding ticket. Use the vault's `Target Industries` folder to identify
or validate them where applicable.

Explicit onboarding information wins · approved vault information next · never invent a vertical ·
never add an unrelated one · if the vertical information is ambiguous, **flag it rather than guess**.

## 8 · Vertical blocklists

Vertical blocklists exist and are in `Blocklists/`. They are normally used for the commercial
campaign scrape.

Check the applicable blocklist when required · apply **only** the relevant one · never assume a
vertical is blocklisted without supporting information · **never apply a vertical blocklist to
geolocation** · never treat the commercial-scrape blocklist as a geolocation blocklist.

Client-specific exclusions in `Blocklists/Client-Specific Exclusions.md` are **additive** to the
niche blocklist, not a replacement.

## 9 · Geolocation

Geolocation must be exact. **There are no geolocation blocklists.**

Never guess a geolocation · never invent a geographic target · never broaden or narrow the scope
without evidence · use only the geolocation the onboarding ticket supports · verify it before
creating or configuring campaigns · never substitute a nearby or similar place · never derive
geolocation from a vertical blocklist.

If geolocation is missing, ambiguous or conflicting, **do not create the campaign on an assumed
geography — flag it for review.**

## 10 · Campaign creation

Create **only** the campaigns the onboarding ticket requires. Before creating each one, verify:
client · campaign purpose · campaign name · vertical · geolocation · mailbox/domain requirements ·
campaign settings · sending schedule · applicable blocklist requirements.

After creating, verify the final configuration against the onboarding requirements. The schedule is
always **07:00–21:00, Sunday through Thursday only**.

## 10b · Prospect assignments

Each campaign gets its own assignment in the Cohesive prospecting interface. A client has 1-6
campaigns; **nothing carries between them** — areas, verticals and type are re-derived per campaign.

`python3 scripts/prospect_assignment.py --scaffold COH2-XXXXXX`, fill the nulls from the ticket,
then `--run COH2-XXXXXX` (dry run) and `--apply` to submit. **Submit queues a real scrape**, so
`--apply` is deliberate — hard rule 2.

The spec file exists because rule 1 makes the ticket the source of truth and rule 16 forbids
guessing: per-campaign targeting is settled once in a reviewable JSON file rather than inferred from
prose mid-run. Any unfilled field is a hard stop that flags the ticket naming exactly what's missing.

**When the run finishes, the submitted job names go on the onboarding ticket** as a single comment,
in this exact shape:

```
CHECK SCRAPE:
(CJ) campaign one
(CJ) campaign two
```

One comment per ticket, not per campaign. **Only jobs that actually submitted are listed** — a
campaign that stopped and flagged must never appear there, or someone goes looking for a scrape that
was never queued. If nothing submitted, no comment is posted at all.

Fixed rules the script enforces and verifies by reading back:

* Job name is always **`(CJ) <campaign name>`** — never the client name unless it's part of the
  campaign name.
* **`Exclude Outlook emails` is always turned off.** It defaults **on**, so it always needs changing.
* **`Get multiple contacts per company` on only for RE/PM and Move In/Out**, off otherwise.
* **Blocklisted industries only for Commercial** campaigns — client exclusions plus the vault niche
  list, deduplicated, formatted `{industry}; {industry}; {industry}`.
* Whitelisted industries are **only** the current campaign's verticals.
* **Continue is never clicked until the Subtask has populated** after Expand Query.
* Dedup and stored/overridden campaigns are matched on the `Organization — Campaign` option label,
  and a mismatched organization is refused rather than selected.

## 11 · Campaign numbers and names comment

When campaigns are created for the onboarding ticket, post the **campaign numbers and campaign
names** to the onboarding ticket.

Only campaigns newly created during this onboarding. **Nothing else** — no existing campaign numbers
or names, no unrelated campaigns, no verticals, no geolocation, no mailbox information, no other
campaign detail. Numbers and names only.

## 12 · Verticals and geolocation comment

Post the verticals and geolocation as a **separate comment**, never combined with the campaign
numbers and names update. Its only purpose is to document the targeting.

It must contain: the required verticals · the required geolocation.

It must contain **none** of: campaign numbers · campaign names · parentheses · numbered formatting ·
numbers · unrelated information.

Follow the required onboarding comment format exactly.

> Check a drafted comment before posting:
> `python3 scripts/check_onboarding_standard.py --comment-check <file.md>`

## 13 · Required processing sequence

Work in this order, every time.

| Step | Do |
|---|---|
| 1 | **Read the onboarding ticket** in full; identify every piece of required information. |
| 2 | **Read the connected ticket**; determine the approved mailbox domains. No unrelated tickets. |
| 3 | **Check Obsidian** — `Onboarding Email Template`, `Whitelabel Clients`, `Redbird Leads Client`, `Target Industries` — before creating drafts, notes or deciding what applies. |
| 4 | **Determine mailboxes** — only domains explicitly in the connected ticket. Verify before proceeding. |
| 5 | **Determine campaign requirements** — names, verticals, geolocation, mailboxes, settings, blocklists. |
| 6 | **Configure campaigns** — required ones only, schedule 07:00–21:00 Sun–Thu, then verify. |
| 7 | **Create Gmail drafts** from the `Onboarding Email Template` note, customised. Draft only. |
| 7b | **Create the Clerk user** — `scripts/clerk_onboarding.py`. Credentials from that draft, mandatory duplicate check first, correct application verified by ID, user verified after creation, then `created clerk` on the ticket. |
| 7c | **Create the prospect assignments** — `scripts/prospect_assignment.py`, one per campaign, `(CJ) <campaign name>`, Outlook exclusion off, subtask gate respected, then post the `CHECK SCRAPE:` job-name list to the ticket. |
| 8 | **New whitelabel client** — create the note under `Whitelabel Clients` from the Redbird Leads Client basis. |
| 9 | **Update the ticket** — campaign numbers and names first, then the separate verticals/geolocation comment. Never mixed. |
| 10 | **Final verification** — the checklist below. |

## 14 · Final verification checklist

- [ ] Mailboxes use only domains from the connected ticket
- [ ] No unrelated domains were used
- [ ] The correct Obsidian email template was used
- [ ] Required Gmail drafts were created
- [ ] New whitelabel notes were created where applicable
- [ ] The original Redbird Leads Client note was **not** modified
- [ ] Campaigns were created only where required
- [ ] Campaign names are correct
- [ ] Campaign numbers are correct
- [ ] Verticals are correct
- [ ] Geolocation is accurate
- [ ] Applicable vertical blocklists were handled correctly
- [ ] No geolocation blocklist was assumed or applied
- [ ] Sending schedule is 07:00 to 21:00
- [ ] Sending days are Sunday through Thursday only
- [ ] Campaign numbers and names were posted for newly created campaigns only
- [ ] Verticals and geolocation were posted as a separate comment
- [ ] That comment contains no numbers
- [ ] That comment contains no parentheses
- [ ] Duplicate check completed successfully and found no duplicate
- [ ] Clerk user created under the correct application, and re-read to verify
- [ ] `created clerk` posted only after that verification passed
- [ ] No credential appeared in any comment, log or screenshot
- [ ] One prospect assignment per campaign, with no targeting carried between them
- [ ] Every job name follows `(CJ) <campaign name>`
- [ ] `Exclude Outlook emails` off on every assignment
- [ ] Multiple contacts per company on only for RE/PM and Move In/Out
- [ ] Blocklisted industries populated only for Commercial, deduplicated, semicolon format
- [ ] `CHECK SCRAPE:` comment posted with the job names, listing only jobs that submitted
- [ ] No unsupported information was added anywhere

Mechanical checks:
`python3 scripts/check_onboarding_standard.py <campaign_id> … --domains <from connected ticket>`
verifies schedule and mailbox provenance live; `--comment-check <file>` verifies the
verticals/geolocation comment format; `--fix-schedule` writes the correct window.

## 15 · Interaction with the rest of CLAUDE.md

These rules sit on top of, and do not replace, the repo's hard rules — in particular: no
client-facing email without John's go-ahead (including whitelabel partners) · no `POST /schedule` or
`/schedule-restart` without explicit approval · every scrape job needs `whitelistedAreas` set · verify
every write by re-reading live · never print a credential · Linear writes go through **john**.

Onboarding tickets also still get their two post-launch check-back tickets — one at 3 days and one at
1 week after launch, assigned to john.
