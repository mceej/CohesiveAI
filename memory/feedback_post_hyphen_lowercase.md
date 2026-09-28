---
name: post-hyphen-lowercase-continuation
description: "After the greeting hyphen (\"Hi John - \"), the next word should be LOWERCASE because the body is a continuation of the greeting, not a new sentence. Exception is the pronoun \"I\" which is always capitalized."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 12691410-37b6-4a17-bfcb-9e8f9e2b2f81
---

Cohesive cold-email greetings render as `Hi {{first_name}} - ` (or `Hi - ` for role inboxes). The body text that follows is a **continuation**, not a new sentence — so the next word starts lowercase.

**Rule:**
- ❌ `Hi John - Found your business while looking for ...`
- ✅ `Hi John - found your business while looking for ...`
- ❌ `Hi John - Came across your company while ...`
- ✅ `Hi John - came across your company while ...`

**Exception — the pronoun "I":** English always capitalizes "I" regardless of position. So `Hi John - I work with other businesses nearby` is correct.

**How to apply:** When the opener spintax starts with anything other than "I" (a verb like "Found / Came / Was / Saw / Noticed", or a noun phrase), use lowercase. Apply at spintax-option level — every option in `{...|...|...}` follows the same rule.

**Why:** Capital-after-hyphen reads as a stitched-together template (greeting block + body block both written independently and concatenated). Lowercase reads as one fluid sentence and looks human-written.

**Caught:** 2026-05-24 on Insurance Business Outreach draft template (Smartlead 3392076), variant D opener spintax was `{Found ...|Came across ...|Was looking ...|Saw ...}`. Operator: "If after hyphen, shouldn't be capitalized e.g., - {F is wrong". Fixed to `{found ...|came across ...|was looking ...|saw ...}`.
