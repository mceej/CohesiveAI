---
name: smartlead-campaign-preview-url
description: "Correct Smartlead campaign URL path for operator preview is /analytics, NOT /sequence. Use this for staging PREVIEW campaigns and any hand-off link."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 3681ecf1-1028-47bc-b9b4-7e51db6e7f34
---

When handing back a Smartlead campaign link for operator review (e.g. staging PREVIEW campaigns per [[reference_smartlead_staging_preview_campaigns]]), the correct URL path is:

```
https://app.smartlead.ai/app/email-campaign/{id}/analytics
```

NOT `/sequence`. The operator opens campaigns via the analytics view to see the preview of rendered copy. Repeatedly handing over `/sequence` URLs is wrong and the operator has flagged it multiple times.

**How to apply:**
- Any time you create or reference a Smartlead campaign URL for the operator (PREVIEW staging clones, newly-created customer campaigns, regen drops), use `/analytics`.
- Applies to all hand-off links, not just regens.

Corrected 2026-05-24 after I handed back `/sequence` URLs for Bangers & Dinks PREVIEW campaigns 3391690 + 3391692.

**Repeat slip 2026-05-24:** handed back `/sequence` URL twice in a single session for campaign 3392076 (Insurance Business Outreach draft template) even with this memory loaded. Operator response was emphatic ALL-CAPS. There is no scenario in which `/sequence` is the right link to hand the operator — `/sequence` is the editing view, `/analytics` is the operator review view. If I'm typing `app.smartlead.ai/app/email-campaign/{id}/` I should auto-complete `analytics`. Never `sequence`. Never `summary`. Never the bare id.
