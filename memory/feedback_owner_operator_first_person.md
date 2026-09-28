---
name: Owner-operator outreach uses first-person ownership, not company branding
description: For Cohesive customers who are owner-operators (single-property STR hosts, individual contractors, sole proprietors), email copy should say "I host / I own / we run" rather than "I'm with [Company]. We do X." Company-branded openers ("I'm with Bumble Bee Blinds") apply to multi-employee companies, not owner-operators.
type: feedback
originSessionId: b47ee0f9-2c76-422e-bbb6-6759e139331c
---
Cohesive cold-email copy has two different opener patterns depending on customer type:

**Multi-employee company / service provider** ("I'm with [Company]" pattern):
- e.g., Bumble Bee Blinds, Alliance Insulations
- Opener: `{I'm with|We're with} [Company]. We {handle|do|install} [service] for [audience]...`
- Signature ends with `<div>[Company]</div>`

**Owner-operator / sole proprietor** ("I own/host" pattern):
- e.g., Ivander Capital (single-host short-term rentals)
- Opener: `{I host|I own and host|We host|We own and host|I run|We run} [thing]...`
- Signature does NOT include the company name line — just `%sender-firstname%` and `%sender-name%`

**Why:** For owner-operators, "I'm with [Company]" reads stiff and corporate when the prospect can tell from context (LinkedIn, website, the offering itself) that it's one person running things. First-person ownership feels like a friendly DM from a peer, not a marketing pitch. For real companies with employees, "I'm with [Company]" sets the relationship correctly (it's the company reaching out, not just one person).

**How to apply:**
- During campaign drafting, ask: is this customer a single-person operation, or do they have a real team/brand identity?
- Owner-operator signals: solo-founded LLC, "I" in their About page, no team page, single phone number, the offering is inherently personal (STR host, freelance professional, solo trades).
- Company signals: team pages, multiple service categories, fleet/equipment, "we" in their copy, multi-location.
- When in doubt, ask the operator before drafting — it's a copy direction, not a fact about the data.
- Drop the `<div>[Company]</div>` signature line for owner-operators. Keep `%sender-firstname%` and `%sender-name%`.

**Tested:** 2026-05-10 on Ivander Capital × 4 audiences (campaigns 3313906-3313909). Initial draft used "I'm with Ivander Capital. We host..." pattern (mirroring Bumble Bee). Operator flagged — Ivander is a single-host STR operator, "I own/host" reads way more authentic. Reworked to first-person ownership spintax `{I host|I own and host|We host|We own and host|I run|We run}` and dropped the company-name signature line.
