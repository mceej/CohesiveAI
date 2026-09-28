---
name: reference-smartlead-email-accounts-pagination-unreliable
description: "Smartlead's offset-paginated /email-accounts/ public endpoint silently drops pages — use Hasura GraphQL for exact account counts/lists."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 3837207d-3558-4f20-a0e0-f0dc86673c0f
---

The Smartlead public API `GET /api/v1/email-accounts/?offset=&limit=` is **unreliable for full enumeration**. Discovered 2026-05-21 (House Pro Digital inbox fix-up):

- Two back-to-back full paginations returned **different totals** (6001 vs 5501 accounts).
- A `from_email ILIKE '%housepro%'` search via pagination found **93** matches; the true count was **191**. Pagination silently dropped ~half.
- Cause: transient timeouts / short pages mid-pagination. Breaking the loop on `len(batch) < limit` compounds it (a transient short page ends pagination early).

**Correct approach — query Hasura GraphQL directly** (`https://fe-gql.smartlead.ai/v1/graphql`, internal JWT bearer token):

```graphql
# exact count
{ email_accounts_aggregate(where: {from_email: {_ilike: "%housepro%"}}) { aggregate { count } } }

# full list (table is `email_accounts`, NOT `email_account`)
query { email_accounts(
  where: {_or: [{from_email: {_ilike: "%housepro%"}}, {from_name: {_ilike: "%housepro%"}}]},
  limit: 2000
) { id from_email from_name client_id is_smtp_success is_imap_success } }
```

One query, exact, no pagination flakiness. Hasura reads work with just a signature-valid JWT (see [[reference_smartlead_internal_token]]).

If you must use the offset endpoint, page until **3 consecutive empty** pages (not until first short page) and dedupe by `id`.

Related: [[reference_smartlead_campaign_creation_pipeline]] mentions paginating `/email-accounts/` for inbox search — prefer Hasura instead.
