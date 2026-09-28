---
name: ZapMail API quirks (v1 vs v2, provider, SLA, pricing)
description: Non-obvious behaviors of the ZapMail API that bit the provisioning bot — pick the right endpoint and auth header per use case.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
**Two API surfaces:**
- `app.zapmail.ai/api/v1/` (auth: `Authorization: bearer <ZAPMAIL_APP_TOKEN>`) — used by `_zm_app_get` in `provision_inboxes.py`.
- `api.zapmail.ai/api/v2/` (auth: `x-auth-zapmail`, `x-service-provider`, `x-workspace-key` headers) — used by `_zm_get` / `_zm_post`.

**Critical: v1 doesn't surface Google-workspace domains regardless of the `x-service-provider` header.** Verified empirically. Use v2 for any read that might involve a Google domain. The bot's `wait_for_mailboxes_active` was broken for Google for a long time because it used v1; fixed in commit `48996be` to use v2 with per-domain provider routing via `domains_by_provider: dict[str, str]`.

**Domain status vs. mailbox status — two different fields:**
- `domain.status` (in `/domains` or `/mailboxes/list`) = registrar handshake done. Goes ACTIVE within minutes of buy.
- `mailbox.status` (per inbox in `/mailboxes/list`'s `domains[].mailboxes[]`) = tenant provisioning done. Goes ACTIVE much later.
- ZapMail UI's "STATUS: Active" column is the domain field. Operators have repeatedly read this as "mailboxes done" — they're not. The right-most column even says "DNS will be set up once mailboxes are active."
- Bot wording must say "inboxes IN_PROGRESS" not "domain still provisioning" to avoid this confusion.

**Tenant provisioning SLA (as of 2026-05-01):**
- Microsoft/Outlook tenant: **24-72h** in ZapMail's posted estimate (was 12-24h in older copy). Bot polls up to 72h with hourly heartbeats.
- Google: typically minutes to a few hours.
- 36h with-pending-inboxes is the bot's escalation threshold — at that point a VA should open a ZapMail support ticket; sitting on the cron alone has diminishing returns.

**TLD pricing (as of 2026-05-01):**
- `.com`: $12.99/yr buy, $20.99/yr renew. **Default for new buys.**
- `.co`: deprecated 2026-05-01. Passing `tlds:["co"]` to the availability API silently returns 0 results. Old `.co` inventory still works for existing mailboxes.

**Mailbox lifecycle gotchas:**
- Fresh-bought domain may not accept `mailboxes` POST for ~30-90s after buy (registrar still settling). Bot handles via 3-attempt retry with 15s+45s waits in `create_mailboxes._create_for_domain`.
- Mailbox usernames within a domain typically activate as a batch (Microsoft tenant provisions them together). Per-DOMAIN progressive export is the right granularity, not per-inbox.
- `_zm_app_get` returns `{"data": {}, "_auth_error": True}` on 401 (legacy path); `_zm_get` doesn't have that signal — use the v2 endpoint and treat exceptions as transient.

**Domain availability response shape:**
- Endpoint: `POST /api/v2/domains/available` with `{"domainName": "...", "tlds": ["com"], "years": 1}`.
- Returns `data.availableDomains[{domainName, status, isPremiumDomain, domainPrice, renewPrice}]` + `data.exactMatch` (nullable). NOT `data.domains` or `data.suggestions` (older docs are wrong).

**Exact-match availability check (verified 2026-05-25):**
Pass the FULL domain *with .com* as `domainName` (NOT just the base/root). Then `data.exactMatch.status` reliably returns one of:
- `"AVAILABLE"` → buyable
- `"UNAVAILABLE"` → registered to someone else
- `null` → likely already owned in your workspace (the API short-circuits) — `domains/buy` will return 409 `Workspace account already exists for this domain`. Distinguish via `GET /domains?contains=...`.
Passing just the root (e.g. `"emaustin"` instead of `"emaustin.com"`) returns only suggestion-style results that DO NOT include the queried exact name — `check_domain_availability` in `provision_inboxes.py` relies on AI-generated names that happen to match suggestion-engine prefix variants, which is brittle for hand-picked candidates. For one-off batches, pass full domains.

**Rate limits (verified 2026-05-25 on `/domains/available`):**
HTTP 429 starts around ~30-40 requests in quick succession. The response body is empty JSON so `exactMatch` ends up `null`, which can be misread as "unavailable" — causing false negatives across an entire location's batch if you don't inspect `_http_status`. Mitigations: (1) sleep ≥1.5s between probes, (2) check `_http_status == 429` and back off 30/60/90/120/150s before retrying. 429s are per-IP, not per-workspace.
