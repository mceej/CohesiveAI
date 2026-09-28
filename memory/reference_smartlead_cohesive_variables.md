---
name: smartlead-cohesive-available-variables
description: Authoritative list of merge-tag variables actually populated by the Cohesive scraper for Smartlead leads. Use this before writing template copy — do NOT invent variables.
metadata: 
  node_type: memory
  type: reference
  originSessionId: f2585a0b-9062-44d9-8982-61750507f474
---

The Cohesive lead pipeline populates a FIXED set of merge tags. Inventing tags like `{{building_address}}` or `{{sub_market}}` produces empty fields at send time and embarrasses the customer.

## Available variables

**Standard Smartlead lead fields** (always populated if the lead row has them):
- `{{first_name}}`, `{{last_name}}`
- `{{email}}`, `{{phone_number}}`
- `{{company_name}}` — company associated with the lead
- `{{website}}`, `{{linkedin_url}}`, `{{company_url}}`
- `{{location}}` — raw location string from the scraper

**Cohesive scraper-enriched custom fields** (populated by the lead-gen enrichment step):
- `{{informalIndustry}}` — casual industry name (e.g. "clinic", "warehouse", "restaurant")
- `{{informalAddress}}` — casual location (e.g. "Charlotte", "the upstate", "Dallas")
- `{{emailType}}` — `"personal"` for individual inboxes, otherwise role/generic (info@, etc.)

**Smartlead built-in date/time helpers** (always available):
- `{{sl_day_of_week}}` — e.g. "Monday"
- `{{sl_time_of_day}}` — e.g. "morning"
- `{{sl_date "now_wd 2Days" "dddd"}}` — date helpers with formatting

## Required patterns

- Wrap optional fields in `{{#if X}}...{{else}}...{{/if}}` because not every lead has them. Standard examples in Doctors Land / Transworld / S3CONCEPTS campaigns:
  - `{{#if informalAddress}}{{informalAddress}}{{else}}your area{{/if}}`
  - `{{#if informalIndustry}}your {{informalIndustry}} business{{else}}your business{{/if}}`
- `{{emailType}}` conditional greeting is required — see [[feedback-smartlead-emailtype-conditional]].

## What does NOT exist (don't hallucinate)

Industrial real estate / commercial RE leads do NOT have:
- `{{building_address}}` — property address per lead (not scraped)
- `{{sub_market}}` — RE sub-market classification (not scraped)
- `{{lease_expiration}}`, `{{cap_rate}}`, `{{building_size}}` — none of these exist

For RE outreach: substitute `{{informalAddress}}` (with fallback) for area-level references, and use generic phrasing for building-specific references. If you genuinely need a property-level field, the lead list itself must carry it as a custom column AND the operator must confirm it's being populated.

## Verification

Open any reference campaign and search for `{{` in the email body — those are the variables in use. Good reference campaigns:
- Doctors Land Co (id 2358393) — sale-leaseback pitch, qualifying-question pattern
- Transworld Marie Fuentes (id 2647731) — business broker, "buyers looking for your business"
- S3CONCEPTS (id 3354346) — local services, `{{informalIndustry}}` heavy

Related: [[reference-smartlead-spintax-quirks]] (head/tail merge-tag bug), [[reference-smartlead-nested-spintax-bug]] (no nesting), [[reference-smartlead-campaign-creation-pipeline]] (4-step API recipe).

Discovered 2026-05-19 during Lee & Associates campaign build — I hallucinated `{{building_address}}` and `{{sub_market}}` from the customer's approved copy without checking what the scraper actually delivers. Operator caught it.
