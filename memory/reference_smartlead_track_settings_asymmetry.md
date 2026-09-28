---
name: smartlead-track-settings-read-write-asymmetry
description: "Smartlead's POST /campaigns/{id}/settings expects `DONT_TRACK_EMAIL_OPEN` / `DONT_TRACK_LINK_CLICK`, but GET /campaigns/{id} returns the same fields as `DONT_EMAIL_OPEN` / `DONT_LINK_CLICK`. Naive round-trip fails with 400."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 97ebcbe2-035f-412d-8006-beb127146c81
---

When mirroring campaign settings from one Smartlead campaign onto another, **do not pass `track_settings` straight from GET to POST**. The endpoint values diverge.

| GET returns | POST expects |
|---|---|
| `DONT_EMAIL_OPEN` | `DONT_TRACK_EMAIL_OPEN` |
| `DONT_LINK_CLICK` | `DONT_TRACK_LINK_CLICK` |
| `DONT_REPLY_TO_AN_EMAIL` | `DONT_TRACK_REPLY_TO_AN_EMAIL` |

Round-tripping unconverted produces: `400 {"error":"Invalid track_settings value - DONT_EMAIL_OPEN"}`

**Why:** Discovered 2026-05-14 while mirroring J&D Painting fake-name campaign settings. cohesive-app's `backend/clients/smartlead/campaign.ts:173 convertTrackSetting` already implements this mapping for the same reason.

**How to apply:** Any script that reads campaign settings via GET and pushes them back via POST must apply the mapping. The cohesive-app TS client handles this — Python ad-hoc scripts often don't.

Other settings fields (`stop_lead_settings`, `unsubscribe_text`, `send_as_plain_text`, `follow_up_percentage`, `enable_ai_esp_matching`) round-trip cleanly. Only `track_settings` has the asymmetry.

Related: [[reference_fake_name_twin_pattern]] (where the mirror is commonly used).
