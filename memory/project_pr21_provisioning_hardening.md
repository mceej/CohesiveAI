---
name: PR #21 ZapMail provisioning + adjust_targeting hardening
description: Status of cohesive-slack-bots PR #21 — large feature branch with ZapMail inbox provisioning, ADJUST_TARGETING skill, and many rounds of Codex-driven hardening.
type: project
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
PR: https://github.com/cohesive-dev/cohesive-slack-bots/pull/21
Branch: `feature/prewarmed-volume-target` (target: `main`)

**Why:** Ships ZapMail inbox provisioning + adjust_targeting + .co→.com cutover (ZapMail dropped .co on 2026-05-01). Many follow-on hardening commits driven by two rounds of Codex review and operator dogfooding.

**How to apply:** When asked about provisioning bot behavior, this branch is the canonical state — read commits with `git log feature/prewarmed-volume-target` from `cohesive-slack-bots/`.

**Key categories of fixes shipped on this branch:**
- Cross-customer email leakage (customer inboxes were tagged `258486` = pool tag → got attached to other customers' campaigns). Fixed.
- Smartlead `api_key` leak via exception messages (`requests` HTTPError contains the URL). Fixed at client boundary via `SmartleadError` + `redact_secrets()` + `_raise_for_status_redacted` in `email_engine/smartlead_variants.py`.
- Race conditions in `pending_*` dicts (atomic `pop()` instead of read-then-del; creation-time TTL via `_set_pending`).
- Linear "Done" gated on real completeness (warmup + forwarding + Linear-update validation, not just "domain bought").
- Bare `cancel` actually clears pending state (was being eaten by `_cmd_stop_polling`).
- Targeting OVERRIDE filed under Cohesive org (was filing under customer org → silently failed in worker). Plus poll_scrape_jobs auto-restart on the new job.
- Per-domain progressive export (Google domains finish in min, Outlook in 24-72h — don't wait for slowest).
- Inventory-first selection: `prior_run_domains` extracted from Linear comments, probed via `_check_owned` before AI generation. With retries to handle transient ZapMail blips.
- Provider-aware Outlook/Google assignment (was positional slicing → cross-provider buy rejections).
- Polling cap raised 36h→72h, hourly heartbeat, 36h escalation warning to ZapMail support.
- Idempotent mailbox creation (probe existing usernames, skip; retry-with-wait for fresh-buy registrar lag).
- Parser advisory `needs_human` (no longer blocks confirm); extracts `domain_format_hint` from descriptions; doesn't hallucinate `redirect_domain` from customer name.

**Outstanding (not in PR):**
- Cleanup script: existing customer-provisioned inboxes still carry tag `258486` from before the bleed-stop. Need a one-shot script to identify + untag.
- Durable provisioning ledger / startup recovery — bot restarts kill in-flight polling threads (Lorenzo's overnight thread died this way). `pending_provisions/<id>.json` is written but nothing reads it on restart.
- **v2 ADJUST_TARGETING — `whitelist_set` (whitelist replace).** Currently the bot refuses on confirm with "v1 supports service area changes + industry removals only". Common single-industry-narrowing requests (e.g. COH2-168219 "ensure restaurant campaign for Mountain Insurance only has foodservice/restaurants") have to be hand-routed. Scope the safest subset first: tickets where the ask is unambiguously "narrow to a single named industry" (concrete + catch-all already extracted by parser). Destructive case (replacing an N-entry whitelist) needs a clear DESTRUCTIVE confirm prompt — preview already shows the LOSING set; just need the executor to actually run it.

**Operational note:** Bot reads `SMARTLEAD_INTERNAL_API_TOKEN` at module import → restart required after any token rotation. Local dev reads from `environments/.env.dev`; prod reads from Azure App Service config.
