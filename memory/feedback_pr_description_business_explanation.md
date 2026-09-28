---
name: pr-description-business-explanation
description: "PR descriptions must include a plain-English business-explanation section alongside the technical sections — framed from the operator/user perspective, no jargon."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: a076d1d3-4385-4558-bb9c-8c4b3c44fcb1
---

Every PR description must include a short, non-technical "business
explanation" section — what problem this solves and what changes for
the user/operator — in addition to the usual technical Summary / Why /
What changed / Test plan sections.

Place the business explanation at or near the top of the description
(before the technical sections), title it something like
"What this does (plain English)" or "Business explanation". Keep it
short: 2-4 sentences or a small bullet list.

**Why:** PR descriptions are read by non-engineers — the CTO at the
merge-review step, operators looking up "why does this exist," future
maintainers skimming. A pure-technical description forces them to
translate. Got told this on 2026-05-13 on PR #32 (cohesive-slack-bots
`fix/add-followups-524-resilience`) — the original description had
Summary / Why / What changed / Test plan all framed in engineering
terms, no plain-English version.

**How to apply:** Lead the description with a "What this does (plain
English)" or "Business explanation" section. Frame it from the
operator's perspective — "When X happens, you'll now see Y instead of
Z." No jargon, no implementation terms (status codes, API endpoints,
function names). Keep the technical sections after, unchanged. This is
distinct from a "Summary" — Summary can still be terse bullets;
business explanation is the human-readable narrative that doesn't
require domain context to understand.

Related: [[never-merge-prs]] (CTO is the merge gate, so the
description must be intelligible to them as a non-engineer reader of
the code change).
