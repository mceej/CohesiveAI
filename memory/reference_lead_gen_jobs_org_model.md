---
name: lead-gen-jobs-org-model
description: "How LeadGenerationJob.platformOrganizationId actually maps: it's Cohesive's INTERNAL scrape-runner org, not the customer org. /jobs without orgId returns all jobs across the system."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 28e27257-ea90-46fc-abfa-f83e21b0f97b
---

`LeadGenerationJob.platformOrganizationId` on Cohesive's lead-gen service refers to the **internal Cohesive org** that runs the scrape (the lead-generation runner org), NOT the customer's org. The customer is encoded in the JOB NAME (e.g., "(CJ) McCarthy Painting - RE/PM") and in `whitelistedAreas` / `whitelistedIndustries`.

**Practical consequence for `/jobs` endpoint**: calling `GET /jobs` with NO `platformOrganizationId` query param returns ALL jobs from the last 10 days across the system (~hundreds of jobs). This is the right call for cross-customer analysis (geo concentration, RE/PM audience mapping, etc.). The response includes `query`, `whitelistedAreas`, `name`, `status`, `createdAt`, `azureBlobKey` — the `omit: { query: true }` only applies when explicitly omitting in the serializer code path.

**Why:** Prospectr's `TARGET_ORG = "cmit7hio511dqrd0tga7gdzsm"` is the internal data-delivery org; customer-specific orgs are tracked in cohesive-app's Supabase `platform_organizations` table separately. Don't iterate /jobs by customer org IDs — that's not the data model.

**How to apply:** For any "what are Cohesive customers scraping" question, hit `GET cohesive-lead-generation-...azurewebsites.net/jobs` with no params, parse job.name for customer identity, parse job.whitelistedAreas (`"City, ST; City, ST; ..."`) for geo, parse job.whitelistedIndustries for vertical intent. See `Automation Projects/smartlead/cohesive_repm_geo_concentration.py`.
