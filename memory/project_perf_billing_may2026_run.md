---
name: perf-billing-runbook
description: "Monthly performance-billing RUNBOOK (reusable). May-2026 cycle INVOICED 2026-05-18: 23 live Stripe invoices, $2,060. Turnkey for next month: org-ID map pinned (no re-disambiguation), scripts + 4-pass gate + invoicer all built in Automation Projects/."
metadata: 
  node_type: memory
  type: project
  originSessionId: e353d30e-9250-4f5c-95bf-cf7f9ed22406
---

Reusable monthly runbook. **May-2026 cycle = DONE/INVOICED 2026-05-18** (window Apr 16–May 15: 159 raw → 83 billable → **$1,970**, 23 live invoices; Seventeen Shine credited $180→$90 post-invoice on client dispute 2026-05-18). Next month: bump the window, fresh state dir, reuse everything below.

## Window naming
File label lags one month: `perf_billing_<MonthOfRunEnd+1>` — May cycle covered Apr 16–May 15 → files named `perf_billing_may2026*`. June cycle = May 16–Jun 15 → `perf_billing_jun2026*`. Set `WIN_START`/`WIN_END` in `perf_billing_run.py`.

## Scripts (all in `Automation Projects/`)
- `perf_billing_run.py` — `resolve` (roster→org via Supabase, cached) / `count "Name"...` (resumable, on-disk cache) / `status`. Holds the ROSTER (name,email,tier) + window.
- `perf_billing_stripe.py [--refresh]` — computes subscription-coverage per customer → `stripe/<slug>.json`.
- `perf_billing_build_ledger.py` — builds `_ledger.json` + `.csv` from counted/ + decisions.json + tiers (re-filter only; no Smartlead re-pull).
- `perf_billing_send_invoices.py` — **canonical invoicer** (replaces Colab `perf_billing_colab.py`). Modes: `--dry-run` (default), `--test [--tier 20|30|40]` (dummy to kevin@cohesiveapp.com), `--void <id…>`, `--send` (typed "SEND INVOICES" or `--yes`), `--limit N` (pilot), `--skip-email`, `--allow-new` (off by default — HOLDs unknown customers, never silently creates).
Mechanics detail: [[interested-leads-billing-count]]. Gate rules: [[billing-two-pass-gate]]. Roster/tiers: [[perf-billing-client-roster]]. Support channel: [[support-email-slack-channel]].

## Standard monthly procedure
1. New window in `perf_billing_run.py`; fresh `perf_billing_<mon>_state/`.
2. `resolve` — most orgs auto-match; the pinned ones below are already known (skip operator disambiguation).
3. `count` two-at-a-time → per customer: realness review (Sure/Yes COUNT; exclude confused/declined/vendor-pitch/role-reversed/networking-BNI-chamber) → **dispute scan = Gmail MCP (kevin@cohesiveapp.com) querying both support@ group copies AND direct customer email threads in the billing window** — see [[support-email-slack-channel]] (Slack mirror is lossy; verified failed for Seventeen Shine 5/8) → geo flag → Stripe gate auto-applies → write exclusions to `decisions.json` → rebuild. Surface borderline to operator.
4. Dry-run invoicer → 1-customer live pilot → verify → send remainder with `--skip-email <pilot email>`.
5. Mark memory cycle done.

## PINNED org-ID + email + tier map (verified 2026-05-18 — reuse; saves the disambiguation round)
`name | billing_email | tier | platformOrganizationId`
- Impeccable Cleaning | impeccacleaning@gmail.com | $20 | cm3qi47wn00cmfdzlzhiose2p
- Sun Pristine Maids | hello@sunpristinemaids.com | $20 | cm3w3126e00aotzveicyuqni4
- Liberty Commercial Cleaning | LIBERTY946@COX.NET | $20 | cm4ipe5mi01htbkcrs7fi9b5g
- ECA-BA | carl@eca-ba.com | $20 | cm51d6wng00vzv5wa3u9q3lic  *(business brokerage, not cleaning — "interested"=open to selling)*
- OctoMaids | cloudaffiliate@gmail.com | $20 | cm5n133wd01xz1429jhrti84c  *(pinned: active org, not the deprecated dup)*
- Jersey Pro Cleaners | jovany@jerseyprocleaners.com | $20 | cm5n2v3kw0004cwvrlsadgh6j
- Prime Clean | info@primecleanba.com | $20 | cm5wux80d006aarujb8lexf9f  *(pinned; NOT "Prime Clean Care")*
- Eco-Clean Earth | info@ecocleanearth.com | $20 | cm5zpxi510000ui0od9zam9gc
- Mentha Clean | jonathan@menthaclean.com | $20 | cm6ifelpx000r4o9pdkv0sh5a
- State of the Art Cleaning | timothyoleary@live.com | $20 | cm6l6562l050ftnnnocanfv5j
- Anago Norcal (Ryan Sicotte) | ivan.chong@anagonorcal.com | $20 | cm79qyxgf02s8fknwrkq6qeut
- Anago Norcal (Freddy Calvillo) | ivan.chong@anagonorcal.com | $20 | cm79qy2qv02pl1v09e6f1g93b  *(2 sub-orgs, shared email, bill SEPARATELY, 2 invoices)*
- Vested BB (Ken Detato) | kdetato@verizon.net | $20 | cm79ealix01es1v093x31ff9m  *(brokerage like ECA-BA)*
- Goode Cleaning | harrygoodmanjr@gmail.com | $20 | cm6ju7wpj01jb1qwrrqi25wqe
- Got Mess We Clean | Gotmessweclean@gmail.com | $20 | cm9u7vaxo004db40tp86rtq5q
- Spotless Sweeps | info@spotlesssweeps.com | $20 | cmbi3qxan07wq8l0t6x7xblvz  *(distinct from Get Spotless/Baymark)*
- Rooted Digital | mboudreaux320@gmail.com | $20 | cmdxnm8nn0bmeb30tsa11wtow
- Simply Tidy Cleaning Services | diamond@simplytidycleaningservice.com | $30 | cmf3097rp0002s61j30x3zmhg  *(was on a $250/mo trial → trial-covered May)*
- Get Spotless Cleaning / Baymark | info@baymarkusa.com | $20 | cmeiqqewv08irrb0thyegs8r3  *(org "Spotless Cleaning"; roster email is a Baymark billing alias)*
- LL Home Cleaning Services | Info@llhomecleaningservices.com | $30 | cmg8n0sqx0000s61j3828w5p9  *(tier $30 confirmed despite a 4/1 $20 offer)*
- Citi Clean Services | chad@citicleanservices.com | $30 | cmi6uxzpd0ybbny0t7umrojd8  *(NOT the "House Pro Version" org)*
- eMaids of San Diego | contact@emaidsofsandiego.com | $30 | cminrbwv40c29ml0t3vmbawpq  *(CONSERVATIVE: high-dispute; bill only clearly-strong asks; restaurants/retail dropped 4/17)*
- PBS Cleans | cory@pbscleans.com | $30 | cmjyvf9mf06o3o50tfcw0skxi
- Seventeen Shine Services | **iamseventeenservices@gmail.com** | $30 | cmjx84aek0429o50t0cldqpt1  *(Stripe cus_TX9a7NgTww3UMs Lichelle Wright; do NOT use seventeenshineservices@gmail.com — no Stripe record)*
- Indy Cleans | zach@indycleans.com | $30 | cmk1ngv750303p50tx62nyr6r
- Imperiall (Carv Group) | finance@carvgroup.com | $30 | cmk1o666o030gp50trfp0lzry  *(org "Imperiall")*
- Trustus Commercial Cleaning | jdhill206@gmail.com | $20 | cmkoeyyzw0000m1iou4ll2z42  *(org "Trust Us Commercial Cleaning"; disputes leads)*
- eMaids of Cobb County | jennifer@emaidsofcobb.com | $30 | cmnrswei72l52pb0ultn0d1rc  *(separate from eMaids SD; NORMAL handling)*
- Columbia Cleans | hello@columbiacleans.com | $30 | cmo24pguonluro40ukzgw732t
- Wow 1 Day Painting (Orlando) | michel.baitelli@wow1day.com | $30 | cmnxnvh4a19f8o40uqwin4brj  *(painting, not cleaning)*
- Nevcomm Facility Services | luizneves@nevcomm.com | $30 | cmiqj4jkh0o7ord0tl9fh2nse
- Steezy Cleaning Services | scsllc32@gmail.com | $30 | cml00ighl46mzp80uh0ktzli8
- OJS Janitorial | ojs@ojsjanitorial.com | $30 | cmoka1kxl32q7qj0uk09cpi30
- The Cleaning Authority | seaoakley@gmail.com | $30 | cmimdwjoo003kml0tqw5c5tgn
- Sunshine Services | yoni@sunshineservices.com | $30 | cmd7kuid1000ecm0t9565yuj3
- Nana's Cleaning Services | contact@nanascleaningca.com | $30 | cmgr6oivy0000s61jve3kx6i8
- North Shore Cleaning | service@northshoreclean.com | $30 | cmong4dkl3cz7nv0uwexnqpt5
- Prestige Luxury Cleanings | vicquintero113@gmail.com | $30 | cmo8x15vw3udapc0tnw5x3f3j
- S & S Co. Cleaning | sandscompaniesllc@gmail.com | $30 | cmjswy18j0iwjn00trhfvbyrs
- Cherish Commercial Cleaning | malcolmmann@cherishcommercialcleaning.com | $30 | cma1n3vmp0594cz0tl5qqu89s

*(Roster can change month to month — re-confirm membership/tiers with operator; verify pinned org IDs still resolve before trusting. New customers need disambiguation like the OctoMaids/Prime Clean/Anago pattern.)*

## Locked operator rules (carry forward; see [[billing-two-pass-gate]])
- Default $20/lead; "Performance (30)"=$30. Same count method all tiers.
- 4-pass gate: realness (Sure/Yes count) → #cohesiveai-support dispute → geo flag → Stripe subscription-coverage. Persist per-lead ledger; rule changes re-filter.
- Stripe gate: $0 subs never block; **trials count as active subs** (non-$0 trialing → trial period covered); only non-zero SUBSCRIPTION charges (not prior perf invoices) → coverage = last non-zero sub charge +1 month.
- Invoicer never silently creates Stripe customers (HOLD + flag; `--allow-new` to override). Numeric roster column not billing-relevant. Dead campaigns (404) auto-skip → `gone_campaigns.json`.
- Post-invoice dispute fix: edit `decisions.json` → rebuild → `--void` the invoice → reissue.
