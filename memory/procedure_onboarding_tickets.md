---
name: Onboarding ticket procedure — pointer and API-level detail
description: The authoritative procedure lives in ONBOARDING.md at the repo root. This note holds the API-level detail and the worked examples behind it, plus what the checker covers.
type: procedure
originSessionId: 5c26d58d-9916-46d9-8c10-4dacd95d9dbb
---
**The procedure itself is `ONBOARDING.md` at the repo root.** John set it as the permanent operating
rule for onboarding tickets on 2026-09-27 (an earlier, narrower two-rule version of the same thing
was set the same day and is superseded by it). It applies automatically to every onboarding ticket
without the user restating it, and is summarised as hard rules 7 and 8 in `CLAUDE.md`.

This note is the mechanical companion: the endpoints, the indices, and the cases that caused each
rule to exist.

## The two rules that are easiest to get wrong

**Mailbox provenance.** Only domains from the ticket *directly connected* to the onboarding ticket.
Linear relations usually don't link it, so search the COH2 team by client name for
`Purchase mailboxes — <persona>, <client>` /
`Purchase mailboxes (N Google + N Outlook) — <client> (<persona>)` /
`Purchase N Outlook and N Gmail (N inboxes) for <persona>, <client>`. Domains are in the description
as a `Zapgmail Google:` / `Zapmail Outlook:` list, restated in the assignment comment with usernames.

**Schedule.** Sun–Thu, 07:00–21:00, client's local tz. Smartlead days are `0 = Sunday … 6 = Saturday`,
so `days: [0,1,2,3,4]`. `[1,2,3,4,5]` is Mon–Fri — the standard drift, and wrong.

## Endpoints

| Action | Call |
|---|---|
| Read campaign settings **and** schedule | `GET /campaigns/{id}` → `scheduler_cron_value` `{tz, days, startHour, endHour}` |
| Write schedule | `POST /campaigns/{id}/schedule` `{timezone, days_of_the_week, start_hour, end_hour, min_time_btw_emails, max_new_leads_per_day}` |
| **There is no** `GET /campaigns/{id}/schedule` | it returns `Cannot GET` — read the campaign object instead |
| Attach mailboxes | `POST /campaigns/{id}/email-accounts` `{"email_account_ids":[…]}` |
| Detach mailboxes | `DELETE /campaigns/{id}/email-accounts` same body; returns `{"ok":true,"result":N}` |
| Verify attachment | `GET /campaigns/{id}/email-accounts` — check every id landed, and that `from_name` is a single persona |

## Worked examples behind the rules

- **Base collision.** True North *Craftsmen* is base `tnservices` (COH2-177215); `tncservices.co` and
  its eight siblings belong to True North *Cleaning*. Using `tnc*` would put two clients on one base
  and make every future persona/fleet lookup return the wrong client.
- **Two personas on one campaign.** True North's four campaigns carried 12 generic `Christine M`
  boxes plus the client's 24 `Olivia T` boxes — a prospect would get the first email from one name and
  the follow-up from the other. The generics were detached 2026-09-27.
- **Warm-up floor.** `updateDailySentCount` (4 AM UTC) resets `message_per_day` from warm-up
  reputation, so a box with no reputation yet sits at 1/day and a manual raise is overwritten. A fleet
  is usable roughly 14 days after warm-up starts.
- **Gmail draft threading.** `update_draft` can change `threadId` and break threading. Delete and
  recreate with `replyToMessageId` instead.

## Don't "correct" these

Sampled 28 active campaigns 2026-09-27: `max_leads_per_day` **300** is the majority (18 of 28) and
`follow_up_percentage` 50 is as common as 40; gaps of 33 and 40 minutes are both widespread. Leave
them unless the ticket says otherwise. Only the Sun–Thu 07:00–21:00 window is standardised.

## Checker

`python3 scripts/check_onboarding_standard.py …`

- `<campaign_id> …` → schedule window/days/tz, mailbox count and health, single-persona check
- `--domains a.co,b.co` → mailbox provenance: flags boxes outside the list and purchased domains not attached
- `--fix-schedule [--tz ZONE]` → writes the Sun–Thu 07:00–21:00 window, then re-reads to verify
- `--comment-check FILE` → the verticals/geolocation comment (ONBOARDING.md § 12): no numbers, no
  parentheses, no numbered formatting, no campaign identity

Exits 1 on any failure, so it can gate a hook or CI step. Reads the Smartlead key at call time from
`memory/reference_smartlead_public_api_key.md`, which stores it split as a stable prefix plus a
rotating suffix — assemble both, never hardcode, never print it.
