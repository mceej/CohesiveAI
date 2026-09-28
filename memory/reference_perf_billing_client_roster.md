---
name: perf-billing-client-roster
description: "The performance-billing client roster (40 clients, May-2026 cycle) with per-client rate tier. Plain 'Performance' = $20/lead (historical per Apr CSV); 'Performance (30)' = $30/lead. Stripe price IDs + the ambiguous numeric column noted. Lead COUNT method is identical across tiers — only the $ rate differs."
metadata: 
  node_type: memory
  type: reference
  originSessionId: e353d30e-9250-4f5c-95bf-cf7f9ed22406
---

The monthly performance-billing run covers ~40 clients. The **lead-count method is identical for everyone** (3-pass gate in [[interested-leads-billing-count]] + [[billing-two-pass-gate]]); only the **per-lead $ rate differs by tier**:

- **"Performance"** (no suffix) → **$20 / lead** — the DEFAULT. Operator-confirmed 2026-05-17 ("by default it's the $20, not $40"). Also matches `perf_billing_apr2026.csv` where every plain-Performance client billed via the `# $20/Response` column (e.g. Sun Pristine `0,6,` = 6×$20). Stripe price `price_1QhfwPEOUrAGwNVPN0np584P`.
- **"Performance (30)"** → **$30 / lead**. Stripe price `price_1TMu16EOUrAGwNVP4oM1JOir`.
- (Legacy **$40** tier: Stripe price `price_1QhfyuEOUrAGwNVPvSu8GEda` — no clients on it in the Apr cycle.)
- Stripe invoicing script: `Automation Projects/perf_billing_colab.py` (Colab; reads `perf_billing_<month>.csv` with `# $40/Response` / `# $20/Response` / `# $30/Response` quantity columns).

**Numeric column = NOT billing-relevant** (operator-confirmed 2026-05-17). Informational only (plan size / inbox count). Ignore it for invoice math. **Invoice = billable_leads × rate** ($20 plain Performance, $30 Performance (30)). No retainer floor, no lead cap.

## Roster (May-2026 cycle) — name | email | tier | numeric

| Client | Email | Tier ($/lead) | num |
|---|---|---|---|
| Impeccable Cleaning | impeccacleaning@gmail.com | Performance ($20) | 80 |
| Sun Pristine Maids | hello@sunpristinemaids.com | Performance ($20) | 80 |
| Liberty Commercial Cleaning | LIBERTY946@COX.NET | Performance ($20) | 80 |
| ECA-BA | carl@eca-ba.com | Performance ($20) | 80 |
| OctoMaids | cloudaffiliate@gmail.com | Performance ($20) | 80 |
| Jersey Pro Cleaners | jovany@jerseyprocleaners.com | Performance ($20) | 80 |
| Prime Clean | info@primecleanba.com | Performance ($20) | 80 |
| Eco-Clean Earth | info@ecocleanearth.com | Performance ($20) | 80 |
| Mentha Clean | jonathan@menthaclean.com | Performance ($20) | 80 |
| State of the Art Cleaning | timothyoleary@live.com | Performance ($20) | 80 |
| Anago Norcal (Ryan Sicotte) | ivan.chong@anagonorcal.com | Performance ($20) | 160 |
| Anago Norcal (Freddy Calvillo) | ivan.chong@anagonorcal.com | Performance ($20) | — |
| Vested BB (Ken Detato) | kdetato@verizon.net | Performance ($20) | 120 |
| Goode Cleaning | harrygoodmanjr@gmail.com | Performance ($20) | 80 |
| Got Mess We Clean | Gotmessweclean@gmail.com | Performance ($20) | 80 |
| Spotless Sweeps | info@spotlesssweeps.com | Performance ($20) | 80 |
| Rooted Digital | mboudreaux320@gmail.com | Performance ($20) | — |
| Simply Tidy Cleaning Services | diamond@simplytidycleaningservice.com | Performance (30) $30 | 150 |
| Get Spotless Cleaning / Baymark | info@baymarkusa.com | Performance ($20) | 80 |
| LL Home Cleaning Services | Info@llhomecleaningservices.com | Performance (30) $30 | 120 |
| Citi Clean Services | chad@citicleanservices.com | Performance (30) $30 | 120 |
| eMaids of San Diego | contact@emaidsofsandiego.com | Performance (30) $30 | 150 |
| PBS Cleans | cory@pbscleans.com | Performance (30) $30 | 150 |
| Seventeen Shine Services | seventeenshineservices@gmail.com | Performance (30) $30 | 120 |
| Indy Cleans | zach@indycleans.com | Performance (30) $30 | 180 |
| Imperiall (Carv Group) | finance@carvgroup.com | Performance (30) $30 | 180 |
| Trustus Commercial Cleaning | jdhill206@gmail.com | Performance ($20) | 180 |
| eMaids of Cobb County | jennifer@emaidsofcobb.com | Performance (30) $30 | 150 |
| Columbia Cleans | hello@columbiacleans.com | Performance (30) $30 | 90 |
| Wow 1 Day Painting (Orlando) | michel.baitelli@wow1day.com | Performance (30) $30 | 180 |
| Nevcomm Facility Services | luizneves@nevcomm.com | Performance (30) $30 | 180 |
| Steezy Cleaning Services | scsllc32@gmail.com | Performance (30) $30 | 180 |
| OJS Janitorial | ojs@ojsjanitorial.com | Performance (30) $30 | 90 |
| The Cleaning Authority | seaoakley@gmail.com | Performance (30) $30 | 90 |
| Sunshine Services | yoni@sunshineservices.com | Performance (30) $30 | 180 |
| Nana's Cleaning Services | contact@nanascleaningca.com | Performance (30) $30 | 120 |
| North Shore Cleaning | service@northshoreclean.com | Performance (30) $30 | 120 |
| Prestige Luxury Cleanings | vicquintero113@gmail.com | Performance (30) $30 | 120 |
| S & S Co. Cleaning | sandscompaniesllc@gmail.com | Performance (30) $30 | 120 |
| Cherish Commercial Cleaning | malcolmmann@cherishcommercialcleaning.com | Performance (30) $30 | 120 |

Note: "Trustus Commercial Cleaning" is plain "Performance" ($20) despite numeric 180 — tier is set by the suffix, not the number. Anago Norcal has TWO sub-orgs (Ryan Sicotte / Freddy Calvillo) sharing email ivan.chong@anagonorcal.com — bill separately like the CCG sub-org pattern in [[interested-leads-billing-count]].

Related: [[interested-leads-billing-count]] (count method + ledger), [[billing-two-pass-gate]] (exclusion rules).
