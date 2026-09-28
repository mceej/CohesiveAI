# Cohesive AI ops — project context

Loaded automatically in every session in this folder. Keep it short; detail lives in the
files it points to.

## Read these before acting

| When | Read |
|---|---|
| Any session, before using a system | **`ACCESS.md`** — what's reachable, where each credential lives, the rules |
| Scraping or onboarding ticket | The **Obsidian COHAI vault** (`mcp__obsidian-cohai__*`) — blocklists, onboarding templates, target industries. Check it every time; the notes change. |
| Building or editing campaigns | `memory/reference_smartlead_*.md`, and `memory/reference_campaign_templates_by_niche.md` for the base template |
| **Any onboarding ticket** | **`ONBOARDING.md`** — the authoritative 10-step procedure and final-verification checklist. Read it before touching the ticket, every time. |
| Anything unfamiliar | `memory/MEMORY.md` — index of 90+ notes |

## What this account can reach

**Working:** Smartlead public API + smart-delivery · the scraping service (`/jobs`) · Azure blob
lead files · Linear as **john** (`email-forward@cohesiveapp.com`) · Gmail as
`support@getcohesiveai.com` · Drive as `ranniella@` · Calendar · Slack · Obsidian vault ·
lead-vault MCP (790k leads) · Supabase production DB (credential in a memory note).

**Not reachable:** Smartlead internal REST and Hasura (need a browser JWT) · ZapMail (no token) ·
the `cohesive-app` GitHub repo (`gh` is a personal account).

Run `python3 scripts/check_access.py` to re-verify and refresh `ACCESS.md`. Do it when something
fails unexpectedly, or when the timestamp there is more than a week old.

## Hard rules

1. **No client-facing email without John's explicit go-ahead.** Draft it, then ask. This includes
   whitelabel partners (RedBird, ModernEdge, Simplex360, Workhorse GP).
2. **No `POST /schedule` or `/schedule-restart` without explicit approval.** Real money, visible to
   customers. Show the payload first.
3. **Every scrape job needs `whitelistedAreas` set.** Unset means no geographic limit — the cause of
   repeated out-of-area complaints (COH2-177091). 229 of 1,204 live jobs currently have it unset.
4. **Verify every write by re-reading live.** Write responses and logs have both been wrong before.
5. **Never print a credential** in chat, a ticket, a commit or a document — reference the path.
6. **Linear writes go through john**, never kyle.
7. **Onboarding tickets follow `ONBOARDING.md`** — the full procedure, in order, with its
   final-verification checklist. It applies automatically; the user never has to restate it. The three
   things most often got wrong:
   - **Mailboxes: only the domains in the connected purchase ticket.** Never generic/pre-warmed pool
     boxes, never another client's fleet (`tnservices` = True North Craftsmen, `tncservices` = True
     North Cleaning — different clients).
   - **Schedule: Sun–Thu, 07:00–21:00, client's local tz** → Smartlead `days: [0,1,2,3,4]` (`0`=Sun).
     `[1,2,3,4,5]` is Mon–Fri and is wrong. Verify after writing; there is no GET on `/schedule`.
   - **Two separate ticket comments:** campaign numbers + names in one (nothing else), verticals +
     geolocation in another — and that one carries **no numbers and no parentheses**.
8. **Never guess on an onboarding ticket.** Domains, mailboxes, campaign numbers/names, verticals,
   geolocation, client details, settings — if the ticket or its connected ticket doesn't say, stop
   that action, name what's missing, finish everything else. There are **no geolocation blocklists**;
   a vertical blocklist must never be used to decide geography.

9. **Billing and Stripe go to Marj.** When a ticket I'm handling turns out to involve billing or
   Stripe, that part is not mine to action — it splits out to a new COH2 ticket assigned to
   **marjorie@cohesiveapp.com**, who coordinates billing with Kevin and owns the **Stripe Action
   Tracker**. Precedent: COH2-177920 — *"This is about billing, so please assign it to Marj because
   she's already coordinating with Kevin."* The rest of the source ticket stays where it is.
   Run `python3 scripts/billing_escalation.py <ticket…>` — dry run by default, `--apply` to create.
   It links the two tickets both ways and leaves a pointer comment on the source.

10. **Clerk users: duplicate check first, always.** The Clerk stage of onboarding runs through
    `scripts/clerk_onboarding.py` (`ONBOARDING.md` §5b). Credentials come only from that ticket's own
    Gmail draft — never generated, never logged, draft never sent. **Never create a Clerk user until
    the username has passed the duplicate check** at `cohesiveactions.streamlit.app/link_campaigns`;
    a duplicate, a failed check, an unavailable page or an ambiguous result all stop and flag the
    ticket. Clerk's create-user modal has no organization picker, so the org is a navigation step —
    go by app/instance ID from `scripts/clerk_partner_orgs.json`, then re-verify the rendered name
    (two apps are both called `Cohesive AI`). Comment `created clerk` only after the user is re-read
    and confirmed in the right application.

11. **Prospect assignments: one per campaign, never mixed.** `scripts/prospect_assignment.py`
    (`ONBOARDING.md` §10b), spec-file driven so targeting is never inferred mid-run. Job name is
    always `(CJ) <campaign name>`; **`Exclude Outlook emails` defaults ON and must always be turned
    off**; multiple-contacts-per-company only for RE/PM and Move In/Out; blocklisted industries only
    for Commercial, deduped, `{a}; {b}; {c}`. Never click Continue before the Subtask populates.
    Finish by posting `CHECK SCRAPE:` followed by the `(CJ)` job names to the onboarding ticket —
    one comment, listing **only** the jobs that actually submitted.
    **Submit queues a real scrape — that is hard rule 2**, so `--apply` is deliberate and dry run is
    the default.

12. **Blocked tickets are mirrored to the "John Automation Blocked" sheet.**
    `scripts/blocked_sheet_sync.py` adds a row when a ticket is flagged blocked and removes it once
    the ticket is Done. **Linear is the source of truth** — record a block with
    `--add COH2-XXXXXX "reason"`, which comments on the ticket; never edit the sheet as the primary
    record. Needs a Google credential (service account or `client_secret.json`); without one it
    writes `blocked_sheet_pending.csv` instead of failing.

## Copy standards

Flat spintax only (no nested groups, no single-option `{x}`, never end an option with a merge tag).
Guard every merge tag with `{{#if}}` or prospects get "We operate in  and noticed…". No fabricated
physical presence ("drove past", "crew nearby", "I noticed your building"). No filler openers
("Following up", "Circling back", "Just checking in", "Hope this finds you well"). Copy must not
read as AI-written.

## ⚠️ Known security exposures — flag, don't quietly rely on

1. The scraping service accepts **unauthenticated writes** — anyone who knows the hostname can queue
   or restart production scrapes.
2. Blob storage is **world-readable** and `/jobs` publishes the keys, so `/jobs → azureBlobKey →
   full customer lead list` needs no login.
3. A **production database password sits in plain text** in `memory/reference_interested_leads_billing_count.md`.
4. The **"John Automation Blocked" sheet is world-editable by link** (`type: anyone, role: writer`) —
   anyone with the URL can edit or delete rows without signing in. Verified 2026-09-28.

Verified 2026-09-25. Raise these with Kevin rather than treating them as normal tooling.
