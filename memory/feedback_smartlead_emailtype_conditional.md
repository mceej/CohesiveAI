---
name: Smartlead emailType conditional greeting (Cohesive standard)
description: All Cohesive Smartlead campaign bodies must open with the {{#if emailType '==' "personal"}} conditional so role-based emails (info@, contact@) get a name-less greeting instead of "Hi  ,". Required on every step including bumps.
type: feedback
originSessionId: 3a74b985-9a40-4b4e-be68-6107d4331e2e
---
Every Smartlead sequence body Cohesive sends must wrap the opening greeting in this Handlebars conditional so the email renders cleanly whether the recipient is a personal address or a role-based one (info@, contact@, hello@, sales@, etc.):

```
{{#if emailType '==' "personal"}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{first_name}} {{else}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{/if}} - <opening sentence>
```

- **Personal branch** renders e.g. `Hi Bob ` (note trailing space + first name).
- **Else branch** renders just `Hi ` (no name).
- Both branches lead into the body via ` - <sentence>` (dash separator), so neither produces an awkward `Hi ,` greeting on its own line.

**Why:** Without this conditional, sending to `info@church.com` produces `Hi ,` (empty `{{first_name}}` leaves a comma alone) which signals cold-spam immediately. The conditional has been the proven Cohesive convention across customer campaigns (e.g., Corporate Cleaning Group campaign 2411380, March 2026 backup) and is non-negotiable.

**How to apply:**
- Use this on **every** step of every Cohesive customer campaign — first email, every bump, breakup. Not just the first email.
- Greeting variants inside each branch should match (same `{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }` block) so spintax variant counts stay consistent.
- Follow the conditional with ` - ` and the opening sentence on the same `<div>`. Don't put the greeting on its own line — it leaves trailing whitespace artifacts in the role-based branch.
- The first word AFTER the ` - ` separator must be **lowercase** (it's a continuation of the greeting clause, not a new sentence). Applies to first email AND bumps. Exception: pronouns like "I"/"I'm" stay capitalized per English rules.
  - ✅ `Hi John - do you have any upcoming services...`
  - ✅ `Hi John - I'm Bryan Keith, a country artist...` (I stays capitalized)
  - ❌ `Hi John - Do you have any upcoming services...`
- Subject lines do NOT need the conditional (subjects don't usually contain greetings).

**Tested:** 2026-05-03 in Bryan Keith Music campaign 3275146. Initial draft missed the conditional and used `{Hi|Hello|Hey} {{first_name}},` which produced `Hi ,` for role inboxes — operator flagged.
