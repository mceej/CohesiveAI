---
name: spintax-density-subjects-and-body
description: "Operator wants HIGH spintax density on both subject lines and body, not just a few choice points. Subjects must be multi-option casual spintax pools, not fixed strings. Validator must check subject casualness per spintax option."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 4e1c8875-3c4d-4e2a-bcba-994bfafcb666
---

When regenerating Cohesive campaign copy, default to **dense** spintax, not sparse. Operator (2026-05-17, Vertical Roofing regen): "subject line and body in general needs way more spintax."

- **Body:** spintax nearly every lexical choice point (verbs, framing phrases, connectors, CTAs) — target ~15-20 flat spintax groups per first-touch variant, not ~5. Still flat only (no nesting — [[reference_smartlead_nested_spintax_bug]]) and no option ending in a merge tag ([[reference_smartlead_spintax_quirks]]).
- **Subjects:** must be a multi-option spintax pool (e.g. 5-6 casual options per variant per step-kind), NOT a single fixed string. Keep distinct pools per variant + per fresh/bump ([[feedback_repm_audience_and_distinct_openers]]).
- **Control A** keeps its legacy subject (it's the untouched A/B baseline) — only spintax the variants and any A clauses you were explicitly asked to fix.

**Validator implication:** the casual-subject rule ([[feedback_subject_lines_internal_casual]] — lowercase, <=3 words, no "?") must be evaluated **per expanded spintax option**, not across the whole raw spintax string. Counting words across `{a|b|c}` after stripping braces over-counts and falsely fails. Also run the nested-spintax + merge-tail checks on the subject too, since subjects now carry spintax.

**Why:** More spintax = less repeated literal n-gram surface across high-volume sends = weaker content fingerprint, on top of the distinct-archetype work. Operator treats spintax density as a first-class deliverability lever, applied to subjects as much as body.
