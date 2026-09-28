---
name: Cohesive customer campaign naming conventions
description: Common patterns in customer campaign names within an org — affects ADJUST_TARGETING smart-defaulting and intent-vs-state diagnosis.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Customer orgs typically have multiple Smartlead campaigns named by the
business vertical they target. Two common patterns:

**Single-vertical campaigns** — name describes a specific industry/vertical.
Examples: "Mountain Insurance (Kevin) - Restaurant", "Industrial",
"Construction", "Trucking". Bot's smart default heuristic
(`_match_campaign_to_ticket`) scores by token overlap between ticket
text and campaign name's distinguishing part (after stripping common
org-name prefix).

**Catch-all campaigns** — name signals "everything" / "general business".
Most common label: "Direct Commercial" (or "Commercial", "General"). The
operator's actual semantic: this campaign should target ANY commercial
business, not just literal "commercial" companies — its scrape query is
intentionally broad.

**How to apply (intent-vs-state diagnosis):**

- A "Direct Commercial" / "Commercial" / similar campaign with a broad
  scrape query is NOT a misconfiguration — don't propose narrowing the
  scrape unless the ticket explicitly targets this campaign with a narrow
  intent.
- For a ticket like "blocklist private homes from Mountain Insurance",
  the appropriate action depends on which campaign the operator targets:
    - If they target "Restaurant" — narrow change makes sense.
    - If they target "Direct Commercial" — adding to blocklist is fine
      (subtractive), but don't suggest narrowing whitelist (would break
      the catch-all intent).
- Smart-default may pick "Direct Commercial" for ambiguous tickets that
  mention "commercial" — operator can override via `edit campaign N`. Not
  a bug; just a known false-positive case.
