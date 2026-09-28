---
name: Smartlead spintax + merge tag parsing quirks
description: Smartlead's spintax/Handlebars parser breaks when a spintax option ends with {{merge_tag}} — the }}} sequence is misread as a triple-brace handlebars block. Reorder so merge tags never sit at the end of a spintax option.
type: reference
originSessionId: 3a74b985-9a40-4b4e-be68-6107d4331e2e
---
When saving sequences via `POST /campaigns/{id}/sequences`, Smartlead pre-parses the subject/body as Handlebars. The spintax `{option1|option2}` and merge tags `{{first_name}}`, `{{company_name}}` etc. share the `{`/`}` character set, so the parser can confuse adjacent braces.

**The specific failure mode:** A spintax option that ends with a merge tag produces `}}}` (two from the merge tag, one from the spintax close). Smartlead's parser reads this as `{{{var}}}` (Handlebars unescaped triple-brace) and errors with:
```
Invalid format - ... Parse error ... or {{{"company_name"}}} ... Expecting 'CLOSE_UNESCAPED', ... got 'CLOSE_RAW_BLOCK'
```

**Examples:**
- ❌ Breaks: `{Upcoming services|Music for an upcoming service|Live music for {{company_name}}}`
- ✅ Works: `{Upcoming services|Live music for {{company_name}}|Music for an upcoming service}` (move merge-tag option away from the end)
- ✅ Works: `{Hi|Hello} {{first_name}},` (merge tag is OUTSIDE the spintax block — fine)
- ✅ Works: `{Does {{company_name}} have|Do you have} ...` (merge tag in middle of an option — followed by other text — fine)

**Rule:** No spintax option may **end** with a `{{merge_tag}}`. Either reorder so a non-merge-tag option is last, or append trailing text/punctuation after the merge tag in that option (e.g. `Live music for {{company_name}}?`).

This applies to BOTH subject and email_body fields, and to any nested spintax. The `delete_all_followed_emails` failure is the same root cause if you see it elsewhere.

**HTTP status returned:** 406 Not Acceptable. Body contains the offending field path (e.g. `sequences[0] - subject[0]`).

**Tested:** 2026-05-03 while creating campaign 3275146 (Bryan Keith Music - Religious Institutions). Reordering the subject from "...|Live music for {{company_name}}}" to "...|Live music for {{company_name}}|Music for an upcoming service|..." resolved it.

**Inverse bug — the `{{{` symmetric case:** A spintax option that STARTS with a merge tag at the very beginning of the spintax block produces `{{{` (one from spintax open + two from merge tag). Smartlead parses this as a triple-stash unescaped handlebars expression, then errors when the merge tag's `}}` doesn't match a closing `}}}`. Same root cause, opposite end.

- ❌ Breaks: `{{{informalIndustry}}|company|business}` (spintax opens, immediately followed by `{{merge}}` → `{{{`)
- ✅ Works: `{company|{{informalIndustry}}|business}` (something between `{` and `{{`)
- ✅ Works: `{ {{informalIndustry}}|company|business}` (leading space — but ugly)

Failure: `HTTP 406 ... Parse error ... Expecting 'CLOSE_RAW_BLOCK' ... got 'CLOSE_UNESCAPED'`. Tested 2026-05-24 creating campaign 3392076.

**Validator should reject both** `{{{` AND `}}}` in any pre-render template body/subject.
