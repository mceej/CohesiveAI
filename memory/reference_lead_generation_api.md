---
name: Lead-generation API service
description: Node/TS lead-generation backend (separate from the cohesive-data scraper UI). The April Prospectr orchestrator fires jobs against this service.
type: reference
originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---
Repo: `/Users/kevinzhang/Documents/Automation Projects/lead-generation/` — Node + TS, Prisma, Azure Blob storage, Sentry. Run locally with `yarn dev` (port 4000).

- **Prod URL:** `https://cohesive-lead-generation-hkdjgqbthtgfe6ah.eastus-01.azurewebsites.net` (Azure App Service, eastus-01).
- **Local URL:** `http://localhost:4000`.
- **Endpoints used by the April orchestrator:**
  - `POST /schedule` — queue a new scrape job. Body: `{platformOrganizationId, clientPlatformOrganizationId, jobName, query (semicolon-separated), queryAction, autoUploadingLeads, includeGenericEmails, scrapingMode, deduplicateConfigs, dataSource ("BRIGHTDATA"|"COHESIVE"), multipleContacts, excludeOutlook}`.
  - `POST /schedule-restart` — restart a stuck job at a chosen stage; accepts `args.startQuery` (mid-scrape resume) or `args.startRow` (mid-enrichment resume).
  - `GET /jobs?platformOrganizationId=<orgId>` — list jobs in org. Statuses include `running`, `scheduled`, `completed`, `failed`. `running + scheduled` count toward concurrency.

**Disambiguation:** this is NOT the `cohesive-data` Next.js scraper UI at `~/cohesive-data/` (which has the Apollo/Google overlays). That app is a manual UI for ad-hoc scrapes; the lead-generation service here is the headless backend that the April Prospectr orchestrator drives programmatically. Both can talk to scrapers, but they are separate codebases.
