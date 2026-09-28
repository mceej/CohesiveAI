---
name: Trust LLMs over regex edge cases
description: When validating LLM-produced structured output, prefer type/cardinality checks + the operator preview-confirm loop over regex shape validation
type: feedback
originSessionId: d45d6a44-d4d5-44ae-a88d-9d9adfecf3ad
---
When an LLM is producing structured output (geo entries, parsed plans, etc.), don't bolt regex shape-validation on top of the output.

**Why:** Per operator (2026-05-09 review of geo-intent resolver in adjust_targeting.py): "Can we generally speaking, not be afraid to use LLMs to process info? I fear too many regex edge cases is brittle." Real-world city/county/state-suffix shapes have endless edge cases (St. Paul, Saint-Tropez, county aliases, Canadian 2-letter codes, etc.); regex either over-rejects (false-positive failures on valid input) or under-rejects (false-positive successes on invalid input). The LLM with `temperature=0` + explicit prompt + structured JSON output is the source of truth.

**How to apply:**
- DO: type-check (`isinstance(x, list)`), cap counts (max N entries), reject empty/None gracefully.
- DON'T: per-entry regex shape validation (e.g. `^.*, [A-Z]{2}$` for "City, ST").
- Rely on the operator-in-the-loop: bot shows what was resolved in the preview, operator can `cancel` or `edit` if wrong. This is the real guard, not regex.
- If the LLM misbehaves at the structural level (returns string instead of list, returns `kind: "refused"` with non-empty areas, etc.), iterate the prompt — don't add downstream sanitizers.
- Caveat: still validate at SYSTEM BOUNDARIES — user input from external systems, untrusted API payloads. The "trust the LLM" principle applies to LLM-produced output you control the prompt for.
