---
name: Clerk user creation for onboarding, with mandatory duplicate check
description: The Clerk stage of onboarding - credentials from the ticket's own Gmail draft, a blocking duplicate check on the Streamlit link_campaigns page, creation under the correct Clerk application verified by ID, then "created clerk" on the ticket.
type: procedure
originSessionId: 5c26d58d-9916-46d9-8c10-4dacd95d9dbb
---
Procedure text lives in `ONBOARDING.md` section 5b. Script: `scripts/clerk_onboarding.py`.
Mapping: `scripts/clerk_partner_orgs.json`. This note holds the live DOM facts and the
findings that shaped the implementation, verified 2026-09-27.

## Core rule

Never create a Clerk user until the username passes the duplicate check. Duplicate, failure,
unavailability or ambiguity all stop and flag. A failed check is never "no duplicate".

## Facts established by looking, not assuming

**Clerk's create-user modal has no organization picker.** Fields are `input[name="email_address"]`,
`input[name="password"]`, checkboxes `skip_password_checks` / `skip_restriction_checks`, submit
`[data-testid="create-user"]`. The user is created in whatever application is currently open, so
picking the organization is a *navigation* step with no in-form safety net. The script goes to
`/apps/{app_id}/instances/{instance_id}/users` and then re-reads the "Switch application" button to
confirm the rendered name matches before creating.

**Two Clerk applications are both named `Cohesive AI`.** The spec's "the one without an icon" is
`app_2jO3S7hpxCARwcgNjHapxvn1SdG` (the default instance). The other, `app_3GotMgWpermwfb4i6zWAXSk8Lb5`,
has a blue logo. Only the ID separates them safely. The full switcher holds **29 applications**.

**`Propex` does not exist.** The written spec maps ModernEdge to `Propex`; the real application is
**`Prospex`** (`app_32hth7kJnWWH1h2HfIsSDK4Sib0`), which `project_prospectr_april_order.md` also calls
the Modern Edge whitelabel. One letter apart, so the config marks ModernEdge
`needs_confirmation: true` and the script refuses those tickets until a human clears it.

**The duplicate-check page.** `https://cohesiveactions.streamlit.app/link_campaigns` wraps the app in
a same-origin iframe titled `streamlitApp`; the script uses the inner URL
`https://cohesiveactions.streamlit.app/~/+/link_campaigns` and skips the iframe entirely.

* Field: `[data-testid="stSelectbox"] input[role="combobox"]` — a **searchable dropdown**, not a
  text input. Options render as `li[role="option"]` with the label `Org Name (login@email.com)`.
* No match renders an `li` with the exact text **`No results`**. That string is the discriminator
  between a genuine miss and a page that failed to load.
* **Matching must be exact on the email inside the parentheses.** Typing `brothersgutters.com`
  returns four organizations, none of them necessarily the username. Substring matching would block
  legitimate onboardings; ignoring the match would create a real duplicate.
* Before trusting a miss, the script confirms the list actually populated — zero options with an
  empty filter means the page did not load, which is a stop, not a pass.
* **Never click `Link Campaign(s)`** on that page. It performs a real linking action and is not part
  of the check.

**Credential format.** Both vault templates (`Cohesive AI Client.md`, `Whitelabel Clients/Redbird
Leads Client.md`) render credentials identically:

```
Your temporary login is:
- Email: {{client login email}}
- Password: redbirdonboarding1234
```

The script also accepts `Login:` / `Temporary password:` as seen in ticket comments. Missing or
unreadable values stop the run — credentials are never generated or guessed, and the draft is
never sent.

## Credential handling

Passwords are wrapped in a `Secret` whose `__str__`, `__repr__` and `__format__` all return
`********`, so a password cannot reach a console line, an f-string, a traceback or a Linear comment
without an explicit `.reveal()`. `redact()` scrubs exception text before it is posted. Nothing is
hard-coded.

## Running it

Playwright **is installed** as of 2026-09-27 — `playwright 1.63.0` into the framework Python 3.14
(the same bare `python3` every script here uses; the repo has no venv convention, so a venv would
have broken existing invocations). Chromium 153 + headless shell are in `~/Library/Caches/ms-playwright`.
Reinstall with `python3 -m pip install playwright && python3 -m playwright install chromium`.

Both Clerk and Gmail need existing sessions, so the script attaches to a signed-in Chrome over CDP
rather than logging in itself:

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9222
python3 scripts/clerk_onboarding.py COH2-175197            # dry run
python3 scripts/clerk_onboarding.py COH2-175197 --apply
```

`--partner "Cohesive Direct"` skips auto-detection. Auto-detection matches aliases against the
onboarding ticket **and its connected tickets only**; no match, or more than one, is a stop rather
than a guess. Verified correct on COH2-175197, 175365, 175443, 177277 (RedBird), 175438
(Simplex360) and 177214 (Workhorse GP).

## Verified live, 2026-09-27

Duplicate check exercised through Playwright against the real page:

| Username | Result |
|---|---|
| `richard.tice@brothersgutters.com` | DUPLICATE — matched its existing org |
| `newperson@brothersgutters.com` | no duplicate — 0 options, "No results" path |
| `support@legicleaningservices.com` | **DUPLICATE — `Legi Cleaning Services (support@legicleaningservices.com)`** |

That last one is the LeGi conflict flagged on COH2-175197: LeGi is already a direct Cohesive client,
and the RedBird onboarding would have created a second account on the same login. The script stops
and flags it.

Failure paths were tested by pointing `DUPE_URL` at a wrong page and at an unreachable host. Both
raise `AmbiguousCheck` and stop — neither returns "no duplicate". That is the property that matters
most; re-test it after any change to the selectors.
