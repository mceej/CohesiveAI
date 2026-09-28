---
name: Parser extraction hygiene — blocklist scope, soft wishlist, county routing
description: Three rules for what the ADJUST_TARGETING parser should and shouldn't auto-emit as structured params (vs raw_instructions for operator handling)
type: feedback
originSessionId: d45d6a44-d4d5-44ae-a88d-9d9adfecf3ad
---
When the parser turns ADJUST_TARGETING tickets into structured params, three operator-flagged rules apply to keep the bot from over-applying guidance as filter changes:

**Rule 1 — Blocklist is industries/building types only.**
Per operator (2026-05-10, Brightworks COH2-168503): "When processing blocklists, should only focus on industries/building types — no point saying 'small one-off cleaning jobs', that's meaningless."

The blocklist filter (`filter_csv.check_blocklisted_industry`) does strict same-or-equivalent matching against business categories. Non-industry terms (job size/duration descriptors, square-footage rules, engagement/quality rules, geographic exclusions) won't match anything and just bloat the blocklist.

- INCLUDE in `blocklist_add`: "property management companies", "movers", "food trucks", "apartment buildings"
- EXCLUDE (route to `raw_instructions`): "small one-off cleaning jobs", "Small suites (<1,000 sq ft)", "low-frequency prospects", "Houston leads" (geo exclusions go in service_area, not industry blocklist)

**Rule 2 — Soft wishlist ≠ hard mandate.**
Per same operator session: "In this ticket case, we don't need to actually change the whitelist, I think it would be more of a suggestion."

Auto-emitting `whitelist_add` / `blocklist_add` for SOFT preference language over-applies the operator's guidance:
- SOFT (→ `raw_instructions` verbatim, no auto-apply): "prioritize X", "prefer X", "lean toward X", "ideally we'd like more X", "reduce/deprioritize Y", "if possible focus on X"
- HARD (→ structured params): "only X", "remove all Y", "exclude X going forward", "stop targeting Y"

The operator decides whether soft preferences become filter changes — bot doesn't make that call automatically.

**Rule 3 — County phrases route to `ui_mode=area`, never `simple`.**
"Limit to Travis, Williamson, and Bastrop counties only" was routing to `ui_mode=simple` (ZIP-list mode) instead of `ui_mode=area` (where PR #26's geo resolver fires). Bot then died with "Simple mode requires zip_codes."

For county-level phrases: emit `ui_mode=area`, `cities=[]`, `geo_intent_raw=<original phrase>`. Resolver expands at preview time. `simple` mode is exclusively for explicit 5-digit ZIP lists.

**How to apply across both prompts (parser + resolver):**
- Parser: extracts to typed params for actionable items, dumps non-actionable text into `raw_instructions` for operator review.
- Resolver: only consumes `geo_intent_raw` (or comments-context disambiguation), not `raw_instructions`.
- The boundary is "what can the bot apply mechanically" vs "what does the operator handle manually."
