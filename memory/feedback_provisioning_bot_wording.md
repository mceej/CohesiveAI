---
name: Provisioning bot operator-facing wording rules
description: Recurring wording corrections from operator (Kevin) on the cohesive-slack-bots provisioning flow. The same conflations have come up multiple times — get them right the first time.
type: feedback
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Recurring corrections that show up on every parser/preview/log change for the provisioning bot. Apply preemptively.

**1. "Domain still provisioning" is wrong wording.**
**Why:** ZapMail marks the *domain* ACTIVE within minutes of buy (registrar handshake done). What stays `IN_PROGRESS` for hours-to-days is the per-mailbox tenant provisioning. Operators check the ZapMail UI, see `Status: Active` on the domain, and conclude the bot's polling is broken. Confused multiple times.
**How to apply:** Always frame waiting state in terms of *inboxes / mailboxes*, not *domains*. Pattern: `M/N mailbox(es) ACTIVE; K still IN_PROGRESS across D domain(s) (Outlook tenant provisioning can take 24-72h per ZapMail)`. Domains can be referenced as "domains with pending inboxes" but never as "in progress" themselves.

**2. Don't hallucinate redirect_domain from customer name.**
**Why:** Operator caught the parser inventing `redirect_domain: enviro-masterphoenixwest.com` from the persona "Siobhan Nilan / Enviro Master Phoenix West" when the ticket had no URL. If left, bot would forward customer traffic to a domain they don't own.
**How to apply:** Parser only populates `redirect_domain` when an actual URL appears in the ticket text. Customer name alone is not evidence — set `do_not_redirect: true` and `redirect_domain: null`.

**3. `domain_intent_summary` is forward-looking, not historical.**
**Why:** Operator caught the parser writing summaries like "Bot has already recovered 5 domains and purchased 1 fresh; remaining 1 to be AI-generated." Accurate as a description of a prior run, but misleading when it appears in the preview for a NEW run that's about to act differently. The Linear comments contain prior-run state — that's input to `prior_run_domains`, not material for the summary.
**How to apply:** `domain_intent_summary` describes the style of names + constraints THIS run will use. Don't retell prior status; don't name specific domains as "to be purchased"; don't quote recovery counts.

**4. `needs_human` is advisory, not blocking.**
**Why:** When the parser flagged `needs_human=true`, the bot used to refuse to populate `pending_provision[ts]`, so the operator's `confirm` had nothing to match and fell through to weird intent dispatch. The whole point of human-in-loop is that the operator IS the human reviewer.
**How to apply:** Always populate pending state for PURCHASE/ADJUST_TARGETING. Show the warning in the preview with a footer like `(Confirming overrides the parser's review flag — read the warning above first.)` Never block confirm on `needs_human`.

**5. "Reuse" log noise is confusing.**
**Why:** Original log emitted `Buying: Attempting X...` then `Reusing: ↻ X — already in inventory` per domain — two lines, looks like a buy attempt followed by a no-op recovery. Operator wants one clean line per domain.
**How to apply:** Single outcome line per domain. `🛒 X (Outlook) — fresh buy, ~$13` for actual purchases; `↻ X (Outlook) — recovered from inventory, no buy needed` for already-owned. No pre-call "Attempting" line.

**6. OVERRIDE is the right `queryAction` default for adjust-targeting `/schedule`.**
**Why:** Codex flagged this as a high-severity bug initially; operator overrode: "OVERRIDE is correct — it allows us to reuse the entire new scrape query instead of append." `_post_schedule_override` correctly defaults to OVERRIDE; don't switch to APPEND.
**How to apply:** Don't accept Codex pushback on this one without checking with operator. APPEND is only for explicit `scrape_query_extend` cases.

**7. Always try to do full if possible (partial-purchase override).**
**Why:** Codex recommended blocking on partial purchases; operator overrode: "Can we always try to do full if possible?" Means retry-to-full before falling back to partial.
**How to apply:** Buy step has a retry-to-full loop (commit `dd92634`) — if `len(bought) < target` after the initial pass, generate fresh candidates excluding already-tried, retry up to 3 passes. Only fall back to "partial — please confirm" after retries are exhausted.
