---
name: smartlead-bulk-lead-upload-dedup-seed-campaign-mechanics
description: "How to bulk-upload a large lead list into a Smartlead campaign as a dedup seed — Cloudflare UA gotcha, settings flags, response-field semantics, throughput."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---

Used to seed Prospectr's delivered contacts into a placeholder Smartlead campaign so the lead-gen `loadExistingLeads` dedup (which reads campaign leads' email+website) includes them on future scrapes. Campaign 3040109 = "Prospectr Placeholder Campaign" (DRAFTED, org user_id 21050).

**Endpoint:** `POST https://server.smartlead.ai/api/v1/campaigns/{cid}/leads?api_key=...`
Body: `{ "lead_list": [ {email, first_name, last_name, phone_number, company_name, website, location, custom_fields:{...}} ... up to 100 ], "settings": {...} }`

**CLOUDFLARE 1010 GOTCHA:** `POST` with `Python-urllib`'s default User-Agent is blocked by Cloudflare with `HTTP 403, body "error code: 1010", Server: cloudflare` (browser-signature ban). GET works fine, POST doesn't. Fix: use `requests` (or any client) with a real browser `User-Agent` header, e.g. `Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36`. This is a transport-layer block, not a Smartlead app error — don't waste time on the API key.

**Required settings flag:** `ignore_duplicate_leads_in_other_campaign: true`. These emails already exist in other Cohesive campaigns; without this flag Smartlead skips them and the campaign never gets seeded. Also set `ignore_global_block_list: true`, `ignore_unsubscribe_list: true` for a dedup seed (we want every contact in regardless).

**Response-field semantics** (commonly misread):
- `upload_count` = leads attached to THIS campaign this request (what you want — all of them).
- `total_leads` = net-NEW leads created in the account's global lead DB. Much lower than upload_count when re-uploading historical contacts (e.g. 51/100, 6/10) because most already exist account-wide from prior campaigns. NOT a failure — they still get attached to this campaign.
- `already_added_to_campaign` = already in THIS specific campaign (0 on first seed).
- `duplicate_count`/`block_count`/`invalid_email_count` = actual rejections.
- To check the campaign's true running total: `GET /campaigns/{cid}/leads?...&limit=1` → top-level `total_leads`.

**Throughput reality:** 100-lead batches take ~7-8s EACH (Smartlead-side processing, not client rate-limiting). So ~7-8 batches/min ≈ ~45-50K leads/hr. A 700K upload is ~12-16 hrs, not minutes. Public API rate limit is 600 req/min but you'll never approach it at this batch latency. To go faster, parallelize disjoint batch ranges across 3-4 workers (stay under 600/min combined).

**Resumable uploader pattern:** keep a JSON state file `{next_batch, uploaded}`; on each successful batch write state; on restart resume from `next_batch`. Retry per-batch with backoff (4 attempts), treat HTTP 429 as sleep-30s-and-retry. `nohup python3 -u … &` to survive disconnects. Reference impl: `/tmp/prospectr_upload.py` (April 2026 run).

**Field mapping used for Prospectr master → Smartlead:** email→email, firstName→first_name, lastName→last_name, businessPhone→phone_number, businessName→company_name, businessUrl→website, businessAddress→location (NOT informalAddress — that's just the city; operator wants full address in `location`), custom_fields = {informalIndustry, informalAddress, businessIndustry, emailType}.
