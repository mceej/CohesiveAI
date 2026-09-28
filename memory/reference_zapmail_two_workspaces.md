---
name: zapmail-two-workspaces
description: Cohesive runs TWO ZapMail workspaces under the same API key — any code that lists/exports/touches mailboxes must iterate both or risk false-zombie classifications.
metadata: 
  node_type: memory
  type: reference
  originSessionId: 2045ac50-6519-403b-a67d-de5e10c3af97
---

Cohesive's ZapMail account has **two workspaces** sharing one API key. They're addressed via the `x-workspace-key` header on every API call.

| Workspace | UUID | Approx volume (2026-05-21) |
|---|---|---|
| **Cohesive AI** (default / "currentWorkspace") | `f11b56d9-de5f-4b05-9f4c-179039dd4dd8` | ~13K Microsoft + ~4K Google mailboxes |
| **Cohesive AI Annual** | `2c4acace-2588-4108-8dea-2c2c5f0515cb` | ~1.1K Microsoft + ~295 Google mailboxes |

**How to enumerate dynamically**: `GET https://api.zapmail.ai/api/v2/workspaces` with the auth header returns `data.currentWorkspace` (one object) plus `data.workspaces` (array of OTHER workspaces — excludes current). To get the full list: `[currentWorkspace["id"]] + [w["id"] for w in workspaces]`. Doc: https://docs.zapmail.ai/retrieve-all-workspaces-13489896e0

**Why this matters**: Most code in `cohesive-slack-bots/bots/investigation/skills/provision_inboxes.py` hardcoded the default workspace UUID directly in the `_zm_request` headers. Any feature that:

- Looks up mailboxes by domain (`GET mailboxes/list`)
- Exports mailboxes to a downstream tool (`POST exports/mailboxes`)
- Counts inventory
- Migrates/renames/deletes mailboxes

...will MISS the Annual workspace's mailboxes if it doesn't iterate both. In the reconnect-from-zapmail flow this produced a false-zombie classification (mailbox showed as "deleted from ZapMail" when it was actually fine, just in the other workspace).

**Pattern to follow** (codified in PR #38 r4 of cohesive-slack-bots):
1. Make `workspace_key` an explicit param threaded through `_zm_request` and its public callers (`_zm_get`, `_zm_post`, `_zm_post_raw`); default = "Cohesive AI" UUID to keep existing callers working.
2. New `_list_workspace_ids()` helper in the skill — fetches `/workspaces`, caches per-process, falls back to default-only on error.
3. For lookups: iterate workspaces × providers (workspaces outer since most inventory is in default; ~2 GETs typical, 4 worst case).
4. When you act on a found mailbox (`POST exports/mailboxes`, mailbox update, etc.) you MUST pass the same workspace_key that found it — exports/mutations are workspace-scoped and a mismatch silently no-ops or hits the wrong mailbox.

**Zombie classification rule**: require EVERY (workspace, provider) combination to return a clean "not found" before declaring a mailbox a zombie. Any errored lookup with no successful find anywhere → `lookup_failed`, not zombie (caller should retry, not give up). Same logic as the one-provider-error bug Codex flagged earlier, extended to the workspace axis.

**Why:** Operator caught this gap in r4 review of PR #38. False-zombie classifications would have told operators to attach pre-warmed replacements when Annual-workspace inboxes were actually recoverable.

**How to apply:** When touching any ZapMail mailbox lookup, mutation, or export code, audit for hardcoded workspace UUIDs. Update to iterate via `_list_workspace_ids()` (or its equivalent in the cohesive-app side if one exists). The cohesive-app side (`backend/clients/zapmail/`) may have the same issue — worth a cross-repo check before shipping anything ZapMail-wide.

Related memory: [[reference_zapmail_api_quirks]] — covers v1/v2, x-service-provider, status field quirks.
