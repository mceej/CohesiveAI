---
name: Cohesive Smartlead campaign default settings (ideal)
description: When creating a new Cohesive customer campaign in Smartlead, these are the operator-preferred defaults. Don't blindly mirror inspiration campaigns — their pacing/follow-up settings may not match the current ideal.
type: feedback
originSessionId: b47ee0f9-2c76-422e-bbb6-6759e139331c
---
When creating a Smartlead customer campaign, set these explicitly — don't trust the API defaults or copy them from an inspiration campaign without checking.

**Ideal settings (set on create or via UI before launch):**
- `min_time_btwn_emails`: **40** (set via `/schedule` endpoint as `min_time_btw_emails`)
- `max_new_leads_per_day`: 300 (set via `/schedule` endpoint)
- `follow_up_percentage`: **40** (set via `/settings` endpoint)
- `send_as_plain_text`: **true** (set via `/settings` endpoint)
- `track_settings`: `["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"]` ← **POST input values** (set via `/settings` endpoint)
- `stop_lead_settings`: `REPLY_TO_AN_EMAIL` (set via `/settings` endpoint)

**API quirk — `track_settings` input ≠ output:** The `POST /campaigns/{id}/settings` endpoint requires `DONT_TRACK_EMAIL_OPEN` / `DONT_TRACK_LINK_CLICK`. The `GET /campaigns/{id}` response returns the same fields as `DONT_EMAIL_OPEN` / `DONT_LINK_CLICK` (without `TRACK_`). Don't round-trip GET values back to POST — the API rejects them with `400 Invalid track_settings value`.

**Working settings call:**
```python
requests.post(f"{BASE}/campaigns/{cid}/settings?api_key={KEY}", json={
    "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
    "stop_lead_settings": "REPLY_TO_AN_EMAIL",
    "send_as_plain_text": True,
    "follow_up_percentage": 40,
    "unsubscribe_text": "",
})
```

**Why:**
- Open/click tracking on cold outreach hurts deliverability (pixel + link-rewriter gets flagged). Off by default.
- Plain text mirrors human writing; HTML reads as marketing.
- 40 min throttle and 40% follow-up are the current Cohesive baseline — different from older campaigns (e.g., Bumble Bee Blinds 3236071 has 145 min / 50%, which was the older preference).

**How to apply:**
- Set these on every new customer campaign before pushing to ACTIVE. The 4-step API recipe (`reference_smartlead_campaign_creation_pipeline.md`) doesn't currently set them — extend the schedule call or add an `update-settings` call.
- When using an existing campaign as "inspiration," copy COPY (subjects/bodies/sequence shape) but NOT pacing/tracking settings without checking. Older campaigns drift from current defaults.

**Tested:** 2026-05-10 on campaign 3313692 (Alliance Insulations - Construction); operator manually set in UI and flagged the diff. Then re-tested via `/settings` API on campaigns 3313906-3313909 (Ivander Capital × 4 audiences) — discovered the `DONT_TRACK_*` input-value quirk; the call works once that's used.
