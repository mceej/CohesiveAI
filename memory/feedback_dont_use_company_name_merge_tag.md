---
name: dont-use-company-name-merge-tag
description: "Don't use {{company_name}} inline in cold email body/subject - renders raw including \"LLC\", \"Inc.\", \"Corp.\" which reads awkward. Use second-person (\"you\" / \"your\") or generic phrasing instead."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f2585a0b-9062-44d9-8982-61750507f474
---

Default rule: do NOT use `{{company_name}}` as a merge tag inline in cold email body copy or subject lines.

**Why:** `{{company_name}}` renders the raw scraped value, which usually includes legal suffixes — "Acme Industrial LLC", "Smith Co., Inc.", "Vargas Logistics Corp." Inline, these read awkward and clearly templated:
- "Does Acme Industrial LLC use a tenant rep broker?" — stilted
- "How far is Smith Co., Inc. from its next renewal?" — obviously machine-generated
- "the {{company_name}} pipeline" → "the Vargas Logistics Corp. pipeline"

Cohesive's scraper doesn't normalize legal suffixes out, and stripping them at template time isn't reliable (would need a transformation step that handles "LLC", "L.L.C.", "Inc", "Inc.", "Incorporated", "Corp", "Corp.", "Corporation", "Co", "Co.", "Ltd", etc., plus international variants).

**How to apply:** When generating template copy:
- Replace `{{company_name}}` references with second-person ("you" / "your" / "your team" / "your operation")
- For audience-specific framing, use `{{informalIndustry}}` with fallback (`{{#if informalIndustry}}your {{informalIndustry}} business{{else}}your business{{/if}}`) — informalIndustry is normalized at scrape time
- The signature line "Lee & Associates" or whatever company is fine — that's the SENDER's company, hardcoded, not a merge tag

**Exception:** The signature block where `%sender-name%` and the customer's company name appear in hardcoded form (e.g. `<div>Lee & Associates</div>`) is fine — that's the sender identity, not the recipient's company.

**Bonus side effect:** Switching to "you" / "your" generally makes copy more direct and second-person, which aligns with [[feedback-body-professional-tone]] and reduces third-person aggregating that gets flagged ("Most industrial tenants don't realize..." → "You might not realize...").

Discovered 2026-05-19 during Lee & Associates campaign build — operator caught it after I used `{{company_name}}` heavily across Tenants Variant B/C and Investors variants.
