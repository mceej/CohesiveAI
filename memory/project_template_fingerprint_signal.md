---
name: Template fingerprinting auto-regen trigger (future build)
description: SHARP trigger definition — smart-delivery placement_score declining over 3+ tests AND warmup_reputation stable AND DKIM/SPF passing. Includes the targeted regen prompt operators have used effectively.
type: project
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
**Future build (not yet planned, do not implement without operator confirm):** auto-regenerate Smartlead campaign templates when *content fingerprinting* signal is detected.

## Trigger (sharpened 2026-05-04)

The earlier framing relied on reply_rate decline. After researching smart-delivery + warmup interaction, the actual fingerprinting trigger is:

**ALL of the following:**
1. Smart-delivery `placement_score` for this campaign declining over 3+ consecutive weekly tests (drop >20pp from trailing 4-week average)
2. Warmup `reputation` stable (avg of last 14d snapshots within 5% of trailing 30d)
3. DKIM/SPF pass rates from latest smart-delivery test ≥ 95% (rules out auth issues)
4. Reply rate decline is downstream — confirming signal but NOT a primary trigger

Reply-rate decline alone produces too many false positives. **The proximate signal is placement_score from smart-delivery** because it tests actual campaign content. Reply rate is the lagging indicator.

See `reference_smart_delivery_api.md` for the per-test data shape and DKIM/SPF axis. See the diagnostic matrix there for which fix applies in which scenario — fingerprinting (regen) is only ONE of four possible diagnoses for "bad placement."

## Why NOT just rebuild the existing `refreshCampaignTemplates` cron

It's archaic (last edit May 2025, hardcoded to one campaign id 1710854). The cron pattern of "blanket weekly regen for everyone" is wrong — most customers don't need it most weeks. The right pattern is **per-customer, triggered by detected fingerprinting**, not on a schedule.

That said, the underlying mechanic (`refreshCampaignTemplate` → `rewriteTemplateBody` → `incrementallyUpdateCampaignTemplate`) is sound:
- `smartleadCampaignTemplateArchive` table backs up originals (recovery)
- Variant-at-a-time updates so partial failure doesn't break the campaign
- Only acts on `status === "ACTIVE"` campaigns
- The `prompt` parameter to `rewriteTemplateBody` is the steering knob — currently always uses the default

## The targeted prompt for fingerprinting recovery

Operator has had success with this pattern (slack: "regenerate template all make the variants much shorter with no cosine similarity, avoid common marketing phrases like quick question or {first_name}, question"):

```
You are rewriting an email sequence to recover from suspected
content fingerprinting. The PRIMARY GOAL is to make variants
look STRUCTURALLY DIFFERENT to ESP filters — not just paraphrased.

Hard rules (violate any → output is rejected):
- Each variant MUST be ≤ 4 sentences total
- Variants MUST differ structurally — different opening verbs,
  different sentence counts, different paragraph shapes.
  Target cosine similarity between variants < 0.3
- BANNED phrases (do not use any of these or close variants):
  "quick question", "wanted to reach out", "I noticed",
  "I came across", "{first_name}, question", "Hope this finds you",
  "Just wondering if", "Reaching out because"
- BANNED structures: opening with "Hi {first_name}, quick question"
  or any "[Greeting], [single-word lead-in]" pattern

Style: direct, conversational, no marketing-speak. Lead with the
specific value or specific question. Sign off varies per variant.

Preserve the merge tags ({{informalAddress}}, {{informalIndustry}})
and the {{#if emailType '==' "personal"}}...{{/if}} conditional.
```

Pass this as the `prompt` parameter to `POST /sequence` (lead-generation API). The endpoint already accepts it — just nothing currently overrides the default.

## Implementation when this is built

1. Detect fingerprinting via the trigger above (requires customer-health time-series)
2. Bot proposes regen to operator via Slack with diff preview
3. On confirm: hit `/sequence` with custom prompt + ALL existing safety net (`smartleadCampaignTemplateArchive` for rollback, `incrementallyUpdateCampaignTemplate` for variant-at-a-time)
4. Schedule a follow-up smart-delivery test 1 week post-regen to validate placement recovery
5. If placement doesn't recover within 2 tests, escalate to human triage (problem isn't content)

## Pair with operator confirm — destructive action

Match the `feedback_explicit_confirms.md` principle. Even if confidence is high, regen is non-trivial — operator should always see what's about to happen and have one-click apply. Never blanket auto-regen.
