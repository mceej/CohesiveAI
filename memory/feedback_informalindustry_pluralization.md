---
name: informalindustry-pluralization-gotcha
description: "Never write `{{informalIndustry}}s` to pluralize — the merge tag returns arbitrary strings like \"industry\" or \"bakery\" that don't take a naïve `+s` (\"industrys\", \"bakerys\"). Pluralize the wrapping noun instead (\"{{informalIndustry}} businesses\", \"{{informalIndustry}} companies\")."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 12691410-37b6-4a17-bfcb-9e8f9e2b2f81
---

`{{informalIndustry}}` is a free-form string Cohesive populates from lead data. Values include nouns that DON'T pluralize with naïve `+s`:
- "industry" → "industrys" ❌ (should be "industries")
- "bakery" → "bakerys" ❌ (should be "bakeries")
- "lawn care" → "lawn cares" ❌ (mass noun, doesn't pluralize)
- "machinery" → "machinerys" ❌

Also values where appending `s` looks awkward even when grammatically OK:
- "self-storage" → "self-storages" — weird
- "real estate" → "real estates" — wrong

**Rule:** Never append `s` directly to `{{informalIndustry}}`. Pluralize a wrapping noun the merge tag describes:

- ❌ `other {{informalIndustry}}s nearby`
- ✅ `other {{informalIndustry}} businesses nearby`
- ✅ `other {{informalIndustry}} companies nearby`
- ✅ `other {{informalIndustry}} operators nearby`
- ✅ `other businesses in {{informalIndustry}}`

**With `{{#if}}` fallbacks:**
- ❌ `{{#if informalIndustry}}{{informalIndustry}}s{{else}}businesses{{/if}}`
- ✅ `{{#if informalIndustry}}{{informalIndustry}} businesses{{else}}local businesses{{/if}}`
- ✅ `{{#if informalIndustry}}{{informalIndustry}} companies{{else}}businesses{{/if}}`

**Pattern source:** the active Mountain Insurance campaigns (e.g. 2652600) use `{{informalIndustry}} businesses` — the canonical safer pattern. Older Simple Lane / Blue Angel templates use `{{informalIndustry}}s` and inherit the bug for industries like "industry" / "bakery" / "machinery".

**Caught:** 2026-05-24 on Insurance Business Outreach draft template (Smartlead 3392076) after operator flagged: "Can't do {{#if informalIndustry}}{{informalIndustry}}s{ - it might look weird if it's like industry (then it'll turn into industrys which is wrong)". Replaced all `{{informalIndustry}}s` occurrences in opener spintax + body with `{{informalIndustry}} businesses`.

**Same caution applies to other free-form merge tags:** `{{informalAddress}}`, `{{first_name}}`, `{{company_name}}` — never append `s` or apostrophe-s blindly. Restructure phrasing instead.
