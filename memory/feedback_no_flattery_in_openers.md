---
name: no-flattery-in-openers
description: "Cold-email openers must give a CONCRETE, factual reason the sender found the recipient — never fake-flattery like \"stood out\", \"caught my eye\", \"popped up\", \"happened to be on my radar\". These read as BS and undermine trust on first impression."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 12691410-37b6-4a17-bfcb-9e8f9e2b2f81
---

**Banned opener phrasings (all flattery/fluff):**
- "your company stood out"
- "your business caught my eye"
- "your operation popped up while I was searching"
- "your name came up"
- "couldn't help but notice you"
- Any variant that compliments the recipient as the reason for outreach

**Why:** Cold recipients know the sender didn't actually have a moment of organic admiration. Flattery in line 1 reads as obviously templated and trips skepticism before they even reach the offer. Per [[feedback_drop_graceful_exit_filler]] this is the same family of fingerprinted cold-mail tells.

**How to apply — replace with a concrete "how I found you":**
- "Found your business while looking for `{{informalIndustry}}`s online."
- "Came across your company while searching for `{{informalIndustry}}`s in `{{informalAddress}}`."
- "Was looking through `{{informalIndustry}}`s in the area and saw yours."
- "Found your website while researching `{{informalIndustry}}`s nearby."
- "I work with other businesses in the area and noticed your company."  (local-network framing — factual)
- "I was passing by and noticed your business."  (proximity — factual, only when sender actually has physical presence)

The pattern is: **describe an action the sender actually performed** (looking up businesses in an area, working with local businesses, being nearby) — not a reaction to the recipient. Merge tags `{{informalIndustry}}` and `{{informalAddress}}` (with `{{#if}}` fallbacks) ground the search in the recipient's actual context, making the line feel targeted instead of generic.

**Caught:** 2026-05-24 in `Draft template for Insurance Business Outreach to Local Businesses` (Smartlead 3392076). First-pass variant D used "your company stood out / caught my eye / popped up while I was searching" — operator: "Avoid fluff like your company stood out — that's so BS. Just say found them online or something." Rewrote with "Found your business while looking for `{{informalIndustry}}`s in `{{informalAddress}}`" pattern.

**Banned family 2 — fake-personal-proximity claims:** Same root sin, different surface. Templates (and generic regen) get reused across many customer/sender pairs — the sender almost certainly was NOT physically near the recipient. So:

- ❌ `I was recently in the area`
- ❌ `I was in {{informalAddress}}`
- ❌ `I was passing by` / `I was driving by`
- ❌ `I'm based nearby` / `I'm often in {{informalAddress}}`
- ❌ `I was around the neighborhood`
- ❌ Any first-person "I was/am physically near you" framing

**Allowed substitute — SERVICE-AREA framing at the company level** (per [[feedback_repm_audience_and_distinct_openers]]):

- ✅ `we cover {{informalAddress}} and work with businesses there`
- ✅ `our agency serves businesses in {{informalAddress}}`
- ✅ `we handle business insurance for companies across {{informalAddress}}`
- ✅ `we work with other businesses in {{informalAddress}} on their X`

The distinction: **company-level operating area (verifiable, scalable)** vs. **personal physical presence (unverifiable, BS in a template)**. The `feedback_repm_audience_and_distinct_openers` memory carved out an exception that proximity is "valid for Commercial/Direct templates" — operator has since generalized: even for Commercial templates, drop personal-proximity claims because the template fans out across many sender/recipient pairs where the claim isn't true. Use service-area framing across the board.

**Caught (proximity specifically):** 2026-05-24 same campaign 3392076 — variant C opener was "{I was recently in/nearby and noticed your business|I was passing by|I'm based nearby|I was around the neighborhood}". Operator: "remove stuff like 'I was recently in the area'". Rewrote to service-area: "{we cover {{informalAddress}} and work with businesses there|our agency serves businesses in {{informalAddress}}|...}".

**Banned family 3 — unverifiable customer-geography claims about the sender.** Even the "company-level service-area" fallback is BS in a template. A template fans out to many sender/recipient pairs; we don't know the sender's actual service area, and we definitely don't know that they've served businesses in the recipient's specific city (`{{informalAddress}}`). So:

- ❌ `we work with businesses in {{informalAddress}}` (claims sender has customers in recipient's city — unverifiable)
- ❌ `we serve {{informalAddress}}` (same)
- ❌ `we cover {{informalAddress}}` (same)
- ❌ `we've helped other {{informalIndustry}} businesses in the {{informalAddress}} area lower premiums` (same — sender may have never worked in that city)
- ❌ `our agency serves businesses in {{informalAddress}}` (same)

**Allowed — generic / vague / capability-led / verifiable-action framings:**

- ✅ `I work with other businesses nearby and noticed your company` (vague "nearby" — could mean near the sender; not a specific verifiable claim about sender's customer base in recipient's city)
- ✅ `we work with other businesses on their insurance` (no geo claim at all)
- ✅ `we put together quick rate comparisons for businesses considering a change` (capability, not customer-base claim)
- ✅ `we've helped other businesses lower premiums after a review` (general credibility, no geo)
- ✅ `looking for {{informalIndustry}} businesses in {{informalAddress}}` IF framing the SENDER'S SEARCH ACTION (verifiable — sender did the search). Only unsafe when framing the sender's CUSTOMER GEOGRAPHY.

**The principle:** in a template, only claim things that are true regardless of which sender forks it. Sender's CAPABILITY (offers, services, agency type) is safe. Sender's specific CUSTOMER GEOGRAPHY isn't — the city in `{{informalAddress}}` is whoever the lead happens to be, and it doesn't match the sender's actual book of business.

**Caught (customer-geo claims):** 2026-05-24 same campaign 3392076 — third-pass variant C opener was `{we cover {{informalAddress}} and work with businesses there|our agency serves businesses in {{informalAddress}}|...}`. Operator: "we can't say they work with businesses in {{informalAddresses}}, might not be true". Same issue found in step 3 body credibility line: `We've helped other businesses in the {{informalAddress}} area lower premiums` — dropped the geo qualifier. Rewrote variant C as pure capability-led: "we put together quick rate comparisons for businesses considering a change on their insurance" (no sender-customer-geo claim).

**Brace-bug guard:** When using merge tags in opener spintax, ensure each spintax option ENDS with punctuation (not the merge tag) and does NOT START with `{{` — see [[reference_smartlead_spintax_quirks]] for the symmetric `{{{` and `}}}` parser bugs.
