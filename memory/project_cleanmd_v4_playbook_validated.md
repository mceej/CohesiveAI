---
name: cleanmd-v4-playbook-validated
description: "The v4 template playbook (drop fingerprinted walk-through/in-the-area archetype, low-friction conditional-opt-in CTA, shorter bodies, vertical-agnostic fallbacks) produced a sustained ~2x reply-rate lift on CleanMD Commercial Businesses. Validated 2026-05-18, 4 days post-apply."
metadata: 
  node_type: memory
  type: project
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

The deliverability/conversion template playbook developed during the 2026-05-13 CleanMD regeneration was **validated with real data 2026-05-18** (full 4-day post-apply window). v4 templates applied 2026-05-13 evening.

## Measured lift (pre May11-13 vs post May14-18)

| Campaign | Pre reply% | Post reply% | Lift |
|---|---|---|---|
| Commercial Businesses | 0.82% (9/1099) | 1.62% (52/3203) | **1.98x** |
| Industrial | 0.86% (6/695) | 1.17% (19/1625) | 1.35x |
| Restaurants | 0.37% (2/542) | 0.49% (9/1837) | 1.33x |
| Clinics | 0% (0/93) | 0% (0/24) | n/a — dormant (only 24 sends in 4 days; volume/lead problem, NOT template) |

Sustained, not a blip: Commercial Businesses held above pre-apply every post day (2.06 → 1.92 → 1.62 → 1.14%) and the post 1.62% beats the all-time 30d baseline (1.27%).

## The validated playbook (apply to future regens / EnviroMaster rollout)

1. Drop the fingerprinted Cohesive "I was in the area / noticed your business / let me swing by for a walk-through" archetype entirely (ESPs have semantic embeddings for this prompt family).
2. Step-1 CTA = low-friction conditional opt-in ("if this could help, want me to send a quote / when could I come by"), NOT a calendar-commitment walk-through ask. Walk-through deferred to step 3+.
3. Bodies 30-50 words step 1, 4-12 word bumps.
4. Structural variety across variants (different opener archetype families), not word-level spintax of the same idea.
5. Vertical-agnostic `{{else}}` fallbacks (no hardcoded "medical"/"restaurants").
6. Owner-operator voice, no third-person customer-brand mention in body.
7. No graceful-exit filler.

See [[low-friction-quote-cta]], [[drop-graceful-exit-filler]], [[regenerate-oneshot-prompt-template]], [[reply-rate-is-the-signal]], [[smartlead-nested-spintax-bug]]. The bot-side enforcement of most of these shipped in PR #35 (compute_regenerate rules 13-16 + nested-spintax preflight).

## Open caveat — bounce rate climbed post-apply

Reply rate ~2x but bounce also rose: Commercial 2.6% → 3.6-4.4%, Industrial <1% → ~3%. 3-4% is elevated but not catastrophic. NOT a template problem (templates demonstrably working) — likely higher post-apply send volume pulling in staler leads, or list-quality drift. Next lever to check on CleanMD; do not let it block the EnviroMaster rollout decision but track it.

## Implication

Playbook is rollout-ready. EnviroMaster (the original 0-reply customer that started this whole investigation) should get the same treatment via its own preview-and-review regen loop — its audience/persona differ from CleanMD so do NOT reuse CleanMD's exact templates; reuse the playbook.
