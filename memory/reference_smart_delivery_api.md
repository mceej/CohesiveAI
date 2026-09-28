---
name: Smartlead smart-delivery (spam test) API
description: Three working endpoints for deliverability tests, what each returns, the `campaign_id` FK that links tests to Smartlead campaigns, and the DKIM/SPF auth-failure axis hidden in the per-mailbox response.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
Base URL: `https://smartdelivery.smartlead.ai` (DIFFERENT from main Smartlead API at `server.smartlead.ai`)
Auth: `?api_key=...` (same `SMARTLEAD_API_KEY`)

## What smart-delivery actually does

- Sends actual campaign sequence content to ~50-100 seed inboxes at major ESPs (Gmail, Outlook, Yahoo, etc.)
- Tests **CONTENT × SENDER combined** (uses real campaign copy — unlike warmup which uses generic content)
- **Auto-replies** on delivered tests pump up warmup metrics → smart-delivery doubles as a controlled warmup amplifier
- Single test sample size is small per ESP (~1-2 emails per seed inbox per ESP) → high variance per test, **need multi-test trends to be reliable**

## Endpoint 1 — list tests

```
POST /api/v1/spam-test/report?api_key=...
Body: {} (empty)
Returns: array of test objects (capped, see "open questions" below)
```

Response per test (the test-level aggregates are already computed):
```json
{
  "spam_test_id": 413194,
  "test_name": "Rolling Suds (Schaumburg) - RE/PM/HOA - Spam Test",
  "test_type": "manual",                  // also "automated"?
  "status": "COMPLETED",
  "every_days": null,                     // recurrence interval (null = one-shot)
  "current_test_run_no": 0,
  "schedule_start_time": null,
  "test_end_date": null,
  "inbox_count": 75,
  "spam_count": 1,
  "tab_count": 0,
  "adjusted_total_email_count": 76,
  "created_at": "2026-05-04T18:58:04.989Z"
}
```

Compute `placement_pct = inbox_count / adjusted_total_email_count`.

## Endpoint 2 — single test detail (the gold endpoint)

```
GET /api/v1/spam-test/{test_id}?api_key=...
```

Returns much richer metadata, **including `campaign_id` FK to Smartlead campaign**:
```json
{
  "id": 413194,
  "campaign_id": 3249758,                 // ← FK to smart_lead_campaigns.campaignId
  "sequence_variant_id": 5900508,         // which variant tested
  "is_warmup": true,                      // whether auto-reply warmup mode is on
  "spam_filters": ["spam_assassin"],
  "provider_id": [20, 21],                // seed-pool selection
  "min_time_btwn_emails": 10,
  "min_time_unit": "minutes",
  "test_type": "manual",
  "test_run_no": 0,
  "every_days": null,
  ...
}
```

This is the join key. With `campaign_id` we can JOIN tests to `smart_lead_campaigns` natively — no need to string-match `test_name`.

## Endpoint 3 — per-mailbox results (with the hidden DKIM/SPF axis)

```
GET /api/v1/spam-test/report/mailboxes-summary?spam_test_id={test_id}&api_key=...
```

Returns array, one row per (mailbox, ESP) for that test:
```json
[
  {
    "id": 13142798,
    "from_email": "zzimmerman@usemidsixpartners.com",
    "esp": "OUTLOOK",                     // also GMAIL, YAHOO, etc.
    "total_email_count": 84,
    "inbox_count": 80,
    "tab_count": 0,
    "spam_count": 4,
    "placement_count": 12,
    "adjusted_total_count": 84,
    "dkim_pass_count": 82,                // ← AUTH FAILURE AXIS
    "dkim_fail_count": 2,                 // ← (dkim record not propagated to ESP)
    "spf_pass_count": 84,
    "spf_fail_count": 0,
    "percentages": {
      "inbox": "95.24%",
      "tab": "0.00%",
      "spam": "4.76%",
      "dkim_pass": "97.62%",
      "dkim_fail": "2.38%",
      "spf_pass": "100.00%",
      "spf_fail": "0.00%"
    }
  }
]
```

**The DKIM/SPF columns are the diagnostic gold.** They distinguish "bad placement because content fingerprinting" vs "bad placement because auth records aren't propagated to that ESP" — completely different fixes.

## Performance notes

- `mailboxes-summary` for one test: ~5 seconds typical
- For 1000 customers × 3 campaigns × 2 cohorts = ~6000 calls/snapshot run
- **Optimization**: snapshot the `latest_test_id` from previous day. Only re-fetch mailboxes-summary if test_id changed (typically once per week per customer). Most days the deliverability block is unchanged.

## Open questions to confirm before deeper builds

1. **Is `POST /spam-test/report` paginated?** Returned only 10 most-recent in our probe. Likely needs `limit` + `offset` params or a date filter.
2. **Can we filter list-tests by `campaign_id`?** Critical for per-campaign cron lookup. Worth probing `?campaign_id=X` and similar.
3. **Recurring vs manual tests in production.** All 10 visible tests had `every_days: null` and `test_type: 'manual'` — meaning operator runs each weekly test manually. If we want to auto-schedule, we need the test-create endpoint shape (not yet documented).

## Diagnostic matrix this enables (with warmup + smart-delivery + auth axes)

| Placement | DKIM/SPF | Warmup | Diagnosis | Action |
|---|---|---|---|---|
| ≥90% | passing | ≥95% | Healthy | None |
| <70% | **failing** | any | DNS auth issue | Fix DKIM/SPF — no template change |
| <70% | passing | ≥95% | **Content fingerprinting** | Regen templates with cohort-aware prompt |
| <70% | passing | <95% | Sender reputation degrading | Throttle send → 1, amp warmup, source more inboxes |
| <70% on single ESP | failing on that ESP | any | Tenant-specific auth | Verify DNS records propagated to that ESP |

Auth-failure axis was the missing piece for clean action routing — tells you WHICH remediation applies before the operator wastes effort regenerating templates that weren't the issue.
