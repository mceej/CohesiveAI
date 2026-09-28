---
name: smartlead-campaign-tags-no-api
description: "Smartlead CAMPAIGN-level tags (the colored chip under a campaign name, e.g. \"Template\") are not reachable via any API available to us — read or write. Must be applied/checked in the UI."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4e1c8875-3c4d-4e2a-bcba-994bfafcb666
---

Smartlead **campaign-level tags** (distinct from email-account tags in [[reference_smartlead_tag_ids]]) cannot be read or applied programmatically with what we have:

- **Public API** (`api.smartlead.ai/api/v1`, `?api_key=`): `/campaigns/{id}` object has `tags: null`; no campaign-tag endpoint. `/campaigns/tags` rejects every `campaign_id` form with `"campaign_id" must be a number` (source: params).
- **Internal REST** (`server.smartlead.ai/api/email-campaigns/{id}`, Bearer JWT): works for campaign detail (status, schedule, sequences) but the payload has **no tag field**. Every tag route (`campaign-tags`, `get-campaign-tag-list`, `tags-list`, `get-all-tags`, `all-campaign-tags`, `get-all-campaign-tags`) returns `"campaignId" must be a number` (source: params) regardless of query/path/body form — an un-satisfiable validator from our role.
- **Hasura** (`fe-gql.smartlead.ai/v1/graphql`, Bearer JWT — token mechanics in [[reference_smartlead_internal_token]]): token works (`{__typename}` ok) but **introspection is disabled for role "users"** (`introspection is disabled for role: "users"`), and guessed tag/campaign table names (`tag`, `campaign_tag`, `email_campaign_tag*`, `client_tag`, etc.) all 404 in the schema.

**Practical consequence:** to apply or verify a campaign tag, do it in the Smartlead UI (campaign list → tag chip). Don't burn a session re-probing these endpoints.

**Useful side-finding:** matching the **naming convention** can carry the tag implicitly — Cohesive's roofing templates are named `Draft template for roofing outreach to <Segment>` and Smartlead surfaced the pink **"Template"** campaign tag on a new campaign created with that exact name pattern (2026-05-17, campaign 3348319 RE/PM). So replicate the established naming pattern; operator still confirms/adds the tag in-UI.
