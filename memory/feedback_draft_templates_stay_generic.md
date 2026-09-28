---
name: draft-templates-stay-generic
description: "Cohesive \"Draft template for X Business Outreach\" campaigns must use generic, line/product-agnostic copy — no specific products (WC, GL, workers comp, general liability), no specific verticals beyond what merge tags cover. Customer-specific copy comes in at provisioning time."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 12691410-37b6-4a17-bfcb-9e8f9e2b2f81
---

For DRAFTED "Draft template for {INDUSTRY} Business Outreach to {AUDIENCE}" templates in Smartlead (e.g. the 60+ generic templates listed when filtering for `Draft template for`), the copy must stay at the **industry level**, not the **product line level**.

**Examples for an insurance template:**
- ❌ `{WC|GL|workers comp|general liability}` (specific product lines)
- ❌ "How much are you paying for workers' comp and general liability?" (specific products)
- ✅ "your business insurance", "your current coverage", "your commercial policy", "your premiums" (generic)
- ✅ `{coverage|premiums|business insurance}` as a subject pool

**Why:** Templates are starting points. The customer-specific product mix (workers comp focus vs. commercial property vs. health vs. P&C, etc.) gets layered in when the template is forked for a real customer. Locking product specifics into the template forces a re-edit on every fork and misleads viewers about what's reusable. The signature uses literal `Company` as the placeholder for the same reason — see how the cleaning/painting/plumbing drafts handle it.

**How to apply:** When creating or reviewing any `Draft template for ...` Smartlead campaign:
1. Subject pools: industry nouns only (e.g. `coverage`, `rates`, `quote`), not product names.
2. Body CTAs: refer to "your coverage / your policy / your premiums / your business insurance", not specific lines.
3. Signature: `{Title pool, }Company` literal — title pool can be industry-appropriate (`{Agent, |Broker, |Producer, }` for insurance, `{Owner, |CEO, |Manager, |Founder, |Managing Partner, }` for the cleaning-style default).
4. Merge tags `{{informalIndustry}}` / `{{informalAddress}}` carry vertical/geo specificity at send time — use them liberally instead of hardcoding.

**Caught:** 2026-05-24 while creating campaign 3392076 (`Draft template for Insurance Business Outreach to Local Businesses`). Initial v1 had `{WC|GL|workers comp|general liability}` subject pool + body CTAs referencing both products. Operator correction: "it needs to be generic. We can't have subject lines like WC or GL."
