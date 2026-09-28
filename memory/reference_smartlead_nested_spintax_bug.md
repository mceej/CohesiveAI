---
name: smartlead-nested-spintax-bug
description: "Smartlead's spintax parser silently fails on nested `{A|B|{X|Y}}` — leaves the outer `{` literal in rendered output. LLM template generation must forbid nested spintax explicitly."
metadata: 
  node_type: memory
  type: reference
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

Smartlead's spintax renderer **cannot handle nested spintax blocks** (`{A|B|{X|Y}|C}`). When the parser encounters a nested `{` inside an outer spintax block, it silently bails — picks the first option, but leaves the literal outer `{` in the rendered output.

**Symptom:** Subscribers see emails starting with `{Quick question — who handles cleaning for your dental clinic currently?...` (literal opening brace, body otherwise correctly rendered with merge tags filled). This is the visible fingerprint.

**Where it appears:** LLM-generated variants. When asked to produce spintax-rich templates, LLMs default to constructing one large outer spintax block containing options that each include their own internal variations — which is nested spintax. Without explicit constraint, even strong models (Claude Sonnet 4.6 verified 2026-05-13) will produce nested constructs.

**Working pattern (use):**
```
{We run commercial cleaning for {{#if informalIndustry}}{{informalIndustry}} spaces{{else}}medical facilities{{/if}}.|I do commercial cleaning, mostly for medical facilities.}

{Want me to send a quick quote?|Happy to share pricing if useful.|Worth getting an estimate together?}
```

Two separate spintax blocks at separate locations. Handlebar conditionals are inside the options (allowed). No `{...|...{X|Y}...}` nesting.

**Forbidden pattern:**
```
{We run cleaning for {{informalIndustry}}.|{I do commercial cleaning|We help with cleanup}, mostly for medical facilities.}
```

Inner `{I do commercial cleaning|We help with cleanup}` is nested inside outer `{...|...}` block. Smartlead silently fails.

## Prompt constraints to enforce

When generating Smartlead variants via LLM, the system prompt **MUST** include:

1. "NEVER nest spintax. `{A|B|C}` is OK. `{A|B|{X|Y}}` is forbidden."
2. "Spintax options must be under 20 words each — long options with nested handlebars hit parser limits."
3. "If you need variation inside a spintax option, split into multiple smaller spintax blocks at separate locations rather than nesting."

## Offline validation pre-apply

Before saving generated variants to Smartlead, run a depth-tracking validator that:
1. Skips `{{...}}` handlebars as units
2. Walks remaining `{`/`}` tracking spintax depth
3. Flags any depth > 1 as a nesting violation

Sample Python (verified working):
```python
def find_nested_spintax(s):
    depth = 0; issues = []; i = 0
    while i < len(s):
        if s[i:i+2] == "{{":
            close = s.find("}}", i)
            if close == -1: break
            i = close + 2; continue
        if s[i] == "{":
            depth += 1
            if depth > 1: issues.append((i, s[max(0,i-30):i+50]))
            i += 1; continue
        if s[i] == "}":
            depth = max(0, depth - 1); i += 1; continue
        i += 1
    return issues
```

Discovered 2026-05-13 during CleanMD template regeneration — first preview pass (compute_regenerate_plan with Claude Sonnet 4.6) produced 8/32 variants with nested spintax, all of which rendered visibly broken in Smartlead's preview pane (`{Quick question…` literal leak). Second pass with explicit no-nesting constraint + offline validation produced 32/32 clean.

Related: [[smartlead-spintax-quirks]] is a separate known parser bug (HTTP 406 when spintax option ends with `}}` merge tag). [[smartlead-emailtype-conditional]] for the conditional greeting pattern that needs to coexist with spintax cleanly.
