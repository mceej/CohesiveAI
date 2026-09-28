---
name: smartlead-public-api-key
description: "The Smartlead public REST API key (server.smartlead.ai/api/v1, passed as ?api_key=) rotates periodically. Rotation symptom = HTTP 401 {\"message\":\"Invalid API Key\"}. Current value lives in CLAUDE.md; ask operator for the new suffix when 401s appear."
metadata: 
  node_type: memory
  type: reference
  originSessionId: e353d30e-9250-4f5c-95bf-cf7f9ed22406
---

The Smartlead **public** REST API key (base `https://server.smartlead.ai/api/v1`, passed as `?api_key=`) is rotated by the operator from time to time. The account/prefix stays the same; only the suffix after the underscore changes.

- Stable prefix: `417795c1-5d23-4490-8917-3525793920dd_`
- Suffix as of 2026-05-17: `m87528t` (previous: `7x9j8yh`)
- **Rotation symptom:** every call returns HTTP 401 `{"message":"Invalid API Key"}` — including `/campaigns` list, not just one campaign. (A single-campaign 401 with others working = permissions/wrong workspace, NOT rotation.)
- **Canonical source of truth:** the Smartlead API section of `/Users/kevinzhang/Documents/Automation Projects/CLAUDE.md`. This memory will go stale just like CLAUDE.md — when 401s appear, ask the operator for the new suffix and update CLAUDE.md, don't trust the suffix written here.

This is the **public** key — distinct from the Smartlead **internal/Hasura** session token in [[smartlead-internal-token]] (different mechanics, different failure mode).
