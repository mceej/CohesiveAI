---
name: repm-audience-and-distinct-openers
description: "Two copy rules for Cohesive campaign regen — (1) RE/PM segment targets realtors OR property managers, so copy can't assume a portfolio or single location; (2) regenerated variants need genuinely distinct opener archetypes, not a shared opener with only the CTA swapped."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 4e1c8875-3c4d-4e2a-bcba-994bfafcb666
---

**Rule 1 — RE/PM = realtors OR property managers.** A Cohesive "RE/PM" campaign reaches both. Copy must apply broadly to either:
- Realtors do NOT have a "portfolio" or "properties you manage" — they list/sell, work with clients' properties, care about a roof issue holding up a closing / pre-sale inspections.
- Property managers DO manage buildings — leak response, ongoing maintenance.
- Also: RE/PM contacts have NO single physical location, so the "I drove by / noticed your building nearby" proximity premise is incoherent for them — drop it entirely for RE/PM.
- **Allowed substitute for the proximity opener (operator-provided 2026-05-17, corrected per Codex review):** frame SERVICE-AREA COVERAGE — where the sender's *company* operates — NOT personal presence. e.g. `We cover {{#if informalAddress}}{{informalAddress}}{{else}}your area{{/if}} and work with property contacts there` / `We handle roofing around {{#if informalAddress}}{{informalAddress}}{{else}}your market{{/if}} for client properties`. Do NOT use `I'm often in {{informalAddress}}` — that still implies personal field presence and echoes the banned "in the area" pattern.
- Safe broad framing: position as a **go-to / on-call roofer** for "the properties you work with" / "client properties". **Do NOT enumerate roles** ("realtors and property managers") in the body — this contradicts `email_engine/principles.py` rule 23 (Heterogeneous audience naming): a realtor reading a list that names PMs feels the email isn't for them. Use an umbrella term that fits anyone in the list ("others in real estate", "people in your line of work"). Cover both pains (a roof problem "holding up a closing or turning into an emergency") WITHOUT naming the roles.
- Contrast: a Commercial/Direct campaign IS a single physical business location, so the drive-by/proximity opener is valid there (keep it on one variant for opener diversity).

**Rule 2 — regenerated variants need distinct opener archetypes.** Do not ship B/C/D with the same opening sentence and only a different CTA. Identical openers across variants defeat anti-fingerprinting and only test one hook. Use structurally different openers, e.g.: A=control, B=question-led (no-name, role-safe), C=declarative-credibility (or proximity drive-by where valid), D=value/pain-led. Vary subjects per variant too (distinct casual pools), not one shared subject.

**Why:** Operator corrected both in the 2026-05-17 Vertical Roofing Co regen. First pass used PM-only "portfolio/properties you manage" language (wrong for realtors) and a single shared opener across B/C/D with only the CTA changing (operator: "generate completely different variants to reduce spam filters, catch people not used to different opening lines").

**How to apply:** On any RE/PM campaign regen, write audience-neutral go-to-roofer copy and strip proximity premises. On ANY multi-variant regen, give each variant its own opener archetype + subject pool. Combine with existing rules: flat spintax only ([[reference_smartlead_nested_spintax_bug]]), no spintax option ending in a merge tag ([[reference_smartlead_spintax_quirks]]), emailType conditional greeting ([[feedback_smartlead_emailtype_conditional]]), casual lowercase subjects ([[feedback_subject_lines_internal_casual]]), low-friction first-touch CTA ([[feedback_low_friction_quote_cta]]), and review via staging clones ([[reference_smartlead_staging_preview_campaigns]]).
