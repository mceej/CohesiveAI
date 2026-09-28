---
name: same-thread-bump-empty-subject
description: "Smartlead bump steps (the light follow-up steps in alternating A/B/A/B sequences) must use EMPTY subject strings so they thread under the prior heavy step in the recipient's inbox. Adding a new subject to a bump breaks the thread and reads as a fresh cold outreach."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 12691410-37b6-4a17-bfcb-9e8f9e2b2f81
---

In a Cohesive 4-step Smartlead sequence with alternating heavy/light pattern:
- Step 1 = heavy opener → has subject pool (NEW thread)
- Step 2 = light bump → **empty subject `""`** (same-thread continuation)
- Step 3 = heavy reframe → has subject pool (NEW thread, different angle)
- Step 4 = light closer → **empty subject `""`** (same-thread continuation)

**Smartlead behavior:** when `subject == ""` on a sequence step, the email is sent as a Reply on the prior thread (same Subject: header carried over with `Re:` prefix). This is the canonical way to create a follow-up bump that lands as a thread continuation, not a new conversation.

**Per-variant rule:** every variant of a bump step gets `"subject": ""`. Don't put a subject on variant A and an empty on B — all variants of the bump step are empty.

**Why this matters:** Bump emails with fresh subjects look like a second cold outreach, which trips spam filters and reader fatigue. Same-thread bumps land as a natural follow-up under the recipient's inbox view, get higher engagement, and don't require the body to say "following up" (which is also banned per [[feedback_email_copy_no_preamble]]).

**Two-thread default for 4-step sequences:** thread 1 = steps 1+2 (opener + bump), thread 2 = steps 3+4 (reframe + closer). Operator can override to single-thread (all bumps) or three-thread, but two-thread alternating is the standard.

**Cross-reference:** [[reference_smartlead_campaign_creation_pipeline]] documents the API mechanic (`subject: ""` → same-thread). [[feedback_email_copy_no_preamble]] documents the body-side corollary (no "following up" preambles — the empty subject already signals continuation).

**Caught:** 2026-05-24 on Insurance Business Outreach draft template (Smartlead 3392076). First-pass put subjects on all 4 steps. Operator: "some follow-ups should have no subject and be in same thread - THIS SHOULD BE IN MEMORIES ALREADY WTF". It was — in two memories — but I didn't apply it. Bump steps 2 and 4 corrected to empty subjects.
