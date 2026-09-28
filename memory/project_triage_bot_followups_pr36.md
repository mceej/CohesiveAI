---
name: triage-bot-followups-pr36
description: Two parked operator-requested triage bot followups after PR
metadata: 
  node_type: memory
  type: project
  originSessionId: 2045ac50-6519-403b-a67d-de5e10c3af97
---

After cohesive-slack-bots PR #36 (recent reply-rate windows + sends history + disconnected inbox display) the operator parked two followups that mirror the manual UI triage flow. Both are NOT yet built.

**1. Auto-export-and-reconnect disconnected inboxes from ZapMail**

PR #36 surfaces disconnected inbox addresses inline (e.g., "🔌 Disconnected: alice@x.com (SMTP+IMAP, 25/d), ..."). The followup: a triage-bot subcommand that takes those addresses, checks whether each one exists in ZapMail, and automatically re-exports the still-living ones back into Smartlead to recover the SMTP/IMAP connection. Manual UI triage already does this — codify the same flow as a one-liner.

Build notes:
- Look at the existing manual UI triage to see exactly what "re-export from ZapMail" sequence is.
- ZapMail API quirks per memory `[[reference_zapmail_api_quirks]]`: v1 doesn't surface Google domains — use v2 with `x-service-provider` header; `domain.status != mailbox.status`; Outlook tenant has 24-72h SLA.
- Zombie guard per memory `[[reference_warmup_reenable]]`: ~70% of warmup-off accounts are ZapMail-deleted. Same applies here — disconnected ≠ recoverable. Must verify the inbox still exists in ZapMail before attempting re-export.
- Likely shape: `triage <customer>` → bot shows disconnected list → operator types `reconnect 1` (or `reconnect 1,3` for specific campaigns) → bot attempts ZapMail re-export per `[[feedback_explicit_confirms]]` (don't bundle the destructive step into the diagnostic).

**2. Sequential refill if a single refill doesn't add enough net-new contacts**

Today: `refill` triggers ONE scrape. If that scrape returns too few net-new leads after dedup, the operator manually fires another refill.

**Correction (2026-05-21)**: Earlier draft of this memory claimed "manual UI triage already chains these automatically." That is WRONG. Verified via Explore agent against cohesive-app `backend/services/triage/`: each campaign gets exactly ONE refill per triage job, hardcoded `dataSource: COHESIVE`, no retry-count field on `CampaignTriageJob`, no escalation, terminal state on refill failure is `require_manual_scrape`. The `tryFollowUpRefill` function referenced in a code comment doesn't exist. So this followup is BRAND NEW behavior — no UI pattern to mirror.

Build notes:
- "Too small" heuristic needs to be defined — probably "after dedup, net-new < some absolute floor (e.g. 500)" OR "net-new < X% of remaining leads needed".
- Will interact with existing yield-decay reality per memory `[[reference_prospectr_workflow]]` (EXTRA1-N rounds yield 0.9 → 0.08/query) — so the retry cap matters; chasing diminishing yields is wasted budget.
- Coordinate with the existing refill flags in PR #21 work: `bd` (Brightdata), `mc` (multi-contacts), `no_outlook`. Sequential retries probably want to escalate (e.g. round 1 = cohesive scraper, round 2 = BD).
- Should NOT auto-refill on a fresh campaign with a brand-new scrape query — the first scrape returning small is a diagnostic signal, not a "retry harder" trigger.

Both items are NOT in flight. PR #36 is the parent; build on top of it once merged.

**Why:** Operator wants to close the gap between manual-UI triage and Slack-bot triage so the bot becomes the canonical entry point, with the manual flow as fallback only.

**How to apply:** When these come up, check the manual UI triage script first to lift the exact sequencing — don't re-derive from scratch.

**Update 2026-05-21:** Item #1 (auto-reconnect from ZapMail) is implemented and under review as cohesive-slack-bots PR #38 (`feat/triage-reconnect-disconnected-zapmail`). Includes ZapMail re-export → 2s propagation → Smartlead verify → warmup re-enable → per-campaign reallocate/reschedule. Four Codex review rounds: r1 (P2/P3 cleanup), r2 (strict 2xx check + always-verify + zombie-vs-lookup-failed split), r3 (one-provider-error fix), r4 (multi-workspace iteration). See [[zapmail-two-workspaces]] for the workspace constant. Item #2 (sequential refill) still parked.

**Cohesive-app follow-up (parked, queued behind PR #38 finalization):** cohesive-app has the SAME multi-workspace gap as the slack bot did pre-r4 — `backend/clients/zapmail/index.ts:queryZapMail` never sets `x-workspace-key`, so every cohesive-app ZapMail call defaults to the "Cohesive AI" workspace and silently skips "Cohesive AI Annual". Affected consumers: `interval/emailAction.ts:exportZapMailInboxesToSmartlead` (blast export to Smartlead skips Annual mailboxes), `backend/services/triage/index.ts:redirectDomainsForCampaign` (Annual-workspace domains attached to triaged campaigns silently skipped during forwarding cleanup), `backend/services/request-more.ts` (same pattern). Design proposal drafted but NOT implemented — Codex review of the design is queued behind PR #38 completion. Two patterns proposed: (1) list-style funcs (`getZapMailDomains`, `getZapMailMailboxesWithPagination`) aggregate across workspaces transparently and embed `workspaceKey` in returned items; (2) act-on-IDs funcs (`exportZapMailMailboxes` with ids, `addDomainForwarding`) require explicit `workspaceKey` from caller (grouped by workspace when IDs span multiple). New `listZapMailWorkspaces()` helper mirrors slack bot's `_list_workspace_ids`. Behavior change: blast export now includes Annual.
