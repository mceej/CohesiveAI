---
name: Domain redirects are deliverability-critical
description: Removing bad-reputation domains from active campaigns via ZapMail forwarding redirects has a huge real-world impact on spam placement. Current trigger (warmup_reputation < 85) is too narrow — needs smart-delivery signal.
type: reference
originSessionId: 8f3c1aea-d0a7-498c-936d-a4e08f17b0d8
---
**What it does**: `redirectDomainsForCampaign` in `backend/services/triage/index.ts` calls ZapMail's `addDomainForwarding({forwardTo: ""})` on bad-reputation inboxes' domains, which effectively pulls them out of the active send rotation. Despite the name, this is functionally "remove bad domains from the campaign."

**Real-world impact (J&D Painting, 2026-05-12)**:
- Direct Commercial campaign — Smartlead spam placement tests:
  - Before redirects: ~50% spam / 50% inbox
  - After redirects: 1.08% spam / 98.92% inbox
- RE/PM campaign: 24.56% spam → still high, in progress
- The 50pt swing on Direct Commercial is the canonical case for why this auto-action matters.

**Current trigger gap**: `redirectDomainsForCampaign` only redirects domains for inboxes where `warmup_details.warmup_reputation < 85`. Warmup reputation measures internal warmup-pool engagement — it is NOT the same as actual inbox-vs-spam placement to real recipients. An inbox can have reputation ≥ 85 and still land 50% of sends in spam (J&D inboxes were exactly this).

**Better signal**: Smartlead's smart-delivery (spam placement test) API directly measures inbox-vs-spam placement. See `reference_smart_delivery_api.md`. The per-mailbox-summary also carries DKIM/SPF pass-fail. Either or both should drive redirect decisions in addition to (or instead of) the warmup_reputation threshold.

**How to apply**: When building or fixing triage redirect logic, don't rely solely on `warmup_reputation`. Combine with recent smart-delivery results. A reasonable rule of thumb: redirect if smart-delivery spam % > some threshold (e.g. 20%) OR DKIM/SPF failing OR warmup_reputation < 90, whichever fires first.

**Operational note**: redirects are non-reversible in the sense that once a domain is forwarded away, the mailboxes on it stop receiving for that campaign. So the threshold should be tuned to avoid false positives that retire still-good domains.
