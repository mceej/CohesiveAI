---
name: cohesive-data localhost scraping server
description: Localhost Next.js server that runs Puppeteer-based Apollo/Google/sales-nav scrapers used to fulfill data-delivery client orders.
type: reference
originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---
Repo: `/Users/kevinzhang/cohesive-data/` (Next.js app, runs locally for scraping work).

- Scraping job services live under `src/backend/services/jobs/` (e.g. `apollo-contacts-scraping.ts`).
- Puppeteer setup in `src/backend/utils/puppeteer.ts` — toggle `headless: false` when debugging selector breakage.
- UI overlays for queueing scrape jobs: `src/components/WebScrapingOverlay`, `CreatingGooglePlacesScrapingJobOverlay`, `CreateApolloCompaniesScrapingJobOverlay`, `CreatingApolloContactsScrapingJobOverlay`, `CreatingGoogleAddressesScrapingJobOverlay`.
- Local DB: `DATABASE_URL=postgresql://postgres:thlacroe@localhost:5432/cohesive_data` (set in `environments/.env.dev`, currently lives in stash on `main`).
- Sister repo with standalone Python scrapers: `/Users/kevinzhang/cohesive-scrapers/` (apollo, sales-nav, true-people-search, open-corporates, corporation-wiki).

Use this server when the user mentions "queueing scrapes" or "the localhost server" for client data orders (e.g. Prospectr).

**How a scrape job is created (lead-generation flow):**
1. Five scraper pages at `src/pages/webscrapers/`: `google-maps.tsx`, `googlemaps-places.tsx`, `googlemaps-addresses.tsx`, `apollo-companies.tsx`, `apollo-contacts.tsx`. Pick the right one for the data type wanted.
2. Click "New Job" → opens an overlay component (`Creating*ScrapingJobOverlay`) with a single textarea. Enter submits, Shift+Enter newlines.
3. Submit → mutation hook (e.g. `useCreateGooglePlacesScrapingJob`) → POST `/api/jobs/<job-type>` → backend `create<Foo>ScrapingJob(orgId, query)` creates a Job DB row, fires async work, decrements org credits.
4. **Multi-query trick:** the backend splits the input string on `;` and runs each segment as its own search in parallel via `Promise.allSettled` (`google-places-scraping.ts:39`). To queue many queries at once, paste them into one textarea joined with `; `.
5. Backend pipeline: search via Bright Data (Google) or Puppeteer (Apollo) → flatten results → JSON→CSV → upload to Azure blob → store file metadata → update Job status (`completed`/`failed`) → fire Pusher event so the jobs table live-refreshes.
6. Apollo Contacts uses Puppeteer to scrape obfuscated email addresses; selectors are fragile. When debugging, flip `headless: false` in `src/backend/utils/puppeteer.ts` and bump the `.apolloio-css-vars-reset.zp.zp-overlay` timeouts (those tweaks live in the WIP stash on `main`).
