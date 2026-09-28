---
name: Smartlead internal API token mechanics
description: How `SMARTLEAD_INTERNAL_API_TOKEN` works, why "rotation" alone often doesn't fix 401s, and how to grab a genuinely fresh token.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
The bot's "internal" Smartlead REST endpoints (`server.smartlead.ai/api/email-campaigns/...`) use a JWT bearer token via env var `SMARTLEAD_INTERNAL_API_TOKEN`. Different from the public `?api_key=` used by `api.smartlead.ai/api/v1/...`.

**Two different validators behind the same token:**
- **Hasura GraphQL** (`fe-gql.smartlead.ai/v1/graphql`) — validates JWT signature only. As long as signature is good and `exp` claim hasn't passed, accepts. No session lookup. *Reads keep working*.
- **REST internal** (`server.smartlead.ai/api/...`) — validates against a server-side **session** table. When someone logs out, rotates, or Smartlead invalidates the session, the JWT becomes a 401 with body `"Session expired. Please login again."` even if the JWT itself isn't `exp`-expired. *Writes break*.

**Why "rotation" doesn't always fix 401s:**
- A token that was generated weeks ago (look at `iat` in the JWT payload) likely has a dead session even if it's freshly placed in env config.
- Smartlead bumps `token_version` (visible in JWT payload as `user.token_version`) when invalidating en masse. v2 tokens died when v3 rolled out (~2026-04-27).

**How to get a genuinely fresh token:**
1. Open Smartlead in a browser, log in (or use an actively-used tab).
2. DevTools → Network → click anywhere in the UI to fire a request to `server.smartlead.ai/api/...`.
3. Copy the `Authorization: Bearer …` header from that request. `iat` should be from minutes ago.
4. Don't log out of that browser session afterward — it kills the token immediately.
5. Multiple people logging in as the same user can invalidate each other.

**Verifying a token works:**
```python
# Hasura probe (will pass even on dead-session tokens):
requests.post('https://fe-gql.smartlead.ai/v1/graphql',
  headers={'Authorization': f'Bearer {token}'},
  json={'query': '{ __typename }'})
# REST probe (the real test — will 401 if session is dead):
requests.post('https://server.smartlead.ai/api/email-campaigns/delete-email-campaign-multiple-leads',
  headers={'Authorization': f'Bearer {token}'},
  json={'campaignId': '<known>', 'emailLeadIds': [], 'emailLeadMapIds': []})
# Empty arrays = no actual deletion; you'll get 400 (validation) on success or 401 (auth) on dead session.
```

**Where the bot loads it from:**
- Local: `cohesive-slack-bots/environments/.env.dev` (read at module import, see `shared/smartlead_internal.py:24`)
- Prod: Azure App Service config (env var injected at container start)
- **Either way: bot must restart to pick up a new value.** Editing the file or Azure config doesn't notify the running process.
