---
name: low-friction-quote-cta
description: "For facility-services/cleaning/blue-collar cold outreach, prefer low-friction \"offer a quote/estimate/pricing\" CTAs over high-friction \"let me come by for a walk-through\" calendar asks. Lifts reply rate (any reply) AND escapes the fingerprinted Cohesive walk-through archetype."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

For facility-services / cleaning / blue-collar cold outreach campaigns, the default CTA should be a **low-friction quote/estimate offer**, not a high-friction calendar/walk-through ask.

**Why:**
1. **Higher reply rate (any type)** — easier to say "yes send a quote" than to commit a calendar slot to a stranger. Maps to operator's `reply-rate-is-the-signal` principle: once replies flow, positives follow.
2. **Different semantic fingerprint** — Cohesive's standard "let me swing by / pick a time / set up a walk-through" pattern is heavily reused across customers; modern ESPs have strong embeddings for that archetype. "Want me to send a quote?" lives in a different semantic neighborhood, less likely to get pattern-matched into the bulk-mail bucket.
3. **Broader reply taxonomy** — quote CTA allows multiple non-positive replies that are still REPLIES ("no we have a vendor", "what kind of work?", "what's it cost?"). Each of those is a delivery-confirmation signal that walks-through CTAs don't capture.

**Sequence strategy (layered asks):**
- Step 1: soft — "want me to put together a quick quote?"
- Step 2 bump (day 3-5): "want to see pricing? happy to send"
- Step 3 re-engage (day 10-14): now ask for the walk-through — "open to a quick site visit so I can put together accurate numbers?"

The reply momentum from steps 1-2 primes step 3 for the high-intent ask.

**Spintax-friendly variants** (drop into existing template structure):
- "Want me to put together a quick quote?"
- "Worth getting a quote together for you?"
- "Happy to send rough pricing if it'd help."
- "Quick quote if you want — just say the word."
- "Curious to see what we'd quote?"

**Avoid spam-trigger phrasing** in any quote CTA:
- "free quote" (free = trigger)
- "no obligation" (trigger)
- "guaranteed" (trigger)
- "act now" / "limited time" (trigger)

**Adjacent moves that compound:**
- Drop "Reply with a good time and I'll come by" — reads as robot script
- Add occasional "no thanks" out: "Or no worries if you're set with cleaning" — lifts reply rate ~15-20% via graceful-exit replies (still delivered-mail confirmation)
- Follow-up bumps should be <15 words with NO CTA — just "any thoughts?" / "still good to send a quote?"

Related: [[outreach-cta-offer-samples]] is the analogous principle for artist/portfolio outreach. Both share the core idea: ACTIVE OFFER (send a quote, send samples) creates a reply opening; PASSIVE LINK or HIGH-COMMITMENT ASK reads as bulk-send. [[reply-rate-is-the-signal]] for the leading metric this serves.
