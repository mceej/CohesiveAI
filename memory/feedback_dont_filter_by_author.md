---
name: Don't bolt author-authority filtering onto LLM prompts
description: When LLM prompts get auxiliary context (comments, forwarded text), don't gate by author-trust gradients. Operator preview-confirm is the safeguard.
type: feedback
originSessionId: d45d6a44-d4d5-44ae-a88d-9d9adfecf3ad
---
When threading auxiliary context (Linear comments, email threads, forwarded customer text) into an LLM prompt, **don't** add an elaborate author-authority gradient ("trust @cohesiveapp.com authors, ignore non-operators, list known names"). Just hand the LLM the raw context.

**Why:** Per operator (2026-05-10 review of geo-intent resolver in adjust_targeting.py): *"Why do we even care about the user? We can accept all comments."* Author-authority machinery is brittle in three ways:
- It drifts out of sync as the team changes (hardcoded names go stale).
- First-name trust ("John", "Kyle", "Ran") false-positives on customer/guest commenters.
- Two prompts that both filter by author can disagree (parser said "Kevin or Ranniella"; resolver said something broader; both were wrong-shaped).

**How to apply:**
- The LLM is competent at distinguishing operator amendments from forwarded customer text by *context cues*: `>` quote prefixes, `Forwarded message` headers, signature lines, bot-status phrasing like "filtered and updated query." Codify those cues in the prompt instead of trying to filter authors.
- The real safeguards are upstream: the LLM's primary directive is narrow ("resolve THIS geo phrase, not extract entries from comments"); the operator preview-confirm gates destructive action.
- Email field fetch from Linear is still worth keeping — `[Name <email@domain>]:` is useful as raw signal even without an explicit authority rule. Just don't *name specific people* in the prompt.
- Two prompts that both consume comments should use the same heuristic. If you find them diverging, that's a smell — simplify both rather than adding more rules.

**Counter-example:** if the LLM is being used to take a directly-destructive action with no operator-in-the-loop (e.g. an autonomous cron that auto-applies amendments from comments), author filtering becomes load-bearing. That's not the case for the targeting bot — every apply is operator-confirmed.
