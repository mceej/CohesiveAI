---
name: Billing and Stripe items split out to Marj
description: Any ticket that turns out to involve billing or Stripe gets that part split into its own COH2 ticket assigned to marjorie@cohesiveapp.com, who owns the Stripe Action Tracker. Script does the detection, creation, linking and verification.
type: procedure
originSessionId: 5c26d58d-9916-46d9-8c10-4dacd95d9dbb
---
John's standing rule, 2026-09-27: **when handling a ticket that involves billing or Stripe,
automatically create a Linear ticket for it and assign it to Marj.** Summarised as hard rule 9 in
`CLAUDE.md`.

## Who and why

**Marj** = `marjorie@cohesiveapp.com`, Linear displayName `marjorie`,
id `46ad8496-7e0d-48d4-aa26-0c0b15baf954`. She coordinates billing with Kevin and owns the tracker.

The precedent is written into COH2-177920's own description: *"This is about billing, so please
assign it to Marj because she's already coordinating with Kevin."* She is already the assignee on
the billing tickets in the estate (COH2-177920, COH2-175388, COH2-172129).

## The Stripe Action Tracker

Not a Linear field — a separate tracker Marj maintains, with a row per billing action. From
COH2-176908 (row 675), the columns in play are: **customer id** (`cus_…`) · **action**
(Credit / refund / pause) · **amount or duration** · **reason** · **Already updated in Stripe?** ·
**Updated the Client?**

That ticket is also the cautionary tale: Stripe *had* been updated and the tracker said the client
was informed, but the only message the client had actually received was *"forwarded to our billing
team"* — nobody had told him the credit went through. **Treat "updated in Stripe" and "client told"
as two separate questions.** There is no URL for the tracker recorded anywhere; don't invent one.

## Script

`python3 scripts/billing_escalation.py <tickets…>` — **dry run by default**, nothing is written
until `--apply`.

| Flag | Effect |
|---|---|
| `COH2-176908 COH2-175529` | explicit tickets (bare numbers also accepted) |
| `--scan-assignee john --days 14` | sweep recent tickets instead; paginates, so a wide window isn't truncated |
| `--state Todo` | restrict a scan to one workflow state |
| `--due YYYY-MM-DD` | override the due date (default: source's due date, else 2 business days out, skipping weekends) |
| `--include-low` | also escalate weak signals (default: report, don't escalate) |
| `--force` | create a second billing ticket for a source that already has one |
| `--no-source-comment` | skip the pointer comment on the source |
| `--apply` | actually write |

**What it does on `--apply`:** creates a COH2 issue assigned to Marj with the evidence quoted and
the source linked · adds a `related` relation · comments on the source saying the billing side went
to Marj and that nothing else about the ticket changed · then **re-reads the new issue live** and
confirms the assignee email and the relation landed (hard rule 4). Writes authenticate with
`LINEAR_API_KEY`, which is the john account (hard rule 6).

**Idempotent.** Every created ticket carries `<!-- billing-escalation source=COH2-XXXXX -->` in its
description. Before creating, the script walks the source's relations both ways and skips if it finds
that marker. `--force` overrides.

## Detection, and why it is tiered

Triggers are exactly what John asked for: **`billing`** or **`stripe`**, word-boundary,
case-insensitive, across title + description + comments.

Automation boilerplate is skipped as a source of matches: ranniella's `**Re-dated …`, the
`**Correction — close-out date fixed` comments, and the `This comment thread is synced to` Slack
mirrors.

Two things are blanked before matching, because a naive scan floods Marj:

1. **URLs.** The standard onboarding email carries a `buy.stripe.com` payment link, so a raw scan
   flagged every forwarded onboarding thread. A payment link is not a billing request.
2. **Known boilerplate phrases** — `stripe payment link for set up fee`,
   `subscription starts 2 weeks later`.

Then each match is tiered:

- **high** — the term is in the **title**, or a billing-action word sits within 220 characters
  (`refund`, `credit`, `chargeback`, `charge(d)`, `invoice`, `dispute`, `tracker`, `billed`,
  `not be charged`, `hold/pause/resume/next billing`, `proration`, `receipt`, `subscription`).
- **low** — a bare mention with no billing action near it. Reported, **not** escalated.

`rate` and `price` are deliberately **not** action words: this workspace says "reply rate" and
"bounce rate" constantly, and including them marked almost everything high.

Measured on a 4-day window of john's tickets: 245 scanned → 22 high, 6 low held back, 217 clean.
