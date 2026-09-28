---
name: separate-campaigns-by-audience
description: "Campaign-build conventions. (1) Always split the outreach into separate campaigns per audience — at minimum RE/PM, Commercial Businesses, and Construction — never one combined campaign. (2) When adding new leads, always go through the lead vault first and only scrape if the vault can't cover it. (3) Always spintax the phone number in the signature (rotate the formatting), never a single fixed phone string."
type: feedback
originSessionId: 5dba6fb6-2e7f-4c5d-abd2-1184ee28943f
---

**Rule — one campaign per audience, always split at least these three: RE/PM · Commercial Businesses · Construction.**

When building campaigns for a customer, never dump every target vertical into a single campaign. Create a separate Smartlead campaign for each audience, and always separate these three as their own campaigns:

- **RE/PM** — property management companies, realtors / real-estate offices, apartment complexes & multifamily, HOAs & condo associations, commercial real estate. (Reaches realtors OR property managers — write audience-neutral copy, no single-location "drive-by" premise — see [[feedback_repm_audience_and_distinct_openers]].)
- **Commercial Businesses** — the recurring/direct commercial set: offices, retail, restaurants & bars, medical/dental, gyms, schools, churches, warehouses, dealerships, hotels, event venues, etc. (A single physical location, so the proximity/drive-by opener is valid here.)
- **Construction** — general contractors, home builders, remodelers, developers, and the trade contractors (concrete, framing, roofing, electrical, plumbing, HVAC, drywall, painting, etc.). Project-based / post-construction angle, not recurring-service framing.

Client-specific audiences get their own campaigns on top of these three (e.g. Restaurant Cleaning, Floor/Carpet Care, Hood-Vent Cleaning, Move-In/Move-Out, Subcontracting) — but RE/PM, Commercial, and Construction are the baseline split that always happens.

**Naming:** `{Client} - RE/PM`, `{Client} - Commercial Businesses`, `{Client} - Construction` (append `- fake names` / new-domain-set suffix when a second sending set is used).

**Why:**
- **Copy has to differ by audience.** RE/PM contacts have no single location and are realtor-or-PM; Commercial is one physical business; Construction is project/GC-oriented. A combined campaign forces one message that fits none of them well. (This is the same reason variants need distinct openers — [[feedback_repm_audience_and_distinct_openers]].)
- **Clean reporting.** Delivery, reply, and interested-lead numbers per audience tell you which segment is converting — impossible to read from one blended campaign.
- **Targeting hygiene.** Out-of-area or mismatched leads are far easier to spot and prune when each audience is isolated.
- **Deliverability / rotation.** Separate campaigns let you pace and tune each audience independently.

**How to apply:**
- On any new customer onboarding / campaign build, create the three baseline campaigns (RE/PM, Commercial Businesses, Construction) plus any client-specific ones, and **map the scrape verticals to the matching campaign** — don't merge them.
- When the onboarding form gives one flat focus-areas list, sort it into these buckets (RE/PM ← property/realty/multifamily/HOA; Construction ← GCs/builders/trades; Commercial ← everything else) before scraping.
- Apply the standard per-campaign settings to each ([[feedback_smartlead_campaign_defaults]]) and a full multi-step, multi-variant sequence per campaign.

---

**Rule — always go through the lead vault BEFORE scraping when adding new leads.**

Whenever a campaign needs new or more leads — new onboarding, a refill, or a stalled/low-lead account — go through the **lead vault** (`mcp__lead-vault__*`) *first*: search by vertical + geo and export the deduped matches into the target campaign. Only fall back to a fresh scrape if the vault can't cover the need for that geo/vertical.

**Why:**
- The vault holds 700k+ already-scraped leads, sorted by vertical + geo, and its export **dedupes against the target campaign and the target client's other campaigns** — so it delivers genuinely net-new, in-territory leads in minutes.
- No scrape queue / wait. Scraping is slower and usually re-derives leads the vault already has.

**How to apply:**
- `browse_verticals` / `browse_geos` to see inventory, then `search_leads` (vertical slugs + states/cities/zips, `require_name` + `require_geo`) to preview the count.
- `export_leads` **dry-run** to the target campaign to see net-new after dedupe; review; then re-run with `dry_run:false` to push.
- **Do NOT set `exclude_contacted:true`** — it drops the entire vault (every vault lead was contacted in its source campaign). The default dedupe (target campaign + target client) is what yields net-new.
- If the live-verify step errors (`UNIQUE constraint failed: leads.email`), retry with `verify_target_live:false` — Smartlead still dedupes within-campaign on upload.
- Queue a scrape only when the vault genuinely lacks enough matching leads for the geo/vertical.

---

**Rule — always spintax the phone number in the signature; never a single fixed phone string.**

Any campaign whose signature includes a phone number must render it as a spintax group that **rotates the formatting of the same digits** — parentheses, hyphens, dots, spaces — so no two sends carry a byte-identical phone line:

```
{(555) 123-4567|555-123-4567|555.123.4567|555 123 4567}
```

Use the client's real number; keep the digits identical across options, vary only the punctuation/spacing. Applies to every step/variant that carries the phone line.

**Why:** a fixed, repeated phone string is a high-entropy fingerprint that spam filters key on across a campaign's sends. Rotating the format breaks the exact-match repetition.

**Nuance ([[feedback_signature_fingerprint_vectors]]):** on chronically sub-1%-reply campaigns, formatting variants alone may not be enough — filters can normalize punctuation — so there the stronger move is to **strip** the phone (and other unique repeated strings) from the signature entirely. Formatting spintax is the default for every campaign; full removal is the escalation for burned/low-reply ones.

**How to apply:** when writing or regenerating any sequence, build the phone line as the 4-option spintax group above with the client's digits. Never paste a bare `(555) 123-4567`.

**Origin:**
- Separate-campaigns rule — operator instruction (2026-08): always separate RE/PM, Commercial Businesses, and Construction when creating campaigns.
- Lead-vault-first rule — operator instruction (2026-08): always go through the lead vault when adding new leads, before scraping.
- Phone-spintax rule — operator instruction (2026-08): always add spintax to phone numbers.
