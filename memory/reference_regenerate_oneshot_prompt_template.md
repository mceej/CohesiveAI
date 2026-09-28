---
name: regenerate-oneshot-prompt-template
description: "Validated one-shot prompt template for the `regenerate template` Slack command. Pasted with customer-specific tweaks (business type, CTAs, subject style). Confirmed to produce good output 2026-05-14 on CleanMD."
metadata: 
  node_type: memory
  type: reference
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

This is the operator-validated long-form one-shot prompt template for the Cohesive AI Bot `regenerate template <seqs>` Slack command. It was iterated up during a multi-pass CleanMD regeneration session 2026-05-13/14 and confirmed to produce good output without requiring multiple re-runs.

**Note:** Many of these rules are being baked into the bot's system prompt via PR #35 (compute_regenerate strengthening — rules 13/14/15 + new BANNED_BODY_PHRASES entries). Once #35 merges, the operator can use a shorter prompt — only customer-specific bits (business type, preferred CTAs, subject style, customer-specific avoid list) need to remain. See [[low-friction-quote-cta]] and the related session feedback memories.

## Template (paste-ready, customize CAPS sections per customer)

```
@Cohesive AI Bot regenerate template <SEQ_STEPS>

Generate FRESH <BUSINESS_TYPE> outreach variants. Goal: maximize REPLY rate
and escape the fingerprinted Cohesive prompt family.

STYLE
- Bodies very short: 30-50 words for first-touch steps, 4-12 words for bumps
- Vary STRUCTURE across variants, not just words — some 1 sentence, some 3,
  some question-first, some statement-first. Low cosine similarity across the set
- Subject lines: 1-2 words max, ALL LOWERCASE, NO question marks
  (e.g., <CUSTOMER-SPECIFIC SUBJECT EXAMPLES>)
- Owner-operator voice: "we run a <SERVICE> crew" / "I do <SERVICE>" —
  NEVER name the customer's company in the body
- Audience-agnostic fallbacks: if {{#if informalIndustry}}…{{else}} fires, use
  generic terms ("businesses" / "commercial spaces" / "facility" / "your space").
  NEVER hardcode verticals like "medical" / "restaurants" / "clinics" in fallback —
  non-vertical leads sometimes spill into vertical campaigns

CTA — use conditional opt-in framing, vary the ask across variants:
- <CUSTOMER-SPECIFIC CTA 1>
- <CUSTOMER-SPECIFIC CTA 2>
- <CUSTOMER-SPECIFIC CTA 3>
- <CUSTOMER-SPECIFIC CTA 4>
Each variant should pick a DIFFERENT ask. Don't repeat the same CTA across variants.

AVOID
- "quick question" / "{{first_name}}, question" pattern (over-fingerprinted opener)
- "I was in the area" / "noticed your business" / unconditional "swing by"
  (fingerprinted Cohesive archetype that ESPs now pattern-match)
- Marketing fluff: "no pressure if you're set" / "happy to share either way" /
  "guaranteed" / "free quote" / "no obligation" / "act now"
- Graceful-exit closer lines — end at the CTA, no softening padding
- <CUSTOMER-SPECIFIC AVOID PHRASE if any>

STRUCTURAL — renderer correctness
- NEVER nest spintax. {A|B|C} is fine. {A|B|{X|Y}} silently breaks Smartlead's
  parser and leaves literal `{` in the rendered email. Use multiple separate
  spintax blocks at separate locations instead of nesting
- Spintax options under 20 words each
```

## What's customer/campaign-specific vs general

| Section | Customer-specific? |
|---|---|
| Business type (`<BUSINESS_TYPE>`, `<SERVICE>`) | Yes — must be set per customer |
| Subject examples | Yes — varies by customer's voice |
| CTA list | Yes — operator strategic choice per customer |
| Customer-specific avoid phrases | Optional, per discovered patterns |
| Everything else | General — applies to all Cohesive customers |

## Optional signature rule

The 2026-05-13 CleanMD draft included `"Double signature — signature is ONLY %sender-firstname%, NO %sender-name%"`. This is **optional and customer-specific** — per [[owner-operator-first-person]], signatures legitimately vary between firstname-only and firstname+fullname stacked. Use the strict firstname-only rule only when the operator specifically wants the casual look; otherwise omit and let the bot default to the standard Cohesive pattern.

## After PR #35 merges, shorter version

Once the system-prompt rules from PR #35 are live, this one-shot can collapse to:

```
@Cohesive AI Bot regenerate template <SEQ_STEPS>

<BUSINESS_TYPE> service. Subject lines 1-2 words, all lowercase.

CTAs — vary across variants:
- <CTA 1>
- <CTA 2>
- <CTA 3>

Also avoid: <CUSTOMER-SPECIFIC AVOID if any>
```

The bot baseline carries: nested-spintax prohibition, audience-genericity, archetype-family diversity, no-graceful-exit, the "in the area" / "noticed your business" archetype caps, BANNED_BODY_PHRASES enforcement.

Related: [[low-friction-quote-cta]], [[smartlead-nested-spintax-bug]], [[drop-graceful-exit-filler]], [[reply-rate-is-the-signal]].
