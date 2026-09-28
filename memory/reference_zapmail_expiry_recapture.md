---
name: ZapMail expireOn fields + churn-recapture mechanics
description: Two distinct expireOn fields (mailbox monthly + domain yearly) + autoRenew flag enable a churn-recapture automation — capture warmed inboxes from churning customers BEFORE ZapMail deletes them at billing rollover.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
ZapMail bills monthly per mailbox, yearly per domain. When customers churn, their inboxes will be deleted at the next billing date — but **between churn and deletion, those inboxes are still warmed and functional**, eligible for reassignment to other customers who need supply.

## The fields (queryable via `GET /api/v2/domains?contains=<domain>`)

**Domain-level:**
| Field | Type | Meaning | Example |
|---|---|---|---|
| `expireOn` | ISO 8601 | Annual registration expiry | `2027-03-04T23:59:59.000Z` |
| `autoRenew` | bool | Whether registration auto-renews | `false` |
| `registeredOn` | ISO 8601 | Original registration date | `2026-03-04T14:03:08.000Z` |
| `unusedDomainNotification` | string\|null | Set when ZapMail flags domain as unused | usually `null` |

**Mailbox-level** (from `mailboxes/list` → domains[].mailboxes[]):
| Field | Type | Meaning | Example |
|---|---|---|---|
| `expireOn` | ISO 8601 | **Monthly mailbox subscription expiry** (the one that matters for churn-recapture) | `2026-05-06T23:59:59.000Z` |
| `assignedOn` | ISO 8601 | When this mailbox was assigned to a person | `2026-03-07T14:24:50.058Z` |
| `isWarmedUp` | bool | ZapMail's view of warmup completion | `true` |
| `status` | string | `ACTIVE`, others TBD | `ACTIVE` |

## The actual deletion timeline

For `gomethodmaids.co` (probed 2026-05-04):
- Mailbox `expireOn`: 2026-05-06 (subscription expires)
- UI showed deletion date: 2026-06-03
- → ZapMail keeps mailboxes for ~28 days after expiry as a grace window before actual deletion

So the recapture window is **approximately (mailbox.expireOn) → (mailbox.expireOn + 28 days)**. Inboxes are dead-to-customer at expireOn but still recoverable for a month.

## The churn-recapture trigger logic

```
1. Identify churning customers:
   SELECT po.* FROM platform_organizations po WHERE po.paused = true

2. For each churning customer's domains:
   GET /api/v2/domains?contains=<customer_domain>
   → Get all domain_ids + mailbox-level expireOn

3. Eligible-for-recapture window:
   mailbox.status = ACTIVE
   AND mailbox.isWarmedUp = true                          # warmup investment is salvageable
   AND mailbox.expireOn BETWEEN (NOW - 28d) AND (NOW + 14d)  # within recapture window
   AND domain.autoRenew = false                            # confirms not getting renewed
   AND mailbox NOT YET ATTACHED to any active campaign     # already detached or low-value

4. Match against demand:
   SELECT customers WHERE inbox_send_capacity_used > 80%
   AND has_room_for_more_inboxes
   AND NOT same_org_as_churning_customer (avoid weird optics)

5. Action options:
   a. ALERT operator with details (safest v1)
   b. Auto-detach from churning org → retag → attach to needier customer
   c. Bonus: extend `domain.autoRenew = true` if recapture is committed
```

## What's automatable vs not

**Automatable end-to-end** (all data exposed):
- Detection of churn + impending deletion
- Eligibility filtering
- Operator alert with actionable list

**Possibly automatable but needs ZapMail behavior verification:**
- Reassignment of mailbox ownership across customers (does ZapMail support this, or only delete-and-recreate?)
- Renewal extension (`POST /api/v2/domains/{id}/renew`?) — endpoint not yet probed
- Detaching/reattaching domain forwarding when ownership changes

## Open follow-up probes

1. Is there a `POST /api/v2/domains/{id}/renew` endpoint to extend autoRenew when we want to keep an inbox?
2. Does `unusedDomainNotification` reliably flag inactive domains BEFORE expiry? Could be a leading signal.
3. Cross-customer mailbox transfer — UI says "transfer," `transferInternally: true` field on domain — does the API expose a `POST /domains/transfer/internal` for moving a mailbox between Cohesive's customer cohorts?

## Why this matters strategically

Pre-warmed inbox supply is the bottleneck for "we need more send capacity NOW" triage actions (e.g., when a customer's inboxes are tanking and we want to add fresh ones). Buying new ones takes 24-72h to warm. Reusing churned-customer inboxes that are ALREADY warmed is the only fast supply lever.

Today this is a manual process if it happens at all. With this data exposure it becomes a daily cron candidate.
