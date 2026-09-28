---
name: Always require explicit operator confirmation for destructive actions
description: Operator preference — never bundle destructive actions under a single confirm. Each destructive step needs its own explicit confirm verb.
type: feedback
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Operator (Kevin) stated principle: "In general, we always want to be explicit and let users explicitly confirm."

**Why:** Cohesive's bot operates on customer campaigns where mistakes have real cost (deleted leads, broken scrape configs, wasted spend). Bundling destructive actions under one confirm creates surprise — operator confirms the intent but doesn't fully process the destructive consequence (e.g., "confirm" applies the whitelist swap AND silently removes 891 leads). When the destructive step is broken out, the operator sees the count and explicitly opts in.

**How to apply:**

1. **Each destructive step gets its own confirm verb.** Don't combine config changes + lead removal under one `confirm`. Pattern:
   - `confirm` → config changes (filter strings, scrape query)
   - Bot then posts the destructive preview (count + reasons)
   - `remove filtered` (existing verb) → actual lead removal
2. **Defaults are non-destructive.** New flags (`apply_cleanup`, etc) default to require opt-in, not opt-out. If the bot is computing a destructive preview, the act of executing the destruction is always a separate operator command.
3. **Bare `confirm` is for the safe parts.** Anything that'd remove rows / cancel campaigns / spend money requires an additional explicit verb. Even if the operator just confirmed a plan that included a destructive step, the bot must surface the count and require a new confirm before doing it.
4. **`confirm <note>` scopes the safe parts.** Notes like `confirm no scrape changes` apply to non-destructive levers. The destructive cleanup is always behind its own confirm regardless of note.
5. **Existing pattern to mirror:** `filter leads X` → `filter N criteria` (preview) → `remove filtered` (destructive). New flows should reuse `remove filtered` rather than invent new destructive verbs.

**Counter-examples — DO NOT do these:**

- ❌ `confirm` triggers config + cleanup in one shot (silent destruction)
- ❌ `apply_cleanup=True` by default for narrowing modes (operator-surprise risk)
- ❌ "Confirm will also remove 891 leads — reply `confirm` to proceed" (still one verb for two actions)

**Correct pattern:**

```
Bot:   📋 Plan:
         • Whitelist: REPLACE (5 → 3)
         • Cleanup preview: 891 of 1,243 leads would not match new whitelist
       
       Reply `confirm` to update the whitelist filter (cleanup confirmed separately).

Kevin: confirm
Bot:   ✅ Whitelist updated.
       
       📊 891 leads now don't match new whitelist (612 outside industry, ...).
       Reply `remove filtered` to remove them, or leave them alone.

Kevin: remove filtered
Bot:   ✅ Removed 891 leads.
```
